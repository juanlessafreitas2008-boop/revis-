# Revisô — contexto do projeto (para continuar em outro chat)

> Atualizado em 04/12/2026; em 12/12/2026 entraram vendas pela Wiapy, Supabase ligado e IA gemini-3.5-flash (ver CLAUDE.md, seção "Vendas", e supabase/LEIA.md).
> **O projeto-fonte completo e editável está na pasta `reviso/`** (reconstruído e conferido: compila igual ao site publicado, pixel a pixel). Não precisa do computador antigo nem do zip da biblioteca. Rode `npm install` e `npm run dev`. Guia técnico: `reviso/CLAUDE.md`.

## 1. O produto
**Revisô** é um site + app (web, online) para:
- **Famílias (mães/pais):** tiram foto da revisão escolar do filho; a IA lê as questões e gera uma **versão nova** (outras palavras, trocar questão, mais fácil/difícil), pela BNCC da série. Modo **"Estude mais"** (modo caderno) gera exercícios extras por série/matéria/tema. A criança entra com **PIN** e resolve na tela (acertos na hora, sequência de dias, estrelas).
- **Professores:** geram prova, lista, plano de aula, apostila e roteiro de trabalho **no padrão ABNT** (margens 3/2 cm, Arial 12, NBR 6023), alinhados à **BNCC**; baixam em Word/PDF. Têm **aulas prontas** e ideia de aula do dia.
- Do 1º ano do Fundamental à 3ª série do Ensino Médio.
- Um app nativo virá **depois**; por enquanto é tudo web.

**Dono:** Juan Lessa. O conteúdo será **auditado por uma professora** antes de publicar.

## 2. Planos e preços (decididos)
- **Lançamento (vitalício):** **100 vagas no total** para os dois planos, pagamento **uma vez só**: **Essencial R$ 24,90** ou **Pro R$ 39,90**, para sempre. Objetivo: levantar caixa; depois do lançamento, os planos passam a ser mensais (Essencial R$ 24,90/mês, Pro R$ 39,90/mês). A landing diz "Você faz parte das 100 primeiras pessoas" (falta ligar o contador real de vagas).
- **Essencial:** R$ 24,90/mês · **100 gerações por semana** · tudo, para famílias e professores.
- **Pro:** R$ 39,90/mês (selo "+ R$ 15 por mês") · **gerações ilimitadas** · tudo do Essencial. A única diferença entre os planos é o limite. No app, quem entra como mãe/pai vê só as funções da família e troca para o **modo professor** (Perfil/Configurações) para usar as de professor.
- **Modo criança:** sem PIN.
- **Teste grátis da landing:** simulação com uma revisão pronta (não chama a IA). O exemplo de plano de aula (ABNT e personalizado) fica na seção "Material de aula pronto".
- **PDFs:** duas versões, *personalizada* (colagem com a Nuvi) e *simples* (família: papel branco; professor: ABNT). Modelo único em `public/app/pdf/modelo.js`.
- Pagamento: ainda não ligado.

## 3. Identidade visual
- Nome **Revisô**; mascote **Nuvi** (nuvenzinha com rostinho, gradiente holográfico #7FE7F2 → #C9A8FF → #FF9ECF → #FFD59A, contorno marinho #16213f). Na sequência de dias, ela aparece pegando fogo e de óculos escuros.
- Paleta da landing: céu de **fim de tarde** (#3a3a78, #5b4a8c, #a46a8e, #dc9a86, #f0c7a2), névoa #f6d9bf, papel #fff6ec / #f4e6d8, tinta **marinho #16213f**.
- Fontes: **Archivo** (variável, com eixo de largura), **IBM Plex Mono**; no app também **Fraunces** (serifa dos títulos).
- **App no celular:** estilo vidro claro (referência "Ramadan" que o Juan mandou): faixa de dias em bolinhas, cartão do arco (questões feitas × meta 10), cartão azul da sequência, pílula laranja com a próxima missão, perfil com céu escuro "Boa tarde", cartão amarelo de progresso diário, barra de navegação de vidro.
- **App no computador:** painel escuro ameixa #2b1e33 com coral (referência "painel de games" vermelho): menu de ícones à esquerda, destaque coral com a **escolinha flutuante**, fileira "Criar agora" (1º cartão inclinado), "Últimas atividades", coluna direita com anel de estatística, calendário do mês e barras por dia, trilho com os perfis dos filhos.
- **Ícones:** ilustrados em SVG (estilo "clay", com gradientes) — não usar emoji. Leves, dentro do próprio HTML.
- **PDFs:** referência editorial (brochura com números gigantes "01", "02"): marinho #16213f, azul-claro #cfe2f5, rosa #e0708c; abertura de capítulo com número enorme e círculo; ilustrações vetoriais (sem fotos).

## 4. O que já existe (tudo no zip)
### Landing (`reviso/`)
- Base: biblioteca de prompts "Zênite" (Vite sem framework, GSAP), reconstruída como projeto próprio e legível: seções em `src/sections/`, CSS separado por seção, animações em 8 módulos comentados em `src/motion/`.
- Hero: **escolinha em miniatura flutuando** (gerada no Google Flow, Nano Banana 2.1, recortada do fundo magenta → `public/img/ilha-escola.webp`, 1261×1323), nuvens em camadas, parallax do cursor, nome "Revisô" com a Nuvi, HUD "17:40 · fim de tarde" / "100 vagas · R$ 19,90", saída para dentro da nuvem.
- Segunda parte: nuvens derivando atrás (6 por seção), Como funciona, Professores (folha ABNT), Planos (faixa de lançamento com borda holográfica e 100 pontinhos; cartões Essencial/Pro alinhados), Teste grátis (prévia de exemplo), rodapé.
- O computador antigo (pasta `C:\Users\Juan\Downloads\zenite (1)`) tem uma versão **anterior**: a versão atual e oficial é a deste pacote.

### App (`reviso/public/app/index.html`, arquivo único, formatado)
- Login (família ou professor, nome, e-mail) — **por enquanto dados no navegador (localStorage)**.
- Família: Hoje (calendário navegável com setas + mês inteiro, arco, sequência, próxima missão), Gerar por foto (3 passos), Estude mais, Biblioteca (Materiais do aluno / Novidades da BNCC), Perfil (filhos com PIN, progresso diário, assinar Pro). Modo da criança com PIN, quiz, comemoração.
- Professor: Hoje (ideia do dia, criar, últimos materiais), Criar (tipo, série, matéria, **habilidade BNCC opcional**, tema, nº de questões, escola) → folha ABNT com **Baixar Word** e PDF/imprimir, Aulas prontas (biblioteca), Meus materiais, Perfil.
- IA: **Gemini** (`gemini-3.5-flash`), chave colada em Configurações (só no navegador por enquanto). Sem chave → **modo demonstração**.
- **BNCC para orientar a IA:** `bncc.json` (amostra de 13 habilidades; precisa da **extração completa** do documento oficial do MEC + complemento de Computação). O sistema filtra 5–15 habilidades por série/matéria/tema e manda só essas no prompt; a IA escolhe da lista ou marca "ideia nova"; o código é **validado** contra a tabela (código inexistente é removido); o professor pode escolher a habilidade (opcional). Selo no resultado: "Baseado em…", "Ideia nova…" ou "Habilidade escolhida".
- **Revisão automática:** com a chave ligada, uma 2ª chamada revisa gabarito/conteúdo/idade antes de entregar; checagem sem IA das múltiplas escolhas.
- `biblioteca.json`: 6 novidades da BNCC (Computação, Educação Digital e Midiática 2026, PNED Lei 14.533/2023, alfabetização até o 2º ano, IA no MEC, diretrizes de Arte) + **12 aulas prontas** (1º ano EF → 3ª série EM). Códigos marcados para conferência da professora.

### PDFs (`reviso/pdf/`)
- `build.py`: gera PDF A4 a partir de JSON (Playwright/Chromium), design fixo no estilo da referência. Fontes embutidas do pacote npm Fontsource.
- Pilotos: **Apostila 5º ano Ciências** (29 páginas, 6 capítulos, experimentos, 8 exercícios por capítulo, gabarito) e **Caderno de aulas prontas** (15 páginas, 12 aulas).
- `PROMPTS-PRODUCAO.md`: prompt de sumário (Sonnet), de capítulo (Haiku esforço alto), de aula pronta, de revisão (Sonnet). Exceções: 1º/2º ano e exatas do EM → Sonnet também no capítulo.

## 5. Onde está publicado
- Página publicada no Claude: **"Revisô · Site e App"** (site + `app/index.html`). Em páginas publicadas no Claude, conexões externas são bloqueadas: lá o app roda só em **modo demonstração** (sem Gemini, sem download).

## 6. Contas e conexões
- **Supabase:** plano grátis no limite de 2 projetos ativos (less-direito, dpejurix). O Juan pediu para **esperar** antes de subir. Opções: pausar um projeto ou fazer upgrade.
- **Netlify:** conectado; publicar site novo precisa da autorização explícita do Juan (endereço sugerido `reviso.netlify.app`).
- **Higgsfield:** a conta não tem o plano necessário para gerar imagens. Imagens foram feitas no **Google Flow** (navegador do Juan).
- **Gemini:** o Juan tem chaves de API.
- Skills entregues (para instalar): supabase, supabase-postgres-best-practices, web-design-guidelines, copywriting, webapp-testing. O zip **sanja-flow** é um servidor MCP local (automação do Google Flow) para instalar pelo Claude Code no computador do Juan.

## 7. Próximos passos (em ordem)
1. Abrir o projeto `reviso/` (npm install, npm run dev) e conferir.
2. **Extrair a BNCC completa** (PDF oficial do MEC + complemento de Computação) para `bncc.json` (código, série, componente, unidade temática, descrição).
3. Liberar Supabase → login de verdade, tabelas (usuários, filhos com PIN, materiais, gerações por semana, planos), RLS, função no servidor chamando o Gemini com a chave protegida (resposta estruturada + revisão), limite de 100 gerações por semana no Essencial.
4. Ligar a geração de PDF no app usando o mesmo design do `build.py`.
5. Produzir conteúdo em lotes: 100–150 aulas prontas e apostilas (definir: 1 por série com todas as matérias, ou 1 por série e matéria), sempre com revisão da professora.
6. Publicar no Netlify (com autorização) e ligar o pagamento.
7. Teste grátis real na landing (precisa do servidor).

## 8. Preferências do Juan
- Fala português; não é programador em tempo integral (estuda Desenvolvimento de Software) — explicar em linguagem simples.
- Quer o site **leve** (pode ter muitos acessos).
- Gosta de ver tudo funcionando "por aqui" (páginas publicadas), não rodando pela pasta.
- Prefere perguntas antes de construir algo grande; aprova pilotos antes da produção em escala.
