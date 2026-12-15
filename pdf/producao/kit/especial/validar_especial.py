"""Revisô · confere o Especial de fim de ano e férias.
Uso: python3 validar_especial.py [pasta-da-série ...]
Reaproveita as regras do Kit (validar_kit.conferir) e acrescenta as do especial."""
import sys, re, collections, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import validar_kit as vk
from kit_comum import SERIES, SLUG, dist

AQUI = pathlib.Path(__file__).resolve().parent
ENTRADA = AQUI / 'entrada'
COLECAO = 'Especial de fim de ano e férias'
TEMAS = {'natal': ('Natal e fim de ano', 15), 'anonovo': ('Ano Novo', 8), 'ferias': ('Férias', 15),
         'voltaaulas': ('Volta às aulas', 7), 'carnaval': ('Carnaval', 5)}
POR_SLUG = {v: k for k, v in SLUG.items()}
ID = re.compile(r'^e(\d\d)-(natal|anonovo|ferias|voltaaulas|carnaval)-(\d\d)$')


def conferir(p, serie):
    E, A, d = vk.conferir(p, serie)
    E = [e for e in E if not e.startswith('"colecao"') and not e.startswith('id deve começar')]
    if not d:
        return E, A, d
    if d.get('colecao') != COLECAO:
        E.append(f'"colecao" deve ser "{COLECAO}"')
    m = ID.match(p.stem)
    if not m:
        E.append('id deve ser e<série>-<tema>-<n>, ex.: e04-natal-02')
    else:
        if int(m.group(1)) != SERIES.index(serie) + 1:
            E.append(f'id deve começar com e{SERIES.index(serie) + 1:02d}-')
        nome, qtd = TEMAS[m.group(2)]
        if d.get('tema') != nome:
            E.append(f'"tema" deve ser "{nome}"')
        if not 1 <= int(m.group(3)) <= qtd:
            E.append(f'{m.group(2)} vai de 1 a {qtd}')
    if d.get('tipo') != 'explicacao':
        E.append('"tipo" deve ser "explicacao"')
    if not d.get('duracao'):
        E.append('falta "duracao"')
    bl = d.get('blocos') or []
    din = [b for b in bl if b.get('t') == 'passos' and str(b.get('titulo', '')).startswith('Dinâmica')]
    if not din:
        E.append('falta o bloco {"t":"passos","titulo":"Dinâmica: ..."}')
    elif not 4 <= len(din[0].get('itens') or []) <= 7:
        A.append('a dinâmica deve ter de 4 a 7 passos')
    if not any(b.get('t') == 'lista' and b.get('titulo') == 'Materiais' for b in bl):
        E.append('falta o bloco {"t":"lista","titulo":"Materiais","itens":[...]}')
    return E, A, d


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    pastas = [ENTRADA / a for a in args] if args else sorted(x for x in ENTRADA.iterdir() if x.is_dir())
    ruim = total = 0
    for pasta in pastas:
        serie = POR_SLUG.get(pasta.name)
        if not serie:
            print(f'✗ pasta {pasta.name} não é uma série'); ruim += 1; continue
        temas, mats, tit = collections.Counter(), collections.Counter(), collections.Counter()
        for p in sorted(pasta.glob('*.json')):
            total += 1
            E, A, d = conferir(p, serie)
            if d:
                temas[d.get('tema')] += 1; mats[d.get('materia')] += 1; tit[(d.get('titulo') or '').lower()] += 1
            if E or A:
                print(f'{"✗" if E else "·"} {pasta.name}/{p.name}')
                for x in E: print('   ERRO ', x)
                for x in A: print('   aviso', x)
            ruim += bool(E)
        for t, n in tit.items():
            if n > 1: print(f'✗ título repetido no {serie}: {t}'); ruim += 1
        falta = ', '.join(f'{nome} {temas[nome]}/{q}' for nome, q in TEMAS.values())
        print(f'  {serie}: {sum(temas.values())}/50 · {falta} · matérias: {dict(mats)}')
        if sum(temas.values()) == 50 and (len(mats) < len(dist(serie)) or mats['Português'] < 10 or mats['Matemática'] < 10):
            print(f'✗ {serie}: use todas as matérias da série, com 10 ou mais de Português e de Matemática'); ruim += 1
    print(f'\n{total - ruim} de {total} arquivos sem erro.')
    sys.exit(1 if ruim else 0)


if __name__ == '__main__':
    main()
