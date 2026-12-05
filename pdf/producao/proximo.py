"""Revisô · mostra o PRÓXIMO LOTE a produzir, com tudo o que a IA precisa saber.

Uso:
  python3 pdf/producao/proximo.py                 -> próximas 10 aulas
  python3 pdf/producao/proximo.py aula 10
  python3 pdf/producao/proximo.py apostila 1      (apostila: 1 por vez)
  python3 pdf/producao/proximo.py nuvi 5

Pula o que já está pronto no catálogo e o que já está em pdf/producao/entrada/.
Escreve o lote também em pdf/producao/lote-atual.md (para colar no prompt)."""
import sys
from comum import catalogo, bncc, codigos, tipo_do, ENTRADA, PUBLICADOS, PROD

tipo = sys.argv[1] if len(sys.argv) > 1 else 'aula'
n = int(sys.argv[2]) if len(sys.argv) > 2 else (1 if tipo == 'apostila' else 10)

ja = {p.stem.upper() for p in ENTRADA.glob('*.json')} | {p.stem.upper() for p in PUBLICADOS.glob('*.json')} if PUBLICADOS.exists() else {p.stem.upper() for p in ENTRADA.glob('*.json')}
B = bncc()
so = sys.argv[3] if len(sys.argv) > 3 else None  # ex.: "Nuvi Leituras"
fila = [i for i in catalogo() if tipo_do(i) == tipo and i['status'] == 'a produzir' and i['id'] not in ja and (not so or i['tipo'] == so)][:n]
if not fila:
    sys.exit(f'Nada a produzir do tipo "{tipo}". 🎉')

linhas = [f'# Lote: {len(fila)} × {tipo}', '']
for i in fila:
    linhas.append(f"## {i['id']} · {i['serie']} · {i['materia']}")
    linhas.append(f"- Tema: {i['tema']}")
    for c in codigos(i.get('bncc', '')):
        h = B.get(c)
        linhas.append(f"- BNCC {c}: {h['d'] if h else '⚠ CÓDIGO NÃO ENCONTRADO NA TABELA (avise o Juan)'}")
    if i.get('habilidade') and not codigos(i.get('bncc', '')):
        linhas.append(f"- Habilidade: {i['habilidade']}")
    if i['tipo'].startswith('Nuvi'):
        linhas.append(f"- Coleção: {i['tipo']} (siga a seção dela em prompts.md)")
    if i.get('obs'):
        linhas.append(f"- Observação: {i['obs']}")
    linhas.append(f"- Salvar como: pdf/producao/entrada/{i['id']}.json")
    linhas.append('')
texto = '\n'.join(linhas)
(PROD / 'lote-atual.md').write_text(texto, encoding='utf-8')
print(texto)
