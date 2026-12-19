// Confere a sintaxe de todos os <script> inline do app (public/app/index.html) com o próprio Node.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { tmpdir } from "node:os";
import { join } from "node:path";
const arq = process.argv[2];
const html = readFileSync(arq, "utf8");
const re = /<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)<\/script>/gi;
let m, n = 0, erros = 0;
const pasta = join(tmpdir(), "reviso-sintaxe");
mkdirSync(pasta, { recursive: true });
while ((m = re.exec(html))) {
  if (/type=["'](?!module|text\/javascript)/i.test(m[1])) continue;
  const f = `${pasta}/s${n++}.${/module/.test(m[1]) ? "mjs" : "js"}`;
  writeFileSync(f, m[2]);
  try { execFileSync(process.execPath, ["--check", f], { stdio: "pipe" }); }
  catch (e) { erros++; console.log(f, String(e.stderr).slice(0, 600)); }
}
console.log(`${n} scripts, ${erros} com erro`);
process.exit(erros ? 1 : 0);
