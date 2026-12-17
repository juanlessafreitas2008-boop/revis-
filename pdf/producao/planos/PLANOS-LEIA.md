# Planos de aula dinâmicos · guia de produção

Meta: **50 aulas prontas por série** (600 no total). Já existem 246 (as antigas, em `antigas.json`, vindas do `biblioteca.json`).
As novas ficam em `pdf/producao/planos/entrada/<série>/<id>.json` e o app as recebe por `python3 pdf/producao/planos/montar_planos.py`.
Quantas faltam por série e matéria: `python3 pdf/producao/planos/validar_planos.py --resumo`.

## O que é um plano novo
Uma aula de verdade para a professora usar no dia seguinte: **com uma dinâmica** (jogo, estações, debate, experimento, gincana, dramatização…), passo a passo claro, tempo de cada etapa e **pelo menos 1 desenho próprio** que ajuda a aula (para projetar, copiar no quadro ou imprimir).

## Formato (veja `exemplo-plano.json`)
| campo | o que vai |
|---|---|
| `id` | `pl<série com 2 dígitos>-<matéria>-<nn>`: `pl05-cie-01`. Matérias: por, mat, cie, his, geo, ing, art, edf, com. Igual ao nome do arquivo. |
| `serie`, `materia` | como no app: "5º ano", "1ª série EM"; "Português", "Educação Física", "Computação"… |
| `titulo` | curto e convidativo, diz o tema e a dinâmica. Não repete título de outra aula da série. |
| `bncc` | 1 a 3 códigos **só da tabela**: `python3 pdf/producao/kit/habilidades.py "5º ano" Ciências`. Do ano e da matéria da aula. |
| `duracao` | "50 min" ou "100 min" (2 aulas). As etapas somam exatamente isso. |
| `dinamica` | uma destas: Jogo, Gincana, Estações, Debate, Júri simulado, Experimento, Investigação, Dramatização, Ao ar livre, Música e movimento, Mão na massa, Sala invertida, Desafio em equipes, Entrevista e pesquisa. Varie dentro da série. |
| `objetivos` | 2 a 4, começando com verbo. |
| `materiais` | só o que uma escola pública tem ou consegue fácil (papel, cartolina, tampinhas, barbante, dado, celular da professora). |
| `preparo` | o que a professora faz antes da aula (montar estações, recortar cartões, dividir grupos). |
| `etapas` | 4 a 6: `{"nome","min","texto"}`. O texto explica a dinâmica em detalhe: o que a professora fala, o que os alunos fazem, regras do jogo, perguntas para puxar a discussão, exemplos com números ou palavras reais da aula. Pelo menos 120 caracteres por etapa. Uma etapa pode ter `"fig"` (nome do desenho) e `"legenda"`. |
| `avaliacao` | o que observar ou recolher, com critério claro. |
| `adaptacao` | inclusão: deficiência, dificuldade de leitura, turma grande, sem recurso. |
| `casa` | tarefa curta e possível de fazer em casa. |
| `desenhos` | 1 a 3 SVG próprios, cada um usado em uma etapa (`fig`). |

## Desenhos
Mesmo padrão do Kit (`pdf/producao/kit/KIT-LEIA.md`, seção "Ilustrações"):
- Nome `<id>-<palavra>`; SVG com `viewBox`, no máximo 6000 bytes; só `svg, g, rect, circle, ellipse, line, polyline, polygon, path, text, tspan`; proibido script, style, image, foreignObject, href, url(, on….
- Estilo Revisô: contorno `#16213f` (stroke-width 3), cantos arredondados, cores da Nuvi `#ff9ecf #f5b47c #94dbe3 #f6c86e #a8e0a0 #c9a8ff #e0708c`, fundo `#fff8ef`, texto `font-family="Arial"` 11 a 16.
- O desenho **ensina** ou **organiza a dinâmica**: tabuleiro do jogo, mapa das estações, esquema do conteúdo, linha do tempo, gráfico com os números da aula, cartões para recortar. Tudo bate com o texto.
- Converta em PNG para olhar antes de entregar: `soffice --headless --convert-to png --outdir /tmp/<pasta>/png arquivo.svg`. Corrija texto cortado ou sobreposto.

## Regras de conteúdo
- **Fato não se inventa.** Datas, nomes e números reais só se você tiver certeza; dado criado para a aula é dito como exemplo.
- Português do Brasil, linguagem de professora para professora. **Sem travessão** (— ou –) e sem emoji.
- Nada de marca, pessoa real viva em destaque, tema impróprio para a idade. Inclusão e respeito sempre.
- Variedade: cada matéria da série com temas diferentes entre si e diferentes das antigas (leia os títulos da série no `antigas.json`). Use habilidades BNCC que as antigas usaram pouco.
- Confira contas com Python antes de salvar.

## Conferir
`python3 pdf/producao/planos/validar_planos.py <pasta-da-série>`: corrija todo ERRO e os avisos que fizerem sentido.
