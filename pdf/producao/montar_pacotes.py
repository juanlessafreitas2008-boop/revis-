"""Revisô · monta os pacotes do professor a partir do que já existe (sem IA):
- Planejamento anual: aulas prontas + atividades do Kit + avaliação de cada bimestre, por série e matéria.
- Avaliações prontas: diagnóstica + 4 bimestrais por série e matéria, com questões do Kit (sem repetir).
Saída: public/app/planejamentos/<série>.json e public/app/avaliacoes/<série>.json.
Rodar de novo depois de publicar aulas ou atividades novas: python3 pdf/producao/montar_pacotes.py"""
import json, pathlib, itertools

APP = pathlib.Path(__file__).resolve().parents[2] / "public" / "app"
BIB = json.loads((APP / "biblioteca.json").read_text())
KIT = json.loads((APP / "atividades" / "indice.json").read_text())
NOMES_AV = ["Diagnóstica", "1º bimestre", "2º bimestre", "3º bimestre", "4º bimestre"]


def quartos(xs):
    n = len(xs)
    return [xs[n * i // 4 : n * (i + 1) // 4] for i in range(4)]


def questoes_de(atividades):
    """questões de uma lista de atividades, guardando a habilidade e o assunto"""
    out = []
    for a in atividades:
        for b in a.get("blocos", []):
            if b.get("t") == "questao":
                q = {k: v for k, v in b.items() if k != "t"}
                out.append({"q": q, "bncc": a.get("bncc", []), "assunto": a["titulo"]})
    return out


def escolher(qs, n, usadas):
    """uma questão por habilidade, em rodízio; múltipla escolha primeiro; nunca repete"""
    por = {}
    for x in qs:
        chave = (x["bncc"] or ["—"])[0]
        por.setdefault(chave, []).append(x)
    for lst in por.values():
        lst.sort(key=lambda x: 0 if x["q"].get("alternativas") else 1)
    out = []
    for rodada in itertools.count():
        mexeu = False
        for c in sorted(por):
            lst = por[c]
            while lst and id(lst[0]) in usadas:
                lst.pop(0)
            if lst and len(out) < n:
                x = lst.pop(0)
                usadas.add(id(x))
                out.append(x)
                mexeu = True
        if len(out) >= n or not mexeu:
            break
    return out


def resposta(q):
    alts = q.get("alternativas") or []
    if alts and q.get("correta") is not None and q["correta"] < len(alts):
        return f"({'abcde'[q['correta']]}) {alts[q['correta']]}"
    return q.get("resposta") or "Resposta pessoal."


(APP / "planejamentos").mkdir(exist_ok=True)
(APP / "avaliacoes").mkdir(exist_ok=True)
tot_p = tot_a = 0
for ser in KIT["series"]:
    slug, serie = ser["slug"], ser["serie"]
    lista = json.loads((APP / "atividades" / f"{slug}.json").read_text())["itens"]
    codigos = {}
    for i in lista:
        codigos.setdefault(i["materia"], i["m"])
    materias = list(dict.fromkeys(list(ser["materias"]) + [a["materia"] for a in BIB["aulas"] if a["serie"] == serie]))
    plan, aval = {}, {}
    for m in materias:
        aulas = sorted([a for a in BIB["aulas"] if a["serie"] == serie and a["materia"] == m], key=lambda a: (a.get("bncc") or ["~"])[0])
        ativ = []
        if m in codigos:
            ativ = json.loads((APP / "atividades" / slug / f"{codigos[m]}.json").read_text())["itens"]
            ativ.sort(key=lambda a: a["id"])  # a ordem do Kit já é a progressão do ano
        qa, qt = quartos(aulas), quartos(ativ)
        provas = []
        if ativ:
            usadas = set()
            base = [escolher(questoes_de(qt[b]), 10, usadas) for b in range(4)]
            diag = escolher(questoes_de(ativ), 12, usadas)
            for nome, xs in zip(NOMES_AV, [diag] + base):
                if not xs:
                    continue
                provas.append({
                    "id": f"av-{slug}-{codigos[m]}-{NOMES_AV.index(nome)}",
                    "nome": nome,
                    "titulo": f"Avaliação {'diagnóstica' if nome == 'Diagnóstica' else 'do ' + nome} · {m}",
                    "habilidades": sorted({c for x in xs for c in x["bncc"]}),
                    "questoes": [{**x["q"], "resposta": resposta(x["q"]), "bncc": x["bncc"]} for x in xs],
                })
        if provas:
            aval[m] = provas
            tot_a += len(provas)
        bims = []
        for b in range(4):
            av = next((p for p in provas if p["nome"] == NOMES_AV[b + 1]), None)
            bims.append({
                "bimestre": b + 1,
                "habilidades": sorted({c for x in qa[b] + qt[b] for c in (x.get("bncc") or [])}),
                "aulas": [{"id": a["id"], "titulo": a["titulo"], "bncc": a.get("bncc", [])} for a in qa[b]],
                "atividades": [{"id": a["id"], "titulo": a["titulo"], "bncc": a.get("bncc", [])} for a in qt[b]],
                "avaliacao": av and {"id": av["id"], "titulo": av["titulo"], "n": len(av["questoes"])},
            })
        if any(x["aulas"] or x["atividades"] for x in bims):
            plan[m] = bims
            tot_p += 1
    aviso = "Montado a partir das aulas prontas e do Kit de atividades da Revisô, na ordem da BNCC. Revise e ajuste à sua turma."
    (APP / "planejamentos" / f"{slug}.json").write_text(json.dumps({"serie": serie, "aviso": aviso, "materias": plan}, ensure_ascii=False, separators=(",", ":")))
    (APP / "avaliacoes" / f"{slug}.json").write_text(json.dumps({"serie": serie, "materias": aval}, ensure_ascii=False, separators=(",", ":")))
print(f"{tot_p} planejamentos (série × matéria) e {tot_a} avaliações")
