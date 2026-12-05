-- Aplicada no projeto reviso (gjfycnjiasdozawkcnup) em 05/12/2026. Veja supabase/LEIA.md.

-- Estado do app de cada pessoa (filhos, materiais, preferências) em um JSON
create table public.estados (
  user_id uuid primary key references auth.users(id) on delete cascade,
  dados jsonb not null default '{}'::jsonb,
  atualizado timestamptz not null default now()
);
alter table public.estados enable row level security;
create policy "ver o proprio estado" on public.estados for select to authenticated using ((select auth.uid()) = user_id);
create policy "criar o proprio estado" on public.estados for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "atualizar o proprio estado" on public.estados for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);

-- Plano de cada pessoa: só o servidor (ou o Juan no painel) altera
create table public.assinaturas (
  user_id uuid primary key references auth.users(id) on delete cascade,
  plano text not null default 'essencial' check (plano in ('essencial','pro')),
  vitalicio boolean not null default false,
  pago_em timestamptz,
  obs text,
  criado timestamptz not null default now()
);
alter table public.assinaturas enable row level security;
create policy "ver a propria assinatura" on public.assinaturas for select to authenticated using ((select auth.uid()) = user_id);

-- Uso da IA por semana (contado pela função do servidor)
create table public.uso_ia (
  user_id uuid not null references auth.users(id) on delete cascade,
  semana date not null,
  chamadas int not null default 0,
  primary key (user_id, semana)
);
alter table public.uso_ia enable row level security;
create policy "ver o proprio uso" on public.uso_ia for select to authenticated using ((select auth.uid()) = user_id);

-- Rodízio das chaves do Gemini (qual usar primeiro); só o servidor lê
create table public.ia_rodizio (
  id int primary key default 1 check (id = 1),
  proxima int not null default 0,
  atualizado timestamptz not null default now()
);
insert into public.ia_rodizio (id, proxima) values (1, 0);
alter table public.ia_rodizio enable row level security;

-- Vagas do lançamento (o site lê; o Juan atualiza no painel)
create table public.vagas (
  id int primary key default 1 check (id = 1),
  total int not null default 100,
  vendidas int not null default 0,
  hoje int not null default 0,
  data date
);
insert into public.vagas (id, total, vendidas, hoje, data) values (1, 100, 2, 2, '2026-12-04');
alter table public.vagas enable row level security;
create policy "todos veem as vagas" on public.vagas for select to anon, authenticated using (true);

-- Toda conta nova ganha uma assinatura Essencial
create or replace function public.nova_conta()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.assinaturas (user_id) values (new.id) on conflict do nothing;
  return new;
end $$;
create trigger ao_criar_conta after insert on auth.users for each row execute function public.nova_conta();

-- Soma 1 ao uso da semana (chamada só pelo servidor)
create or replace function public.contar_uso(p_user uuid, p_semana date)
returns int language sql security definer set search_path = '' as $$
  insert into public.uso_ia (user_id, semana, chamadas) values (p_user, p_semana, 1)
  on conflict (user_id, semana) do update set chamadas = public.uso_ia.chamadas + 1
  returning chamadas;
$$;
revoke execute on function public.contar_uso(uuid, date) from public, anon, authenticated;
revoke execute on function public.nova_conta() from public, anon, authenticated;
