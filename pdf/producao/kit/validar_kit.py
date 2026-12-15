"""Revisô · confere as atividades do Kit (formato, gabarito, BNCC, tamanho, equilíbrio).
Uso:
  python3 validar_kit.py                 -> tudo em entrada/
  python3 validar_kit.py 3-ano           -> só uma série (pasta)
  python3 validar_kit.py 3-ano --resumo  -> só os totais
Sai com código 1 se houver ERRO. Aviso não bloqueia."""
import sys, re, collections, json
from kit_comum import SERIES, SLUG, MAT, COLECAO, ENTRADA, dist, antigo, ler, bncc

B = bncc()
BLOCOS = {'dica', 'texto', 'tabela', 'subtitulo', 'questao', 'palavras', 'silabas', 'frases', 'lista', 'passos', 'desenho', 'figura'}
EXPLICA = {'dica', 'texto', 'tabela', 'subtitulo', 'lista', 'passos'}
EMOJI = re.compile('[\U0001F300-\U0001FAFF☀-➿]')
POR_SLUG = {v: k for k, v in SLUG.items()}


def vazio(x):
    return x is None or (isinstance(x, str) and not x.strip()) or (isinstance(x, (list, dict)) and not x)


def textos(d):
    for b in d.get('blocos') or []:
        for k in ('texto', 'titulo', 'enunciado', 'resposta'):
            if isinstance(b.get(k), str):
                yield b[k]
        for k in ('paragrafos', 'itens', 'alternativas', 'cab'):
            for x in b.get(k) or []:
                if isinstance(x, str):
                    yield x
        for l in b.get('linhas') or [] if isinstance(b.get('linhas'), list) else []:
            for x in l:
                yield str(x)
    for k in ('titulo', 'resumo'):
        if isinstance(d.get(k), str):
            yield d[k]


SVG_PROIBIDO = re.compile(r'<script|<foreignObject|<image|\son\w+\s*=|href\s*=|url\(|<style|javascript:', re.I)


def conferir_desenhos(d, E, A, nova):
    """Ilustrações próprias (SVG desenhado no arquivo): "desenhos": {"<id>-nome": "<svg ...>"};
    usadas por {"t":"figura","nome":...,"legenda":...} e por "fig" numa questão."""
    des = d.get('desenhos') or {}
    if not isinstance(des, dict):
        E.append('"desenhos" deve ser um objeto {nome: "<svg>"}')
        des = {}
    pref = f"{d.get('id')}-"
    for nome, svg in des.items():
        if not str(nome).startswith(pref):
            E.append(f'desenho "{nome}": o nome deve começar com "{pref}"')
        if not isinstance(svg, str) or not svg.strip().startswith('<svg') or not svg.strip().endswith('</svg>'):
            E.append(f'desenho "{nome}": deve ser um <svg ...>...</svg>')
            continue
        if 'viewBox' not in svg:
            E.append(f'desenho "{nome}": falta viewBox')
        if SVG_PROIBIDO.search(svg):
            E.append(f'desenho "{nome}": tem script, link, imagem externa, estilo ou evento (proibido)')
        if len(svg.encode()) > 6000:
            E.append(f'desenho "{nome}": {len(svg.encode())} bytes, o máximo é 6000 (site leve)')
    usados = []
    for b in d.get('blocos') or []:
        if b.get('t') == 'figura':
            usados.append(b.get('nome'))
        if b.get('t') == 'questao' and b.get('fig'):
            usados.append(b.get('fig'))
    for u in usados:
        if u not in des:
            E.append(f'figura "{u}" não está em "desenhos"')
    for nome in des:
        if nome not in usados:
            A.append(f'desenho "{nome}" não é usado em nenhum bloco')
    if nova and not usados:
        E.append('atividade nova (151 por ano) precisa de pelo menos 1 ilustração: bloco "figura" ou "fig" numa questão')
    if len(json.dumps(d, ensure_ascii=False).encode()) > 40000:
        A.append('arquivo grande (mais de 40 KB): simplifique os desenhos')


def conferir(p, serie_pasta):
    E, A = [], []
    try:
        d = ler(p)
    except Exception as e:
        return [f'JSON inválido: {e}'], [], None
    if d.get('id') != p.stem:
        E.append(f'"id" ({d.get("id")}) diferente do nome do arquivo ({p.stem})')
    for k in ('id', 'colecao', 'serie', 'materia', 'faixa', 'titulo', 'resumo', 'tipo', 'bncc', 'blocos'):
        if vazio(d.get(k)):
            E.append(f'falta "{k}"')
    if d.get('colecao') != COLECAO:
        E.append(f'"colecao" deve ser "{COLECAO}"')
    s, m = d.get('serie'), d.get('materia')
    if s != serie_pasta:
        E.append(f'série "{s}" não bate com a pasta ({serie_pasta})')
    if m not in dist(serie_pasta):
        E.append(f'matéria "{m}" não faz parte do kit do {serie_pasta}')
    elif not p.stem.startswith(f'k{SERIES.index(serie_pasta) + 1:02d}-{MAT[m]}-'):
        E.append(f'id deve começar com k{SERIES.index(serie_pasta) + 1:02d}-{MAT[m]}-')
    if d.get('faixa') != f'{m} · {s}':
        A.append(f'"faixa" deveria ser "{m} · {s}"')
    if d.get('tipo') not in ('lista', 'explicacao'):
        E.append('"tipo" deve ser "lista" ou "explicacao"')
    if len(d.get('titulo') or '') > 70:
        A.append('título longo (mais de 70 letras)')
    # BNCC
    for c in d.get('bncc') or []:
        h = B.get(c)
        if not h:
            E.append(f'BNCC {c} não existe na tabela oficial')
            continue
        if s not in h.get('s', []):
            E.append(f'BNCC {c} é de {", ".join(h["s"])}, não de {s}')
        if m and m not in h.get('m', []):
            E.append(f'BNCC {c} é de {", ".join(h["m"])}, não de {m}')
    # blocos
    bl = d.get('blocos') or []
    if not bl or bl[0].get('t') != 'dica' or bl[0].get('titulo') != 'Vamos entender':
        E.append('o 1º bloco deve ser {"t": "dica", "titulo": "Vamos entender", "texto": ...}')
    qs = []
    for k, b in enumerate(bl, 1):
        t = b.get('t')
        onde = f'bloco {k}'
        if t not in BLOCOS:
            E.append(f'{onde}: tipo desconhecido "{t}"'); continue
        if t == 'dica' and vazio(b.get('texto')):
            E.append(f'{onde}: dica sem texto')
        if t == 'texto' and (vazio(b.get('paragrafos')) or not isinstance(b['paragrafos'], list)):
            E.append(f'{onde}: texto precisa de "paragrafos" (lista)')
        if t == 'tabela':
            cab, lin = b.get('cab') or [], b.get('linhas') or []
            if not cab or not lin or any(len(l) != len(cab) for l in lin):
                E.append(f'{onde}: tabela precisa de "cab" e "linhas" com o mesmo número de colunas')
        if t in ('palavras', 'silabas', 'frases', 'lista', 'passos') and vazio(b.get('itens')):
            E.append(f'{onde}: falta "itens"')
        if t == 'questao':
            qs.append(b)
            if vazio(b.get('enunciado')):
                E.append(f'{onde}: questão sem enunciado')
            if 'alternativas' in b:
                a = b['alternativas']
                if not isinstance(a, list) or not 3 <= len(a) <= 5:
                    E.append(f'{onde}: use de 3 a 5 alternativas')
                elif not isinstance(b.get('correta'), int) or not 0 <= b['correta'] < len(a):
                    E.append(f'{onde}: "correta" precisa ser o número (0, 1, 2…) da alternativa certa')
                elif len(set(str(x).strip().lower() for x in a)) < len(a):
                    E.append(f'{onde}: alternativas repetidas')
            elif b.get('itens'):
                if vazio(b.get('resposta')):
                    E.append(f'{onde}: questão de marcar precisa de "resposta" para o gabarito')
            elif b.get('linha') or b.get('linhas'):
                if vazio(b.get('resposta')):
                    E.append(f'{onde}: falta "resposta" (vai para o gabarito)')
            else:
                E.append(f'{onde}: questão sem alternativas e sem linha para responder')
    n = len(qs)
    tipo = d.get('tipo')
    if tipo == 'lista' and not 14 <= n <= 16:
        E.append(f'{n} questões (lista: de 14 a 16)')
    if tipo == 'explicacao':
        if not 8 <= n <= 12:
            E.append(f'{n} questões (explicação: de 8 a 12)')
        if sum(1 for b in bl if b.get('t') in EXPLICA) < 3:
            E.append('explicação precisa de pelo menos 3 blocos de explicação (dica, texto, tabela, subtitulo, lista ou passos)')
    mult = sum(1 for q in qs if q.get('alternativas'))
    if n and not (0.3 <= mult / n <= 0.8):
        A.append(f'{mult} de {n} questões de múltipla escolha (o bom é misturar: entre 30% e 80%)')
    pessoais = sum(1 for q in qs if str(q.get('resposta', '')).lower().startswith('resposta pessoal'))
    if pessoais > 3:
        A.append(f'{pessoais} questões com "Resposta pessoal" (máximo 3)')
    cs = [q['correta'] for q in qs if isinstance(q.get('correta'), int)]
    if len(cs) >= 5 and len(set(cs)) == 1:
        E.append('todas as respostas certas na mesma letra')
    # texto
    for x in textos(d):
        if '—' in x or '–' in x:
            E.append(f'travessão no texto: "{x[:50]}…" (use vírgula, dois-pontos ou ponto)'); break
    for x in textos(d):
        if EMOJI.search(x):
            E.append(f'emoji no texto: "{x[:40]}"'); break
    # ilustrações (obrigatórias nas atividades acima do número antigo: as 50 novas de cada ano)
    nova = False
    if m in dist(serie_pasta):
        mm = re.match(r'^k\d\d-[a-z]+-(\d+)$', p.stem)
        nova = bool(mm) and int(mm.group(1)) > antigo(serie_pasta)[m]
    conferir_desenhos(d, E, A, nova)
    return E, A, d


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    so_resumo = '--resumo' in sys.argv
    pastas = [ENTRADA / a for a in args] if args else sorted(x for x in ENTRADA.iterdir() if x.is_dir())
    ruim = total = 0
    contagem = collections.Counter()
    titulos = collections.defaultdict(list)
    enunc = collections.Counter()
    for pasta in pastas:
        serie = POR_SLUG.get(pasta.name)
        if not serie:
            print(f'✗ pasta {pasta.name}: não é uma série ({", ".join(SLUG.values())})'); ruim += 1; continue
        for p in sorted(pasta.glob('*.json')):
            total += 1
            E, A, d = conferir(p, serie)
            if d:
                contagem[(serie, d.get('materia'))] += 1
                titulos[(serie, (d.get('titulo') or '').strip().lower())].append(p.stem)
                for q in d.get('blocos') or []:
                    if q.get('t') == 'questao':
                        enunc[(serie, q.get('enunciado', '').strip().lower())] += 1
            if E or (A and not so_resumo):
                if not so_resumo or E:
                    print(f'{"✗" if E else "·"} {pasta.name}/{p.name}')
                    for x in E: print('   ERRO ', x)
                    if not so_resumo:
                        for x in A: print('   aviso', x)
            ruim += bool(E)
    for (s, t), ids in titulos.items():
        if len(ids) > 1:
            print(f'✗ títulos repetidos no {s}: {", ".join(ids)}'); ruim += 1
    rep = [(k, v) for k, v in enunc.items() if v > 2 and len(k[1]) > 25]
    for (s, e), v in rep[:15]:
        print(f'· aviso: enunciado repetido {v}x no {s}: "{e[:60]}"')
    print('\nTotais por série e matéria (feito / meta):')
    for pasta in pastas:
        s = POR_SLUG.get(pasta.name)
        if not s: continue
        dd = dist(s)
        linha = ', '.join(f'{m} {contagem[(s, m)]}/{dd[m]}' for m in dd)
        print(f'  {s}: {sum(contagem[(s, m)] for m in dd)}/{sum(dd.values())} · {linha}')
    print(f'\n{total - ruim} de {total} arquivos sem erro.')
    sys.exit(1 if ruim else 0)


if __name__ == '__main__':
    main()
