// Lista modelos e mede latência rápida (sem imprimir a chave)
import { readFileSync } from "node:fs";
const KEY = readFileSync(process.env.KEYFILE, "utf8").trim();
const H = { "Content-Type": "application/json", "x-goog-api-key": KEY };

const lst = await (await fetch("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200", { headers: H })).json();
const nomes = (lst.models || []).map((m) => m.name.replace("models/", "")).filter((n) => /flash|pro/.test(n) && /gemini-3/.test(n));
console.log("modelos:", nomes.join(", "));

const prompt = `Caderno de exercícios extras (modo caderno) 5º ano, Matemática, tema frações, 5 questões BNCC. Cada questão: {"enunciado":string,"tipo":"multipla"|"aberta","alternativas":[4 strings se multipla],"correta":0-3 se multipla,"resposta":string curta,"bncc":"código BNCC provável"}. Responda só JSON {"titulo":string,"questoes":[...]}`;
const alvos = (process.argv[2] || "gemini-3.5-flash,gemini-3-flash-preview,gemini-3.5-flash-lite,gemini-3.6-flash,gemini-3.7-flash,gemini-3.8-flash").split(",");
for (const m of alvos) {
  for (const think of ["minimal", "low", null]) {
    const t0 = Date.now();
    try {
      const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${m}:generateContent`, {
        method: "POST",
        headers: H,
        signal: AbortSignal.timeout(60000),
        body: JSON.stringify({
          contents: [{ parts: [{ text: prompt }] }],
          generationConfig: { responseMimeType: "application/json", temperature: 0.7, ...(think ? { thinkingConfig: { thinkingLevel: think } } : {}) },
        }),
      });
      const j = await r.json().catch(() => ({}));
      const s = ((Date.now() - t0) / 1000).toFixed(1);
      if (!r.ok) {
        console.log(`${m} think=${think}: HTTP ${r.status} ${j?.error?.status || ""} ${String(j?.error?.message || "").slice(0, 80)} (${s}s)`);
        continue;
      }
      const txt = (j.candidates?.[0]?.content?.parts || []).map((p) => p.text || "").join("");
      let ok = false, nq = 0;
      try { const o = JSON.parse(txt); ok = true; nq = (o.questoes || []).length; } catch {}
      const u = j.usageMetadata || {};
      console.log(`${m} think=${think}: ${s}s json=${ok} q=${nq} out=${u.candidatesTokenCount} thought=${u.thoughtsTokenCount || 0}`);
    } catch (e) {
      console.log(`${m} think=${think}: ERRO ${String(e).slice(0, 80)} (${((Date.now() - t0) / 1000).toFixed(1)}s)`);
    }
  }
}
