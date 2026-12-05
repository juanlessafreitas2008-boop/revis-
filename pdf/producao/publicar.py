"""Revisô · coloca no app o conteúdo que passou na conferência.

Uso:
  python3 pdf/producao/publicar.py              -> publica tudo de pdf/producao/entrada/ que passar no validar.py
  python3 pdf/producao/publicar.py --pdf        -> idem, e gera os PDFs para a professora revisar (pdf/saida/professora/)

O que faz com cada arquivo:
  aula      -> entra em public/app/biblioteca.json (lista "aulas")
  apostila  -> vira public/app/apostilas/<serie>-<materia>.json e entra em biblioteca.json (lista "alunos")
  nuvi      -> entra em public/app/nuvi.json (lista "itens")
Depois marca o item no catálogo como "pronta (falta professora)" e move o arquivo para entrada/publicados/.
Nada vai para o site de verdade até o Juan mandar subir (GitHub -> Netlify)."""
import sys, re, json, shutil, asyncio, unicodedata
from comum import catalogo, gravar, ler, tipo_do, turmas_de, ENTRADA, PUBLICADOS, CATALOGO, APP, RAIZ
from validar import conferir

GRUPO = {'Nuvi Leituras': 'leituras', 'Nuvi Livros': 'livros', 'Nuvi Projetos': 'projetos', 'Nuvi Interpretação': 'textos', 'Nuvi Matemática': 'contas'}


def slug(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def main():
    gerar_pdf = '--pdf' in sys.argv
    cat = catalogo()
    porid = {i['id']: i for i in cat}
    bib = ler(APP / 'biblioteca.json')
    nuv = ler(APP / 'nuvi.json')
    PUBLICADOS.mkdir(exist_ok=True)
    feitos, pdfs = [], []
    for arq in sorted(ENTRADA.glob('*.json')):
        erros, _ = conferir(arq)
        if erros:
            print(f'✗ {arq.name}: tem erro, rode o validar.py e corrija')
            continue
        cid = arq.stem.upper()
        item = porid[cid]
        d = ler(arq)
        t = tipo_do(item)
        if t == 'aula':
            d['id'] = cid.lower()
            d.setdefault('serie', item['serie'])
            d.setdefault('materia', item['materia'])
            bib['aulas'] = [a for a in bib['aulas'] if a['id'] != d['id']] + [d]
            pdfs.append(('plano', d, cid))
        elif t == 'apostila':
            nome = f"{slug(item['serie'])}-{slug(item['materia'])}.json"
            corpo = {'tipo': 'aluno', **{k: v for k, v in d.items() if k != 'id'}}
            gravar(APP / 'apostilas' / nome, corpo)
            ent = {'id': 'ap-' + cid.lower(), 'tipo': 'apostila', 'titulo': d['titulo'], 'serie': item['serie'], 'materia': item['materia'],
                   'paginas': 4 + 5 * len(d['capitulos']), 'arquivo': f'apostilas/{nome}', 'temas': [c['titulo'] for c in d['capitulos']]}
            bib['alunos'] = [a for a in bib['alunos'] if a['id'] != ent['id']] + [ent]
            pdfs.append(('apostila', corpo, cid))
        else:
            d['id'] = cid.lower()
            d['grupo'] = GRUPO.get(d.get('colecao') or item['tipo'], 'leituras')
            d['colecao'] = d.get('colecao') or item['tipo']
            d.setdefault('turmas', turmas_de(item['serie']) or ['1º ano'])
            nuv['itens'] = [x for x in nuv['itens'] if x['id'] != d['id']] + [d]
            pdfs.append(('ficha', d, cid))
        item['status'] = 'pronta (falta professora)'
        shutil.move(str(arq), PUBLICADOS / arq.name)
        feitos.append(cid)
        print(f'✓ {cid} publicado no app ({t})')
    if not feitos:
        sys.exit('Nada publicado.')
    gravar(APP / 'biblioteca.json', bib)
    gravar(APP / 'nuvi.json', nuv)
    gravar(CATALOGO, cat)
    # CSV do catálogo em dia (mesmas colunas)
    import csv
    with open(CATALOGO.with_suffix('.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['id', 'tipo', 'serie', 'materia', 'tema', 'bncc', 'habilidade', 'status', 'obs'], extrasaction='ignore')
        w.writeheader()
        w.writerows(cat)
    if gerar_pdf:
        asyncio.run(pdfs_professora(pdfs))
    print(f'\n{len(feitos)} publicados. Falta: a professora revisar e o Juan mandar subir.')


async def pdfs_professora(lista):
    """Gera a versão simples de cada item (a mais fácil de revisar) em pdf/saida/professora/."""
    sys.path.insert(0, str(RAIZ / 'pdf'))
    import gerar_pdf
    pasta = RAIZ / 'pdf' / 'saida' / 'professora'
    pasta.mkdir(parents=True, exist_ok=True)
    for tipo, dados, cid in lista:
        tmp = pasta / f'{cid}.json'
        tmp.write_text(json.dumps({'tipo': tipo, 'dados': dados}, ensure_ascii=False), encoding='utf-8')
        try:
            await gerar_pdf.gerar(str(tmp), ['simples'])
            out = RAIZ / 'pdf' / 'saida' / f'{cid}-simples.pdf'
            if out.exists():
                shutil.move(str(out), pasta / f'{cid}.pdf')
        finally:
            tmp.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
