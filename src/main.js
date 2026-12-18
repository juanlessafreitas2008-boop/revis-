/* Revisô · ordem de montagem do site:
   grão → nome em letras (e do tamanho que cabe) → ilha → nuvens → HUD → entrada armada → solta a trava da primeira pintura
   → liga o palco (cursor + saída) e a nav → toca a entrada quando ilha, nuvens e fontes estão prontas (no máximo 3 s).
   O CSS NÃO é importado aqui: vem por <link> no index.html (senão a página pinta crua por um instante no dev). */
import gsap from 'gsap';
import { criarGrao } from './motion/grao.js';
import { dividirEmLetras, ajustarNome } from './motion/letras.js';
import { prepararIlha } from './motion/ilha.js';
import { prepararNuvens } from './motion/nuvens.js';
import { criarHud } from './motion/hud.js';
import { armarEntrada } from './motion/entrada.js';
import { ligarPalco } from './motion/palco.js';
import { ligarNav } from './motion/nav.js';
import { ligarRastreamento } from './motion/rastreamento.js';

const reduzido = matchMedia('(prefers-reduced-motion: reduce)').matches;
const hero = document.querySelector('.hero');
const palco = hero?.querySelector('.palco');
const nav = document.querySelector('.nav');

criarGrao();

if (palco) {
  dividirEmLetras(palco.querySelector('.marca__linha'));
  const ajustar = ajustarNome(palco.querySelector('.marca'));
  document.fonts.ready.then(ajustar);
  const imagens = [prepararIlha(palco), ...prepararNuvens(palco).imagens()].filter(Boolean);
  const entrada = armarEntrada({
    gsap, palco, reduzido,
    hud: palco.querySelector('[data-hud]') ? criarHud(palco, gsap) : null,
  });
  ligarPalco({ hero, palco, nav, reduzido });
  const carregou = Promise.all(imagens.map((img) => img.decode().catch(() => {})));
  const limite = new Promise((ok) => setTimeout(ok, 3000));
  Promise.race([Promise.all([carregou, document.fonts.ready]), limite]).then(() => { ajustar(); entrada.tocar(); });
}

document.documentElement.classList.add('armada'); // solta a trava da primeira pintura (estilo crítico no <head>)
ligarNav(nav);
ligarRastreamento();

// nuvens da segunda parte: param quando a seção sai da tela (regra do site: deriva pausa fora da tela)
if ('IntersectionObserver' in window) {
  const io = new IntersectionObserver((es) => es.forEach((e) => e.target.classList.toggle('lp-ceu--parado', !e.isIntersecting)), { rootMargin: '100% 0px' } /* acorda as nuvens uma tela antes: a passagem do topo não precisa montar tudo de uma vez */);
  document.querySelectorAll('.lp-ceu').forEach((c) => { c.classList.add('lp-ceu--parado'); io.observe(c); });
}

// links internos (#como, #planos…) rolam suave
document.querySelectorAll('a[href^="#"]').forEach((a) =>
  a.addEventListener('click', (e) => {
    let alvo = null;
    try { alvo = document.querySelector(a.getAttribute('href')); } catch {}
    if (alvo) { e.preventDefault(); alvo.scrollIntoView({ behavior: reduzido ? 'auto' : 'smooth' }); }
  }),
);
