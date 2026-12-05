# Produção dos materiais da Revisô · guia para a IA

Você vai escrever o **conteúdo** (JSON) dos materiais que ficam guardados no app: aulas prontas, apostilas e fichas da Nuvi.
O **desenho do PDF já está pronto** (`public/app/pdf/modelo.js`): o app monta o PDF na hora, a partir do JSON.
Então o trabalho aqui é só escrever bem, conferir e publicar. Nada de mexer em design, site ou app.

## Regra de ouro
- **Fato não se inventa.** Use só os códigos BNCC que o lote mostra (vêm da tabela oficial). Não crie código.
- Conteúdo correto, linguagem da idade, exemplos do dia a dia brasileiro, sem marcas nem pessoas reais.
- Português do Brasil, sem erros. Nada de travessão (—) no meio de frases; use vírgula, dois-pontos ou ponto.
- Gabarito sempre conferido: a alternativa certa precisa ser mesmo a certa.
- Tudo passa pela professora antes de ir para o site.

## O ciclo (repita até acabar)
1. **Pegar o lote:** `python3 pdf/producao/proximo.py aula 10` (ou `apostila 1`, ou `nuvi 5`).
   Ele mostra cada item com série, matéria, tema e o texto oficial da BNCC, e salva em `pdf/producao/lote-atual.md`.
2. **Escrever:** um arquivo por item em `pdf/producao/entrada/<ID>.json` (ex.: `AU002.json`),
   **exatamente no formato do molde** (`pdf/producao/moldes/`). Siga o prompt do tipo em `prompts.md`.
3. **Conferir:** `python3 pdf/producao/validar.py`. Corrija todo **ERRO**. Leia os **avisos** (corrija se fizer sentido).
4. **Publicar no app:** `python3 pdf/producao/publicar.py --pdf`
   Coloca no app, marca no catálogo como "pronta (falta professora)" e gera o PDF de cada um em `pdf/saida/professora/`.
5. **Mostrar ao Juan:** diga quantos ficaram prontos e quantos faltam. Mande os PDFs da professora quando ele pedir.
6. **Não subir** para o GitHub/Netlify sem o Juan mandar ("sobe").

## Ordem sugerida (catálogo com 440 itens; 427 a produzir)
1. **Nuvi Leituras (47) e Nuvi Livros (36)**: prioridade, é o que as famílias mais usam. Lotes de 5.
2. **Nuvi Interpretação (20) e Nuvi Matemática (24)**: lotes de 5.
3. **Aulas prontas (234)**: lotes de 10, do 1º ano ao Ensino Médio.
4. **Apostilas (50)**: uma por vez (Português, Matemática, Ciências, História e Geografia).
5. **Nuvi Projetos (16)**.
Para pegar só um tipo da Nuvi: `python3 pdf/producao/proximo.py nuvi 5 "Nuvi Leituras"`.

## Qual modelo usar
| trabalho | modelo | por quê |
|---|---|---|
| Aulas prontas, Nuvi Leituras/Projetos | **Sonnet** | volume grande, texto curto, precisa estar certo |
| Apostilas (sumário e capítulos) | **Sonnet** (Opus no 1º e 2º ano e em Matemática do EM, se quiser mais segurança) | texto longo com explicação e gabarito |
| Nuvi Livros (historinhas) | **Sonnet** | precisa de boa escrita para criança |
| Conferência | o script `validar.py` (sem gastar IA) | confere formato, BNCC e gabarito |
| Haiku | só para tarefas mecânicas (ex.: ajustar formato de um JSON) | escreve mais rápido, mas erra mais conteúdo e gabarito |

## Arquivos
| arquivo | o que é |
|---|---|
| `proximo.py` | mostra o próximo lote (com BNCC oficial) |
| `validar.py` | confere formato, campos, gabarito, tempos e BNCC (existe? série e matéria batem?) |
| `publicar.py` | põe no app (`biblioteca.json`, `apostilas/`, `nuvi.json`), atualiza o catálogo e gera os PDFs da professora |
| `moldes/` | um exemplo real de cada formato: `aula.json`, `apostila.json`, `nuvi-leitura.json`, `nuvi-livro.json`, `nuvi-projeto.json` |
| `prompts.md` | o pedido de cada tipo de material |
| `entrada/` | onde você salva os JSON; os publicados vão para `entrada/publicados/` |
| `../conteudo/catalogo.json` | a lista completa (156 itens) e o status de cada um |
