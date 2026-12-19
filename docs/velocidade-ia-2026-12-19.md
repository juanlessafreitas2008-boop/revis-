# Velocidade da geração de perguntas · diagnóstico e correção (19/12/2026)

Pedido do Juan (19/12, 01:31): gerar novas perguntas está demorando demais no modo foto, caderno e professor;
o modo família é o mais lento.

## Causas encontradas
| # | onde | problema | efeito |
|---|---|---|---|
| 1 | função `ia` | sem tempo máximo no `fetch` ao Gemini | um modelo travado segurava o pedido até o Supabase cortar (150 s) |
| 2 | função `ia` | modelo lotado (503) era tentado nas 7 chaves antes de trocar de modelo | 15 a 70+ s perdidos por pedido quando o 3.5-flash está lotado |
| 3 | app, modo família · foto | na nuvem, "Gerar revisão nova" fazia 2 chamadas seguidas (`transformar` + `revisar`), a 2ª reenviando tudo | foto = 3 chamadas (ler + transformar + revisar); professor só 1 |
| 4 | app, `raciocinioDe` | "Matemática" no pedido jogava até a leitura da foto (só transcrição) no caprichado | leitura da foto bem mais lenta em Matemática/Física/Química |
| 5 | função `ia` | caprichado = pensamento sem limite | 20–30 s por pedido no caprichado |
| 6 | app, `geminiNuvem` | repetia até 3 vezes qualquer erro, mesmo depois de 60+ s esperando | a espera podia triplicar |
| 7 | função `ia` | 4 consultas ao banco em fila + gravações antes de responder | ~0,3–0,5 s a mais em todo pedido |
| 8 | app | foto a 1600 px / JPEG 0,85 | upload e leitura mais pesados no celular |

## O que mudou
**Função `supabase/functions/ia/index.ts`**
- Tempo máximo por tentativa (20 s rápido / 40 s caprichado) e para o pedido inteiro (50 s / 80 s).
- 503/500/404/tempo esgotado = problema do **modelo**: pula direto para o próximo modelo, que fica alguns segundos no
  fim da fila (memória da instância). Só 429/401/403 (problema da **chave**) trocam de chave.
- Corrida escalonada: se o modelo da vez passa de 9 s (rápido) / 20 s (caprichado), o próximo começa junto e vale quem
  responder primeiro (o outro é cancelado).
- Caprichado = `thinkingLevel: "low"` (antes ilimitado). Modelo que recusa `minimal` (3.7/3.8, HTTP 400) passa a usar
  `low` sozinho.
- Consultas ao banco em paralelo; rodízio + `contar_uso` depois da resposta (`EdgeRuntime.waitUntil`).
- Ordem dos modelos trocável pelo segredo opcional `GEMINI_MODELOS` (sem novo deploy). Log `ia ok: modelo chave N em X ms`.
- Sem mudança de banco, de tabelas ou de segredos obrigatórios.

**App `public/app/index.html`**
- Modo família · foto: a conferência pedagógica (gabarito, índice `correta`, linguagem da série, BNCC da lista) vai
  **no mesmo pedido** que gera (`CONFIRA`), mais a limpeza local `limparQuestoes`. A 2ª chamada `revisar` só roda com
  chave própria (igual ao modo professor). O mesmo `CONFIRA` entrou no caderno (`ia.ferias`) e no professor (`ia.prof`).
- Leitura da foto (`ia.ler`) sempre no rápido (só no caprichado se a pessoa escolheu "Caprichado").
- Cliente repete só 1 vez e só se a falha veio rápida (< 15 s).
- Foto reduzida para 1280 px / JPEG 0,8; BNCC começa a baixar enquanto a foto é lida.
- Barra de progresso com tempos novos (`ESPERA_IA`) e dica do caprichado "10 a 20 segundos".
- Rastreamento (Pixel/DeuROI), preços, checkout: **não mexidos**.

## Medições
Gemini real, banco simulado, antes e depois **ao mesmo tempo** (mesmas condições do Google), 2 rodadas,
4º ano. Detalhes em `testes/ia-velocidade/resultados/`. O Google estava instável (3.5-flash dando 503 e travando 60 s),
que é justamente a situação que os usuários estão vivendo.

```chart
type: bar
title: Tempo médio por fluxo (s) · menor é melhor
unit: s
fluxo,Antes,Depois
Família · foto (Matemática),112.4,15.5
Caderno Matemática 10q,30.4,10.3
Caderno Português 10q,43.6,6.4
Professor lista Mat. 10q,10.7,8.9
Professor + nova pergunta,6.9,13.6
```

| fluxo | antes R1 | antes R2 | depois R1 | depois R2 |
|---|---|---|---|---|
| Família · foto (Mat.) | 144,7 s (3 chamadas) | 80,2 s (3 chamadas) | 10,8 s (2 chamadas) | 20,2 s (2 chamadas) |
| Caderno Matemática 10q | 52,4 s | 8,3 s | 9,5 s | 11,0 s |
| Caderno Português 10q | 80,0 s | 7,1 s | 4,9 s | 7,9 s |
| Professor lista Mat. 10q | 13,0 s | 8,3 s | 9,7 s | 8,0 s |
| Professor + nova pergunta | 6,9 s | 6,9 s | 4,4 s | 22,9 s |

- O 22,9 s do "+ nova pergunta" (R2, depois) foi o `gemini-3-flash-preview` demorando em 1 pedido; no teste de modelos
  do mesmo horário esse modelo variou de 4,7 s a 14,2 s. Ponto a acompanhar no log depois de publicar.
- Qualidade (20 gerações): 0 gabaritos fora do lugar e 0 códigos BNCC inexistentes ou de outra série, antes e depois.
  Contas de uma amostra de 10 questões de Matemática conferidas à mão: todas certas (1 enunciado ambíguo: pede
  "fração simplificada" e o gabarito é 2/4).

### Falhas simuladas (determinístico, sem chave)
| cenário | antes | depois |
|---|---|---|
| normal (3.5-flash em 5 s) | 5,9 s | 5,6 s |
| 3.5-flash lotado (503) | 27,0 s | 8,6 s |
| 3.5-flash lento (30 s) | 30,9 s | 14,6 s |
| 3.5-flash travado | sem resposta (≥ 155 s, Supabase corta) | 14,6 s |
| 3.5-flash e 3-flash lotados | 45,0 s | 8,6 s |
| modelo que recusa "minimal" (3.8) | (erro 400) | 1,6 s, depois 1,1 s |

### Modelos hoje (19/12, ~02:00, 5 questões de frações, `modelos-2026-12-19.txt`)
| modelo | minimal | low | sem thinkingConfig |
|---|---|---|---|
| gemini-3.5-flash | travou 60 s | 503 | travou 60 s |
| gemini-3-flash-preview | 503 | 14,2 s | 4,7 s |
| gemini-3.5-flash-lite | 1,8 s | 1,7 s | 1,6 s |
| gemini-3.6-flash | 51,1 s | travou 60 s | 37,1 s |
| gemini-3.7-flash | 400 (não aceita) | travou 60 s | 57,9 s |
| gemini-3.8-flash | 400 (não aceita) | 12,0 s | 13,8 s |

Os 3.6/3.7/3.8 não foram mais rápidos hoje; a ordem padrão continua 3.5-flash → 3-flash-preview → 3.5-flash-lite.
Se o 3.5-flash seguir instável, dá para pôr o 3-flash-preview na frente só com o segredo
`GEMINI_MODELOS=gemini-3-flash-preview,gemini-3.5-flash,gemini-3.5-flash-lite` (sem deploy).

## Para ir ao ar (precisa do "pode" do Juan)
1. Merge do PR em `main` e publicação do site/app (Cloudflare Pages).
2. Deploy da função `ia` no Supabase `gjfycnjiasdozawkcnup`:
   `npx supabase functions deploy ia --project-ref gjfycnjiasdozawkcnup` (manter o "Verify JWT" como está hoje),
   ou Dashboard → Edge Functions → ia → Code → colar `supabase/functions/ia/index.ts` → Deploy.
3. Ordem: primeiro a função, depois o app (cada um funciona com a versão antiga do outro).
4. Conferir: gerar 1 revisão por foto e 1 caderno em Matemática; no log da função aparece `ia ok: … em X ms`.
5. Volta atrás: redeploy do `index.ts` do `main` anterior e revert do merge.
