// Revisô · função da IA (Gemini) com rodízio de chaves
// As chaves ficam só aqui no servidor, como segredos: GEMINI_KEY_1 ... GEMINI_KEY_10 (hoje há 7)
//
// Velocidade (dez/2026):
// - cada tentativa tem tempo máximo (antes um pedido podia ficar pendurado até o limite do Supabase);
// - modelo fora do ar (503/500/404/tempo esgotado) pula direto para o próximo modelo,
//   em vez de repetir o mesmo modelo nas 7 chaves; chave com problema (429/401/403) troca só a chave;
// - corrida escalonada: se o modelo da vez demora, o próximo começa junto e vale quem responder primeiro;
// - modelo que acabou de falhar fica "de castigo" por alguns segundos e vai para o fim da fila;
// - consultas ao banco em paralelo e contagem de uso depois da resposta (EdgeRuntime.waitUntil).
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
// ordem dos modelos; dá para trocar sem mexer no código com o segredo GEMINI_MODELOS (lista separada por vírgula)
const MODELOS_PADRAO = ["gemini-3.5-flash", "gemini-3-flash-preview", "gemini-3.5-flash-lite"];
// tempos em milissegundos
const TEMPO = {
  rapido: { tentativa: 20_000, corrida: 9_000, total: 50_000 },
  caprichado: { tentativa: 40_000, corrida: 20_000, total: 80_000 },
};
const CASTIGO: Record<string, number> = { "503": 60_000, "500": 20_000, "404": 600_000, tempo: 60_000, rede: 20_000 };
// memória da instância (dura enquanto a função estiver "quente")
const frio = new Map<string, number>();
// modelos que não aceitam thinkingLevel "minimal" (3.7 e 3.8 respondem 400): passam a usar "low"
const semMinimal = new Set<string>();

function modelos(): string[] {
  const env = (Deno.env.get("GEMINI_MODELOS") || "").split(/[,\s]+/).filter(Boolean);
  const base = env.length ? env : MODELOS_PADRAO;
  const agora = Date.now();
  const quentes = base.filter((m) => (frio.get(m) || 0) <= agora);
  const castigados = base.filter((m) => (frio.get(m) || 0) > agora);
  return [...quentes, ...castigados];
}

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

// roda depois de responder, quando o Edge Runtime deixa; senão espera aqui mesmo
function depois(p: Promise<unknown>) {
  const er = (globalThis as { EdgeRuntime?: { waitUntil?: (p: Promise<unknown>) => void } }).EdgeRuntime;
  if (er?.waitUntil) er.waitUntil(p.catch((e) => console.error("depois:", e)));
  else return p.catch((e) => console.error("depois:", e));
}

type Resultado =
  | { ok: true; resultado: unknown; modelo: string; chave: number }
  | { ok: false; tipo: "chave" | "repetir" | "modelo" | "formato" | "pedido"; motivo: string; mensagem?: string };

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return resp(405, { erro: "metodo" });
  const t0 = Date.now();

  const URL = Deno.env.get("SUPABASE_URL")!;
  const auth = req.headers.get("Authorization") || "";
  const usuario = createClient(URL, Deno.env.get("SUPABASE_ANON_KEY")!, { global: { headers: { Authorization: auth } } });
  const admin = createClient(URL, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);

  // login, corpo do pedido e rodízio ao mesmo tempo
  const [{ data: u }, corpo, { data: rod }] = await Promise.all([
    usuario.auth.getUser(),
    req.json().catch(() => null) as Promise<{ prompt?: string; imgs?: { mime: string; b64: string }[]; raciocinio?: string } | null>,
    admin.from("ia_rodizio").select("proxima").eq("id", 1).maybeSingle(),
  ]);
  if (!u?.user) return resp(401, { erro: "entrar", mensagem: "Entre na sua conta para usar a IA." });
  if (!corpo) return resp(400, { erro: "pedido" });

  const prompt = String(corpo.prompt || "");
  const imgs = Array.isArray(corpo.imgs) ? corpo.imgs.slice(0, 6) : [];
  // "rapido" = pensamento mínimo; "caprichado" = pensamento baixo (low): confere melhor o gabarito sem pensar sem limite
  const caprichado = corpo.raciocinio === "caprichado";
  if (!prompt || prompt.length > 60000) return resp(400, { erro: "pedido", mensagem: "Pedido vazio ou grande demais." });
  if (imgs.some((i) => !/^image\//.test(i?.mime || "") || String(i?.b64 || "").length > 8_000_000))
    return resp(400, { erro: "imagem", mensagem: "Foto inválida ou grande demais." });

  // plano e limite da semana (as duas consultas juntas)
  const sem = semana();
  const [{ data: ass }, { data: uso }] = await Promise.all([
    admin.from("assinaturas").select("plano, ativo").eq("user_id", u.user.id).maybeSingle(),
    admin.from("uso_ia").select("chamadas").eq("user_id", u.user.id).eq("semana", sem).maybeSingle(),
  ]);
  if (!ass?.ativo)
    return resp(402, { erro: "sem_plano", mensagem: "Seu acesso ainda não foi liberado. Se você já comprou, vá em Configurações → Adicionar e-mail da compra." });
  const plano = ass?.plano === "pro" ? "pro" : "essencial";
  if ((uso?.chamadas || 0) >= LIMITE[plano])
    return resp(429, { erro: "limite", mensagem: "Você chegou ao limite desta semana. No Pro as gerações não têm limite." });

  const ks = chaves();
  if (!ks.length) return resp(503, { erro: "sem_chaves", mensagem: "A IA ainda não foi ligada (faltam as chaves)." });
  const tempo = caprichado ? TEMPO.caprichado : TEMPO.rapido;
  const tBanco = Date.now() - t0;

  const conteudo = (modelo: string) => ({
    contents: [{ parts: [{ text: prompt }, ...imgs.map((i) => ({ inline_data: { mime_type: i.mime, data: i.b64 } }))] }],
    generationConfig: {
      responseMimeType: "application/json",
      temperature: 0.7,
      ...(/lite/.test(modelo) ? {} : { thinkingConfig: { thinkingLevel: caprichado || semMinimal.has(modelo) ? "low" : "minimal" } }),
    },
  });

  // uma tentativa: um modelo com uma chave, com tempo máximo
  const abertos = new Set<AbortController>();
  async function chamar(modelo: string, i: number): Promise<Resultado> {
    const ctl = new AbortController();
    abertos.add(ctl);
    const relogio = setTimeout(() => ctl.abort("tempo"), tempo.tentativa);
    try {
      const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${modelo}:generateContent`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "x-goog-api-key": ks[i] },
        body: JSON.stringify(conteudo(modelo)),
        signal: ctl.signal,
      });
      const j = await r.json().catch(() => ({}));
      if (r.ok) {
        const texto = (j.candidates?.[0]?.content?.parts || []).map((p: { text?: string }) => p.text || "").join("");
        try {
          return { ok: true, resultado: JSON.parse(texto), modelo, chave: i };
        } catch {
          return { ok: false, tipo: "formato", motivo: `${modelo} chave ${i + 1}: resposta fora do formato` };
        }
      }
      const motivo = `${modelo} chave ${i + 1}: ${r.status} ${j?.error?.status || ""}`;
      const bruto = JSON.stringify(j);
      // chave inválida, sem permissão ou sem cota: troca só a chave
      if (r.status === 429 || r.status === 401 || r.status === 403 || /API_KEY|API key/i.test(bruto))
        return { ok: false, tipo: "chave", motivo };
      // modelo que não aceita o nível "minimal": guarda e tenta de novo com "low"
      if (r.status === 400 && /thinking ?level/i.test(bruto) && !semMinimal.has(modelo)) {
        semMinimal.add(modelo);
        return { ok: false, tipo: "repetir", motivo };
      }
      // erro do pedido em si: não adianta trocar de chave
      if (r.status === 400) return { ok: false, tipo: "pedido", motivo, mensagem: j?.error?.message || "A IA recusou o pedido." };
      // 503 (modelo lotado), 500, 404 (modelo não existe): o problema é do modelo, não da chave
      frio.set(modelo, Date.now() + (CASTIGO[String(r.status)] || CASTIGO["500"]));
      return { ok: false, tipo: "modelo", motivo };
    } catch (e) {
      const porTempo = ctl.signal.aborted && ctl.signal.reason === "tempo";
      if (ctl.signal.aborted && !porTempo) return { ok: false, tipo: "modelo", motivo: `${modelo}: cancelado` };
      frio.set(modelo, Date.now() + (porTempo ? CASTIGO.tempo : CASTIGO.rede));
      return { ok: false, tipo: "modelo", motivo: `${modelo} chave ${i + 1}: ${porTempo ? "tempo esgotado" : String(e).slice(0, 120)}` };
    } finally {
      clearTimeout(relogio);
      abertos.delete(ctl);
    }
  }

  // corrida escalonada entre modelos
  const fila = modelos();
  let proxChave = (rod?.proxima || 0) % ks.length;
  let ultimoErro = "";
  let recusa = "";
  const vencedor = await new Promise<Extract<Resultado, { ok: true }> | null>((fim) => {
    let acabou = false;
    let ativos = 0;
    let idx = 0;
    const terminar = (r: Extract<Resultado, { ok: true }> | null) => {
      if (acabou) return;
      acabou = true;
      clearTimeout(prazo);
      abertos.forEach((c) => c.abort("vencido"));
      fim(r);
    };
    const prazo = setTimeout(() => {
      ultimoErro ||= "prazo total esgotado";
      terminar(null);
    }, tempo.total);

    const lancar = () => {
      if (acabou) return;
      if (idx >= fila.length) {
        if (ativos === 0) terminar(null);
        return;
      }
      rodar(fila[idx++]);
    };

    const rodar = async (modelo: string) => {
      ativos++;
      let correu = false;
      const corrida = setTimeout(() => {
        correu = true;
        lancar();
      }, tempo.corrida);
      let formato = 0;
      for (let t = 0; t < ks.length && !acabou; t++) {
        const i = proxChave;
        proxChave = (proxChave + 1) % ks.length;
        const r = await chamar(modelo, i);
        if (acabou) break;
        if (r.ok) {
          terminar(r);
          break;
        }
        ultimoErro = r.motivo;
        if (r.tipo === "chave" || r.tipo === "repetir") continue;
        if (r.tipo === "formato" && ++formato < 2) continue;
        if (r.tipo === "pedido") recusa = r.mensagem || recusa;
        break;
      }
      clearTimeout(corrida);
      ativos--;
      if (acabou) return;
      // este modelo falhou: chama o próximo (se a corrida ainda não chamou) ou encerra se não sobrou ninguém
      if (!correu) lancar();
      else if (ativos === 0) lancar();
    };

    lancar();
  });

  if (vencedor) {
    const ms = Date.now() - t0;
    // rodízio e contagem de uso depois de responder
    const p = Promise.all([
      admin.from("ia_rodizio").update({ proxima: (vencedor.chave + 1) % ks.length, atualizado: new Date().toISOString() }).eq("id", 1),
      admin.rpc("contar_uso", { p_user: u.user.id, p_semana: sem }),
    ]);
    const esperando = depois(p);
    if (esperando) await esperando;
    console.log(`ia ok: ${vencedor.modelo} chave ${vencedor.chave + 1} em ${ms} ms (banco ${tBanco} ms, ${caprichado ? "caprichado" : "rapido"})`);
    return resp(200, {
      resultado: vencedor.resultado,
      chave: vencedor.chave + 1,
      modelo: vencedor.modelo,
      raciocinio: caprichado ? "caprichado" : "rapido",
      ms,
    });
  }
  if (recusa) return resp(400, { erro: "ia", mensagem: recusa });
  console.error("todas as tentativas falharam:", ultimoErro, `(${Date.now() - t0} ms)`);
  return resp(502, { erro: "ia_fora", mensagem: "A IA está ocupada agora. Tente de novo em alguns minutos." });
});
