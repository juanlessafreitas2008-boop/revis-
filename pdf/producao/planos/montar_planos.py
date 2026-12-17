"""Revisô · monta as aulas prontas no app (site leve).
- public/app/aulas/<série>-<matéria>.json: as aulas completas (antigas + planos novos válidos).
- public/app/biblioteca.json, lista "aulas": só o resumo (id, série, matéria, título, BNCC, duração, dinâmica).
A tela abre a lista com o resumo e baixa o arquivo da série só ao abrir uma aula.
Uso: python3 pdf/producao/planos/montar_planos.py   (depois: python3 pdf/producao/montar_pacotes.py)"""
import json, subprocess, sys
from planos_comum import SERIES, SLUG, ENTRADA, APP, AQUI, CURTA, ler

ORDEM_MAT = ['Português', 'Matemática', 'Ciências', 'História', 'Geografia', 'Inglês', 'Arte', 'Educação Física', 'Computação']


def gravar(p, d, ind=None):
    p.write_text(json.dumps(d, ensure_ascii=False, indent=ind, separators=None if ind else (',', ':')) + ('\n' if ind else ''), encoding='utf-8')


def main():
    bib = ler(APP / 'biblioteca.json')
    antigas = ler(AQUI / 'antigas.json')
    ids = {a['id'] for a in antigas}
    # aula completa publicada direto no biblioteca.json (publicar.py antigo) entra nas antigas
    extra = [a for a in bib['aulas'] if 'etapas' in a and a['id'] not in ids and not a['id'].startswith('pl')]
    if extra:
        antigas += extra
        gravar(AQUI / 'antigas.json', antigas, 0)
    # só entram os planos novos sem ERRO
    r = subprocess.run([sys.executable, str(AQUI / 'validar_planos.py'), '--resumo'], capture_output=True, text=True)
    ruins = {l.split('/')[-1].replace('.json', '').strip() for l in r.stdout.splitlines() if l.startswith('✗')}
    novas = []
    for s in SERIES:
        for p in sorted((ENTRADA / SLUG[s]).glob('pl*.json')) if (ENTRADA / SLUG[s]).exists() else []:
            if p.stem not in ruins:
                novas.append(ler(p))
    (APP / 'aulas').mkdir(exist_ok=True)
    for velho in (APP / 'aulas').glob('*.json'):
        velho.unlink()
    resumo, n = [], {}
    for s in SERIES:
        da = [a for a in antigas if a['serie'] == s] + [a for a in novas if a['serie'] == s]
        da.sort(key=lambda a: (ORDEM_MAT.index(a['materia']) if a['materia'] in ORDEM_MAT else 99, 'etapas' in a and a['id'].startswith('pl'), a['id']))
        for m in dict.fromkeys(a['materia'] for a in da):
            gravar(APP / 'aulas' / f"{SLUG[s]}-{CURTA[m]}.json", [a for a in da if a['materia'] == m])
        n[s] = len(da)
        for a in da:
            r_ = {k: a[k] for k in ('id', 'serie', 'materia', 'titulo', 'bncc', 'duracao') if k in a}
            if a.get('dinamica'):
                r_['din'] = a['dinamica']
            resumo.append(r_)
    bib['aulas'] = resumo
    gravar(APP / 'biblioteca.json', bib, 1)
    tam = (APP / 'biblioteca.json').stat().st_size // 1024
    print(f'Aulas prontas: {len(resumo)} ({len(antigas)} antigas + {len(novas)} novas; {len(ruins)} com erro ficaram de fora)')
    print('  ' + ', '.join(f'{s} {n[s]}' for s in SERIES))
    tams = [f.stat().st_size // 1024 for f in (APP / 'aulas').glob('*.json')]
    print(f'  biblioteca.json: {tam} KB; {len(tams)} arquivos em aulas/, o maior com {max(tams)} KB')


if __name__ == '__main__':
    main()
