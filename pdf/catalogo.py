# Monta o catálogo de produção da Revisô a partir da BNCC (public/app/bncc.json) e das aulas já prontas.
import json, sys, csv, re, pathlib, collections
app = pathlib.Path(sys.argv[1]); saida = pathlib.Path(sys.argv[2])
B = json.load(open(app / 'bncc.json'))['habilidades']
bib = json.load(open(app / 'biblioteca.json'))
SERIES = [f'{i}º ano' for i in range(1, 10)] + ['1ª série EM', '2ª série EM', '3ª série EM']
EM = SERIES[9:]
usados = set(c for a in bib['aulas'] for c in a['bncc'])

def da_serie(s, m, so_dela=True):
    hs = [h for h in B if s in h['s'] and m in h['m']]
    if so_dela and s not in EM:
        exclusivas = [h for h in hs if len(h['s']) == 1]
        if len(exclusivas) >= 3: hs = exclusivas
    return hs

def serie_em(h):
    # a BNCC do Médio não define série: distribuímos pela competência (sugestão editorial)
    m = re.match(r'EM13[A-Z]+(\d)', h['c']); comp = int(m.group(1)) if m else 1
    return EM[0] if comp <= 2 else EM[1] if comp == 3 else EM[2]

def candidatas(s, m):
    hs = da_serie(s, m)
    if s in EM:
        hs = [h for h in hs if serie_em(h) == s] or hs
    return hs

def tema_de(h):
    o = (h.get('o') or '').split(';')[0].strip()
    return o or h.get('u') or h['d'].split(',')[0][:60]

def escolher(s, m, n, evitar):
    hs = [h for h in candidatas(s, m) if h['c'] not in evitar]
    por_u = collections.OrderedDict()
    for h in hs: por_u.setdefault(h.get('u') or h.get('o') or h['c'][:8], []).append(h)
    escolhidas = []
    grupos = list(por_u.values())
    i = 0
    while len(escolhidas) < n and any(grupos):
        g = grupos[i % len(grupos)]
        if g: escolhidas.append(g.pop(0))
        i += 1
    return escolhidas

linhas = []
def add(tipo, s, m, hs, status='a produzir', titulo='', obs=''):
    linhas.append({'id': f'{tipo[:2].upper()}{len(linhas) + 1:03d}', 'tipo': tipo, 'serie': s, 'materia': m,
                   'tema': titulo or (tema_de(hs[0]) if hs else ''), 'bncc': ' · '.join(h['c'] for h in hs),
                   'habilidade': hs[0]['d'] if hs else '', 'status': status, 'obs': obs})

# ---- aulas prontas (108) ----
prontas = {(a['serie'], a['materia']): a for a in bib['aulas']}
ja = set()
def aulas(s, m, n):
    evitar = set(usados)
    for k in range(n):
        a = prontas.get((s, m))
        if a and (s, m) not in ja:
            ja.add((s, m))
            hs = [next(h for h in B if h['c'] == c) for c in a['bncc']]
            add('Aula pronta', s, m, hs, 'pronta (piloto)', a['titulo'])
            continue
        hs = escolher(s, m, 1, evitar)
        evitar.update(h['c'] for h in hs)
        add('Aula pronta', s, m, hs, obs='' if hs else 'sem habilidade específica')
for s in SERIES[:5]:
    for m in ['Português', 'Matemática', 'Ciências', 'História', 'Geografia']: aulas(s, m, 2)
for s in SERIES[5:9]:
    for m in ['Português', 'Matemática', 'Ciências', 'História', 'Geografia', 'Inglês']: aulas(s, m, 1)
for s in EM:
    for m in ['Português', 'Matemática', 'Ciências', 'História', 'Geografia', 'Inglês', 'Arte', 'Educação Física']: aulas(s, m, 1)
for s in SERIES[:10]: aulas(s, 'Computação', 1)
# aulas piloto que não caíram em nenhum slot (ex.: 3ª série EM Computação) entram também
for (s, m), a in prontas.items():
    if (s, m) not in ja:
        hs = [next(h for h in B if h['c'] == c) for c in a['bncc']]
        add('Aula pronta', s, m, hs, 'pronta (piloto)', a['titulo']); ja.add((s, m))

# ---- apostilas (fase 1: Português e Matemática, 6 capítulos cada) ----
for s in SERIES:
    for m in ['Português', 'Matemática']:
        hs = escolher(s, m, 6, set())
        caps = ' | '.join(f'{tema_de(h)} ({h["c"]})' for h in hs)
        add('Apostila', s, m, hs, titulo=f'Apostila de {m} · {s}', obs='Capítulos: ' + caps + (' · série sugerida (o Médio não define série)' if s in EM else ''))
linhas.append({'id': 'AP-PILOTO', 'tipo': 'Apostila', 'serie': '5º ano', 'materia': 'Ciências', 'tema': 'Matéria, água e vida', 'bncc': 'EF05CI01 · EF05CI02 · EF05CI03 · EF05CI04 · EF05CI05 · EF05CI06 · EF05CI08', 'habilidade': '', 'status': 'pronta (piloto)', 'obs': '34 páginas, já na Biblioteca'})

# ---- Nuvi (22 novos) ----
NUVI = [('Nuvi Leituras', '2º ano', t) for t in ['Família do CH', 'Família do LH', 'Família do NH', 'Sílabas com R: BR, CR, PR', 'Sílabas com L: BL, CL, PL', 'Som do S e do SS', 'Palavras com G e J', 'Leio um texto maior']] + \
       [('Nuvi Livros', '3º ao 5º ano', t) for t in ['História longa 1', 'História longa 2', 'História longa 3', 'História longa 4', 'História longa 5', 'História longa 6', 'História longa 7', 'História longa 8', 'História longa 9', 'História longa 10']] + \
       [('Nuvi Projetos', '1º ao 5º ano', t) for t in ['Volta às aulas', 'Festa junina', 'Dia das Crianças', 'Natal e fim de ano']]
for col, s, t in NUVI:
    linhas.append({'id': f'NV{len(linhas) + 1:03d}', 'tipo': col, 'serie': s, 'materia': 'Leitura' if col != 'Nuvi Projetos' else 'Projeto', 'tema': t, 'bncc': '', 'habilidade': '', 'status': 'a produzir', 'obs': 'temas das histórias definidos na produção' if col == 'Nuvi Livros' else ''})

with open(saida / 'catalogo.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0].keys())); w.writeheader(); w.writerows(linhas)
json.dump(linhas, open(saida / 'catalogo.json', 'w'), ensure_ascii=False, indent=1)
c = collections.Counter((l['tipo'], l['status']) for l in linhas)
for k, v in sorted(c.items()): print(k, v)
print('total', len(linhas), '| sem habilidade:', sum(1 for l in linhas if l['tipo'] in ('Aula pronta', 'Apostila') and not l['bncc']))
