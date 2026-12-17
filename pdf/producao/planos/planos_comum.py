"""Revisô · planos de aula dinâmicos (50 por série): metas, caminhos e leitura."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'kit'))
from kit_comum import SERIES, SLUG, NUM, bncc, ler  # noqa: E402

AQUI = pathlib.Path(__file__).resolve().parent
ENTRADA = AQUI / 'entrada'
RAIZ = AQUI.parents[2]
APP = RAIZ / 'public' / 'app'
CURTA = {'Português': 'por', 'Matemática': 'mat', 'Ciências': 'cie', 'História': 'his', 'Geografia': 'geo',
         'Inglês': 'ing', 'Arte': 'art', 'Educação Física': 'edf', 'Computação': 'com'}
# total de aulas prontas por série (antigas + novas) = 50
META = {
    'INI': {'Português': 12, 'Matemática': 12, 'Ciências': 7, 'História': 5, 'Geografia': 5, 'Arte': 3, 'Educação Física': 3, 'Computação': 3},
    'FIN': {'Português': 10, 'Matemática': 10, 'Ciências': 6, 'História': 5, 'Geografia': 5, 'Inglês': 5, 'Arte': 3, 'Educação Física': 3, 'Computação': 3},
    'EM': {'Português': 11, 'Matemática': 11, 'Ciências': 7, 'História': 4, 'Geografia': 4, 'Inglês': 4, 'Arte': 3, 'Educação Física': 3, 'Computação': 3},
}
DINAMICAS = ['Jogo', 'Gincana', 'Estações', 'Debate', 'Júri simulado', 'Experimento', 'Investigação', 'Dramatização',
             'Ao ar livre', 'Música e movimento', 'Mão na massa', 'Sala invertida', 'Desafio em equipes', 'Entrevista e pesquisa']


def faixa(serie):
    i = SERIES.index(serie)
    return 'INI' if i < 5 else 'FIN' if i < 9 else 'EM'


def meta(serie):
    return META[faixa(serie)]


def antigas():
    """Aulas prontas já publicadas (as 246 do biblioteca.json, guardadas em antigas.json)."""
    return ler(AQUI / 'antigas.json')


def faltam(serie):
    """Quantas aulas novas por matéria para chegar à meta."""
    ja = {}
    for a in antigas():
        if a['serie'] == serie:
            ja[a['materia']] = ja.get(a['materia'], 0) + 1
    return {m: n - ja.get(m, 0) for m, n in meta(serie).items() if n - ja.get(m, 0) > 0}


def novo_id(serie, materia, n):
    return f"pl{NUM[serie]:02d}-{CURTA[materia]}-{n:02d}"
