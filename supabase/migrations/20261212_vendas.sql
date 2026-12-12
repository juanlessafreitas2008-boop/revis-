-- Vendas pela Wiapy (12/12/2026). Veja supabase/LEIA.md, seção "Vendas".
-- Fluxo: Wiapy avisa a função `wiapy` -> registrar_compra() grava em `compras`
-- e libera o plano de quem tem conta com o mesmo e-mail. Quem criar conta depois
-- com esse e-mail ganha o plano sozinho (gatilho). Quem usa outro e-mail no app
-- resgata pela tela "Adicionar e-mail da compra" (resgatar_compra).

-- acesso liberado só para quem comprou
alter table public.assinaturas add column if not exists ativo boolean not null default false;

-- qual produto da Wiapy libera qual plano (o Juan preenche com os IDs dos produtos)
create table public.produtos_wiapy (
  produto_id text primary key,
  plano text not null check (plano in ('essencial','pro')),
  nome text
);
alter table public.produtos_wiapy enable row level security;

-- cada pagamento recebido da Wiapy
create table public.compras (
  payment_id text primary key,
  email text not null,
  nome text,
  produto_id text,
  produto text,
  plano text not null check (plano in ('essencial','pro')),
  status text not null,
  valor int,
  user_id uuid references auth.users(id) on delete set null,
  criado timestamptz not null default now(),
  atualizado timestamptz not null default now()
);
create index compras_email_idx on public.compras (lower(email));
create index compras_user_idx on public.compras (user_id);
alter table public.compras enable row level security;
create policy "ver as proprias compras" on public.compras for select to authenticated using ((select auth.uid()) = user_id);

-- recalcula o plano de uma conta a partir das compras pagas dela
create or replace function public.aplicar_plano(p_user uuid)
returns void language plpgsql security definer set search_path = '' as $$
declare v_plano text; v_pago timestamptz;
begin
  select case when bool_or(plano = 'pro') then 'pro' else 'essencial' end, min(criado)
    into v_plano, v_pago
    from public.compras where user_id = p_user and status = 'paid';
  insert into public.assinaturas (user_id) values (p_user) on conflict do nothing;
  if v_pago is null then
    update public.assinaturas set ativo = false, plano = 'essencial', vitalicio = false where user_id = p_user;
  else
    update public.assinaturas set ativo = true, plano = v_plano, vitalicio = true, pago_em = coalesce(pago_em, v_pago) where user_id = p_user;
  end if;
end $$;

-- grava o aviso da Wiapy (chamada só pela função `wiapy`, com a chave de serviço)
create or replace function public.registrar_compra(
  p_payment text, p_email text, p_nome text, p_produto_id text, p_produto text,
  p_status text, p_valor int
) returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  v_plano text; v_user uuid; v_antes text; v_hoje date := (now() at time zone 'America/Sao_Paulo')::date;
begin
  select plano into v_plano from public.produtos_wiapy where produto_id = p_produto_id;
  if v_plano is null then v_plano := case when p_produto ~* '\mpro\M' then 'pro' else 'essencial' end; end if;
  select status into v_antes from public.compras where payment_id = p_payment;
  select id into v_user from auth.users where lower(email) = lower(p_email) limit 1;

  insert into public.compras (payment_id, email, nome, produto_id, produto, plano, status, valor, user_id)
  values (p_payment, lower(p_email), p_nome, p_produto_id, p_produto, v_plano, p_status, p_valor, v_user)
  on conflict (payment_id) do update set status = excluded.status, atualizado = now(),
    user_id = coalesce(public.compras.user_id, excluded.user_id);

  select user_id into v_user from public.compras where payment_id = p_payment;

  -- contador de vagas: soma na primeira aprovação, tira no estorno/chargeback
  if p_status = 'paid' and v_antes is distinct from 'paid' then
    update public.vagas set vendidas = vendidas + 1,
      hoje = case when data = v_hoje then hoje + 1 else 1 end, data = v_hoje where id = 1;
  elsif p_status in ('refunded','chargedback') and v_antes = 'paid' then
    update public.vagas set vendidas = greatest(vendidas - 1, 0) where id = 1;
  end if;

  if v_user is not null then perform public.aplicar_plano(v_user); end if;
  return jsonb_build_object('plano', v_plano, 'conta', v_user is not null);
end $$;

-- conta nova: ganha a assinatura e pega as compras feitas com o mesmo e-mail
create or replace function public.nova_conta()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.assinaturas (user_id) values (new.id) on conflict do nothing;
  update public.compras set user_id = new.id, atualizado = now()
    where user_id is null and lower(email) = lower(new.email);
  if found then perform public.aplicar_plano(new.id); end if;
  return new;
end $$;

-- "Adicionar e-mail da compra": a pessoa logada traz para a conta dela
-- as compras pagas, ainda sem dono, feitas com outro e-mail.
create or replace function public.resgatar_compra(p_email text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_user uuid := auth.uid(); v_n int;
begin
  if v_user is null then return jsonb_build_object('ok', false, 'motivo', 'entrar'); end if;
  update public.compras set user_id = v_user, atualizado = now()
    where user_id is null and status = 'paid' and lower(email) = lower(trim(p_email));
  get diagnostics v_n = row_count;
  if v_n = 0 then
    if exists (select 1 from public.compras where lower(email) = lower(trim(p_email)) and status = 'paid' and user_id = v_user) then
      return jsonb_build_object('ok', true, 'ja', true);
    end if;
    return jsonb_build_object('ok', false, 'motivo', 'nao_achou');
  end if;
  perform public.aplicar_plano(v_user);
  return jsonb_build_object('ok', true, 'compras', v_n);
end $$;

revoke execute on function public.aplicar_plano(uuid) from public, anon, authenticated;
revoke execute on function public.registrar_compra(text, text, text, text, text, text, int) from public, anon, authenticated;
revoke execute on function public.nova_conta() from public, anon, authenticated;
revoke execute on function public.resgatar_compra(text) from public, anon;
grant execute on function public.resgatar_compra(text) to authenticated;

-- (aplicada à parte: wiapy_token_aprendido) resumo SHA-256 do token da Wiapy, aprendido no 1º aviso
create table public.config_privada (
  chave text primary key,
  valor text not null,
  criado timestamptz not null default now()
);
alter table public.config_privada enable row level security;
