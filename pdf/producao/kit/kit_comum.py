"""Revisô · Kit de atividades: regras comuns (séries, matérias, quantidades, ids)."""
import json, pathlib, re

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
APP = RAIZ / 'public' / 'app'
ENTRADA = AQUI / 'entrada'
COLECAO = 'Kit de atividades'

SERIES = ['1º ano', '2º ano', '3º ano', '4º ano', '5º ano', '6º ano', '7º ano', '8º ano', '9º ano',
          '1ª série EM', '2ª série EM', '3ª série EM']
SLUG = {s: (f'{s[0]}-ano' if 'ano' in s else f'{s[0]}-serie-em') for s in SERIES}
NUM = {s: i + 1 for i, s in enumerate(SERIES)}
MAT = {'Português': 'por', 'Matemática': 'mat', 'Ciências': 'cie', 'História': 'his', 'Geografia': 'geo', 'Inglês': 'ing'}

# 100 atividades por ano, equilibradas
DIST_INI = {'Português': 30, 'Matemática': 30, 'Ciências': 14, 'História': 13, 'Geografia': 13}
DIST_FIN = {'Português': 24, 'Matemática': 24, 'Ciências': 14, 'História': 13, 'Geografia': 13, 'Inglês': 12}
DIST_EM = {'Português': 22, 'Matemática': 22, 'Ciências': 20, 'História': 12, 'Geografia': 12, 'Inglês': 12}


def dist(serie):
    n = NUM[serie]
    return DIST_INI if n <= 5 else DIST_FIN if n <= 9 else DIST_EM


def id_de(serie, materia, i):
    return f'k{NUM[serie]:02d}-{MAT[materia]}-{i:02d}'


def ler(p):
    return json.loads(pathlib.Path(p).read_text(encoding='utf-8'))


def bncc():
    return {h['c']: h for h in ler(APP / 'bncc.json')['habilidades']}
