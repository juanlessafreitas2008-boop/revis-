// Mede os fluxos do app (foto, caderno, professor) contra a função ANTES e DEPOIS, rodando no computador.
// Os pedidos são montados igual ao public/app/index.html (versão antiga e nova).
// Uso: ver LEIA.md (precisa dos servidores antes:8101 e depois:8102 no ar)
const RODADAS = Number(Deno.args[0] || 2);
const URLS = { antes: "http://localhost:8101", depois: "http://localhost:8102" };
const SERIE = "4º ano", MAT = "Matemática";

const bncc = JSON.parse(await Deno.readTextFile("../../public/app/bncc.json")).habilidades as {
  c: string; s: string | string[]; m: string | string[]; d: string; u?: string; o?: string;
}[];
const norm = (t: string) => String(t || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
const temSerie = (h: { s: string | string[] }, s: string) => (Array.isArray(h.s) ? h.s.includes(s) : h.s === s);
const temMat = (h: { m: string | string[] }, m: string) => (Array.isArray(h.m) ? h.m.includes(m) : h.m === m);
function candidatos(serie: string, mat: string, tema: string, max = 12) {
  const pal = norm(tema).split(/\W+/).filter((w) => w.length > 3);
  return bncc.filter((h) => temSerie(h, serie) && (!mat || temMat(h, mat)))
    .map((h) => ({ h, n: pal.filter((w) => norm(h.d + " " + (h.u || "") + " " + (h.o || "")).includes(w)).length }))
    .sort((a, b) => b.n - a.n).slice(0, max).map((x) => x.h);
}
function blocoBNCC(serie: string, mat: string, tema: string) {
  const cs = candidatos(serie, mat, tema);
  return cs.length
    ? `Habilidades BNCC disponíveis para ${serie}/${mat} (escolha SOMENTE desta lista, a que melhor se encaixar): ${cs.map((h) => h.c + " – " + h.d).join(" | ")}. Se nenhuma servir, não invente código: marque base.tipo="nova".`
    : `Não há habilidades cadastradas para ${serie}/${mat}. Não invente código: marque base.tipo="nova".`;
}
const FQ = 'Cada questão: {"enunciado":string,"tipo":"multipla"|"aberta","alternativas":[4 strings se multipla],"correta":0-3 se multipla,"resposta":string curta,"bncc":"código BNCC provável"}.';
const CONFIRA = 'Antes de responder, confira cada questão: resolva você mesmo(a) (faça as contas), garanta que só UMA alternativa está certa e que "correta" é o índice (0-3) dela, que "resposta" bate com o gabarito, que o conteúdo está certo e a linguagem combina com a série, e que os códigos BNCC são da lista dada (se não houver lista, use só códigos reais da série).';
const ACAO = "Reescreva com OUTRAS PALAVRAS, mesmo conteúdo e dificuldade.";
const auto = (p: string) => (/Matemática|Física|Química/i.test(p.slice(0, 1500)) ? "caprichado" : "rapido");
const novo = (v: "antes" | "depois") => v === "depois";

const P = {
  ler: (v: "antes" | "depois") => ({
    prompt: `Leia as fotos de uma revisão escolar (${SERIE}, ${MAT}) e transcreva TODAS as questões. ${FQ} Responda só JSON {"titulo":string,"questoes":[...]}`,
    raciocinio: novo(v) ? "rapido" : "caprichado", // antes: "Matemática" no pedido jogava a leitura no caprichado
  }),
  transformar: (v: "antes" | "depois", qs: { enunciado: string }[]) => {
    const prompt = `Material de revisão BNCC, ${SERIE}, ${MAT}. ${blocoBNCC(SERIE, MAT, qs.map((q) => q.enunciado).join(" "))} Aplique a ação indicada a cada questão; prefira múltipla escolha com 4 alternativas. ${FQ} ${novo(v) ? CONFIRA + " " : ""} Questões: ${JSON.stringify(qs.map((q) => ({ acao: ACAO, q })))} Responda só JSON {"questoes":[...]} na mesma ordem.`;
    return { prompt, raciocinio: auto(prompt) };
  },
  revisar: (json: unknown) => {
    const prompt = `Você é revisor(a) pedagógico(a). Revise este material (revisão escolar, ${SERIE}, ${MAT}). Corrija: conteúdo errado, gabarito errado ou ambíguo (confira o índice "correta"), linguagem inadequada à idade, códigos BNCC que não estejam na lista fornecida. Devolva SOMENTE o JSON corrigido, no mesmo formato. Material: ${JSON.stringify(json)}`;
    return { prompt, raciocinio: auto(prompt) };
  },
  ferias: (v: "antes" | "depois", mat: string, tema: string, n: number) => {
    const prompt = `Caderno de exercícios extras (modo caderno) ${SERIE}, ${mat}${tema ? ", tema " + tema : ""}, ${n} questões BNCC. ${FQ} ${novo(v) ? CONFIRA + " " : ""}Responda só JSON {"titulo":string,"questoes":[...]}`;
    return { prompt, raciocinio: auto(prompt) };
  },
  prof: (v: "antes" | "depois") => {
    const tema = "frações";
    const prompt = `Produza um(a) Lista de exercícios para ${SERIE}, ${MAT}, tema "${tema}". ${blocoBNCC(SERIE, MAT, tema)}  Em "habilidades" coloque só os códigos usados (lista vazia se for ideia nova). Exatamente 10 questões. Referências ABNT NBR 6023 incluindo a BNCC. ${novo(v) ? CONFIRA + " " : ""}Responda só JSON {"titulo":string,"habilidades":[strings],"secoes":[{"titulo":string,"paragrafos":[strings]}],"questoes":[{"enunciado":string,"alternativas":[strings],"resposta":string}],"referencias":[strings]}`;
    return { prompt, raciocinio: auto(prompt) };
  },
};

const foto = { mime: "image/webp", b64: btoa(String.fromCharCode(...await Deno.readFile("../../public/exemplos/teste-matematica-foto.webp"))) };

// cliente igual ao app: antes repetia até 3 vezes (1,5 s e 3 s); depois repete 1 vez só se a falha veio rápida
async function chamar(v: "antes" | "depois", corpo: { prompt: string; raciocinio: string; imgs?: unknown[] }) {
  const tentativas = v === "antes" ? 3 : 2;
  let ultimo: { status: number; j: Record<string, unknown> } = { status: 0, j: {} };
  for (let t = 0; t < tentativas; t++) {
    const ini = Date.now();
    try {
      const r = await fetch(URLS[v], { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer teste" }, body: JSON.stringify(corpo), signal: AbortSignal.timeout(150_000) /* o Supabase corta a função em 150 s */ });
      const j = await r.json().catch(() => ({}));
      ultimo = { status: r.status, j };
      if (r.ok && j.resultado) return { ok: true, ...j, tentativas: t + 1 };
      if ([400, 401, 402, 429].includes(r.status)) break;
    } catch (e) {
      ultimo = { status: 0, j: { erro: String(e) } };
    }
    if (v === "depois" && Date.now() - ini > 15000) break;
    await new Promise((r) => setTimeout(r, v === "antes" ? 1500 * (t + 1) : 1200));
  }
  return { ok: false, ...ultimo.j, status: ultimo.status, tentativas };
}

function qualidade(r: { resultado?: { questoes?: { alternativas?: unknown[]; correta?: number; enunciado?: string }[] } }) {
  const qs = r?.resultado?.questoes || [];
  const mult = qs.filter((q) => Array.isArray(q.alternativas) && q.alternativas.length && q.correta !== undefined);
  const ruins = mult.filter((q) => !(typeof q.correta === "number" && q.correta >= 0 && q.correta < (q.alternativas as unknown[]).length));
  return { questoes: qs.length, multipla: mult.length, gabaritoForaDoLugar: ruins.length };
}

type Linha = { rodada: number; fluxo: string; versao: string; s: number; ok: boolean; chamadas: string; qualidade: unknown };
const linhas: Linha[] = [];
const saidas: Record<string, unknown> = {};
const seg = (ms: number) => Math.round(ms / 100) / 10;

async function fluxo(nome: string, v: "antes" | "depois", passos: () => Promise<{ ok: boolean; detalhes: string[]; final?: unknown }>, rodada: number) {
  const ini = Date.now();
  const r = await passos();
  const s = seg(Date.now() - ini);
  linhas.push({ rodada, fluxo: nome, versao: v, s, ok: r.ok, chamadas: r.detalhes.join(" + "), qualidade: r.final ? qualidade(r.final as never) : null });
  saidas[`${rodada}-${nome}-${v}`] = r.final;
  console.log(`R${rodada} ${nome.padEnd(22)} ${v.padEnd(6)} ${String(s).padStart(6)} s ok=${r.ok} [${r.detalhes.join(" + ")}]`);
}
const det = (nome: string, r: Record<string, unknown>, ms: number) =>
  `${nome}:${seg(ms)}s/${r.ok ? r.modelo : "ERRO " + (r.status || "")}${(r.tentativas as number) > 1 ? `/x${r.tentativas}` : ""}`;

for (let rodada = 1; rodada <= RODADAS; rodada++) {
  // antes e depois rodam AO MESMO TEMPO, para pegar o Gemini nas mesmas condições
  await Promise.all((["antes", "depois"] as const).map(async (v) => {
    // Modo família · foto: ler a foto + gerar a revisão nova (+ 2ª passada revisar() que só existia antes, na nuvem)
    await fluxo("familia-foto-mat", v, async () => {
      const d: string[] = [];
      let t = Date.now();
      const l = await chamar(v, { ...P.ler(v), imgs: [foto] });
      d.push(det("ler", l, Date.now() - t));
      if (!l.ok) return { ok: false, detalhes: d };
      t = Date.now();
      let g = await chamar(v, P.transformar(v, (l.resultado as { questoes: { enunciado: string }[] }).questoes));
      d.push(det("transformar", g, Date.now() - t));
      if (!g.ok) return { ok: false, detalhes: d };
      if (v === "antes") {
        t = Date.now();
        const rv = await chamar(v, P.revisar(g.resultado));
        d.push(det("revisar", rv, Date.now() - t));
        if (rv.ok) g = rv;
      }
      return { ok: true, detalhes: d, final: g };
    }, rodada);
    // Modo caderno (família): 10 questões de Matemática
    await fluxo("caderno-mat-10q", v, async () => {
      const t = Date.now();
      const r = await chamar(v, P.ferias(v, MAT, "frações", 10));
      return { ok: !!r.ok, detalhes: [det("ferias", r, Date.now() - t)], final: r };
    }, rodada);
    // Modo caderno (família): 10 questões de Português (raciocínio rápido)
    await fluxo("caderno-port-10q", v, async () => {
      const t = Date.now();
      const r = await chamar(v, P.ferias(v, "Língua Portuguesa", "substantivos", 10));
      return { ok: !!r.ok, detalhes: [det("ferias", r, Date.now() - t)], final: r };
    }, rodada);
    // Modo professor: lista de exercícios de Matemática (10 questões)
    await fluxo("professor-lista-mat", v, async () => {
      const t = Date.now();
      const r = await chamar(v, P.prof(v));
      return { ok: !!r.ok, detalhes: [det("prof", r, Date.now() - t)], final: r };
    }, rodada);
    // Modo professor: "+ nova pergunta" (1 questão)
    await fluxo("professor-nova-pergunta", v, async () => {
      const t = Date.now();
      const r = await chamar(v, P.ferias(v, MAT, "frações", 1));
      return { ok: !!r.ok, detalhes: [det("ferias", r, Date.now() - t)], final: r };
    }, rodada);
  }));
}
await Deno.mkdir("resultados", { recursive: true });
await Deno.writeTextFile(`resultados/fluxos-${Date.now()}.json`, JSON.stringify({ linhas, saidas }, null, 1));
console.log("\nRESUMO (média em s, só fluxos que deram certo)");
for (const f of [...new Set(linhas.map((l) => l.fluxo))]) {
  const m = (v: string) => {
    const x = linhas.filter((l) => l.fluxo === f && l.versao === v);
    const ok = x.filter((l) => l.ok);
    return `${ok.length ? seg((ok.reduce((a, l) => a + l.s, 0) / ok.length) * 1000) : "-"} s (${ok.length}/${x.length} ok)`;
  };
  console.log(`${f.padEnd(24)} antes ${m("antes").padEnd(18)} depois ${m("depois")}`);
}
