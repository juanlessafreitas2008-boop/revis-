import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
linhas = json.load(open(sys.argv[1]))
wb = Workbook(); ws = wb.active; ws.title = 'Catálogo'
cab = ['Tipo', 'Série', 'Matéria', 'Tema', 'BNCC', 'Status', 'Habilidade (texto oficial)', 'Observações', 'ID']
ws.append(cab)
for l in linhas:
    ws.append([l['tipo'], l['serie'], l['materia'], l['tema'], l['bncc'], l['status'], l['habilidade'], l['obs'], l['id']])
n = len(linhas) + 1
for c in ws[1]:
    c.font = Font(bold=True); c.fill = PatternFill('solid', fgColor='E8EEF8')
larg = {'A': 16, 'B': 13, 'C': 15, 'D': 42, 'E': 22, 'F': 16, 'G': 60, 'H': 50, 'I': 10}
for k, v in larg.items(): ws.column_dimensions[k].width = v
for row in ws.iter_rows(min_row=2, max_row=n):
    for c in row:
        if c.column_letter in 'DGH': c.alignment = Alignment(wrap_text=True, vertical='top')
        else: c.alignment = Alignment(vertical='top')
ws.freeze_panes = 'A2'
t = Table(displayName='Catalogo', ref=f'A1:I{n}'); t.tableStyleInfo = TableStyleInfo(name='TableStyleLight1', showRowStripes=False)
ws.add_table(t)
r = wb.create_sheet('Resumo')
r.append(['Tipo', 'A produzir', 'Pronto', 'Total'])
for tipo in ['Aula pronta', 'Apostila', 'Nuvi Leituras', 'Nuvi Livros', 'Nuvi Projetos']:
    i = r.max_row + 1
    r.append([tipo, f'=COUNTIFS(Catálogo!A:A,A{i},Catálogo!F:F,"a produzir")', f'=COUNTIFS(Catálogo!A:A,A{i},Catálogo!F:F,"pronta*")', f'=B{i}+C{i}'])
i = r.max_row + 1
r.append(['Total', f'=SUM(B2:B{i-1})', f'=SUM(C2:C{i-1})', f'=SUM(D2:D{i-1})'])
for c in r[1]: c.font = Font(bold=True); c.fill = PatternFill('solid', fgColor='E8EEF8')
for c in r[i]: c.font = Font(bold=True)
r.column_dimensions['A'].width = 18
r.append([]); r.append(['Habilidades: textos oficiais da BNCC (MEC, 2018) e do complemento de Computação (2022), via bncc.dev (Profy), CC BY 4.0.'])
r.append(['No Ensino Médio a BNCC não define série: a série de cada habilidade é uma sugestão (competências 1-2 → 1ª, 3 → 2ª, 4-5 → 3ª).'])
wb.save(sys.argv[2]); print('ok', n - 1, 'linhas')
