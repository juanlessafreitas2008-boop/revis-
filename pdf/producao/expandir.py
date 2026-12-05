"""Revisô · amplia o catálogo (rodar uma vez; não duplica se rodar de novo).
Aulas e apostilas saem da tabela oficial da BNCC; fichas e histórias da Nuvi, das listas abaixo."""
import re, collections
from comum import catalogo, gravar, bncc, codigos, CATALOGO, SERIES

cat = catalogo()
B = list(bncc().values())
usados = {c for i in cat for c in codigos(i.get('bncc', ''))}
temas = {(i['tipo'], i['serie'], i['materia'], i['tema']) for i in cat}
num = max(int(re.sub(r'\D', '', i['id']) or 0) for i in cat)
novos = []


def add(prefixo, tipo, serie, materia, tema, bncc_txt='', hab='', obs=''):
    global num
    if (tipo, serie, materia, tema) in temas:
        return
    num += 1
    novos.append({'id': f'{prefixo}{num:03d}', 'tipo': tipo, 'serie': serie, 'materia': materia, 'tema': tema,
                  'bncc': bncc_txt, 'habilidade': hab, 'status': 'a produzir', 'obs': obs})
    temas.add((tipo, serie, materia, tema))


# ---------- aulas prontas (professores): metas por série e matéria ----------
INI = {'Português': 5, 'Matemática': 5, 'Ciências': 3, 'História': 2, 'Geografia': 2, 'Arte': 2, 'Educação Física': 2, 'Computação': 2}
FIN = {'Português': 4, 'Matemática': 4, 'Ciências': 3, 'História': 3, 'Geografia': 3, 'Inglês': 2, 'Arte': 1, 'Educação Física': 1, 'Computação': 2}
EM = {'Português': 4, 'Matemática': 4, 'Ciências': 2, 'História': 1, 'Geografia': 1, 'Computação': 1}
ja = collections.Counter((i['serie'], i['materia']) for i in cat if i['tipo'] == 'Aula pronta')
for s in SERIES:
    metas = INI if s in SERIES[:5] else FIN if s in SERIES[5:9] else EM
    for m, meta in metas.items():
        falta = meta - ja[(s, m)]
        if falta <= 0:
            continue
        hs = [h for h in B if s in h['s'] and m in h['m'] and h['c'] not in usados]
        hs.sort(key=lambda h: (len(h['s']), h['c']))  # primeiro as que são só desta série
        objs = set()
        for h in hs:
            if falta <= 0:
                break
            o = h.get('o') or h['d'][:60]
            if o in objs:
                continue
            objs.add(o)
            usados.add(h['c'])
            add('AU', 'Aula pronta', s, m, o, h['c'], h['d'])
            falta -= 1

# ---------- apostilas novas: Ciências, História e Geografia, 1º ao 9º ano ----------
for s in SERIES[:9]:
    for m in ['Ciências', 'História', 'Geografia']:
        if any(i['tipo'] == 'Apostila' and i['serie'] == s and i['materia'] == m for i in cat + novos):
            continue
        hs = [h for h in B if s in h['s'] and m in h['m']]
        hs.sort(key=lambda h: (len(h['s']), h['c']))
        caps, objs = [], set()
        for h in hs:
            o = h.get('o') or h['d'][:50]
            if o not in objs:
                objs.add(o)
                caps.append(h)
            if len(caps) == 6:
                break
        if len(caps) < 3:
            continue
        add('AP', 'Apostila', s, m, f'Apostila de {m} · {s}', ' · '.join(h['c'] for h in caps), '',
            'Capítulos: ' + ' | '.join(f"{h.get('o') or h['d'][:50]} ({h['c']})" for h in caps))

# ---------- Nuvi Leituras (alfabetização, para pais e mães) ----------
LEIT = [
    ('1º ano', ['Encontros de vogais: AI, EI, OI, UI', 'A família do C (CA, CO, CU)', 'A família do F', 'A família do G (GA, GO, GU)', 'A família do J',
                'A família do N', 'A família do R (RA, RE, RI…)', 'A família do S (SA, SE, SI…)', 'A família do V', 'A família do Z',
                'A família do X', 'O alfabeto da Nuvi', 'Letra inicial e letra final', 'Contando sílabas com palmas', 'Meu nome e o nome dos colegas',
                'Palavras dentro de palavras']),
    ('2º ano', ['Sílabas com R: TR, DR, FR, GR, VR', 'Sílabas com L: FL, GL', 'R e RR: caro e carro', 'C e QU: casa e queijo', 'G e GU: gato e guerra',
                'Ç: palavras com cedilha', 'Til e som nasal: ÃO, ÃE, ÕE', 'M antes de P e B', 'AM, EM, IM, OM, UM', 'AN, EN, IN, ON, UN',
                'L no fim da sílaba: sol, papel', 'S no fim da sílaba: pasta, lápis', 'R no fim da sílaba: porta, mar', 'X com som de CH',
                'Pontuação: ponto, interrogação e exclamação', 'Letra maiúscula: nomes e começo de frase', 'Ordem alfabética', 'Separando as palavras na frase']),
    ('3º ano', ['Leitura com fluência: trava-línguas', 'Parlendas para ler e recitar', 'Bilhete e recado', 'Lista e receita', 'Adivinhas da Nuvi']),
]
for s, ts in LEIT:
    for t in ts:
        add('NV', 'Nuvi Leituras', s, 'Leitura', t)

# ---------- Nuvi Livros (histórias para ler junto) ----------
LIVROS = [
    ('1º ao 2º ano', ['História curta 1', 'História curta 2', 'História curta 3', 'História curta 4', 'História curta 5', 'História curta 6',
                      'História curta 7', 'História curta 8', 'História curta 9', 'História curta 10']),
    ('3º ao 5º ano', ['História longa 11', 'História longa 12', 'História longa 13', 'História longa 14', 'História longa 15',
                      'História longa 16', 'História longa 17', 'História longa 18', 'História longa 19', 'História longa 20']),
    ('3º ao 5º ano', ['Fábula recontada com a Nuvi 1', 'Fábula recontada com a Nuvi 2', 'Fábula recontada com a Nuvi 3',
                      'Lenda brasileira recontada 1 (folclore)', 'Lenda brasileira recontada 2 (folclore)', 'Lenda brasileira recontada 3 (folclore)']),
]
for s, ts in LIVROS:
    for t in ts:
        add('NV', 'Nuvi Livros', s, 'Leitura', t)

# ---------- Nuvi Interpretação (texto + perguntas, por série) ----------
INTERP = {'2º ano': ['Bilhete', 'Convite de aniversário', 'Notícia curta', 'Poema com rimas'],
          '3º ano': ['Fábula', 'Receita', 'Carta pessoal', 'Texto informativo: animais', 'História em quadrinhos (descrita)'],
          '4º ano': ['Conto', 'Notícia', 'Texto informativo: corpo humano', 'Anúncio e propaganda', 'Entrevista'],
          '5º ano': ['Crônica', 'Reportagem curta', 'Texto informativo: planeta', 'Poema', 'Texto de opinião', 'Lenda']}
for s, ts in INTERP.items():
    for t in ts:
        add('NV', 'Nuvi Interpretação', s, 'Leitura', f'Interpretação: {t}')

# ---------- Nuvi Matemática (fichas para fazer em casa) ----------
MAT = {'1º ano': ['Números de 0 a 10', 'Contar e comparar: mais e menos', 'Juntar e somar até 10', 'Formas no dia a dia'],
       '2º ano': ['Números até 100', 'Dezenas e unidades', 'Somar e subtrair com apoio', 'Dinheiro: moedas e notas', 'Horas e calendário'],
       '3º ano': ['Somar com reserva', 'Subtrair com troca', 'Tabuada do 2, 3, 4 e 5', 'Problemas do dia a dia', 'Medidas: metro e centímetro'],
       '4º ano': ['Tabuada do 6 ao 9', 'Multiplicação com dois algarismos', 'Divisão exata', 'Frações: metade, terço e quarto', 'Tabelas e gráficos'],
       '5º ano': ['Divisão com resto', 'Frações equivalentes', 'Números decimais e dinheiro', 'Porcentagem do dia a dia', 'Área e perímetro']}
for s, ts in MAT.items():
    for t in ts:
        add('NV', 'Nuvi Matemática', s, 'Matemática', t)

# ---------- Nuvi Projetos (datas e férias) ----------
for t in ['Carnaval: máscaras e marchinhas', 'Páscoa: ovos e solidariedade', 'Dia das Mães', 'Dia dos Pais', 'Folclore brasileiro',
          'Semana do meio ambiente', 'Dia da árvore e horta', 'Consciência Negra', 'Dia do livro: minha estante', 'Férias: cientista de cozinha',
          'Férias: diário de viagem (mesmo sem viajar)', 'Férias: brincadeiras de antigamente']:
    add('NV', 'Nuvi Projetos', '1º ao 5º ano', 'Projeto', t)

gravar(CATALOGO, cat + novos)
import csv
with open(CATALOGO.with_suffix('.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['id', 'tipo', 'serie', 'materia', 'tema', 'bncc', 'habilidade', 'status', 'obs'], extrasaction='ignore')
    w.writeheader()
    w.writerows(cat + novos)
print('novos:', len(novos), collections.Counter(i['tipo'] for i in novos))
print('total:', len(cat) + len(novos), collections.Counter(i['tipo'] for i in cat + novos))
