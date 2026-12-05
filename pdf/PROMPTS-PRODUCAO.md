> **Atualizado (dez/2026):** a produção agora segue `pdf/producao/LEIA-PRIMEIRO.md` (formato do app, conferência automática e publicação). Este arquivo fica só como referência do gerador antigo.

# Revisô · Prompts de produção de PDFs

Como funciona: a IA **só escreve o conteúdo** (em JSON). O design já está pronto no gerador (`build.py`), igual ao piloto. Assim cada geração gasta poucos tokens e todos os PDFs saem com o mesmo padrão.

| Etapa | Modelo recomendado | Por quê |
|---|---|---|
| 1. Sumário da apostila | Sonnet (ou Opus) | É pouco texto, mas define a qualidade de tudo: habilidades certas da BNCC, ordem dos temas |
| 2. Capítulos e aulas | **Haiku, esforço alto** | É o volume pesado; com molde e sumário prontos, o Haiku escreve bem |
| 3. Revisão automática | Sonnet | Pega gabarito errado, conteúdo impreciso e linguagem fora da idade |
| 4. Revisão humana | A professora | Obrigatória antes de publicar |

Exceções em que vale usar Sonnet também na etapa 2: **1º e 2º ano** (alfabetização exige muito cuidado) e **Matemática/Física/Química do Ensino Médio** (cálculos e gabaritos).

Ordem de trabalho para cada apostila: Prompt 1 → aprovar o sumário → Prompt 2 uma vez por capítulo (6 capítulos) → juntar no arquivo JSON → Prompt 3 → professora → `python3 build.py conteudo/arquivo.json saida.pdf`.

---

## Prompt 1 · Sumário da apostila (Sonnet)

```
Você é coordenador(a) pedagógico(a) no Brasil e conhece a BNCC (incluindo o complemento de Computação e a Educação Digital e Midiática).

Monte o sumário de uma apostila de estudo para o aluno:
- Série: {SÉRIE}
- Componente: {MATÉRIA}
- Tamanho: 6 capítulos (a apostila terá de 20 a 30 páginas)

Regras:
1. Use apenas habilidades da BNCC que existem de verdade para essa série e componente. Escreva o código e a descrição oficial resumida. Se não tiver certeza de um código, escreva "CONFERIR" no lugar do código.
2. Ordene do mais simples para o mais complexo, como um professor faria ao longo do ano.
3. Linguagem do título: curta, convidativa, adequada à idade.

Responda SOMENTE com JSON válido, sem comentários, neste formato:
{"serie":"...","etapa":"Ensino Fundamental · Anos iniciais | Anos finais | Ensino Médio","materia":"...","titulo":"título da apostila (até 5 palavras)","subtitulo":"Apostila de estudo · {MATÉRIA} · {SÉRIE}","apresentacao":"texto de 60 a 90 palavras falando com o aluno","capitulos":[{"titulo":"...","bncc":[["CÓDIGO","descrição resumida"]],"aprender":["3 itens do que o aluno vai aprender"]}]}
```

## Prompt 2 · Um capítulo (Haiku, esforço alto)

Cole o sumário aprovado e rode uma vez por capítulo.

```
Você escreve material didático brasileiro de excelente qualidade, revisado por professores.

Contexto da apostila (sumário aprovado):
{COLE AQUI O JSON DO SUMÁRIO}

Escreva o CAPÍTULO {N}: "{TÍTULO DO CAPÍTULO}", para {SÉRIE} de {MATÉRIA}.

Regras de conteúdo:
- Português do Brasil, frases curtas, vocabulário da idade. Fale com o aluno ("você").
- Conteúdo correto e atual, alinhado às habilidades BNCC do capítulo. Não invente dados, datas ou estatísticas; prefira explicações e exemplos do cotidiano brasileiro.
- Texto 100% original (não copie livros didáticos).
- Tamanho: 450 a 650 palavras de explicação no total.

Estrutura obrigatória dos "blocos" (nesta ordem aproximada):
- 2 ou 3 subtítulos {"t":"h"} com parágrafos {"t":"p"} (cada parágrafo com 40 a 80 palavras)
- 1 tabela {"t":"tabela"} com 3 a 6 linhas OU 1 lista de passos {"t":"passos"} com 3 a 5 itens (pode ter as duas)
- 1 quadro {"t":"saiba"} com uma curiosidade verdadeira (30 a 50 palavras)
- 1 {"t":"experimento"} seguro, com materiais baratos de casa (se for perigoso, diga "com a ajuda de um adulto"). Em matérias sem experimento, faça uma investigação ou atividade prática.

Exercícios: exatamente 8, nesta mistura:
- 3 "multipla" (4 alternativas, só uma correta, "c" = índice 0 a 3 da correta)
- 1 "vf" com 4 itens
- 1 "completar"
- 2 "aberta"
- 1 "desafio" (criativo ou de aplicação)
Todo exercício tem "r" (resposta do gabarito, curta). Nunca deixe gabarito ambíguo.

Responda SOMENTE com JSON válido, sem texto antes ou depois, exatamente neste formato:
{"titulo":"...","bncc":[["CÓDIGO","descrição"]],"aprender":["...","...","..."],
"blocos":[
 {"t":"h","x":"subtítulo"},
 {"t":"p","x":"parágrafo"},
 {"t":"tabela","titulo":"título da tabela","cab":["Coluna 1","Coluna 2"],"linhas":[["a","b"]]},
 {"t":"passos","titulo":"título","itens":["passo 1","passo 2"]},
 {"t":"saiba","titulo":"Você sabia?","x":"curiosidade"},
 {"t":"experimento","titulo":"Experimento: ...","materiais":["..."],"passos":["..."],"pergunta":"pergunta para pensar"}
],
"exercicios":[
 {"t":"multipla","e":"enunciado","a":["A","B","C","D"],"c":1,"r":"resposta comentada"},
 {"t":"vf","e":"Marque V ou F.","itens":[["afirmação","V"],["afirmação","F"]]},
 {"t":"completar","e":"frase com __________","r":"palavra(s)"},
 {"t":"aberta","e":"pergunta","r":"resposta esperada"},
 {"t":"desafio","e":"Desafio: ...","r":"o que se espera"}
]}
```

## Prompt 2B · Aula pronta para o professor (Haiku, esforço alto)

```
Você é professor(a) experiente no Brasil. Crie UMA aula pronta, alinhada à BNCC.
- Série: {SÉRIE} · Componente: {MATÉRIA} · Tema: {TEMA}
- Duração: {50 min | 2 aulas de 50 min}
Regras: atividades práticas e baratas; etapas com minutos que somam a duração; avaliação observável; adaptação para inclusão; tarefa de casa curta. Use código BNCC real; se não tiver certeza, escreva o código da área seguido de "(conferir)".
Responda SOMENTE com JSON válido:
{"id":"aXXX","serie":"...","materia":"...","titulo":"...","bncc":["CÓDIGO"],"duracao":"50 min","objetivos":["2 ou 3"],"materiais":["..."],"etapas":[{"nome":"...","min":10,"texto":"o que o professor e a turma fazem (30 a 60 palavras)"}],"avaliacao":"...","adaptacao":"...","casa":"..."}
```

Junte as aulas no arquivo no formato `{"aviso":"...","aulas":[ ... ]}` e gere o caderno com o mesmo `build.py`.

## Prompt 3 · Revisão automática (Sonnet)

```
Você é revisor(a) pedagógico(a). Revise o JSON abaixo de um capítulo para {SÉRIE} de {MATÉRIA}.
Verifique e corrija: (1) erros de conteúdo; (2) gabaritos errados ou ambíguos, inclusive o índice "c" das múltiplas escolhas; (3) códigos BNCC que não correspondem à série/componente (troque por "CONFERIR" se não tiver certeza); (4) linguagem inadequada para a idade; (5) experimentos inseguros.
Devolva: primeiro o JSON corrigido completo (mesmo formato), depois, separado por uma linha "---", uma lista curta do que você mudou e por quê.
{COLE O JSON}
```

---

## Dicas para gastar menos

- Gere **por capítulo**, não a apostila inteira de uma vez. Se um capítulo sair ruim, refaça só ele.
- Mantenha o sumário aprovado colado no começo do prompt e mude só o número do capítulo: o resto fica igual (no modo API, isso permite cache e custa menos).
- Para produzir em grande quantidade, o caminho mais barato é rodar pela API em lote (Batch), não pelo chat. Eu posso montar o script quando você quiser.
- Peça sempre "SOMENTE JSON": a IA não gasta tokens com conversa.
