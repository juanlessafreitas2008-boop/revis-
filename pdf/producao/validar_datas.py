"""Revisô · confere as datas comemorativas (public/app/datas/*.json) e refaz o datas/indice.json.
python3 pdf/producao/validar_datas.py"""
import json, pathlib, re, sys, unicodedata, subprocess
APP = pathlib.Path(__file__).resolve().parents[2] / "public" / "app"
B = {h["c"]: h for h in json.loads((APP / "bncc.json").read_text())["habilidades"]}
BASE = set(re.findall(r"^    (\w+): '", (APP / "pdf" / "modelo.js").read_text(), re.M))
ORDEM = [("Fevereiro","Carnaval","carnaval"),("Março","Dia Internacional da Mulher","dia-da-mulher"),("Março","Dia Mundial da Água","dia-da-agua"),("Abril","Páscoa","pascoa"),("Abril","Dia dos Povos Indígenas","povos-indigenas"),("Abril","Dia do Livro Infantil","livro-infantil"),("Abril","Tiradentes","tiradentes"),("Maio","Dia do Trabalho","dia-do-trabalho"),("Maio","Dia das Mães","dia-das-maes"),("Junho","Dia do Meio Ambiente","meio-ambiente"),("Junho","Festa Junina","festa-junina"),("Agosto","Dia dos Pais","dia-dos-pais"),("Agosto","Folclore","folclore"),("Setembro","Independência do Brasil","independencia"),("Setembro","Dia da Árvore","dia-da-arvore"),("Setembro","Semana do Trânsito","transito"),("Outubro","Dia das Crianças","dia-das-criancas"),("Outubro","Dia do Professor","dia-do-professor"),("Novembro","Proclamação da República","republica"),("Novembro","Consciência Negra","consciencia-negra"),("Dezembro","Natal","natal")]
TIPOS = {"figura","figuras","colorir","texto","questao","cacapalavras","cruzadinha","ligar","tabela","dica","desenho","subtitulo","lista","passos","palavras","frases","silabas"}
erros, avisos = [], []
def err(d, m): erros.append(f"{d}: {m}")
def sem_acento(w): return re.sub(r"[^A-Z]", "", unicodedata.normalize("NFD", w.upper()).encode("ascii", "ignore").decode())
for mes, nome, id_ in ORDEM:
    f = APP / "datas" / f"{id_}.json"
    if not f.exists(): continue
    try: d = json.loads(f.read_text())
    except Exception as e: err(id_, f"JSON inválido: {e}"); continue
    if d.get("id") != id_: err(id_, "id diferente do nome do arquivo")
    des = d.get("desenhos", {})
    for k, v in des.items():
        if not (isinstance(v, str) and v.startswith("<svg") and v.endswith("</svg>") and "viewBox" in v): err(id_, f"desenho {k} não é um <svg> com viewBox")
        if "<script" in v or "href" in v or "<image" in v: err(id_, f"desenho {k} tem script, link ou imagem")
    figs = BASE | set(des)
    if d.get("figura") not in figs: err(id_, f"figura da capa '{d.get('figura')}' não existe")
    fichas = d.get("fichas", [])
    if len(fichas) < 4: err(id_, f"só {len(fichas)} atividades (mínimo 4)")
    for fi in fichas:
        w = f"{id_}/{fi.get('id')}"
        for c in ["id","colecao","faixa","serie","titulo","resumo","materia","bncc","blocos"]:
            if c not in fi: err(w, f"falta '{c}'")
        if fi.get("colecao") != "Datas comemorativas": err(w, "colecao deve ser 'Datas comemorativas'")
        if fi.get("gabarito") is not True: err(w, "gabarito deve ser true")
        for c in fi.get("bncc", []):
            h = B.get(c)
            if not h: err(w, f"BNCC {c} não existe")
            elif fi.get("materia") and fi["materia"] not in h["m"] and not c.startswith(("EF15AR","EF12EF","EF35EF")): avisos.append(f"{w}: {c} é de {h['m']}, a atividade é de {fi['materia']}")
        tem_fig = False
        for b in fi.get("blocos", []):
            t = b.get("t")
            if t not in TIPOS: err(w, f"bloco desconhecido '{t}'"); continue
            for n in ([b.get("nome")] if t in ("figura","colorir") else b.get("nomes", []) if t == "figuras" else []) + ([b["fig"]] if b.get("fig") else []):
                tem_fig = True
                if n not in figs: err(w, f"desenho '{n}' não existe")
            if t == "questao":
                if not b.get("enunciado"): err(w, "questão sem enunciado")
                a = b.get("alternativas")
                if a:
                    if not (isinstance(b.get("correta"), int) and 0 <= b["correta"] < len(a)): err(w, f"correta inválida em: {b['enunciado'][:40]}")
                    if len(set(a)) != len(a): err(w, f"alternativas repetidas em: {b['enunciado'][:40]}")
                elif not b.get("resposta"): err(w, f"questão aberta sem 'resposta': {b['enunciado'][:40]}")
            if t == "cacapalavras":
                ps = b.get("palavras", [])
                if not 5 <= len(ps) <= 9: err(w, "caça-palavras com 5 a 9 palavras")
                if any(len(sem_acento(p)) > (b.get("tamanho") or 10) for p in ps): err(w, "palavra maior que a grade")
            if t == "cruzadinha":
                for x in b.get("itens", []):
                    if not x.get("dica") or not x.get("resposta"): err(w, "cruzadinha sem dica ou resposta")
            if t == "ligar":
                e_, d_, p_ = b.get("esquerda", []), b.get("direita", []), b.get("pares", [])
                if not (len(e_) == len(d_) == len(p_)) or sorted(d_) != sorted(p_): err(w, "ligar: esquerda, direita e pares não batem")
                if d_ == p_: avisos.append(f"{w}: ligar com a coluna da direita na mesma ordem das respostas")
        if not tem_fig: err(w, "sem nenhum desenho (faixa, colorir ou fig)")
# confere a grade do caça-palavras com o próprio modelo (node)
js = r"""var s=require('fs').readFileSync(process.argv[1],'utf8');var window={};eval(s.replace('typeof window !== "undefined" ? window : this','window'));
var out=[];for(const f of process.argv.slice(2)){const d=JSON.parse(require('fs').readFileSync(f));d.fichas.forEach(x=>(x.blocos||[]).filter(b=>b.t==='cacapalavras').forEach(b=>{const g=window.ReviPDF.cacaGrade(b.palavras,b.tamanho),n=g.length,ls=[];for(let r=0;r<n;r++)ls.push(g[r].join(''));for(let c=0;c<n;c++)ls.push(g.map(r=>r[c]).join(''));for(let k=-n;k<n;k++){let t='';for(let r=0;r<n;r++){const c=r+k;if(c>=0&&c<n)t+=g[r][c]}ls.push(t)}const a=ls.join('|');b.palavras.forEach(w=>{w=w.normalize('NFD').replace(/[̀-ͯ]/g,'').toUpperCase().replace(/[^A-Z]/g,'');if(!a.includes(w))out.push(d.id+': caça-palavras não conseguiu pôr '+w)})}))}console.log(JSON.stringify(out))"""
arqs = [str(APP / "datas" / f"{i}.json") for _, _, i in ORDEM if (APP / "datas" / f"{i}.json").exists()]
r = subprocess.run(["node", "-e", js, str(APP / "pdf" / "modelo.js"), *arqs], capture_output=True, text=True)
try: erros += json.loads(r.stdout)
except Exception: erros.append("não deu para conferir o caça-palavras: " + r.stderr[:200])
for a in avisos: print("aviso:", a)
for e in erros: print("ERRO:", e)
if erros: sys.exit(1)
ind = {"aviso": "Atividades da Revisô para as datas do ano letivo. Conteúdo novo: passa pela revisão da professora.", "datas": []}
for mes, nome, id_ in ORDEM:
    f = APP / "datas" / f"{id_}.json"
    if f.exists():
        d = json.loads(f.read_text())
        ind["datas"].append({"id": id_, "nome": nome, "mes": mes, "pronta": True, "figura": d["figura"], "resumo": d.get("resumo", ""), "n": len(d["fichas"]), "fichas": [{k: x[k] for k in ("id","titulo","resumo","serie","materia")} for x in d["fichas"]]})
    else:
        ind["datas"].append({"id": "", "nome": nome, "mes": mes, "pronta": False, "figura": "", "resumo": "", "n": 0, "fichas": []})
(APP / "datas" / "indice.json").write_text(json.dumps(ind, ensure_ascii=False, indent=1))
print(f"ok: {sum(x['pronta'] for x in ind['datas'])} datas prontas, {sum(x['n'] for x in ind['datas'])} atividades")
