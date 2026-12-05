# Revisô

Site + app de revisões escolares e materiais BNCC/ABNT.

- Para rodar: `npm install` e `npm run dev` → http://localhost:5190 (app em /app/)
- Guia técnico: `CLAUDE.md` · Contexto do produto e próximos passos: `docs/CONTEXTO-REVISO.md`
- PDFs (apostilas e aulas): `pdf/` (`pip install playwright && playwright install chromium`, `npm install` dentro de `pdf/`, depois `python3 build.py conteudo/arquivo.json saida.pdf`)
