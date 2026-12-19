// Supabase simulado para testar a função ia no computador (sem tocar no banco de verdade).
// Cada consulta espera BANCO_MS (padrão 80 ms) para imitar a ida e volta ao banco.
const MS = Number(Deno.env.get("BANCO_MS") || 80);
const dorme = (ms: number) => new Promise((r) => setTimeout(r, ms));
const DADOS: Record<string, unknown> = {
  assinaturas: { plano: "pro", ativo: true },
  uso_ia: { chamadas: 0 },
  ia_rodizio: { proxima: 0 },
};
export const contador = { consultas: 0 };
function consulta(tabela: string) {
  // deno-lint-ignore no-explicit-any
  const b: any = {
    select: () => b,
    eq: () => b,
    update: () => b,
    maybeSingle: async () => {
      contador.consultas++;
      await dorme(MS);
      return { data: DADOS[tabela] ?? null };
    },
    then: (ok: (v: unknown) => unknown, er?: (e: unknown) => unknown) => {
      contador.consultas++;
      return dorme(MS).then(() => ok({ data: null }), er);
    },
  };
  return b;
}
export function createClient(..._a: unknown[]) {
  return {
    auth: {
      getUser: async () => {
        contador.consultas++;
        await dorme(MS);
        return { data: { user: { id: "usuario-teste" } } };
      },
    },
    from: (t: string) => consulta(t),
    rpc: async () => {
      contador.consultas++;
      await dorme(MS);
      return { data: null };
    },
  };
}
