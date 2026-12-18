/* Revisô · rastreamento da página de vendas (somente landing pública; nunca carregado em /app/).
   1. Captura e preserva UTMs e fbclid na sessão.
   2. Carimba todos os botões de compra (pay.wiapy.com) cooperando com o script da Deu ROI (window.drutm)
      e garantindo passagem de utm_*, fbclid, fbclick (_fbc) e fbp (_fbp) até o checkout da Wiapy.
   3. Dispara ViewContent ao visualizar os planos e InitiateCheckout ao clicar em qualquer botão de compra. */

const CHAVE_STORAGE = 'reviso_origem_v1';
const PARAMS_ORIGEM = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'fbclid', 'src', 'sck'];
const PLANOS_PADRAO = {
  '6b1d9717c72f7a6448711fb2': { nome: 'Revisô Essencial', valor: 24.9 },
  '6b1d993ab341cf9c6b3467d0': { nome: 'Revisô Pro', valor: 34.9 },
};

function lerCookie(nome) {
  try {
    const m = document.cookie.match(new RegExp('(?:^|; )' + nome.replace(/[.$?*|{}()[\]\\/+^]/g, '\\$&') + '=([^;]*)'));
    return m ? decodeURIComponent(m[1]) : '';
  } catch {
    return '';
  }
}

function coletarOrigem() {
  let salvo = {};
  try {
    salvo = JSON.parse(sessionStorage.getItem(CHAVE_STORAGE) || '{}') || {};
  } catch {
    salvo = {};
  }
  const atual = new URLSearchParams(location.search);
  let mudou = false;
  for (const k of PARAMS_ORIGEM) {
    const v = atual.get(k);
    if (v) {
      salvo[k] = v;
      mudou = true;
    }
  }
  if (mudou) {
    try {
      sessionStorage.setItem(CHAVE_STORAGE, JSON.stringify(salvo));
    } catch {}
  }
  return salvo;
}

function obterFbc(origem) {
  const cookieFbc = lerCookie('_fbc');
  if (cookieFbc) return cookieFbc;
  if (origem.fbclid) return `fb.1.${Date.now()}.${origem.fbclid}`;
  return '';
}

export function carimbarUrlCheckout(urlOriginal, origem) {
  let url = urlOriginal;
  try {
    if (window.drutm && typeof window.drutm.stamp === 'function') {
      url = window.drutm.stamp(url);
    }
  } catch {}
  try {
    const u = new URL(url, location.origin);
    for (const k of PARAMS_ORIGEM) {
      if (origem[k] && !u.searchParams.has(k)) {
        u.searchParams.set(k, origem[k]);
      }
    }
    const fbc = obterFbc(origem);
    if (fbc && !u.searchParams.has('fbclick')) {
      u.searchParams.set('fbclick', fbc);
    }
    const fbp = lerCookie('_fbp');
    if (fbp && !u.searchParams.has('fbp')) {
      u.searchParams.set('fbp', fbp);
    }
    return u.toString();
  } catch {
    return url;
  }
}

function dadosPlano(link) {
  const idAttr = link.dataset.checkoutId || '';
  const m = (link.getAttribute('href') || '').match(/pay\.wiapy\.com\/([a-zA-Z0-9]+)/);
  const id = idAttr || (m ? m[1] : 'checkout');
  const padrao = PLANOS_PADRAO[id] || { nome: 'Revisô', valor: 34.9 };
  const valor = Number(link.dataset.checkoutValor) || padrao.valor;
  const nome = link.dataset.checkoutPlano || padrao.nome;
  return { id, nome, valor };
}

function dispararMeta(evento, payload) {
  try {
    if (typeof window.fbq === 'function') {
      window.fbq('track', evento, payload);
    }
  } catch {}
}

export function ligarRastreamento() {
  const origem = coletarOrigem();
  const botoes = Array.from(document.querySelectorAll('a[href*="pay.wiapy.com"]'));

  const atualizarTodos = () => {
    const o = coletarOrigem();
    botoes.forEach((a) => {
      if (!a.dataset.hrefBase) a.dataset.hrefBase = a.getAttribute('href') || '';
      a.setAttribute('href', carimbarUrlCheckout(a.dataset.hrefBase, o));
    });
  };

  atualizarTodos();
  // Atualiza novamente após carregamento assíncrono do Meta Pixel (_fbp) e Deu ROI (window.drutm)
  setTimeout(atualizarTodos, 1200);
  setTimeout(atualizarTodos, 3000);

  // ViewContent quando a seção de planos entra na tela (1 vez por sessão de página)
  let viuPlanos = false;
  const planos = document.getElementById('planos');
  const marcarPlanos = () => {
    if (viuPlanos) return;
    viuPlanos = true;
    dispararMeta('ViewContent', {
      content_name: 'Revisô · Planos',
      content_type: 'product_group',
      currency: 'BRL',
      value: 34.9,
    });
  };
  if (location.hash === '#planos') {
    marcarPlanos();
  } else if (planos && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(
      (es) => {
        if (es.some((e) => e.isIntersecting)) {
          marcarPlanos();
          io.disconnect();
        }
      },
      { threshold: 0.25 },
    );
    io.observe(planos);
  }

  // Carimbo final + evento InitiateCheckout no clique de qualquer botão de compra
  botoes.forEach((a) => {
    const preparar = () => {
      const o = coletarOrigem();
      if (!a.dataset.hrefBase) a.dataset.hrefBase = a.getAttribute('href') || '';
      a.setAttribute('href', carimbarUrlCheckout(a.dataset.hrefBase, o));
    };
    a.addEventListener('pointerdown', preparar, { passive: true });
    a.addEventListener('click', () => {
      preparar();
      const { id, nome, valor } = dadosPlano(a);
      dispararMeta('InitiateCheckout', {
        content_name: nome,
        content_ids: [id],
        content_type: 'product',
        currency: 'BRL',
        value: valor,
        num_items: 1,
      });
    });
  });
}
