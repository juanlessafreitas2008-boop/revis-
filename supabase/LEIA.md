# Supabase da Revisô

Projeto: **reviso** (id `gjfycnjiasdozawkcnup`, região São Paulo).
URL: https://gjfycnjiasdozawkcnup.supabase.co

## Tabelas (todas com RLS: cada pessoa só vê o que é dela)
- `estados`: tudo do app de cada conta (filhos, materiais, revisões, preferências), em JSON.
- `assinaturas`: plano de cada conta (`essencial` ou `pro`). Toda conta nova nasce Essencial.
  Para liberar o Pro de quem pagou: Table Editor → assinaturas → mude `plano` para `pro` (e `vitalicio` = true no lançamento).
- `uso_ia`: chamadas à IA por semana (a função conta; Essencial 300 chamadas/semana ≈ 100 gerações, Pro 3000).
- `ia_rodizio`: qual chave do Gemini usar primeiro (só o servidor lê).
- `vagas`: contador do lançamento que o site mostra. Edite `vendidas`, `hoje` e `data` no Table Editor.

## Função `ia` (Edge Function)
- Código: `functions/ia/index.ts` (o mesmo que está publicado).
- Segredos: `GEMINI_KEY_1` … `GEMINI_KEY_5` (Edge Functions → Secrets). Pode pôr até 10.
- Rodízio: começa pela próxima chave da fila; chave com limite/inválida (429/401/403) troca para a seguinte.
- Modelos (dez/2026): gemini-3.5-flash → gemini-3-flash-preview → gemini-3.5-flash-lite. Ordem trocável sem mexer
  no código pelo segredo opcional `GEMINI_MODELOS` (ex.: `gemini-3-flash-preview,gemini-3.5-flash,gemini-3.5-flash-lite`).
- Velocidade: cada tentativa tem tempo máximo (20 s no rápido, 40 s no caprichado; o pedido inteiro no máximo 50/80 s).
  Modelo lotado/fora do ar (503, 500, 404, tempo esgotado) pula direto para o próximo modelo e fica alguns segundos
  no fim da fila. Se o modelo da vez demora (9 s no rápido, 20 s no caprichado), o próximo começa junto e vale quem
  responder primeiro. Modelo que não aceita thinkingLevel "minimal" (3.7/3.8) passa a usar "low" sozinho.
- Raciocínio: "rapido" = thinkingLevel minimal; "caprichado" = thinkingLevel low (antes era ilimitado).
- Contagem de uso (`contar_uso`) e rodízio gravam depois da resposta (EdgeRuntime.waitUntil). O log mostra
  `ia ok: <modelo> chave N em X ms`.
- Publicar: `npx supabase functions deploy ia --project-ref gjfycnjiasdozawkcnup` (só com o "pode" do Juan),
  ou Dashboard → Edge Functions → ia → Code → colar o arquivo → Deploy. Não precisa mudar banco.
- Sem nenhuma chave, o app usa os exemplos (modo demonstração) em vez de dar erro.

## Login
- E-mail e senha. Primeiro acesso = cadastro (confirma o e-mail por link). Esqueci a senha = link por e-mail
  que abre o app na tela "Crie uma senha nova".
- Em Authentication → URL Configuration: **Site URL** = `https://revisobr.netlify.app/app/` e, em
  **Redirect URLs**, `https://revisobr.netlify.app/**`.

## Checklist de lançamento (o que o Juan faz nos painéis)
1. **Netlify → revisobr → Project configuration → Access & security → Visitor access**: desligar a proteção
   (hoje "Team login" está ligado para tudo, e só quem é da equipe abre o site).
2. **Supabase → Authentication → URL Configuration**: Site URL `https://revisobr.netlify.app/app/`;
   Redirect URLs `https://revisobr.netlify.app/**`.
3. **Supabase → Authentication → Sign In / Providers → Email**: deixar "Confirm email" ligado;
   em Passwords, mínimo de 8 caracteres (o app já exige letras e números).
4. **Supabase → Authentication → Emails → SMTP**: o envio padrão do Supabase manda poucos e-mails por hora
   (serve para teste, não para lançamento). Ligar um SMTP próprio (ex.: Resend, Brevo) antes de divulgar.
   Em Templates, dá para traduzir os e-mails de confirmação e de nova senha para o português.
5. **Supabase → Edge Functions → Secrets**: `GEMINI_KEY_1` … `GEMINI_KEY_7` (feito em 12/12) e `WIAPY_TOKEN`.
6. **Quem já pagou** (ex.: as 2 primeiras compras): depois que a pessoa criar a conta, Table Editor →
   `assinaturas` → mudar `plano` para `pro` (se for Pro) e `vitalicio` = true.
7. **Pagamento (depois)**: a plataforma de pagamento avisa o Supabase (webhook) → uma função marca o plano
   em `assinaturas` e soma 1 em `vagas.vendidas`. Fica para a próxima etapa.

## Vendas (Wiapy) · dez/2026
- Produtos na Wiapy (tipo "Link enviado por E-mail": a Wiapy manda por e-mail o link do app quando o pagamento aprova):
  - **Revisô Essencial · acesso vitalício** — R$ 24,90 — checkout https://pay.wiapy.com/6b1d9717c72f7a6448711fb2
  - **Revisô Pro · acesso vitalício** — R$ 34,90 — checkout https://pay.wiapy.com/6b1d993ab341cf9c6b3467d0
  - Os IDs (checkout e entregável) estão na tabela `produtos_wiapy` com o plano de cada um.
- Webhook: Wiapy → Integrações → Webhook → URL `https://gjfycnjiasdozawkcnup.supabase.co/functions/v1/wiapy`,
  eventos Pagamento aprovado, Pagamento estornado e Chargeback; o "Token para autenticação" é o mesmo valor do segredo
  `WIAPY_TOKEN` (Edge Functions → Secrets). Função: `functions/wiapy/index.ts` (verify_jwt = false; quem protege é o token).
- Tabelas: `compras` (cada pagamento), `produtos_wiapy`; `assinaturas.ativo` = comprou. Migração: `migrations/20261212_vendas.sql`.
- Liberação: conta com o mesmo e-mail da compra é liberada sozinha (na compra ou ao criar a conta). Com outro e-mail:
  app → Configurações → "Adicionar e-mail da compra" (função `resgatar_compra`; cada compra só vai para uma conta).
- Estorno/chargeback tiram o acesso e devolvem a vaga. A IA (`ia`) só responde para `ativo = true`.
- Liberar alguém na mão (ex.: as 2 vendas antigas): SQL Editor →
  `select public.registrar_compra('manual-1','email@da.pessoa','Nome','6b1d993ab341cf9c6b3467d0','Revisô Pro','paid',3490);`
  (isso também soma 1 nas vagas; para não somar, ajuste `vagas.vendidas` depois).

## Pacotes extras (14/12/2026)
Ver `migrations/20261214_pacotes.sql`. Cada produto da venda cujo título tenha "planejamento", "avaliações" ou "datas comemorativas" vira um registro em `compras_pacotes` e entra em `assinaturas.pacotes`. Estorno/chargeback tira o pacote. Para fixar por ID: `update produtos_wiapy` / `insert into produtos_wiapy (produto_id, pacote, nome)`.
