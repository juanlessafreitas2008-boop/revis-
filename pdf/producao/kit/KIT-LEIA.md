# Kit de atividades da Revisô · guia de produção

O Kit tem **100 atividades por ano**, do 1º ano do Fundamental à 3ª série do Ensino Médio (1.200 no total).
Cada atividade é um arquivo JSON pequeno. O app monta a tela e o PDF sozinho (`public/app/pdf/modelo.js`, tipo `"ficha"`), com gabarito no fim.
Você só escreve o **conteúdo**. Não mexa em nenhum outro arquivo do projeto.

## Onde salvar
`pdf/producao/kit/entrada/<pasta-da-série>/<id>.json`

| série | pasta | prefixo do id |
|---|---|---|
| 1º ano … 9º ano | `1-ano` … `9-ano` | `k01` … `k09` |
| 1ª, 2ª, 3ª série EM | `1-serie-em`, `2-serie-em`, `3-serie-em` | `k10`, `k11`, `k12` |

Id = `k<série>-<matéria>-<nn>`, com matéria `por`, `mat`, `cie`, `his`, `geo`, `ing` e nn de 01 em diante, sem pular.
Ex.: `k03-mat-07` = 3º ano, Matemática, 7ª atividade.

## Quantas por matéria (por ano)
- 1º ao 5º ano: Português 30, Matemática 30, Ciências 14, História 13, Geografia 13.
- 6º ao 9º ano: Português 24, Matemática 24, Ciências 14, História 13, Geografia 13, Inglês 12.
- Ensino Médio (cada série): Português 22, Matemática 22, Ciências 20 (misture Biologia, Química e Física e diga no título qual é), História 12, Geografia 12, Inglês 12.

Cerca de **1 em cada 5** atividades de cada matéria é do tipo `"explicacao"`; o resto é `"lista"`.

## Formato (siga os dois exemplos)
- `entrada/3-ano/k03-mat-01.json` (tipo lista)
- `entrada/8-ano/k08-his-01.json` (tipo explicação)

```json
{
 "id": "k03-mat-01",
 "colecao": "Kit de atividades",
 "serie": "3º ano",
 "materia": "Matemática",
 "faixa": "Matemática · 3º ano",
 "titulo": "Até 8 palavras, claro e convidativo",
 "resumo": "Uma frase dizendo o que a criança vai treinar.",
 "tipo": "lista",
 "bncc": ["EF03MA05"],
 "blocos": [ ... ]
}
```

### Blocos que você pode usar
| `t` | campos | para quê |
|---|---|---|
| `dica` | `titulo`, `texto` | **o 1º bloco é sempre** `{"t":"dica","titulo":"Vamos entender","texto":"..."}`: explicação curta (40 a 110 palavras) com um exemplo resolvido |
| `texto` | `titulo`, `paragrafos` (lista) | texto para ler e interpretar (Português, História, Inglês), ou explicação mais longa |
| `tabela` | `titulo`, `cab` (lista), `linhas` (lista de listas, mesmo nº de colunas) | quadro, conta armada, comparação |
| `subtitulo` | `texto` | título de seção dentro da explicação |
| `lista` | `titulo`, `itens` | lista de pontos |
| `passos` | `titulo`, `itens` | passo a passo |
| `silabas`, `palavras` | `titulo`, `itens` (MAIÚSCULAS) | alfabetização (1º e 2º ano) |
| `frases` | `titulo`, `itens` | frases curtas para ler (alfabetização) |
| `desenho` | `enunciado`, `altura` (mm, 40 a 60) | espaço para desenhar (não conta como questão; use pouco, só até o 3º ano) |
| `questao` | veja abaixo | as questões (são numeradas sozinhas) |

### Questão
- Múltipla escolha: `{"t":"questao","enunciado":"...","alternativas":["a","b","c","d"],"correta":1}`. `correta` é a posição (0, 1, 2, 3) da certa. Use 4 alternativas (3 pode no 1º e 2º ano). Varie a posição da certa.
- Resposta curta: `{"t":"questao","enunciado":"...","linha":true,"resposta":"..."}` (a linha aparece no fim do enunciado).
- Resposta escrita: `{"t":"questao","enunciado":"...","linhas":2,"resposta":"..."}` (2 a 4 linhas).
- Marcar caixinhas: `{"t":"questao","enunciado":"...","itens":["...","..."],"resposta":"..."}`.
- **Toda questão sem alternativas precisa de `resposta`** (vai para o gabarito). Em pergunta de opinião, escreva `"Resposta pessoal."` e, se der, o que se espera (no máximo 3 por atividade).

### Tamanho
- **lista**: 1 `dica` "Vamos entender" (pode ter mais 1 `tabela` ou `texto` de apoio) e **14 a 16 questões** (o ideal é 15).
- **explicacao**: material para estudar: a `dica` "Vamos entender" + mais 2 a 5 blocos de explicação (`subtitulo`, `texto`, `tabela`, `lista`, `passos`) e depois **8 a 12 questões**.
- Misture os tipos: entre 30% e 80% de múltipla escolha; o resto de resposta curta ou escrita.
- Do mais fácil ao mais difícil. Termine, quando fizer sentido, com uma questão de pensar, aplicar ou criar.

## Regras de conteúdo (não quebrar)
1. **Fato não se inventa.** Datas, nomes, números e definições só os que são certos e conhecidos em livro didático. Nada de estatística atual inventada (população, PIB, porcentagens): se precisar de número, use dados claramente inventados para o exercício ("Uma cidade tem 2 500 moradores...") e nunca atribua a um lugar real.
2. **Gabarito certo.** Confira cada resposta. **Toda conta de Matemática (e de Física/Química) deve ser conferida rodando Python** antes de salvar. A alternativa certa tem que ser a única certa.
3. **BNCC só da tabela**: veja os códigos com `python3 pdf/producao/kit/habilidades.py "3º ano" Matemática`. Use 1 ou 2 códigos que combinem de verdade com a atividade, da série e da matéria certas. Espalhe as atividades pelas habilidades e unidades temáticas do ano, para cobrir o ano todo (não faça 10 atividades do mesmo assunto). No EM, História e Geografia usam `EM13CHS...`; Português usa `EM13LP...` (ou `EM13LGG...`); Inglês usa `EM13LGG...` marcados com Inglês; Ciências usa `EM13CNT...`; Matemática `EM13MAT...`.
4. Português do Brasil, sem erros. **Nada de travessão (— ou –)**: use vírgula, dois-pontos ou ponto. **Sem emoji.** Sem marcas, sem pessoas reais vivas, sem personagens de outros autores. Figuras históricas podem.
5. Linguagem da idade. 1º e 2º ano: frases curtas, palavras-chave em MAIÚSCULAS, foco em alfabetização no Português (sons, sílabas, palavras, frases, pequenos textos). Exemplos do dia a dia brasileiro, nomes variados de crianças.
6. Inglês: enunciados em português, conteúdo em inglês correto.
7. Títulos diferentes entre si dentro do ano.
8. Nada de violência, medo forte, preconceito ou tema impróprio para a idade.

## Conferir
```
python3 pdf/producao/kit/validar_kit.py 3-ano
```
Corrija **todo ERRO** e leia os avisos (corrija se fizer sentido). O validador também mostra quantas atividades faltam por matéria.

## Levar para o app (site leve)
Depois de validar, rode da raiz do repo: `python3 pdf/producao/kit/montar_app.py`.
Ele grava `public/app/atividades/indice.json`, `atividades/<série>.json` (catálogo de cada ano)
e `atividades/<série>/<matéria>.json` (por, mat, cie, his, geo, ing: todas as atividades daquela
matéria, com gabarito no PDF). Na Nuvi, aplica `nuvi-melhorias/` e `nuvi-novos/` em
`public/app/nuvi.json` e gera `nuvi-indice.json` (cartões e busca) e `nuvi/<grupo>-<n>.json`
(pacotes de 16 fichas). São cerca de 100 arquivos no total, porque a prévia aceita no máximo
512 arquivos. O app só baixa cada pacote quando a pessoa abre aquela tela. É seguro rodar de novo: só regrava o que mudou.
