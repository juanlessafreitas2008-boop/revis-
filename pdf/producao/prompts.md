# Prompts de produção (um por tipo)

Use junto com o `lote-atual.md` (gerado pelo `proximo.py`) e o molde do tipo. Responda **só com JSON válido**, um arquivo por item.

---

## 1 · Aula pronta (molde: `moldes/aula.json`)

Para cada item do lote, escreva um plano de aula para o(a) professor(a), no formato do molde:

- `serie`, `materia`: iguais ao lote.
- `titulo`: curto e convidativo (até 8 palavras), sobre o tema.
- `bncc`: lista com o(s) código(s) do lote (os mesmos, sem inventar).
- `duracao`: "50 min" (ou "100 min" se o tema pedir 2 aulas).
- `objetivos`: 2 ou 3, começando com verbo, ligados à habilidade.
- `materiais`: baratos e fáceis de achar em escola pública.
- `etapas`: de 3 a 5, cada uma `{"nome", "min", "texto"}`. Os minutos somam a duração. Texto prático: o que a professora faz e diz, o que os alunos fazem. Pelo menos uma etapa ativa (dupla, grupo, jogo, experimento ou debate).
- `avaliacao`: como observar se aprenderam, com critério concreto.
- `adaptacao`: como incluir quem tem mais dificuldade (e, se fizer sentido, deficiência).
- `casa`: uma tarefa curta e possível para fazer em casa.

Linguagem: clara, para professor(a). Idade dos alunos: a da série. EM = Ensino Médio.

---

## 2 · Apostila (molde: `moldes/apostila.json`)

Uma apostila por vez, para o **aluno** estudar. Use os capítulos e códigos da "Observação" do lote.

- Topo: `serie`, `etapa` ("Ensino Fundamental · Anos iniciais" / "Anos finais" / "Ensino Médio"), `materia`, `titulo` (até 5 palavras), `subtitulo` ("Apostila de estudo · {matéria} · {série}"), `apresentacao` (60 a 90 palavras falando com o aluno).
- `capitulos`: 6, cada um com:
  - `titulo`, `bncc` (`[["CÓDIGO", "descrição resumida"]]`, só códigos do lote), `aprender` (3 itens);
  - `blocos` (8 a 14): `h` (subtítulo), `p` (parágrafo curto), `saiba` (curiosidade), `tabela` (`titulo`, `cab`, `linhas`), `passos` (`titulo`, `itens`), `experimento` (`titulo`, `materiais`, `passos`, `pergunta`; só o que for seguro e com adulto);
  - `exercicios` (5 a 8): `multipla` (`e`, `a` com 4 alternativas, `c` = número da certa, `r` = resposta comentada), `vf` (`e`, `itens`: `[["frase", "V" ou "F"]]`), `completar` ou `aberta` (`e`, `r`).
- Do mais fácil ao mais difícil. Explique antes de cobrar. 1º e 2º ano: frases bem curtas, letra de forma nas palavras-chave.

Se a apostila ficar longa, escreva um capítulo por vez e junte no mesmo arquivo.

---

## 3 · Nuvi Leituras (molde: `moldes/nuvi-leitura.json`)

Ficha de alfabetização com a Nuvi, para fazer com um adulto.
- `colecao`: "Nuvi Leituras"; `faixa`: ex. "Alfabetização · 2º ano"; `titulo`; `resumo` (1 frase).
- `blocos` (7 a 10): `silabas` e `palavras` (MAIÚSCULAS), `frases`, 3 ou 4 `questao` (alternativas com `correta`, ou `linha: true` com `resposta`), 1 ou 2 `desenho`, 1 `dica` para o adulto.

## 4 · Nuvi Livros (molde: `moldes/nuvi-livro.json`)

Historinha original com a Nuvi ou bichinhos, com começo, problema e final feliz, e uma lição leve.
- "História longa" (3º ao 5º ano): 12 a 18 parágrafos curtos em `texto.paragrafos`, depois 4 `questao` de compreensão e 1 `desenho`.
- Nada de violência, medo forte, marcas ou personagens de outros autores.

## 5 · Nuvi Projetos (molde: `moldes/nuvi-projeto.json`)

Projeto temático (volta às aulas, festa junina etc.) para fazer em casa com materiais simples.
- `blocos`: `texto` de abertura, `lista` de materiais, `passos`, 2 ou 3 `questao`, 1 `desenho`, 1 `dica` de segurança.

---

## 6 · Nuvi Livros curtas, fábulas e lendas (molde: `moldes/nuvi-livro.json`)

- "História curta" (1º e 2º ano): 6 a 9 parágrafos de 1 ou 2 frases, palavras simples, 3 `questao` (com `alternativas`) e 1 `desenho`. `faixa`: "Leitura · 1º e 2º ano".
- "Fábula recontada": reconte com palavras suas uma fábula de domínio público (Esopo, La Fontaine), com a moral no fim, em linguagem de hoje. Diga a origem no `resumo` (ex.: "Fábula de Esopo recontada pela Nuvi").
- "Lenda brasileira recontada": Saci, Curupira, Iara, Boitatá, Vitória-régia, Mandioca etc. Versão leve para criança, sem susto forte, citando a região de origem no `resumo`.

## 7 · Nuvi Interpretação (molde: `moldes/nuvi-leitura.json`, com bloco `texto`)

Um texto original do gênero pedido, do tamanho da série, e perguntas de compreensão.
- `colecao`: "Nuvi Interpretação"; `faixa`: "Interpretação · {série}"; `titulo`; `resumo`.
- `blocos`: 1 `texto` (2º ano: 60 a 90 palavras; 3º: 100 a 150; 4º: 150 a 220; 5º: 200 a 280), depois 5 ou 6 `questao`:
  localizar informação, sentido de uma palavra pelo contexto, finalidade do texto, inferência, opinião do leitor (`linhas: 3`). Termine com 1 `dica` para o adulto.

## 8 · Nuvi Matemática (molde: `moldes/nuvi-leitura.json`)

Ficha para fazer em casa com um adulto.
- `colecao`: "Nuvi Matemática"; `faixa`: "Matemática · {série}"; `titulo`; `resumo`.
- `blocos`: 1 `dica` curta explicando a ideia com um exemplo resolvido, depois 6 a 8 `questao` do mais fácil ao mais difícil (contas com `linha: true` e `resposta` exata; problemas do dia a dia com `alternativas`), 1 `desenho` quando ajudar (ex.: "desenhe 3 grupos de 4"). **Confira cada conta duas vezes.**
