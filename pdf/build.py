"""Revisô · gerador de PDFs (apostila do aluno e caderno do professor).
Uso: python3 build.py conteudo/arquivo.json saida.pdf
O design fica todo aqui (uma vez só); o conteúdo vem do JSON que a IA preenche."""
import json, sys, html, base64, pathlib, asyncio
from playwright.async_api import async_playwright

AQUI = pathlib.Path(__file__).parent
def fonte(p): return base64.b64encode((AQUI / 'node_modules' / p).read_bytes()).decode()
FONTES = f"""
@font-face{{font-family:'Archivo';src:url(data:font/woff2;base64,{fonte('@fontsource-variable/archivo/files/archivo-latin-wdth-normal.woff2')}) format('woff2');font-weight:100 900;font-stretch:62% 125%}}
@font-face{{font-family:'Plex';src:url(data:font/woff2;base64,{fonte('@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2')}) format('woff2');font-weight:400}}
@font-face{{font-family:'Plex';src:url(data:font/woff2;base64,{fonte('@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2')}) format('woff2');font-weight:500}}
"""
e = lambda s: html.escape(str(s))

# ilustrações (vetoriais, leves) — uma por capítulo, em rodízio
ILUS = {
 'lupa': '<circle cx="50" cy="50" r="30" fill="#16213f"/><circle cx="50" cy="50" r="21" fill="#cfe2f5"/><circle cx="42" cy="42" r="6" fill="#fff"/><rect x="70" y="72" width="14" height="34" rx="6" transform="rotate(-45 77 89)" fill="#e0708c"/>',
 'gota': '<path d="M60 10C76 36 92 54 92 74a32 32 0 0 1-64 0c0-20 16-38 32-64z" fill="#cfe2f5"/><path d="M60 10C76 36 92 54 92 74a32 32 0 0 1-32 32V10z" fill="#9cc3e6"/><circle cx="48" cy="72" r="7" fill="#fff"/>',
 'folha': '<path d="M20 100C20 50 50 18 104 16c0 54-30 86-84 84z" fill="#9cc3e6"/><path d="M20 100C44 70 66 50 96 26" stroke="#16213f" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M48 70l-6-22M66 52l-4-18M60 62l22 2" stroke="#16213f" stroke-width="3" stroke-linecap="round"/>',
 'torneira': '<rect x="20" y="30" width="56" height="20" rx="8" fill="#16213f"/><rect x="62" y="30" width="18" height="40" rx="8" fill="#16213f"/><rect x="36" y="18" width="10" height="16" rx="3" fill="#e0708c"/><path d="M71 78c6 10 10 15 10 20a10 10 0 0 1-20 0c0-5 4-10 10-20z" fill="#9cc3e6"/>',
 'recicla': '<g fill="none" stroke="#16213f" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"><path d="M44 30l16-16 16 26"/><path d="M92 62l6 22-30 4"/><path d="M34 96l-22-6 14-26"/></g><g fill="#e0708c"><path d="M66 32l12 10 2-16z"/><path d="M70 96l-8-14-10 12z"/><path d="M22 62l18 0-8-14z"/></g>',
 'maca': '<path d="M60 34c-16-12-44-6-44 26 0 30 22 50 34 50 6 0 8-3 10-3s4 3 10 3c12 0 34-20 34-50 0-32-28-38-44-26z" fill="#e0708c"/><path d="M60 34c2-12 8-20 18-24" stroke="#16213f" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M64 26c10-10 22-8 26-4-8 8-18 8-26 4z" fill="#9cc3e6"/><circle cx="38" cy="56" r="6" fill="#fff" opacity=".7"/>',
 'livro': '<path d="M60 26C46 16 26 14 12 18v76c14-4 34-2 48 8z" fill="#cfe2f5"/><path d="M60 26c14-10 34-12 48-8v76c-14-4-34-2-48 8z" fill="#9cc3e6"/><path d="M60 26v76" stroke="#16213f" stroke-width="3"/>',
}
ROD = ['lupa', 'gota', 'folha', 'torneira', 'recicla', 'maca', 'livro']
NUVI = '<g transform="translate(60 62) scale(1.1)"><path d="M-30 24C-46 24-48 2-33 -1C-35-19-14-27-5-15C1-33 27-32 28-10C44-11 48 12 33 19C31 24 27 24 22 24Z" fill="#16213f" transform="translate(3 4)"/><path d="M-30 24C-46 24-48 2-33 -1C-35-19-14-27-5-15C1-33 27-32 28-10C44-11 48 12 33 19C31 24 27 24 22 24Z" fill="#fff6ec" stroke="#16213f" stroke-width="4.5" stroke-linejoin="round"/><circle cx="-9" cy="6" r="3.2" fill="#16213f"/><circle cx="9" cy="6" r="3.2" fill="#16213f"/><path d="M-5 13Q0 17 5 13" fill="none" stroke="#16213f" stroke-width="2.6" stroke-linecap="round"/></g>'
svg = lambda k, cls='': f'<svg class="{cls}" viewBox="0 0 120 120">{ILUS.get(k, NUVI) if k != "nuvi" else NUVI}</svg>'

CSS = FONTES + """
@page{size:A4;margin:14mm 16mm 16mm}
@page cheia{margin:0}
:root{--m:#16213f;--m2:#24335a;--c:#cfe2f5;--c2:#9cc3e6;--r:#e0708c;--p:#fbf7f1;--t:#3a4560}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Archivo,Arial,sans-serif;font-size:11.5pt;line-height:1.55;color:var(--m)}
.mono{font-family:Plex,monospace}
.cheia{page:cheia;break-before:page;width:210mm;height:297mm;position:relative;overflow:hidden}
.num{font-weight:800;font-stretch:62%;line-height:.8;letter-spacing:-.04em}
/* capa */
.capa{background:var(--c)}
.capa .num{position:absolute;left:14mm;top:20mm;font-size:330pt;color:var(--m)}
.capa .circ{position:absolute;right:-30mm;top:60mm;width:150mm;height:150mm;border-radius:50%;background:var(--m)}
.capa .circ svg{position:absolute;inset:20%;width:60%;height:60%}
.capa .circ2{position:absolute;right:58mm;top:178mm;width:34mm;height:34mm;border-radius:50%;background:var(--r)}
.capa .txt{position:absolute;left:16mm;bottom:22mm;right:16mm}
.capa .mat{font-weight:800;font-stretch:70%;font-size:56pt;line-height:.9;text-transform:uppercase}
.capa .tit{font-size:20pt;margin-top:8pt}
.capa .marca{position:absolute;left:16mm;top:12mm;display:flex;align-items:center;gap:6px;font-weight:700;font-size:13pt}
.capa .marca svg{width:26px;height:26px}
.capa .etq{position:absolute;right:16mm;top:12mm;font-size:8.5pt;letter-spacing:.06em}
/* abertura de capítulo */
.abre{background:var(--m);color:#fff}
.abre .metade{position:absolute;right:0;top:0;bottom:0;width:44%;background:var(--m2)}
.abre .num{position:absolute;left:12mm;top:16mm;font-size:250pt;color:var(--c)}
.abre .circ{position:absolute;right:20mm;top:40mm;width:86mm;height:86mm;border-radius:50%;background:var(--c);border:6mm solid var(--m)}
.abre .circ svg{position:absolute;inset:16%;width:68%;height:68%}
.abre .pt{position:absolute;right:14mm;top:132mm;width:18mm;height:18mm;border-radius:50%;background:var(--r)}
.abre .bloco{position:absolute;left:14mm;right:14mm;top:150mm}
.abre h1{font-weight:800;font-stretch:72%;text-transform:uppercase;font-size:40pt;line-height:.95;max-width:120mm}
.abre .rot{font-size:8.5pt;letter-spacing:.08em;color:var(--c2);margin-bottom:6mm}
.abre .apr{margin-top:9mm;max-width:118mm}
.abre .apr b{display:block;font-size:9pt;letter-spacing:.06em;color:var(--r);font-family:Plex;margin-bottom:3mm}
.abre .apr li{list-style:none;padding:2.2mm 0 2.2mm 9mm;border-top:1px solid rgba(255,255,255,.18);position:relative;font-size:11pt}
.abre .apr li::before{content:"";position:absolute;left:0;top:4mm;width:4mm;height:4mm;border-radius:50%;background:var(--c)}
.abre .bncc{position:absolute;left:14mm;right:14mm;bottom:14mm;font-size:8pt;color:var(--c2);border-top:1px solid rgba(255,255,255,.18);padding-top:3mm}
/* conteúdo */
.cap{break-before:page}
.topo{display:flex;justify-content:space-between;align-items:center;font-size:8pt;letter-spacing:.06em;color:var(--t);border-bottom:1.5pt solid var(--m);padding-bottom:2mm;margin-bottom:6mm}
.topo b{color:var(--r)}
h2{font-weight:800;font-stretch:78%;text-transform:uppercase;font-size:19pt;line-height:1;margin:6mm 0 3mm;display:flex;align-items:center;gap:3mm}
h2::before{content:"";width:5mm;height:5mm;border-radius:50%;background:var(--r);flex:none}
p.t{margin:0 0 3.5mm;text-align:justify;hyphens:auto}
.saiba{break-inside:avoid;margin:5mm 0;padding:5mm 6mm 5mm 30mm;background:var(--m);color:#fff;border-radius:6mm;position:relative;min-height:28mm}
.saiba .ic{position:absolute;left:6mm;top:50%;transform:translateY(-50%);width:18mm;height:18mm;border-radius:50%;background:var(--r);display:grid;place-items:center;font-weight:800;font-size:22pt;font-stretch:62%}
.saiba b{display:block;font-family:Plex;font-size:8.5pt;letter-spacing:.06em;color:var(--c);margin-bottom:1.5mm}
table{width:100%;border-collapse:collapse;margin:3mm 0 5mm;break-inside:avoid;font-size:10pt}
caption{text-align:left;font-family:Plex;font-size:8.5pt;letter-spacing:.06em;color:var(--r);padding-bottom:2mm}
th{background:var(--m);color:#fff;text-align:left;padding:2.5mm 3mm;font-weight:600}
td{padding:2.5mm 3mm;border-bottom:1px solid #c9d3e3;vertical-align:top}
tr:nth-child(even) td{background:#eef4fb}
.passos{break-inside:avoid;margin:4mm 0 5mm;background:var(--c);border-radius:6mm;padding:5mm 6mm}
.passos b.l{display:block;font-family:Plex;font-size:8.5pt;letter-spacing:.06em;margin-bottom:2mm}
.passos ol{list-style:none;counter-reset:p}
.passos li{counter-increment:p;padding:2mm 0 2mm 11mm;position:relative;border-top:1px solid rgba(22,33,63,.15)}
.passos li::before{content:counter(p,decimal-leading-zero);position:absolute;left:0;top:1.3mm;font-weight:800;font-stretch:62%;font-size:14pt;color:var(--r)}
.exp{break-inside:avoid;margin:6mm 0;border:2pt solid var(--m);border-radius:6mm;overflow:hidden}
.exp .h{background:var(--r);color:#fff;padding:3mm 6mm;font-weight:700;font-size:12pt}
.exp .c{display:grid;grid-template-columns:1fr 1.5fr;gap:6mm;padding:5mm 6mm}
.exp .c b{font-family:Plex;font-size:8pt;letter-spacing:.06em;display:block;margin-bottom:2mm;color:var(--t)}
.exp ul,.exp ol{padding-left:5mm;font-size:10pt}
.exp .q{background:#eef4fb;padding:3mm 6mm;font-weight:600;font-size:10.5pt}
/* exercícios */
.prat{break-before:page}
.prat .ph{display:flex;align-items:flex-end;gap:5mm;margin-bottom:6mm;border-bottom:1.5pt solid var(--m);padding-bottom:3mm}
.prat .ph .num{font-size:50pt;color:var(--r)}
.prat .ph h3{font-weight:800;font-stretch:72%;text-transform:uppercase;font-size:22pt;line-height:1}
.prat .ph small{display:block;font-family:Plex;font-size:8pt;letter-spacing:.06em;color:var(--t);font-weight:400;text-transform:none}
.ex{break-inside:avoid;display:grid;grid-template-columns:11mm 1fr;gap:3mm;padding:2.4mm 0;font-size:10.5pt;line-height:1.4;border-bottom:1px solid #d6deea}
.ex .n{width:9mm;height:9mm;border-radius:50%;background:var(--m);color:#fff;display:grid;place-items:center;font-weight:700;font-size:10pt}
.ex .n.d{background:var(--r)}
.ex .alt{display:grid;grid-template-columns:1fr 1fr;gap:1mm 6mm;margin-top:2mm;font-size:10.5pt}
.ex .alt span::before{content:"";display:inline-block;width:3.4mm;height:3.4mm;border:1.2pt solid var(--m);border-radius:50%;margin-right:2mm;vertical-align:-.5mm}
.ex .vf div{display:flex;gap:3mm;font-size:10.5pt;margin-top:1.5mm}.ex .vf i{flex:none;width:7mm;height:5.5mm;border:1.2pt solid var(--m);border-radius:1.5mm}
.lin{height:6.5mm;border-bottom:1px solid #b7c3d6}
.tipo{font-family:Plex;font-size:7.5pt;letter-spacing:.06em;color:var(--r);display:block}
/* sumário, apresentação e gabarito */
.sum h2{margin-top:0}
.sum .it{display:grid;grid-template-columns:34mm 1fr;align-items:center;border-bottom:1px solid #c9d3e3;padding:3mm 0}
.sum .it .num{font-size:56pt;color:var(--c2)}
.sum .it b{font-size:14pt;font-weight:700;display:block}
.sum .it small{font-family:Plex;font-size:8pt;color:var(--t)}
.ap{margin:8mm 0;padding:7mm;background:var(--c);border-radius:6mm;display:grid;grid-template-columns:28mm 1fr;gap:6mm;align-items:center}
.ap svg{width:28mm;height:28mm}
.gab{break-before:page}
.gab .g{break-inside:avoid;margin-bottom:5mm}
.gab .g h4{font-weight:800;font-stretch:72%;text-transform:uppercase;font-size:13pt;color:var(--m);border-bottom:1pt solid var(--m);padding-bottom:1mm;margin-bottom:2mm}
.gab .g p{font-size:9.5pt;margin:0 0 1mm}
.fim{background:var(--m);color:#fff}
.fim .num{position:absolute;right:-6mm;bottom:-10mm;font-size:300pt;color:var(--m2)}
.fim .t{position:absolute;left:18mm;top:40mm;right:18mm}
.fim h1{font-weight:800;font-stretch:72%;font-size:40pt;text-transform:uppercase;line-height:.95}
.fim p{margin-top:6mm;max-width:120mm;color:#d6e2f2}
.fim .marca{position:absolute;left:18mm;bottom:18mm;display:flex;gap:3mm;align-items:center;font-weight:700;font-size:16pt}
.fim svg{width:16mm;height:16mm}
/* professor */
.aula{break-before:page}
.aula .cab{display:grid;grid-template-columns:28mm 1fr;gap:5mm;align-items:end;border-bottom:1.5pt solid var(--m);padding-bottom:3mm;margin-bottom:4mm}
.aula .cab .num{font-size:72pt;color:var(--r)}
.aula .cab h3{font-weight:800;font-stretch:74%;text-transform:uppercase;font-size:20pt;line-height:1}
.aula .meta{display:flex;flex-wrap:wrap;gap:2mm;margin:2mm 0 0}
.aula .meta span{font-family:Plex;font-size:7.5pt;padding:1mm 2.5mm;border-radius:9mm;background:var(--c)}
.aula .duas{display:grid;grid-template-columns:1fr 1fr;gap:5mm;margin-bottom:4mm}
.aula .cx{background:#eef4fb;border-radius:4mm;padding:4mm 5mm;font-size:10pt}
.aula .cx b{display:block;font-family:Plex;font-size:7.5pt;letter-spacing:.06em;color:var(--r);margin-bottom:1.5mm}
.aula .cx ul{padding-left:4mm}
.aula .et{display:grid;grid-template-columns:16mm 1fr;gap:3mm;padding:2.5mm 0;border-bottom:1px solid #d6deea;break-inside:avoid;font-size:10.5pt}
.aula .et .m{font-weight:800;font-stretch:62%;font-size:18pt;color:var(--m);line-height:1}
.aula .et .m small{display:block;font-family:Plex;font-size:6.5pt;font-weight:400}
.aula .pe{display:grid;grid-template-columns:1fr 1fr 1fr;gap:4mm;margin-top:4mm}
.aviso{font-family:Plex;font-size:7.5pt;color:var(--t);margin-top:6mm}
"""

def bloco(b):
    t = b['t']
    if t == 'h': return f'<h2>{e(b["x"])}</h2>'
    if t == 'p': return f'<p class="t">{e(b["x"])}</p>'
    if t == 'saiba': return f'<div class="saiba"><span class="ic">!</span><b>{e(b.get("titulo","VOCÊ SABIA?")).upper()}</b>{e(b["x"])}</div>'
    if t == 'tabela':
        cab = ''.join(f'<th>{e(c)}</th>' for c in b['cab'])
        lin = ''.join('<tr>' + ''.join(f'<td>{e(c)}</td>' for c in l) + '</tr>' for l in b['linhas'])
        return f'<table><caption>{e(b.get("titulo","")).upper()}</caption><tr>{cab}</tr>{lin}</table>'
    if t == 'passos': return f'<div class="passos"><b class="l">{e(b.get("titulo","")).upper()}</b><ol>{"".join(f"<li>{e(i)}</li>" for i in b["itens"])}</ol></div>'
    if t == 'experimento':
        return f'''<div class="exp"><div class="h">{e(b["titulo"])}</div><div class="c"><div><b>VOCÊ VAI PRECISAR</b><ul>{"".join(f"<li>{e(m)}</li>" for m in b["materiais"])}</ul></div><div><b>COMO FAZER</b><ol>{"".join(f"<li>{e(m)}</li>" for m in b["passos"])}</ol></div></div><div class="q">Para pensar: {e(b["pergunta"])}</div></div>'''
    return ''

def exercicio(i, x):
    tipo = {'multipla': 'MARQUE A ALTERNATIVA', 'vf': 'VERDADEIRO OU FALSO', 'completar': 'COMPLETE', 'aberta': 'RESPONDA', 'desafio': 'DESAFIO'}[x['t']]
    corpo = f'<span class="tipo">{tipo}</span>{e(x["e"])}'
    if x['t'] == 'multipla': corpo += '<div class="alt">' + ''.join(f'<span>{"abcd"[j]}) {e(a)}</span>' for j, a in enumerate(x['a'])) + '</div>'
    elif x['t'] == 'vf': corpo += '<div class="vf">' + ''.join(f'<div><i></i>{e(it[0])}</div>' for it in x['itens']) + '</div>'
    elif x['t'] in ('aberta', 'completar'): corpo += '<div class="lin"></div>' * (2 if x['t'] == 'aberta' else 1)
    elif x['t'] == 'desafio': corpo += '<div class="lin"></div>' * 2
    return f'<div class="ex"><span class="n {"d" if x["t"]=="desafio" else ""}">{i}</span><div>{corpo}</div></div>'

def resposta(x):
    if x['t'] == 'multipla': return f'({"abcd"[x["c"]]}) {e(x["r"])}'
    if x['t'] == 'vf': return ' · '.join(f'{k+1}) {it[1]}' for k, it in enumerate(x['itens']))
    return e(x['r'])

def aluno(d):
    caps = d['capitulos']; serie_n = ''.join(c for c in d['serie'] if c.isdigit()).zfill(2)
    out = [f'''<section class="cheia capa"><div class="marca">{svg("nuvi")}Revisô</div><span class="etq mono">{e(d["etapa"]).upper()}</span>
<span class="num">{serie_n}</span><div class="circ">{svg(ROD[1])}</div><div class="circ2"></div>
<div class="txt"><p class="mono" style="font-size:9pt;letter-spacing:.08em">{e(d["serie"]).upper()} · APOSTILA DE ESTUDO</p><p class="mat">{e(d["materia"])}</p><p class="tit">{e(d["titulo"])}</p></div></section>''']
    out.append('<section class="cap sum"><div class="topo"><span>REVISÔ · <b>' + e(d['materia']).upper() + '</b></span><span>SUMÁRIO</span></div><h2>O que tem nesta apostila</h2>'
               + ''.join(f'<div class="it"><span class="num">{k+1:02d}</span><div><b>{e(c["titulo"])}</b><small>{" · ".join(e(b[0]) for b in c["bncc"])}</small></div></div>' for k, c in enumerate(caps))
               + f'<div class="it"><span class="num" style="color:var(--r)">✓</span><div><b>Gabarito</b><small>Respostas de todos os exercícios</small></div></div>'
               + f'<div class="ap">{svg("nuvi")}<p>{e(d["apresentacao"])}</p></div></section>')
    for k, c in enumerate(caps):
        n = f'{k+1:02d}'
        out.append(f'''<section class="cheia abre"><div class="metade"></div><span class="num">{n}</span><div class="circ">{svg(ROD[k % len(ROD)])}</div><div class="pt"></div>
<div class="bloco"><p class="rot mono">CAPÍTULO {n} · {e(d["materia"]).upper()} · {e(d["serie"]).upper()}</p><h1>{e(c["titulo"])}</h1>
<div class="apr"><b>NESTE CAPÍTULO VOCÊ VAI APRENDER</b><ul>{"".join(f"<li>{e(a)}</li>" for a in c["aprender"])}</ul></div></div>
<div class="bncc mono">BNCC · {" · ".join(f"{e(b[0])}: {e(b[1])}" for b in c["bncc"])}</div></section>''')
        out.append(f'<section class="cap"><div class="topo"><span>CAPÍTULO <b>{n}</b> · {e(c["titulo"]).upper()}</span><span>{e(d["serie"]).upper()} · {e(d["materia"]).upper()}</span></div>'
                   + ''.join(bloco(b) for b in c['blocos']) + '</section>')
        out.append(f'<section class="prat"><div class="ph"><span class="num">{n}</span><h3>Hora de praticar<small>Capítulo {n} · {e(c["titulo"])}</small></h3></div>'
                   + ''.join(exercicio(i + 1, x) for i, x in enumerate(c['exercicios'])) + '</section>')
    out.append('<section class="gab"><div class="topo"><span>REVISÔ · <b>GABARITO</b></span><span>PARA CONFERIR</span></div><h2>Gabarito</h2>'
               + ''.join(f'<div class="g"><h4>{k+1:02d} · {e(c["titulo"])}</h4>' + ''.join(f'<p><b>{i+1}.</b> {resposta(x)}</p>' for i, x in enumerate(c['exercicios'])) + '</div>' for k, c in enumerate(caps)) + '</section>')
    out.append(f'<section class="cheia fim"><span class="num">FIM</span><div class="t"><h1>Parabéns por chegar até aqui!</h1><p>Continue estudando com a Revisô: tire foto das suas revisões da escola e gere versões novas, ou use o modo Estude mais para praticar ainda mais.</p></div><div class="marca">{svg("nuvi")}Revisô</div></section>')
    return out

def professor(d):
    aulas = d['aulas']
    out = [f'''<section class="cheia capa"><div class="marca">{svg("nuvi")}Revisô</div><span class="etq mono">PARA PROFESSORES</span>
<span class="num">{len(aulas):02d}</span><div class="circ">{svg("livro")}</div><div class="circ2"></div>
<div class="txt"><p class="mono" style="font-size:9pt;letter-spacing:.08em">CADERNO DE AULAS PRONTAS · BNCC</p><p class="mat">Aulas prontas</p><p class="tit">Do 1º ano do Fundamental à 3ª série do Ensino Médio</p></div></section>''']
    out.append('<section class="cap sum"><div class="topo"><span>REVISÔ · <b>AULAS PRONTAS</b></span><span>SUMÁRIO</span></div><h2>Aulas deste caderno</h2>'
               + ''.join(f'<div class="it" style="grid-template-columns:20mm 1fr;padding:1.6mm 0"><span class="num" style="font-size:28pt">{k+1:02d}</span><div><b>{e(a["titulo"])}</b><small>{e(a["serie"])} · {e(a["materia"])} · {e(a["duracao"])}</small></div></div>' for k, a in enumerate(aulas))
               + f'<p class="aviso">{e(d.get("aviso",""))}</p></section>')
    for k, a in enumerate(aulas):
        out.append(f'''<section class="aula"><div class="topo"><span>PLANO DE AULA <b>{k+1:02d}</b></span><span>{e(a["serie"]).upper()} · {e(a["materia"]).upper()}</span></div>
<div class="cab"><span class="num">{k+1:02d}</span><div><h3>{e(a["titulo"])}</h3><div class="meta"><span>{e(a["serie"])}</span><span>{e(a["materia"])}</span><span>{e(a["duracao"])}</span>{"".join(f"<span>BNCC {e(b)}</span>" for b in a["bncc"])}</div></div></div>
<div class="duas"><div class="cx"><b>OBJETIVOS</b><ul>{"".join(f"<li>{e(o)}</li>" for o in a["objetivos"])}</ul></div><div class="cx"><b>MATERIAIS</b><ul>{"".join(f"<li>{e(o)}</li>" for o in a["materiais"])}</ul></div></div>
<h2>Desenvolvimento</h2>{"".join(f'<div class="et"><span class="m">{x["min"]}<small>MIN</small></span><div><b>{e(x["nome"])}.</b> {e(x["texto"])}</div></div>' for x in a["etapas"])}
<div class="pe"><div class="cx"><b>AVALIAÇÃO</b>{e(a["avaliacao"])}</div><div class="cx"><b>ADAPTAÇÃO E INCLUSÃO</b>{e(a["adaptacao"])}</div><div class="cx"><b>TAREFA DE CASA</b>{e(a["casa"])}</div></div>
<p class="aviso">Referência: BRASIL. Ministério da Educação. Base Nacional Comum Curricular. Brasília: MEC, 2018.</p></section>''')
    out.append(f'<section class="cheia fim"><span class="num">FIM</span><div class="t"><h1>Bom trabalho, professor(a)!</h1><p>Na Revisô você adapta qualquer aula deste caderno: troque a série, o tema ou o número de questões e baixe em Word ou PDF no padrão ABNT.</p></div><div class="marca">{svg("nuvi")}Revisô</div></section>')
    return out

async def gerar(js, saida):
    d = json.loads(pathlib.Path(js).read_text(encoding='utf-8'))
    partes = professor(d) if 'aulas' in d else aluno(d)
    doc = f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(partes)}</body></html>'
    pathlib.Path(saida).with_suffix('.html').write_text(doc, encoding='utf-8')
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.set_content(doc, wait_until='load'); await pg.wait_for_timeout(300)
        rod = '<div style="width:100%;font-family:monospace;font-size:7px;color:#8a93ab;padding:0 16mm;display:flex;justify-content:space-between"><span>Revisô · material de estudo pela BNCC</span><span><span class="pageNumber"></span></span></div>'
        await pg.pdf(path=saida, format='A4', print_background=True, display_header_footer=True, header_template='<span></span>', footer_template=rod, prefer_css_page_size=True)
        await b.close()

if __name__ == '__main__':
    asyncio.run(gerar(sys.argv[1], sys.argv[2]))
