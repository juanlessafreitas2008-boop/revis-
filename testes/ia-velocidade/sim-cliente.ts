// Uma chamada simples para a função antes (8201) e depois (8202), ao mesmo tempo; mede o tempo de cada uma.
const corte = Number(Deno.env.get("CORTE_MS") || 155_000);
async function um(porta: number) {
  const ini = Date.now();
  try {
    const r = await fetch(`http://localhost:${porta}`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: "Bearer teste" },
      body: JSON.stringify({ prompt: "teste", raciocinio: "rapido" }),
      signal: AbortSignal.timeout(corte),
    });
    const j = await r.json().catch(() => ({}));
    return `${((Date.now() - ini) / 1000).toFixed(1)} s · HTTP ${r.status} ${j.modelo || j.erro || ""}`;
  } catch {
    return `>= ${(corte / 1000).toFixed(0)} s · sem resposta (o Supabase corta a função em 150 s)`;
  }
}
const [a, d] = await Promise.all([um(8201), um(8202)]);
console.log(`${Deno.args[0]} | antes: ${a} | depois: ${d}`);
