-- Pacotes extras do professor (14/12/2026): Planejamento anual, Avaliações prontas e Datas comemorativas.
-- Vendidos na Wiapy como produto próprio (R$ 9,90, vitalício) e como orderbump dos planos.
-- A função `wiapy` separa os produtos de cada venda: os pacotes vão para registrar_pacote();
-- o plano (Essencial/Pro) continua em registrar_compra(). Uma compra só de pacote NÃO libera o plano
-- nem conta nas vagas do lançamento.

alter table public.assinaturas add column if not exists pacotes text[] not null default '{}';

-- qual produto da Wiapy é qual pacote (preenchido com os IDs reais; o título também serve de reserva)
alter table public.produtos_wiapy alter column plano drop not null;
alter table public.produtos_wiapy add column if not exists pacote text check (pacote in ('planejamento','avaliacoes','datas'));

-- cada pacote pago (um pagamento pode trazer vários: plano + orderbumps)
create table if not exists public.compras_pacotes (
  payment_id text not null,
  pacote text not null check (pacote in ('planejamento','avaliacoes','datas')),
  email text not null,
  produto_id text,
  produto text,
  status text not null,
  valor int,
  user_id uuid references auth.users(id) on delete set null,
  criado timestamptz not null default now(),
  atualizado timestamptz not null default now(),
  primary key (payment_id, pacote)
);
create index if not exists compras_pacotes_email_idx on public.compras_pacotes (lower(email));
create index if not exists compras_pacotes_user_idx on public.compras_pacotes (user_id);
alter table public.compras_pacotes enable row level security;
drop policy if exists "ver os proprios pacotes" on public.compras_pacotes;
create policy "ver os proprios pacotes" on public.compras_pacotes for select to authenticated using ((select auth.uid()) = user_id);

-- recalcula os pacotes de uma conta a partir dos pagamentos aprovados
create or replace function public.aplicar_pacotes(p_user uuid)
returns void language plpgsql security definer set search_path = '' as $$
begin
  insert into public.assinaturas (user_id) values (p_user) on conflict do nothing;
  update public.assinaturas set pacotes = coalesce((
    select array_agg(distinct pacote order by pacote) from public.compras_pacotes where user_id = p_user and status = 'paid'
  ), '{}') where user_id = p_user;
end $$;

-- grava um pacote do aviso da Wiapy (chamada só pela função `wiapy`)
create or replace function public.registrar_pacote(
  p_payment text, p_email text, p_produto_id text, p_produto text, p_status text, p_valor int
) returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_pacote text; v_user uuid;
begin
  select pacote into v_pacote from public.produtos_wiapy where produto_id = p_produto_id and pacote is not null;
  if v_pacote is null then
    v_pacote := case
      when p_produto ~* 'planejamento' then 'planejamento'
      when p_produto ~* 'avalia' then 'avaliacoes'
      when p_produto ~* 'datas' then 'datas' end;
  end if;
  if v_pacote is null then return jsonb_build_object('pacote', null); end if;
  select id into v_user from auth.users where lower(email) = lower(p_email) limit 1;
  insert into public.compras_pacotes (payment_id, pacote, email, produto_id, produto, status, valor, user_id)
  values (p_payment, v_pacote, lower(p_email), p_produto_id, p_produto, p_status, p_valor, v_user)
  on conflict (payment_id, pacote) do update set status = excluded.status, atualizado = now(),
    user_id = coalesce(public.compras_pacotes.user_id, excluded.user_id);
  select user_id into v_user from public.compras_pacotes where payment_id = p_payment and pacote = v_pacote;
  if v_user is not null then perform public.aplicar_pacotes(v_user); end if;
  return jsonb_build_object('pacote', v_pacote, 'conta', v_user is not null);
end $$;

-- conta nova: também pega os pacotes comprados com o mesmo e-mail
create or replace function public.nova_conta()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.assinaturas (user_id) values (new.id) on conflict do nothing;
  update public.compras set user_id = new.id, atualizado = now()
    where user_id is null and lower(email) = lower(new.email);
  if found then perform public.aplicar_plano(new.id); end if;
  update public.compras_pacotes set user_id = new.id, atualizado = now()
    where user_id is null and lower(email) = lower(new.email);
  if found then perform public.aplicar_pacotes(new.id); end if;
  return new;
end $$;

-- "Adicionar e-mail da compra": traz também os pacotes
create or replace function public.resgatar_compra(p_email text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_user uuid := auth.uid(); v_n int; v_p int;
begin
  if v_user is null then return jsonb_build_object('ok', false, 'motivo', 'entrar'); end if;
  update public.compras set user_id = v_user, atualizado = now()
    where user_id is null and status = 'paid' and lower(email) = lower(trim(p_email));
  get diagnostics v_n = row_count;
  update public.compras_pacotes set user_id = v_user, atualizado = now()
    where user_id is null and status = 'paid' and lower(email) = lower(trim(p_email));
  get diagnostics v_p = row_count;
  if v_n + v_p = 0 then
    if exists (select 1 from public.compras where lower(email) = lower(trim(p_email)) and status = 'paid' and user_id = v_user)
      or exists (select 1 from public.compras_pacotes where lower(email) = lower(trim(p_email)) and status = 'paid' and user_id = v_user) then
      return jsonb_build_object('ok', true, 'ja', true);
    end if;
    return jsonb_build_object('ok', false, 'motivo', 'nao_achou');
  end if;
  if v_n > 0 then perform public.aplicar_plano(v_user); end if;
  if v_p > 0 then perform public.aplicar_pacotes(v_user); end if;
  return jsonb_build_object('ok', true, 'compras', v_n, 'pacotes', v_p);
end $$;

revoke execute on function public.aplicar_pacotes(uuid) from public, anon, authenticated;
revoke execute on function public.registrar_pacote(text, text, text, text, text, int) from public, anon, authenticated;
revoke execute on function public.nova_conta() from public, anon, authenticated;
revoke execute on function public.resgatar_compra(text) from public, anon;
grant execute on function public.resgatar_compra(text) to authenticated;
