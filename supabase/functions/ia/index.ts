// Revisô · função da IA (Gemini) com rodízio de chaves
// As chaves ficam só aqui no servidor, como segredos: GEMINI_KEY_1 ... GEMINI_KEY_10 (hoje há 7)
// Quando uma chave falha (limite, inválida, fora do ar), tenta a próxima.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "jsr:@supabase/supabase-js@2";

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const resp = (status: number, corpo: unknown) =>
  new Response(JSON.stringify(corpo), { status, headers: { ...CORS, "Content-Type": "application/json" } });

// limite de chamadas à IA por semana (uma geração pode usar mais de uma chamada)
const LIMITE = { essencial: 300, pro: 3000 } as Record<string, number>;
const MODELOS = ["gemini-3.5-flash", "gemini-3-flash-preview", "gemini-3.5-flash-lite"]; // 3.5-flash em tudo; os outros só se as 7 chaves falharem no principal (2.5 foi desligado pelo Google em dez/2026)

function chaves(): string[] {
  const ks: string[] = [];
  for (let i = 1; i <= 10; i++) {
    const k = Deno.env.get(`GEMINI_KEY_${i}`);
    if (k && k.trim()) ks.push(k.trim());
  }
  const lista = Deno.env.get("GEMINI_KEYS");
  if (lista) lista.split(/[,\s]+/).filter(Boolean).forEach((k) => ks.includes(k) || ks.push(k));
  return ks;
}

// segunda-feira da semana, no horário do Brasil
function semana(): string {
  const agora = new Date(Date.now() - 3 * 3600 * 1000);
  const dia = (agora.getUTCDay() + 6) % 7;
  agora.setUTCDate(agora.getUTCDate() - dia);
  return agora.toISOString().slice(0, 10);
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return resp(405, { erro: "metodo" });

  const URL = Deno.env.get("SUPABASE_URL")!;
  const auth = req.headers.get("Authorization") || "";
  const usuario = createClient(URL, Deno.env.get("SUPABASE_ANON_KEY")!, { global: { headers: { Authorization: auth } } });
  const { data: u } = await usuario.auth.getUser();
  if (!u?.user) return resp(401, { erro: "entrar", mensagem: "Entre na sua conta para usar a IA." });
  const admin = createClient(URL, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);

  let corpo: { prompt?: string; imgs?: { mime: string; b64: string }[]; raciocinio?: string };
  try {
    corpo = await req.json();
  } catch {
    return resp(400, { erro: "pedido" });
  }
  const prompt = String(corpo.prompt || "");
  const imgs = Array.isArray(corpo.imgs) ? corpo.imgs.slice(0, 6) : [];
  // "rapido" = pensamento mínimo (~6 s); "caprichado" = pensamento padrão do modelo (~20 s, gabarito mais certeiro)
  const caprichado = corpo.raciocinio === "caprichado";
  if (!prompt || prompt.length > 60000) return resp(400, { erro: "pedido", mensagem: "Pedido vazio ou grande demais." });
  if (imgs.some((i) => !/^image\//.test(i?.mime || "") || String(i?.b64 || "").length > 8_000_000))
    return resp(400, { erro: "imagem", mensagem: "Foto inválida ou grande demais." });

  // plano e limite da semana
  const { data: ass } = await admin.from("assinaturas").select("plano, ativo").eq("user_id", u.user.id).maybeSingle();
  if (!ass?.ativo)
    return resp(402, { erro: "sem_plano", mensagem: "Seu acesso ainda não foi liberado. Se você já comprou, vá em Configurações → Adicionar e-mail da compra." });
  const plano = ass?.plano === "pro" ? "pro" : "essencial";
  const sem = semana();
  const { data: uso } = await admin.from("uso_ia").select("chamadas").eq("user_id", u.user.id).eq("semana", sem).maybeSingle();
  if ((uso?.chamadas || 0) >= LIMITE[plano])
    return resp(429, { erro: "limite", mensagem: "Você chegou ao limite desta semana. No Pro as gerações não têm limite." });

  const ks = chaves();
  if (!ks.length) return resp(503, { erro: "sem_chaves", mensagem: "A IA ainda não foi ligada (faltam as chaves)." });

  // rodízio: começa pela próxima chave da fila
  const { data: rod } = await admin.from("ia_rodizio").select("proxima").eq("id", 1).maybeSingle();
  const inicio = (rod?.proxima || 0) % ks.length;
  // pensamento mínimo no modo rápido: no teste de 12/12, o 3.5-flash caiu de ~19 s para ~6 s
  const conteudo = (modelo: string) => ({
    contents: [{ parts: [{ text: prompt }, ...imgs.map((i) => ({ inline_data: { mime_type: i.mime, data: i.b64 } }))] }],
    generationConfig: {
      responseMimeType: "application/json",
      temperature: 0.7,
      ...(caprichado || /lite/.test(modelo) ? {} : { thinkingConfig: { thinkingLevel: "minimal" } }),
    },
  });

  let ultimoErro = "";
  let recusa = "";
  for (const modelo of MODELOS) {
    for (let t = 0; t < ks.length; t++) {
      const i = (inicio + t) % ks.length;
      try {
        const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${modelo}:generateContent`, {
          method: "POST",
          headers: { "Content-Type": "application/json", "x-goog-api-key": ks[i] },
          body: JSON.stringify(conteudo(modelo)),
        });
        const j = await r.json().catch(() => ({}));
        if (r.ok) {
          const texto = (j.candidates?.[0]?.content?.parts || []).map((p: { text?: string }) => p.text || "").join("");
          let resultado;
          try {
            resultado = JSON.parse(texto);
          } catch {
            ultimoErro = "resposta fora do formato";
            continue; // tenta de novo com a próxima chave
          }
          await admin.from("ia_rodizio").update({ proxima: (i + 1) % ks.length, atualizado: new Date().toISOString() }).eq("id", 1);
          await admin.rpc("contar_uso", { p_user: u.user.id, p_semana: sem });
          return resp(200, { resultado, chave: i + 1, modelo, raciocinio: caprichado ? "caprichado" : "rapido" });
        }
        ultimoErro = `chave ${i + 1}: ${r.status} ${j?.error?.status || ""}`;
        // erro do pedido em si (não da chave): não adianta trocar de chave; tenta o próximo modelo
        if (r.status === 400 && !/API_KEY|API key/i.test(JSON.stringify(j))) {
          recusa = j?.error?.message || "A IA recusou o pedido.";
          break;
        }
      } catch (e) {
        ultimoErro = `chave ${i + 1}: ${String(e).slice(0, 120)}`;
      }
    }
  }
  if (recusa) return resp(400, { erro: "ia", mensagem: recusa });
  console.error("todas as chaves falharam:", ultimoErro);
  return resp(502, { erro: "ia_fora", mensagem: "A IA está ocupada agora. Tente de novo em alguns minutos." });
});
