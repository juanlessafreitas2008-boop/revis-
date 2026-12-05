"""Revisô · funções comuns da produção (catálogo, BNCC, caminhos)."""
import json, re, pathlib

RAIZ = pathlib.Path(__file__).resolve().parents[2]
PROD = RAIZ / 'pdf' / 'producao'
ENTRADA = PROD / 'entrada'
PUBLICADOS = ENTRADA / 'publicados'
CATALOGO = RAIZ / 'pdf' / 'conteudo' / 'catalogo.json'
APP = RAIZ / 'public' / 'app'

SERIES = ['1º ano', '2º ano', '3º ano', '4º ano', '5º ano', '6º ano', '7º ano', '8º ano', '9º ano',
          '1ª série EM', '2ª série EM', '3ª série EM']


def ler(p):
    return json.loads(pathlib.Path(p).read_text(encoding='utf-8'))


def gravar(p, dados):
    pathlib.Path(p).write_text(json.dumps(dados, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


def catalogo():
    return ler(CATALOGO)


def bncc():
    return {h['c']: h for h in ler(APP / 'bncc.json')['habilidades']}


def codigos(txt):
    """'EF01LP07 · EF01LP08' -> ['EF01LP07', 'EF01LP08']"""
    return re.findall(r'\bEF\d{2}[A-Z]{2}\d{2}\b|\bEM\d{2}[A-Z]{3}\d{3}\b|\bEF\d{2}CO\d{2}\b|\bEM\d{2}CO\d{2}\b|\bEF\d{2,}[A-Z]+\d+\b|\bEM\d{2}[A-Z]+\d+\b', txt or '')


def turmas_de(serie):
    """'3º ao 5º ano' -> ['3º ano', '4º ano', '5º ano']; '2º ano' -> ['2º ano']"""
    m = re.match(r'(\d)º ao (\d)º ano', serie or '')
    if m:
        return [f'{i}º ano' for i in range(int(m[1]), int(m[2]) + 1)]
    return [serie] if serie in SERIES else []


def tipo_do(item):
    t = item.get('tipo', '')
    if t == 'Aula pronta':
        return 'aula'
    if t == 'Apostila':
        return 'apostila'
    if t.startswith('Nuvi'):
        return 'nuvi'
    return t.lower()
