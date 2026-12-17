"""Revisô · confere os planos de aula dinâmicos novos (pdf/producao/planos/entrada/<série>/).
Uso: python3 validar_planos.py [pasta ...] [--resumo]"""
import sys, re, json, collections
from planos_comum import SERIES, SLUG, ENTRADA, CURTA, DINAMICAS, bncc, ler, meta, faltam, antigas, novo_id

EMOJI = re.compile('[\U0001F300-\U0001FAFF☀-➿]')
SVG_PROIBIDO = re.compile(r'<script|<foreignObject|<image|\son\w+\s*=|href\s*=|url\(|<style|javascript:', re.I)
B = bncc()
DE_SLUG = {v: k for k, v in SLUG.items()}
CAMPOS = ['id', 'serie', 'materia', 'titulo', 'bncc', 'duracao', 'dinamica', 'objetivos', 'materiais', 'preparo',
          'etapas', 'avaliacao', 'adaptacao', 'casa', 'desenhos']


def vazio(x):
    return x is None or (isinstance(x, str) and not x.strip()) or (isinstance(x, (list, dict)) and not x)


def textos(d):
    out = [d.get('titulo', ''), d.get('preparo', ''), d.get('avaliacao', ''), d.get('adaptacao', ''), d.get('casa', '')]
    out += list(d.get('objetivos') or []) + list(d.get('materiais') or [])
    for e in d.get('etapas') or []:
        out += [e.get('nome', ''), e.get('texto', ''), e.get('legenda', '')]
    return [str(x) for x in out if x]


def conferir(p, serie):
    E, A = [], []
    try:
        d = ler(p)
    except Exception as e:
        return [f'JSON inválido: {e}'], [], None
    for k in CAMPOS:
        if vazio(d.get(k)):
            E.append(f'falta "{k}"')
    for k in d:
        if k not in CAMPOS:
            A.append(f'campo "{k}" não faz parte do formato')
    if d.get('id') != p.stem:
        E.append(f'"id" ({d.get("id")}) diferente do nome do arquivo ({p.stem})')
    if d.get('serie') != serie:
        E.append(f'"serie" deve ser "{serie}"')
    m = d.get('materia')
    if m not in meta(serie):
        E.append(f'matéria "{m}" fora da lista desta série')
    else:
        mm = re.match(r'^pl(\d\d)-([a-z]+)-(\d\d)$', p.stem)
        if not mm or mm.group(2) != CURTA[m] or p.stem != novo_id(serie, m, int(mm.group(3))):
            E.append(f'nome do arquivo deve ser {novo_id(serie, m, 1)[:-2]}NN')
        elif int(mm.group(3)) > faltam(serie).get(m, 0):
            E.append(f'número {mm.group(3)} passa da meta de {m} nesta série ({faltam(serie).get(m, 0)} novas)')
    if d.get('dinamica') not in DINAMICAS:
        E.append(f'"dinamica" deve ser uma destas: {", ".join(DINAMICAS)}')
    cods = d.get('bncc')
    if not isinstance(cods, list) or not 1 <= len(cods or []) <= 3:
        E.append('"bncc" deve ser uma lista de 1 a 3 códigos')
    else:
        for c in cods:
            h = B.get(c)
            if not h:
                E.append(f'BNCC {c} não existe na tabela')
            elif serie not in h.get('s', []) or m not in h.get('m', []):
                E.append(f'BNCC {c} não é de {serie} em {m} (use habilidades.py)')
    if not 2 <= len(d.get('objetivos') or []) <= 4:
        A.append('o comum é de 2 a 4 objetivos')
    dur = str(d.get('duracao', ''))
    if dur not in ('50 min', '100 min'):
        E.append('"duracao" deve ser "50 min" ou "100 min"')
    ets = d.get('etapas') or []
    if not 4 <= len(ets) <= 6:
        E.append('de 4 a 6 etapas')
    total, figs = 0, []
    for i, e in enumerate(ets):
        if vazio(e.get('nome')) or vazio(e.get('texto')) or not isinstance(e.get('min'), int):
            E.append(f'etapa {i + 1}: precisa de nome, min (número) e texto')
        else:
            total += e['min']
            if len(e['texto']) < 120:
                A.append(f'etapa {i + 1}: texto curto, explique o passo a passo da dinâmica')
        for k in e:
            if k not in ('nome', 'min', 'texto', 'fig', 'legenda'):
                E.append(f'etapa {i + 1}: campo "{k}" não existe')
        if e.get('fig'):
            figs.append(e['fig'])
            if vazio(e.get('legenda')):
                E.append(f'etapa {i + 1}: figura sem "legenda"')
    if dur in ('50 min', '100 min') and total != int(dur.split()[0]):
        E.append(f'as etapas somam {total} min, mas a duração é {dur}')
    des = d.get('desenhos') or {}
    if not isinstance(des, dict):
        E.append('"desenhos" deve ser um objeto {nome: "<svg>"}'); des = {}
    if not 1 <= len(des) <= 3:
        E.append('de 1 a 3 desenhos')
    for nome, svg in des.items():
        if not str(nome).startswith(f'{p.stem}-'):
            E.append(f'desenho "{nome}": o nome deve começar com "{p.stem}-"')
        if not isinstance(svg, str) or not svg.strip().startswith('<svg') or not svg.strip().endswith('</svg>'):
            E.append(f'desenho "{nome}": deve ser um <svg ...>...</svg>'); continue
        if 'viewBox' not in svg:
            E.append(f'desenho "{nome}": falta viewBox')
        if SVG_PROIBIDO.search(svg):
            E.append(f'desenho "{nome}": tem script, link, imagem, estilo ou evento (proibido)')
        if len(svg.encode()) > 6000:
            E.append(f'desenho "{nome}": {len(svg.encode())} bytes, o máximo é 6000')
    for f in figs:
        if f not in des:
            E.append(f'figura "{f}" não está em "desenhos"')
    for nome in des:
        if nome not in figs:
            E.append(f'desenho "{nome}" não aparece em nenhuma etapa ("fig")')
    for x in textos(d):
        if '—' in x or '–' in x:
            E.append(f'travessão: "{x[:50]}…"'); break
    for x in textos(d):
        if EMOJI.search(x):
            E.append(f'emoji: "{x[:40]}"'); break
    if len(json.dumps(d, ensure_ascii=False).encode()) > 16000:
        A.append('arquivo grande (mais de 16 KB): simplifique os desenhos')
    return E, A, d


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    pastas = args or [SLUG[s] for s in SERIES]
    ok = tot = 0
    feitos = collections.Counter()
    for pasta in pastas:
        serie = DE_SLUG[pasta]
        dir_ = ENTRADA / pasta
        tit = collections.Counter(a['titulo'].strip().lower() for a in antigas() if a['serie'] == serie)
        for p in sorted(dir_.glob('*.json')) if dir_.exists() else []:
            tot += 1
            E, A, d = conferir(p, serie)
            if d:
                t = str(d.get('titulo', '')).strip().lower()
                tit[t] += 1
                if tit[t] > 1:
                    E.append('título repetido nesta série')
                if not E:
                    feitos[(serie, d.get('materia'))] += 1
            if E or (A and '--resumo' not in sys.argv):
                print(('✗ ' if E else '· ') + f'{pasta}/{p.name}')
                for e in E:
                    print('   ERRO ', e)
                for a in A:
                    print('   aviso', a)
            ok += not E
    print('\nNovas por série e matéria (feitas / faltam):')
    for pasta in pastas:
        s = DE_SLUG[pasta]
        f = faltam(s)
        print(f'  {s}: {sum(feitos[(s, m)] for m in f)}/{sum(f.values())} · ' + ', '.join(f'{m} {feitos[(s, m)]}/{n}' for m, n in f.items()))
    print(f'\n{ok} de {tot} arquivos sem erro.')
    sys.exit(0 if ok == tot else 1)


if __name__ == '__main__':
    main()
