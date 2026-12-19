# Testes de velocidade da IA (função `ia` + pedidos do app)

Rodam no computador, **sem tocar no Supabase de verdade** (o banco é simulado em `mock-supabase.ts`, 80 ms por consulta).
`antes-main.ts` = a função `ia` como está no `main` (em produção); a nova é `../../supabase/functions/ia/index.ts`.
Precisa do [Deno](https://deno.com) (`DENO` aponta para o executável se não estiver no PATH) e do Node.

A chave do Gemini entra só por arquivo (`KEYFILE=<caminho do arquivo com a chave>`), nunca é impressa nem salva aqui.

## 1. Conferências sem IA (segundos, grátis)
```
node sintaxe.mjs ../../public/app/index.html      # sintaxe do app
node testar-app.mjs ../../public/app/index.html   # peças novas do app (conferência, barra, limpeza de questões)
deno check ../../supabase/functions/ia/index.ts   # tipos da função (rodar dentro desta pasta, usa deno.json)
```

## 2. Falhas simuladas do Gemini (determinístico, sem chave, ~6 min)
```
powershell -File simular.ps1
```
Cenários: normal, modelo lotado (503), modelo lento (30 s), modelo travado (sem resposta) e dois modelos lotados.
`SIMULAR` aceita os tipos `ok`, `503`, `trava` e `semminimal` (modelo que recusa thinkingLevel minimal, como o 3.7/3.8).

## 3. Fluxos reais do app, antes × depois (Gemini de verdade, ~15–25 min)
```
KEYFILE=<arquivo da chave> deno run -A rodar.ts antes-main.ts 8101 &
KEYFILE=<arquivo da chave> deno run -A rodar.ts ../../supabase/functions/ia/index.ts 8102 &
deno run -A fluxos.ts 2      # 2 rodadas; antes e depois rodam ao mesmo tempo (mesmas condições do Google)
```
Fluxos: família · foto (Matemática, foto `public/exemplos/teste-matematica-foto.webp`), caderno de Matemática e de
Português (10 questões), professor · lista de Matemática (10 questões) e professor · "+ nova pergunta".
Cada chamada tem corte de 150 s (o limite do Supabase). Resultado em `resultados/`.

## 4. Velocidade de cada modelo (~5 min)
```
KEYFILE=<arquivo da chave> node modelos.mjs [modelo1,modelo2,...]
```
