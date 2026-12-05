"""Revisô · confere os arquivos de conteúdo ANTES de publicar.

Uso:
  python3 pdf/producao/validar.py                  -> confere tudo em pdf/producao/entrada/
  python3 pdf/producao/validar.py AU002 AU003      -> só esses

Confere: formato igual ao molde, campos vazios, gabarito válido, tempos da aula,
e se cada código BNCC EXISTE na tabela e bate com a série e a matéria do catálogo.
Sai com erro (código 1) se algum arquivo tiver ERRO. AVISO não bloqueia."""
import sys, json
from comum import catalogo, bncc, codigos, tipo_do, ENTRADA, ler

B = bncc()
CAT = {i['id']: i for i in catalogo()}
MAT_BNCC = {'Computação': 'Computação', 'Arte': 'Arte', 'Educação Física': 'Educação Física', 'Inglês': 'Língua Inglesa'}
BLOCOS_NUVI = {'silabas', 'palavras', 'frases', 'questao', 'desenho', 'texto', 'lista', 'passos', 'dica', 'subtitulo'}
BLOCOS_APOS = {'h', 'p', 'saiba', 'tabela', 'passos', 'experimento'}
EXERC = {'multipla', 'vf', 'completar', 'aberta'}


def vazio(x):
    return x is None or (isinstance(x, str) and not x.strip()) or (isinstance(x, (list, dict)) and not x)


def conferir_bncc(cods, item, erros, avisos):
    for c in cods:
        h = B.get(c)
        if not h:
            erros.append(f'BNCC {c} não existe na tabela oficial')
            continue
        if item and item['serie'] in ('1º ano', '2º ano', '3º ano', '4º ano', '5º ano', '6º ano', '7º ano', '8º ano', '9º ano', '1ª série EM', '2ª série EM', '3ª série EM'):
            if h.get('s') and item['serie'] not in h['s']:
                avisos.append(f'BNCC {c} é de {", ".join(h["s"])}, não de {item["serie"]}')
        if item and item.get('materia') and h.get('m'):
            m = MAT_BNCC.get(item['materia'], item['materia'])
            if not any(m.lower() in x.lower() or x.lower() in m.lower() for x in h['m']):
                avisos.append(f'BNCC {c} é de {", ".join(h["m"])}, não de {item["materia"]}')


def questao(q, onde, erros):
    if vazio(q.get('enunciado')):
        erros.append(f'{onde}: questão sem enunciado')
    if 'alternativas' in q:
        a = q['alternativas']
        if not isinstance(a, list) or len(a) < 2:
            erros.append(f'{onde}: alternativas precisam ser uma lista com 2 ou mais')
        elif not isinstance(q.get('correta'), int) or not 0 <= q['correta'] < len(a):
            erros.append(f'{onde}: "correta" precisa ser o número (0, 1, 2…) da alternativa certa')
        elif len(set(map(str.lower, map(str, a)))) < len(a):
            erros.append(f'{onde}: alternativas repetidas')
    elif not (q.get('linha') or q.get('linhas') or q.get('itens')):
        erros.append(f'{onde}: questão sem alternativas e sem linha para responder')


def aula(d, item, erros, avisos):
    for k in ['serie', 'materia', 'titulo', 'bncc', 'duracao', 'objetivos', 'materiais', 'etapas', 'avaliacao', 'adaptacao', 'casa']:
        if vazio(d.get(k)):
            erros.append(f'falta "{k}"')
    if not isinstance(d.get('bncc'), list):
        erros.append('"bncc" precisa ser uma lista de códigos')
    else:
        conferir_bncc(d['bncc'], item, erros, avisos)
        if item:
            pedidos = set(codigos(item.get('bncc', '')))
            if pedidos and not pedidos & set(d['bncc']):
                erros.append(f'não usou nenhuma das habilidades pedidas ({", ".join(sorted(pedidos))})')
    total = 0
    for k, e in enumerate(d.get('etapas') or []):
        if vazio(e.get('nome')) or vazio(e.get('texto')) or not isinstance(e.get('min'), int):
            erros.append(f'etapa {k + 1}: precisa de nome, min (número) e texto')
        else:
            total += e['min']
    try:
        dur = int(str(d.get('duracao', '0')).split()[0])
        if total and abs(total - dur) > 5:
            avisos.append(f'as etapas somam {total} min, mas a duração diz {d.get("duracao")}')
    except ValueError:
        avisos.append('duração fora do formato "50 min"')
    if not 3 <= len(d.get('etapas') or []) <= 6:
        avisos.append('o comum é de 3 a 6 etapas')


def apostila(d, item, erros, avisos):
    for k in ['serie', 'materia', 'titulo', 'subtitulo', 'apresentacao', 'capitulos']:
        if vazio(d.get(k)):
            erros.append(f'falta "{k}"')
    caps = d.get('capitulos') or []
    if not 4 <= len(caps) <= 8:
        avisos.append(f'{len(caps)} capítulos (o padrão é 6)')
    for i, c in enumerate(caps, 1):
        onde = f'capítulo {i}'
        for k in ['titulo', 'bncc', 'aprender', 'blocos', 'exercicios']:
            if vazio(c.get(k)):
                erros.append(f'{onde}: falta "{k}"')
        conferir_bncc([x[0] for x in c.get('bncc') or [] if isinstance(x, list) and x], item, erros, avisos)
        for b in c.get('blocos') or []:
            if b.get('t') not in BLOCOS_APOS:
                erros.append(f'{onde}: bloco de tipo desconhecido "{b.get("t")}" (use {", ".join(sorted(BLOCOS_APOS))})')
        for j, x in enumerate(c.get('exercicios') or [], 1):
            o = f'{onde}, exercício {j}'
            if x.get('t') not in EXERC:
                erros.append(f'{o}: tipo "{x.get("t")}" (use {", ".join(sorted(EXERC))})')
            if vazio(x.get('e')):
                erros.append(f'{o}: sem enunciado ("e")')
            if x.get('t') == 'multipla' and (not isinstance(x.get('a'), list) or not isinstance(x.get('c'), int) or not 0 <= x['c'] < len(x['a'])):
                erros.append(f'{o}: múltipla precisa de "a" (alternativas) e "c" (número da certa)')
            if vazio(x.get('r')) and x.get('t') != 'vf':
                avisos.append(f'{o}: sem resposta no gabarito ("r")')
        if len(c.get('exercicios') or []) < 4:
            avisos.append(f'{onde}: menos de 4 exercícios')


def nuvi(d, item, erros, avisos):
    for k in ['colecao', 'faixa', 'titulo', 'resumo', 'blocos']:
        if vazio(d.get(k)):
            erros.append(f'falta "{k}"')
    for k, b in enumerate(d.get('blocos') or [], 1):
        if b.get('t') not in BLOCOS_NUVI:
            erros.append(f'bloco {k}: tipo desconhecido "{b.get("t")}"')
        if b.get('t') == 'questao':
            questao(b, f'bloco {k}', erros)
    if not any(b.get('t') == 'questao' for b in d.get('blocos') or []) and d.get('colecao') != 'Nuvi Livros':
        avisos.append('nenhuma questão')


def conferir(caminho):
    erros, avisos = [], []
    try:
        d = ler(caminho)
    except json.JSONDecodeError as e:
        return [f'JSON inválido: {e}'], []
    cid = caminho.stem.upper()
    item = CAT.get(cid)
    if not item:
        erros.append(f'{cid} não está no catálogo (o nome do arquivo deve ser o id do catálogo)')
        t = 'aula' if 'etapas' in d else 'apostila' if 'capitulos' in d else 'nuvi'
    else:
        t = tipo_do(item)
        if d.get('serie') and t != 'nuvi' and d['serie'] != item['serie']:
            erros.append(f'série "{d["serie"]}" diferente do catálogo ("{item["serie"]}")')
        if d.get('materia') and t != 'nuvi' and d['materia'] != item['materia']:
            erros.append(f'matéria "{d["materia"]}" diferente do catálogo ("{item["materia"]}")')
    {'aula': aula, 'apostila': apostila, 'nuvi': nuvi}[t](d, item, erros, avisos)
    return erros, avisos


if __name__ == '__main__':
    alvos = [ENTRADA / f'{x.upper()}.json' for x in sys.argv[1:]] or sorted(ENTRADA.glob('*.json'))
    if not alvos:
        sys.exit('Nenhum arquivo em pdf/producao/entrada/.')
    ruim = 0
    for a in alvos:
        if not a.exists():
            print(f'✗ {a.name}: arquivo não existe'); ruim += 1; continue
        e, v = conferir(a)
        print(f'{"✗" if e else "✓"} {a.name}' + (f'  ({len(v)} aviso{"s" if len(v) > 1 else ""})' if v else ''))
        for x in e:
            print('   ERRO  ', x)
        for x in v:
            print('   aviso ', x)
        ruim += bool(e)
    print(f'\n{len(alvos) - ruim} de {len(alvos)} prontos para publicar.')
    sys.exit(1 if ruim else 0)
