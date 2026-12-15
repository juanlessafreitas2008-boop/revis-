"""Revisô · leva o Especial de fim de ano e férias para o app.
Uso (na raiz do projeto):  python3 pdf/producao/kit/especial/montar_especial.py

Fonte: pdf/producao/kit/especial/entrada/<série>/*.json, conferidos por validar_especial.py.
Saída (site leve: cada arquivo só baixa quando a pessoa abre):
  public/app/especial/indice.json            contagem por série e tema (abre a coleção)
  public/app/especial/<série>.json           catálogo leve da série (cartões)
  public/app/especial/<série>/<tema>.json    atividades completas de um tema
"""
import json, pathlib, sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent))
from kit_comum import APP, SERIES, SLUG  # noqa: E402
from validar_especial import conferir, TEMAS, ENTRADA  # noqa: E402

VERSAO = '2026-12-15'
AVISO = 'Especial da Revisô pela BNCC: dinâmicas de Natal, Ano Novo, férias, volta às aulas e Carnaval. Conteúdo novo: passa pela revisão da professora.'
ORDEM = list(TEMAS)


def gravar(p, obj):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    txt = json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    if p.exists() and p.read_text(encoding='utf-8') == txt:
        return
    p.write_text(txt, encoding='utf-8')


def main():
    dest = APP / 'especial'
    indice = {'versao': VERSAO, 'aviso': AVISO, 'temas': [{'id': k, 'nome': v[0]} for k, v in TEMAS.items()], 'series': []}
    total, pulados = 0, []
    for serie in SERIES:
        slug = SLUG[serie]
        itens, pacotes = [], {}
        for arq in sorted((ENTRADA / slug).glob('*.json')):
            erros, _a, d = conferir(arq, serie)
            if erros or not d:
                pulados.append(arq.name)
                continue
            d = dict(d)
            d['gabarito'] = True
            tema = d['id'].split('-')[1]
            pacotes.setdefault(tema, []).append(d)
            nq = sum(1 for b in d.get('blocos', []) if b.get('t') == 'questao')
            din = next((b.get('titulo', '') for b in d.get('blocos', []) if b.get('t') == 'passos'), '')
            itens.append({'id': d['id'], 'm': tema, 'tema': d['tema'], 'materia': d['materia'], 'titulo': d['titulo'],
                          'resumo': d.get('resumo', ''), 'duracao': d.get('duracao', ''), 'din': din, 'nq': nq,
                          'bncc': d.get('bncc', [])})
        if not itens:
            continue
        itens.sort(key=lambda i: (ORDEM.index(i['m']), i['id']))
        for tema, ds in pacotes.items():
            ds.sort(key=lambda x: x['id'])
            gravar(dest / slug / f'{tema}.json', {'serie': serie, 'itens': ds})
        gravar(dest / f'{slug}.json', {'serie': serie, 'itens': itens})
        cont = {}
        for i in itens:
            cont[i['tema']] = cont.get(i['tema'], 0) + 1
        indice['series'].append({'slug': slug, 'serie': serie, 'total': len(itens), 'temas': cont})
        total += len(itens)
        print(f'  {serie}: {len(itens)}')
    indice['total'] = total
    gravar(dest / 'indice.json', indice)
    print(f'Especial: {total} atividades no app.' + (f' Puladas por erro: {", ".join(pulados)}' if pulados else ''))


if __name__ == '__main__':
    main()
