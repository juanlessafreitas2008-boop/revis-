// Testa as peças novas do app isoladas (tiradas do próprio public/app/index.html)
import { readFileSync } from "node:fs";
const html = readFileSync(process.argv[2], "utf8").replace(/\r\n/g, "\n");
const pega = (re) => { const m = html.match(re); if (!m) throw new Error("não achei " + re); return m[0]; };
const codigo = [
  pega(/const ESPERA_IA = [^;]+;/),
  pega(/const CONFIRA =\s*'[^']+';/),
  pega(/const limparQuestoes = \(qs\) =>[\s\S]*?\);\n/),
].join("\n");
const { ESPERA_IA, CONFIRA, limparQuestoes } = new Function(codigo + "; return { ESPERA_IA, CONFIRA, limparQuestoes };")();
let falhas = 0;
const ok = (c, m) => { console.log((c ? "ok   " : "FALHA") + " " + m); if (!c) falhas++; };
const r = limparQuestoes([
  { enunciado: "a", alternativas: ["1", "2", "3", "4"], correta: 7 },
  { enunciado: "" },
  null,
  { enunciado: "b", alternativas: ["x", "y", "z", "w"], correta: 2 },
  { enunciado: "c", tipo: "aberta", resposta: "r" },
]);
ok(r.length === 3, "tira questão vazia/nula");
ok(r[0].tipo === "aberta" && r[0].alternativas === undefined, "gabarito fora das alternativas vira aberta");
ok(r[1].correta === 2 && r[1].alternativas.length === 4, "múltipla escolha certa fica igual");
ok(limparQuestoes(undefined).length === 0, "aguenta lista vazia");
ok(ESPERA_IA.rapido < ESPERA_IA.caprichado, "barra: caprichado espera mais que rápido");
ok(/correta/.test(CONFIRA) && /BNCC/.test(CONFIRA), "conferência pede gabarito e BNCC");
// os 3 pedidos que geram perguntas levam a conferência; ler a foto vai no rápido; 2ª passada só com chave própria
ok((html.match(/\$\{CONFIRA\}/g) || []).length === 3, "CONFIRA em transformar, ferias e prof");
ok(/raciocinio: S\.cfg && S\.cfg\.raciocinio === "caprichado" \? "caprichado" : "rapido"/.test(html), "ia.ler forçado no rápido");
ok(!/if \(iaReal\(\)\) r = await revisar/.test(html), "modo família não faz mais a 2ª chamada na nuvem");
ok((html.match(/if \(S\.cfg\.key\) (r|d) = await revisar/g) || []).length === 2, "revisar só com chave própria (família e professor)");
console.log(falhas ? `${falhas} falha(s)` : "tudo certo");
process.exit(falhas ? 1 : 0);
