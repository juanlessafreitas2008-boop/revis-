"""Revisô · monta no app o Kit de atividades e a Nuvi em arquivos leves.

Uso (na raiz do projeto):  python3 pdf/producao/kit/montar_app.py

Kit (fonte: pdf/producao/kit/entrada/<série>/*.json, conferidos pelo validar_kit):
  public/app/atividades/indice.json          contagem por série e matéria (abre a coleção)
  public/app/atividades/<série>.json         catálogo leve da série (cartões)
  public/app/atividades/<série>/<mat>.json   atividades completas de uma matéria (só quando abre)

Nuvi (fonte: public/app/nuvi.json, que continua sendo o arquivo completo que
publicar.py e nuvi_conteudo.py escrevem):
  + pdf/producao/kit/nuvi-novos/*.json       acrescenta itens novos
  + pdf/producao/kit/nuvi-melhorias/*.json   troca o item de mesmo id
  public/app/nuvi-indice.json                cartões + busca curta (abre a aba Ler)
  public/app/nuvi/<grupo>-<n>.json           pacote de até 16 fichas completas (só quando abre)

Poucos arquivos de propósito: a prévia aceita até 512 arquivos no total.

Rodar de novo é seguro: o resultado é o mesmo.
"""
import json, pathlib, re, shutil, sys, unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit_comum import APP, ENTRADA, SERIES, SLUG, MAT, dist, ler, AQUI  # noqa: E402
from validar_kit import conferir  # noqa: E402

VERSAO = '2026-12-12'
AVISO = 'Atividades da Revisô pela BNCC. Conteúdo novo: passa pela revisão da professora.'


def gravar(p, obj, bonito=False):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    txt = json.dumps(obj, ensure_ascii=False, indent=1) if bonito else json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    if p.exists() and p.read_text(encoding='utf-8') == txt:
        return False
    p.write_text(txt, encoding='utf-8')
    return True


def sem_acento(s):
    return unicodedata.normalize('NFD', str(s or '')).encode('ascii', 'ignore').decode().lower()


# ---------------------------------------------------------------- Kit
def montar_kit():
    dest = APP / 'atividades'
    ordem_mat = list(MAT)
    indice = {'versao': VERSAO, 'aviso': AVISO, 'series': []}
    pulados, total = [], 0
    for serie in SERIES:
        slug = SLUG[serie]
        pasta = ENTRADA / slug
        itens, pacotes = [], {}
        for arq in sorted(pasta.glob('*.json')) if pasta.exists() else []:
            erros, _avisos, d = conferir(arq, serie)
            if erros or not d:
                pulados.append(arq.name)
                continue
            d = {k: v for k, v in d.items()}
            d['gabarito'] = True
            mat = d['id'].split('-')[1]
            pacotes.setdefault(mat, []).append(d)
            nq = sum(1 for b in d.get('blocos', []) if b.get('t') == 'questao')
            itens.append({'id': d['id'], 'm': mat, 'materia': d['materia'], 'titulo': d['titulo'], 'resumo': d.get('resumo', ''),
                          'tipo': d.get('tipo', 'lista'), 'nq': nq, 'bncc': d.get('bncc', [])})
        itens.sort(key=lambda i: (ordem_mat.index(i['materia']) if i['materia'] in ordem_mat else 99, i['id']))
        for mat, ds in pacotes.items():
            ds.sort(key=lambda x: x['id'])
            gravar(dest / slug / f'{mat}.json', {'serie': serie, 'itens': ds})
        # apaga arquivos que não são pacote de matéria (formato antigo: um por atividade)
        if (dest / slug).exists():
            for velho in (dest / slug).glob('*.json'):
                if velho.stem not in pacotes:
                    velho.unlink()
        if not itens:
            continue
        gravar(dest / f'{slug}.json', {'serie': serie, 'itens': itens})
        cont = {}
        for i in itens:
            cont[i['materia']] = cont.get(i['materia'], 0) + 1
        indice['series'].append({'slug': slug, 'serie': serie, 'total': len(itens), 'materias': cont})
        total += len(itens)
        meta = dist(serie)
        print(f'  {serie}: {len(itens)} · ' + ', '.join(f'{m} {cont.get(m, 0)}/{meta[m]}' for m in meta))
    indice['total'] = total
    gravar(dest / 'indice.json', indice)
    return {'total': total, 'de': indice['series'][0]['serie'], 'ate': indice['series'][-1]['serie']} if indice['series'] else None
    print(f'Kit: {total} atividades no app.' + (f' Puladas por erro: {", ".join(pulados)}' if pulados else ''))


# ---------------------------------------------------------------- Nuvi
def busca_curta(i):
    partes = [i.get('titulo'), i.get('resumo'), i.get('faixa')]
    for b in i.get('blocos', []):
        if b.get('t') in ('palavras', 'silabas'):
            partes += b.get('itens', [])
    for b in i.get('blocos', []):
        if b.get('t') == 'texto' and b.get('paragrafos'):
            partes.append(' '.join(b['paragrafos'][0].split()[:18]))
            break
    s = re.sub(r'\s+', ' ', sem_acento(' '.join(str(p) for p in partes if p))).strip()
    return s[:220]


def montar_nuvi(kit=None):
    fonte = APP / 'nuvi.json'
    nuv = ler(fonte)
    itens = nuv['itens']
    porid = {i['id']: n for n, i in enumerate(itens)}
    mudou = 0
    for arq in sorted((AQUI / 'nuvi-melhorias').glob('*.json')):
        d = ler(arq)
        if d.get('id') in porid and itens[porid[d['id']]] != d:
            itens[porid[d['id']]] = d
            mudou += 1
    novos = [ler(a) for a in sorted((AQUI / 'nuvi-novos').glob('*.json'))]
    for d in novos:
        if d['id'] in porid:
            if itens[porid[d['id']]] != d:
                itens[porid[d['id']]] = d
                mudou += 1
            continue
        # entra logo depois do último item da mesma coleção
        pos = max([n for n, x in enumerate(itens) if x.get('grupo') == d.get('grupo')] or [len(itens) - 1]) + 1
        itens.insert(pos, d)
        porid = {i['id']: n for n, i in enumerate(itens)}
        mudou += 1
    if mudou:
        nuv['versao'] = VERSAO
        fonte.write_text(json.dumps(nuv, ensure_ascii=False, indent=1), encoding='utf-8')
    POR = 16
    pos = {}
    for i in itens:
        g = i.get('grupo') or 'outros'
        pos[g] = pos.get(g, 0) + 1
        i_f = f"{g}-{(pos[g] - 1) // POR + 1}"
        i['_f'] = i_f
    leve = {'versao': nuv.get('versao'), 'aviso': nuv.get('aviso', ''), 'colecoes': nuv['colecoes'],
            'itens': [{'id': i['id'], 'colecao': i.get('colecao'), 'faixa': i.get('faixa'), 'titulo': i.get('titulo'),
                       'resumo': i.get('resumo', ''), 'grupo': i.get('grupo'), 'turmas': i.get('turmas', []), 'f': i['_f'], 'b': busca_curta(i)}
                      for i in itens]}
    if kit:
        leve['kit'] = kit  # o cartão do Kit na aba Ler mostra o total sem baixar nada a mais
    esp = APP / 'especial' / 'indice.json'
    if esp.exists():  # cartão do Especial de fim de ano e férias (pdf/producao/kit/especial/montar_especial.py)
        e = json.loads(esp.read_text(encoding='utf-8'))
        if e.get('series'):
            leve['especial'] = {'total': e['total'], 'de': e['series'][0]['serie'], 'ate': e['series'][-1]['serie']}
    gravar(APP / 'nuvi-indice.json', leve)
    pasta = APP / 'nuvi'
    pacotes = {}
    for i in itens:
        f = i.pop('_f')
        pacotes.setdefault(f, []).append(i)
    for f, its in pacotes.items():
        gravar(pasta / f'{f}.json', {'itens': its})
    for velho in pasta.glob('*.json'):
        if velho.stem not in pacotes:
            velho.unlink()
    cont = {}
    for i in itens:
        cont[i.get('grupo')] = cont.get(i.get('grupo'), 0) + 1
    print(f'Nuvi: {len(itens)} itens ({", ".join(f"{k} {v}" for k, v in cont.items())}); {mudou} novos ou melhorados nesta rodada.')
    print(f'  nuvi-indice.json: {(APP / "nuvi-indice.json").stat().st_size // 1024} KB (antes a aba carregava nuvi.json inteiro)')


if __name__ == '__main__':
    import subprocess
    subprocess.run([sys.executable, str(AQUI / 'especial' / 'montar_especial.py')], check=True)
    montar_nuvi(montar_kit())
