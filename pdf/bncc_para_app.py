# Converte o bncc-dados (bncc.dev, CC BY 4.0) para o formato do app Revisô (public/app/bncc.json)
import json, sys, pathlib
raiz = pathlib.Path(sys.argv[1]); destino = pathlib.Path(sys.argv[2])
ef = json.load(open(raiz / 'bncc-2018/ensino-fundamental.json'))
em = json.load(open(raiz / 'bncc-2018/ensino-medio.json'))
co = json.load(open(raiz / 'computacao-2022/computacao.json'))
SERIE = {i: f'{i}º ano' for i in range(1, 10)}
EM = ['1ª série EM', '2ª série EM', '3ª série EM']
COMP = {'ef-comp-lp': 'Português', 'ef-comp-ma': 'Matemática', 'ef-comp-ci': 'Ciências', 'ef-comp-hi': 'História',
        'ef-comp-ge': 'Geografia', 'ef-comp-li': 'Inglês', 'ef-comp-ar': 'Arte', 'ef-comp-ef': 'Educação Física', 'ef-comp-er': 'Ensino Religioso'}
AREA = {'em-area-lgg': ['Português', 'Inglês', 'Arte', 'Educação Física'], 'em-area-mat': ['Matemática'],
        'em-area-chs': ['História', 'Geografia'], 'em-area-cnt': ['Ciências']}
nomes = {c['id']: c['nome'] for c in ef['contextos_organizacao'] + em['contextos_organizacao']}
nomes.update({o['id']: o['nome'] for o in co['objetos_conhecimento']})
nomes.update({e['id']: e['nome'] for e in co['eixos']})
saida = []
for h in ef['habilidades']:
    if h['vigencia']['status'] != 'vigente': continue
    org = h.get('organizacao') or {}
    ut = nomes.get(org.get('unidade_tematica') or org.get('pratica_linguagem') or '', '')
    saida.append({'c': h['codigo'], 's': [SERIE[a] for a in h['anos']], 'm': [COMP[h['componente']]], 'd': h['texto'],
                  'u': ut, 'o': '; '.join(nomes.get(x, '') for x in h.get('objetos_conhecimento') or [] if nomes.get(x))})
for h in em['habilidades']:
    if h['vigencia']['status'] != 'vigente': continue
    m = ['Português'] if h.get('componente') == 'em-comp-lp' else AREA[h['area']]
    saida.append({'c': h['codigo'], 's': EM, 'm': m, 'd': h['texto'], 'u': '', 'o': ''})
for h in co['habilidades_ef']:
    if h['vigencia']['status'] != 'vigente': continue
    saida.append({'c': h['codigo'], 's': [SERIE[a] for a in h['anos']], 'm': ['Computação'], 'd': h['texto'],
                  'u': nomes.get(h.get('eixo'), ''), 'o': '; '.join(nomes.get(x, '') for x in h.get('objetos_conhecimento') or [] if nomes.get(x))})
for h in co['habilidades_em']:
    if h['vigencia']['status'] != 'vigente': continue
    saida.append({'c': h['codigo'], 's': EM, 'm': ['Computação'], 'd': h['texto'], 'u': '', 'o': ''})
codigos = [h['c'] for h in saida]
assert len(codigos) == len(set(codigos)), 'código repetido'
doc = {'versao': 'bncc-dados 2026.08', 'fonte': 'bncc.dev (mantido pela Profy), CC BY 4.0 · https://github.com/bncc-dev/bncc-dados · textos oficiais da BNCC (MEC, 2018) e do complemento de Computação (Parecer CNE/CEB nº 2/2022)',
       'total': len(saida), 'habilidades': saida}
destino.write_text(json.dumps(doc, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
from collections import Counter
print(len(saida), destino.stat().st_size, Counter(m for h in saida for m in h['m']))
