// Revisô · aviso de compra da Wiapy (webhook)
// A Wiapy faz POST com a venda em JSON e manda o token cadastrado no cabeçalho `authorization`.
// O token é obrigatório. Ele é APRENDIDO no primeiro aviso: a função guarda só o resumo SHA-256
// em config_privada (chave 'wiapy_token_sha256') e, dali em diante, recusa avisos sem o mesmo token.
// Para trocar o token: apague essa linha da tabela config_privada e mande um TESTAR na Wiapy com o novo.
// (Se existir o segredo WIAPY_TOKEN, ele vale no lugar do aprendido.)
// Publicada com verify_jwt = false (a Wiapy não manda login do Supabase; quem protege é o token).
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "jsr:@supabase/supabase-js@2";

const json = (status: number, corpo: unknown) =>
  new Response(JSON.stringify(corpo), { status, headers: { "Content-Type": "application/json" } });

// compara sem vazar tempo
function iguais(a: string, b: string) {
  if (!a || !b || a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

async function sha256(t: string) {
  const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t));
  return [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
}

const STATUS_VALIDOS = ["paid", "refunded", "chargedback"];

Deno.serve(async (req) => {
  if (req.method !== "POST") return json(405, { erro: "metodo" });
  const recebido = (req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "").trim();
  if (recebido.length < 12) return json(401, { erro: "token", mensagem: "Cadastre um token (12+ caracteres) na integração da Wiapy." });
  const admin = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
  const fixo = (Deno.env.get("WIAPY_TOKEN") || "").trim();
  if (fixo) {
    if (!iguais(recebido, fixo)) return json(401, { erro: "token" });
  } else {
    const h = await sha256(recebido);
    const { data: cfg } = await admin.from("config_privada").select("valor").eq("chave", "wiapy_token_sha256").maybeSingle();
    if (!cfg) {
      const { error } = await admin.from("config_privada").insert({ chave: "wiapy_token_sha256", valor: h });
      if (error) return json(500, { erro: "banco" });
      console.log("token da Wiapy aprendido");
    } else if (!iguais(h, cfg.valor)) return json(401, { erro: "token" });
  }

  let v: any;
  try {
    v = await req.json();
  } catch {
    return json(400, { erro: "json" });
  }
  // a Wiapy às vezes embrulha a venda em { data: {...} }
  if (v && v.data && !v.payment && !v.customer) v = v.data;

  const status = String(v?.payment?.status || "");
  // pendente, cartão recusado e carrinho abandonado: só confirma o recebimento
  if (!STATUS_VALIDOS.includes(status)) return json(200, { ok: true, ignorado: status || "sem_status" });

  const email = String(v?.customer?.email || "").trim().toLowerCase();
  const pagamento = String(v?.payment?.id || "");
  if (!email || !pagamento) return json(400, { erro: "faltam_dados" });

  const produtos: any[] = Array.isArray(v?.products) ? v.products : [];
  // pacotes extras do professor (produto próprio ou orderbump): Planejamento, Avaliações e Datas
  const ePacote = (p: any) => /planejamento|avalia[çc][õo]es|datas comemorativas/i.test(String(p?.title || ""));
  // sem lista de produtos: vale o próprio checkout
  if (!produtos.length && v?.checkout) produtos.push({ id: v.checkout.id, title: v.checkout.title, price: v?.payment?.amount });
  const pacotes = produtos.filter(ePacote);
  const planos = produtos.filter((p) => !ePacote(p));
  const extras: unknown[] = [];
  for (const p of pacotes) {
    const { data: r, error: e } = await admin.rpc("registrar_pacote", {
      p_payment: pagamento,
      p_email: email,
      p_produto_id: String(p.id || ""),
      p_produto: String(p.title || ""),
      p_status: status,
      p_valor: Number(p?.price ?? p?.amount) || null,
    });
    if (e) {
      console.error("registrar_pacote:", e.message);
      return json(500, { erro: "banco" }); // a Wiapy tenta de novo
    }
    extras.push(r);
  }
  // compra só de pacote: não mexe no plano nem nas vagas
  if (!planos.length && pacotes.length) return json(200, { ok: true, pacotes: extras });

  // se vierem vários (produto + orderbump), registra o principal; o plano Pro vence se houver
  const pro = planos.find((p) => /\bpro\b/i.test(String(p?.title || "")));
  const principal = pro || planos[0] || {};

  const { data, error } = await admin.rpc("registrar_compra", {
    p_payment: pagamento,
    p_email: email,
    p_nome: String(v?.customer?.name || "").slice(0, 120),
    p_produto_id: String(principal.id || v?.checkout?.id || ""),
    p_produto: String(principal.title || v?.checkout?.title || ""),
    p_status: status,
    p_valor: Number(v?.payment?.amount) || null,
  });
  if (error) {
    console.error("registrar_compra:", error.message);
    return json(500, { erro: "banco" }); // a Wiapy tenta de novo
  }
  return json(200, { ok: true, ...data, pacotes: extras });
});
