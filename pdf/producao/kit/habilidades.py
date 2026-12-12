"""Lista as habilidades oficiais da BNCC (tabela do app) para uma série e matéria.
Uso: python3 habilidades.py "3º ano" Matemática"""
import sys
from kit_comum import bncc

s, m = sys.argv[1], sys.argv[2]
for c, h in sorted(bncc().items()):
    if s in h.get('s', []) and m in h.get('m', []):
        print(f"{c} | {h.get('u') or ''} | {h.get('o') or ''} | {h['d']}")
