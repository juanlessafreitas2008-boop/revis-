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
- Rodízio: começa pela próxima chave da fila; se uma falhar (limite, inválida, fora do ar), tenta a seguinte;
  se todas falharem no gemini-2.5-flash, tenta o gemini-2.5-flash-lite.
- Sem nenhuma chave, o app usa os exemplos (modo demonstração) em vez de dar erro.

## Login
- E-mail e senha. Primeiro acesso = cadastro (confirma o e-mail por link). Esqueci a senha = link por e-mail
  que abre o app na tela "Crie uma senha nova".
- Em Authentication → URL Configuration: **Site URL** = `https://revisobr.netlify.app/app/` e, em
  **Redirect URLs**, `https://revisobr.netlify.app/**`.
