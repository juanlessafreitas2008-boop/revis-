# Guia do projeto · Revisô

(Mesmo conteúdo serve como `AGENTS.md` para Codex/Cursor.) Leia também `docs/CONTEXTO-REVISO.md`: produto, preços, decisões e próximos passos.

Site + app do **Revisô**: revisões escolares novas a partir da foto (famílias) e materiais BNCC/ABNT (professores). Landing feita em **Vite sem framework** (HTML, CSS e JS puros) + **GSAP** na entrada; o app é **um arquivo HTML único** em `public/app/`.

## Rodar
```
npm install
npm run dev      # http://localhost:5190
npm run build    # gera dist/ (sobe em qualquer hospedagem estática, inclusive subpasta: base './')
npm run preview
```
Versões travadas: vite 8.3.3, gsap 3.15.0, @fontsource-variable/archivo 5.3.0, @fontsource/ibm-plex-mono 5.3.0. Não rodar `npm audit fix --force`.

## Estrutura
| caminho | o que é |
|---|---|
| `index.html` | só o `<head>` (tema, estilo crítico, `<link>` do CSS, `<script>` do main.js) e a ordem das seções (`<!-- @secao nome -->`) |
| `vite.config.js` | plugin `secoes`: troca cada `<!-- @secao nome -->` por `src/sections/nome.html` |
| `src/sections/nav.html` + `nav.css` | barra de links (some ao descer, volta ao subir) |
| `src/sections/hero.html` + `hero.css` | palco preso com as camadas (céu/serra, nuvens de longe, horizonte, **ilha da escolinha**, frente, sombra, muro, véu), nome "Revisô" + Nuvi, parágrafo, botão, dica, HUD. O `<svg>` no topo define a logo `#nuvem-reviso` |
| `src/sections/landing.html` + `lp.css` | segunda parte: Como funciona, Professores, Planos (lançamento + Essencial/Pro), Teste grátis, rodapé, com **nuvens derivando** atrás |
| `src/sections/simbolos.html` | ícones SVG da segunda parte + script do teste grátis |
| `src/sections/fecho.css` | estilos-base da 1ª seção depois do hero (classe `.fecho`; o hero faz ela subir sobre o fim do palco) |
| `src/styles/site.css` | folha única (por `@import`): fonts, tokens, base, nav, hero, fecho, lp |
| `src/styles/tokens.css` | **cores em papéis** (céu de fim de tarde, névoa, papel, tinta marinho), tipos, tamanhos |
| `src/main.js` | ordem de montagem; importa os módulos de `src/motion/` |
| `src/motion/*.js` | `grao` (ruído), `letras` (nome letra a letra + ajuste), `ilha`, `nuvens` (deriva em loop pelos atributos), `hud`, `entrada` (tabela `ENTRADA`), `palco` (parallax + saída, tabela `SAIDA`), `nav` |
| `public/img/` | `ilha-escola.webp` (1261×1323, recorte transparente) e as nuvens `nuvem-1..7` (sem a 5) |
| `public/app/index.html` | **app inteiro** (família, criança com PIN, professor), sem build: edite direto |
| `public/app/biblioteca.json` | novidades da BNCC + resumo das aulas prontas (carrega só ao abrir a aba); a aula completa fica em `aulas/<série>-<matéria>.json` e baixa ao abrir. Planos novos (dinâmicos, com desenhos): `pdf/producao/planos/` (guia PLANOS-LEIA.md, `validar_planos.py`, `montar_planos.py`, depois `montar_pacotes.py`) |
| `public/app/bncc.json` | **BNCC completa**: 1.617 habilidades oficiais (EF, EM e Computação), formato `{c, s:[séries], m:[matérias], d, u, o}`. Gerada a partir de **bncc-dados** (bncc.dev, mantido pela Profy, CC BY 4.0: dar o crédito, já está em Configurações do app) |
| `public/app/apostilas/*.json` | apostilas da biblioteca (PDF pelo tipo `"apostila"` do modelo: estilo **editorial misto** na personalizada) |
| `public/app/pdf/modelo.js` | **modelo único dos PDFs** (revisão, plano de aula, material do professor), versões *personalizada* (colagem: papel, jornal, estrelas, ondas e a Nuvi) e *simples* (família: papel branco com a Nuvi; professor: ABNT). Divide as páginas sozinho. Texturas: `papel.jpg`, `jornal.jpg` (carregam só ao gerar) |
| `public/app/nuvi.json` | **Aprenda com a Nuvi** (aba LER da família): Nuvi Leituras (alfabetização), Nuvi Livros (10 historinhas) e Nuvi Projetos (férias). Gerado por `pdf/conteudo/nuvi_conteudo.py`; PDF pelo tipo `"ficha"` do modelo |
| `public/vagas.json` | **contador de vagas do lançamento**: `vendidas` = número REAL vendido; `hoje` + `data` (AAAA-MM-DD) = vendas reais do dia, que mostram o aviso só naquele dia. Nunca inventar números (propaganda enganosa, CDC art. 37). Depois do pagamento, o servidor atualiza |
| `public/exemplos/` | PDFs e prévias (WebP) do teste grátis da landing (exemplos prontos, não chamam a IA) |
| `pdf/gerar_pdf.py` | gera PDFs em lote com o **mesmo** `modelo.js` do app: `python3 pdf/gerar_pdf.py pdf/conteudo/exemplo-revisao.json` → `pdf/saida/` (as duas versões). Exemplos de JSON em `pdf/conteudo/exemplo-*.json` |
| `pdf/build.py` | gerador antigo das apostilas longas e do caderno de aulas (design editorial); prompts de produção em `pdf/PROMPTS-PRODUCAO.md` |
| `docs/` | contexto do projeto e o prompt original da biblioteca Zênite (base do hero) |

## Regras que não se quebram
- **Site leve:** nada de imagem nova pesada; reaproveitar as nuvens; `loading="lazy"` fora do hero; ícones em SVG inline (nunca emoji no app).
- **Nenhuma linha reta horizontal** aparecendo na saída do hero (camadas terminam em degradê ou são maiores que a tela).
- **Um grão só**, por cima de tudo.
- Só `transform` e `opacity` por quadro; deriva e flutuação em CSS; pausam fora da tela.
- **Celular nunca rola para o lado** (`document.documentElement.scrollWidth` = largura da tela). Hover só dentro de `@media (hover: hover)`. Alvos de toque de 44 px.
- `prefers-reduced-motion`: sem deriva, entrada, parallax e saída.
- CSS nunca importado pelo JS (no dev a página pintaria crua).
- Cores sempre pelos papéis do `tokens.css`.
- **Fato não se inventa:** preços, prazos, números e depoimentos só os que o Juan deu. Códigos BNCC só da tabela (validar).

## App (public/app/index.html)
- Dados por enquanto no `localStorage` (chave `reviso2`); vai para o **Supabase** quando liberado.
- IA: Gemini (`gemini-3.5-flash`), chave em Configurações; sem chave = modo demonstração com respostas de exemplo (objeto `DEMO`).
- Fluxos: `ia.ler` (foto → questões), `ia.transformar` (ações por questão), `ia.ferias` (Modo caderno), `ia.prof` (materiais ABNT), `revisar` (2ª passada), `blocoBNCC`/`validarBase` (BNCC orientando e validando).
- Layout: celular = vidro claro; computador (≥1000 px) = painel ameixa/coral com laterais.
- Ícones: símbolos `#i-*` no `<defs>`; o texto com emoji é trocado por ícone em `iconizar()` (mapa `EMO`).

## PDFs (regras)
- Um design só: mudou o visual, muda em `public/app/pdf/modelo.js` (o app e o `gerar_pdf.py` usam o mesmo arquivo).
- A IA só escreve o conteúdo (JSON); o modelo faz o desenho. Formato: `{"tipo": "revisao" | "plano" | "material", "dados": {...}}`.
- Questão: `enunciado` + `alternativas` e `correta` (índice), ou `itens` (caixinhas), ou `linha: true` (completar), ou `linhas: n` (resposta escrita); `resposta` vai para o gabarito.
- Folha sempre inteira (sem borda rasgada), para o texto nunca ficar escondido.
- Estilos: **colagem** (revisão da família, materiais gerados), **editorial misto** (apostilas da biblioteca: capa e aberturas com número gigante + Nuvi, estrelas e ondinha só no canto), **branco** (simples da família) e **ABNT** (simples do professor).
- Todo código BNCC de material pronto é conferido contra `bncc.json` (existe, série e matéria batem).

## Como conferir depois de mudar
1. `npm run build` sem erro; `npm run preview`.
2. Hero em 1456×840 e 390×844: nome inteiro, parágrafo legível, nada cobrindo o botão.
3. Rolar devagar: camadas se separam, ilha some na névoa, muro fecha em creme, segunda parte sobe; sem linha reta.
4. Celular sem rolagem lateral; console sem erros.
5. App: login família → adicionar filho → Gerar (modo demonstração) → resolver com PIN; login professor → Criar → Word/PDF.

## Ícones 3D (dez/2026)
- 32 ícones no estilo massinha 3D, nas cores da Nuvi, gerados no Higgsfield (GPT Image 2.6, teste grátis). App: `public/app/icones/<id>.webp` (160 px). Cópias grandes: `pdf/icones3d/grandes/`. Lista com links e o texto-base do estilo: `pdf/icones3d/lista.json`.
- O app troca os emojis do mapa `EMO` pelos ícones (`ic()` / `IC3D`); um ícone novo precisa entrar em `EMO`, em `IC3D` e na pasta `icones/`.

## Supabase e Netlify (dez/2026)
- Supabase: projeto `reviso` (id gjfycnjiasdozawkcnup, São Paulo). Detalhes em `supabase/LEIA.md`; tabelas em `supabase/migrations/`; função da IA em `supabase/functions/ia/index.ts`.
- O app (public/app/index.html) entra com e-mail e senha (telas: entrar, primeiro acesso, esqueci a senha e nova senha pelo link do e-mail), salva o estado em `estados` e chama a IA pela função `ia` (as chaves do Gemini NUNCA vão para o navegador). Sem conta, há o modo demonstração (só no aparelho).
- O plano vem da tabela `assinaturas` (não do navegador). As vagas do site vêm da tabela `vagas` (com vagas.json como reserva).
- Netlify: publicar a pasta `dist` (gerada por build/montar.py) com netlify.toml (publish = ".", sem build).

## Produção dos materiais (dez/2026)
- Kit em `pdf/producao/`: leia `LEIA-PRIMEIRO.md`. Ciclo: `proximo.py` (lote com BNCC oficial) → escrever JSON em `entrada/<ID>.json` no formato de `moldes/` → `validar.py` (formato, gabarito, BNCC) → `publicar.py --pdf` (põe no app, marca o catálogo, gera PDFs da professora em `pdf/saida/professora/`).
- Não subir para o GitHub/Netlify sem o Juan mandar.

## Vendas (dez/2026)
- Checkouts Wiapy: Essencial https://pay.wiapy.com/6b1d9717c72f7a6448711fb2 · Pro https://pay.wiapy.com/6b1d993ab341cf9c6b3467d0 (botões "Quero o…" da landing).
- Webhook da Wiapy → função `wiapy` → tabela `compras` → libera `assinaturas.ativo`. A função `ia` só responde para quem tem `ativo`. Detalhes em `supabase/LEIA.md` (seção "Vendas").
- App → Configurações → "Adicionar e-mail da compra" (`resgatar_compra`) para quem comprou com outro e-mail.
- IA: `gemini-3.5-flash` (reservas `gemini-3-flash-preview` e `gemini-3.5-flash-lite`; ordem trocável pelo segredo `GEMINI_MODELOS`). Cada tentativa tem tempo máximo; modelo lotado/fora do ar (503/500/404/tempo) pula direto para o próximo modelo (só 429/401/403 trocam de chave entre `GEMINI_KEY_1…7`); se o modelo da vez demora, o próximo entra na corrida e vale o primeiro que responder. Contagem de uso e rodízio gravam depois da resposta.
- Raciocínio (acima de cada botão de gerar: "Raciocínio da Nuvi"): Automático (caprichado em Matemática/Física/Química, rápido no resto), Rápido (thinkingLevel minimal, ~6 s) ou Caprichado (thinkingLevel low, ~10–15 s). Ler a foto (`ia.ler`) vai sempre no rápido. O app manda `raciocinio` para a função `ia` e mostra barra de progresso estimada (`ESPERA_IA`). Na nuvem a conferência do gabarito vai no mesmo pedido (`CONFIRA`); a 2ª passada `revisar` só roda com chave própria.

## Professor: banco de questões, cabeçalho e tela inicial (dez/2026)
- **Criar → "Banco de questões"**: as questões do Kit (`atividades/<série>/<matéria>.json`), filtradas por série, matéria, assunto (a habilidade entra sozinha), habilidade BNCC ou palavra; mostra as respostas e monta a prova (`tipo: "Prova"`, `gabarito: true`) sem gastar geração. Depois segue o fluxo normal (editar, Word, PDF, Meus).
- **Perfil → "Meu cabeçalho"** (`S.prof.cab`): modelos `abnt`, `prova`, `simples`, `imagem` (ou vazio = cabeçalho de sempre), com slogan, rede, turma, turno, período, instruções, logo/imagem (reduzidos no navegador) e linhas do aluno. Tela/Word: `cabTela()`; PDF ABNT: `cabecalhoABNT()` em `modelo.js`.
- **Aulas** (professor): subabas Kit de atividades (o mesmo Kit da família), **Planejamento anual** (`planejamentos/<série>.json`) e **Avaliações prontas** (`avaliacoes/<série>.json`: diagnóstica + 4 bimestrais, uma questão por habilidade, sem repetir), ambos montados sem IA por `python3 pdf/producao/montar_pacotes.py` (rodar de novo depois de publicar aulas ou atividades). **Datas comemorativas** (`datas/indice.json` + `datas/<id>.json`, PDF pelo tipo `"ficha"`): blocos novos no `modelo.js` `figura`, `figuras` (faixa de desenhos), `colorir` (desenho em contorno) e `fig` na questão (desenhos em código: mascara, confete, pandeiro, serpentina, bandeirinhas, fogueira, milho, chapeu, sanfona, peixe, estrela), `cacapalavras` (grade fixa pela lista), `cruzadinha` e `ligar`; 21 datas (84 atividades, mais de 100 desenhos), conferidas por `python3 pdf/producao/validar_datas.py` (que também refaz o `indice.json`); desenhos próprios de cada data ficam no campo `desenhos` do arquivo dela (nomes com o prefixo da data). A venda como order bump (Wiapy) ainda não está ligada: tudo aparece liberado.
- **Apostilas**: ao abrir, a apostila inteira aparece em miniatura (mesmo `modelo.js`, versões personalizada e simples) para folhear.
- **Tela inicial**: `manifest.webmanifest`, `sw.js` e `icones/app-*.png` deixam o app instalável; passo 4 do primeiro acesso e cartão no Perfil (`blocoInstalar()`: Android/computador com o pedido do navegador, iPhone com o passo a passo do Safari).

## Pacotes extras do professor (dez/2026)
- Planejamento anual, Avaliações prontas e Datas comemorativas: R$ 9,90 cada, vitalício, vendidos na Wiapy como produto próprio e como orderbump do Essencial e do Pro. Checkouts: Planejamento https://pay.wiapy.com/SDywjdgQKnW · Avaliações https://pay.wiapy.com/urqQdWPmaDG · Datas https://pay.wiapy.com/ZeMeTWylpcL.
- Banco: `assinaturas.pacotes` (text[]), tabela `compras_pacotes`, funções `registrar_pacote`/`aplicar_pacotes` (migração `20261214_pacotes.sql`). A função `wiapy` separa pacote (título com planejamento/avaliações/datas comemorativas) do plano; compra só de pacote não libera plano nem conta vaga.
- App: `VENDA`, `temPacote()`, `ofertaPacote()`; sem o pacote, a subaba mostra a oferta com o botão "Comprar" e "Já comprei, atualizar".
