// Sobe a função ia (antes.ts ou a nova) numa porta local, com Supabase simulado.
// Uso: deno run -A rodar.ts <arquivo da função> <porta>
// KEYFILE = arquivo com a chave do Gemini (a chave nunca é impressa). Ela é repetida em GEMINI_KEY_1..7
// para imitar as 7 chaves de produção (o modelo lotado responde igual para qualquer chave).
// SIMULAR (opcional) = JSON { "<modelo>": { "tipo": "503" | "trava" | "ok", "ms": n } } para simular o Gemini.
const [arquivo, porta] = Deno.args;
const keyfile = Deno.env.get("KEYFILE");
const chave = keyfile ? (await Deno.readTextFile(keyfile)).trim() : "chave-falsa";
for (let i = 1; i <= 7; i++) Deno.env.set(`GEMINI_KEY_${i}`, chave);
Deno.env.set("SUPABASE_URL", "http://supabase-simulado");
Deno.env.set("SUPABASE_ANON_KEY", "anon");
Deno.env.set("SUPABASE_SERVICE_ROLE_KEY", "service");

const sim = JSON.parse(Deno.env.get("SIMULAR") || "{}") as Record<string, { tipo: string; ms?: number }>;
const original = globalThis.fetch;
// limite de parede de uma Edge Function no Supabase (150 s no plano grátis)
const PAREDE = Number(Deno.env.get("PAREDE_MS") || 150_000);
const esperar = (ms: number, sinal?: AbortSignal | null) =>
  new Promise<void>((ok, er) => {
    const t = setTimeout(ok, ms);
    sinal?.addEventListener("abort", () => {
      clearTimeout(t);
      er(new DOMException("abortado", "AbortError"));
    });
  });
export const log: string[] = [];
globalThis.fetch = (async (url: string | URL | Request, init?: RequestInit) => {
  const u = String(url);
  const modelo = u.match(/models\/([^:]+):/)?.[1];
  const c = modelo ? sim[modelo] : undefined;
  if (!c) return original(url, init);
  if (c.tipo === "trava") {
    await esperar(PAREDE, init?.signal);
    throw new Error("parede");
  }
  await esperar(c.ms || 1000, init?.signal);
  // "semminimal": imita o 3.7/3.8, que recusa thinkingLevel minimal com 400
  if (c.tipo === "semminimal" && /"minimal"/.test(String(init?.body)))
    return new Response(JSON.stringify({ error: { code: 400, status: "INVALID_ARGUMENT", message: "Thinking level MINIMAL is not supported for this model." } }), { status: 400 });
  if (c.tipo === "503")
    return new Response(JSON.stringify({ error: { code: 503, status: "UNAVAILABLE", message: "high demand" } }), { status: 503 });
  return new Response(JSON.stringify({ candidates: [{ content: { parts: [{ text: '{"questoes":[{"enunciado":"ok"}]}' }] } }] }), {
    status: 200,
  });
}) as typeof fetch;

const serveOriginal = Deno.serve.bind(Deno);
Object.defineProperty(Deno, "serve", {
  value: (h: Deno.ServeHandler) => serveOriginal({ port: Number(porta), onListen: () => console.log(`pronto ${porta}`) }, h),
});
await import(new URL(arquivo, `file:///${Deno.cwd().replaceAll("\\", "/")}/`).href);
