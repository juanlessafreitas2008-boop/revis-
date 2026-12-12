/* O palco do hero, a cada quadro:
   1) parallax do cursor: cada .camada se desloca ao contrário do mouse, até 26 px × 14 px vezes data-prof (só com mouse);
   2) saída pela rolagem: progresso p de 0 a 1 nos 100svh em que o palco fica preso; cada camada sobe p × data-saida × altura
      e cresce/encolhe com data-escala; a ilha some na névoa; o muro de nuvens sobe e cobre tudo; o véu fecha em creme.
   Só transform e opacity por quadro. Os momentos da saída estão na tabela SAIDA. */
const CURSOR = { x: 26, y: 14 };
export const SAIDA = {
  texto: [0.02, 0.3],   // nome, parágrafo e botão somem
  textoSobe: 0.62,      // quanto o texto sobe (em alturas da tela)
  hud: [0, 0.22],
  sombra: [0.02, 0.3],
  ilha: [0.28, 0.58],   // a ilha some na névoa
  veu: [0.5, 0.9],      // o véu creme fecha a tela
  navFecho: 0.82,       // a nav vira tinta quase cheia
  muro: [1.16, 1.62],   // de onde o muro parte e quanto sobe
};
const limitar = (v, min = 0, max = 1) => Math.min(max, Math.max(min, v));
const suave = (a, b, v) => { const t = limitar((v - a) / (b - a)); return t * t * (3 - 2 * t); }; // smoothstep

export function ligarPalco({ hero, palco, nav, reduzido }) {
  if (reduzido) return null;
  const camadas = [...palco.querySelectorAll('.camada[data-camada]')]
    .filter((el) => el.dataset.camada !== 'muro')
    .map((el) => ({
      el,
      prof: Number(el.dataset.prof) || 0,
      saida: Number(el.dataset.saida) || 0,
      escala: Number(el.dataset.escala) || 0,
      ilha: el.dataset.camada === 'ilha',
    }));
  const muro = palco.querySelector('[data-camada="muro"]');
  const texto = palco.querySelector('.texto');
  const huds = palco.querySelectorAll('.hud');
  const veu = palco.querySelector('.veu');
  const sombra = palco.querySelector('.sombra');
  const alvoCursor = { x: 0, y: 0 };
  const cursor = { x: 0, y: 0 };      // suavizado
  let progresso = 0;                  // suavizado
  let altura = palco.clientHeight;
  let ultimaChave = '';

  // o laço de quadros só roda enquanto algo se mexe (rolagem, mouse, redimensionar); parado, ele dorme
  let rodando = false;
  let visivel = true;
  function acordar() {
    if (rodando) return;
    rodando = true;
    antes = performance.now();
    requestAnimationFrame(quadro);
  }
  addEventListener('pointermove', (e) => {
    if (e.pointerType !== 'mouse') return;
    alvoCursor.x = (e.clientX / innerWidth) * 2 - 1;
    alvoCursor.y = (e.clientY / innerHeight) * 2 - 1;
    if (visivel) acordar();
  }, { passive: true });
  document.documentElement.addEventListener('pointerleave', () => { alvoCursor.x = 0; alvoCursor.y = 0; acordar(); });
  addEventListener('resize', () => { altura = palco.clientHeight; acordar(); });
  addEventListener('scroll', acordar, { passive: true });

  const progressoRolagem = () => { const curso = hero.offsetHeight - innerHeight; return curso > 0 ? limitar(scrollY / curso) : 0; };
  // fora da tela, deriva das nuvens e flutuação da ilha pausam (classe palco--parado no CSS)
  new IntersectionObserver(([e]) => {
    visivel = e.isIntersecting;
    palco.classList.toggle('palco--parado', !visivel);
    if (visivel) acordar();
  }).observe(palco);

  let antes = performance.now();
  function quadro(agora) {
    const dt = Math.min(0.05, (agora - antes) / 1000);
    antes = agora;
    const kCursor = 1 - 0.945 ** (dt * 60);
    const kRolagem = 1 - 0.84 ** (dt * 60);
    cursor.x += (alvoCursor.x - cursor.x) * kCursor;
    cursor.y += (alvoCursor.y - cursor.y) * kCursor;
    const alvo = progressoRolagem();
    progresso += (alvo - progresso) * kRolagem;
    if (Math.abs(alvo - progresso) < 4e-4) progresso = alvo;
    const chave = `${cursor.x.toFixed(4)}|${cursor.y.toFixed(4)}|${progresso.toFixed(4)}|${altura}`;
    if (chave !== ultimaChave) { ultimaChave = chave; aplicar(); } // só mexe no DOM quando algo muda
    const parado = progresso === alvo &&
      Math.abs(alvoCursor.x - cursor.x) < 2e-4 && Math.abs(alvoCursor.y - cursor.y) < 2e-4;
    if (parado) { rodando = false; return; } // nada se mexe: dorme até o próximo evento
    requestAnimationFrame(quadro);
  }

  function aplicar() {
    const p = progresso;
    const opVeu = suave(...SAIDA.veu, p);
    const veuCheio = opVeu > 0.995;
    // na saída, as nuvens param de derivar (menos coisa para recompor a cada quadro enquanto tudo sobe)
    palco.classList.toggle('palco--saindo', p > 0.02);
    for (const c of camadas) {
      const x = -cursor.x * CURSOR.x * c.prof;
      const y = -cursor.y * CURSOR.y * c.prof - p * c.saida * altura;
      const s = 1 + p * c.escala;
      c.el.style.transform = `translate3d(${x.toFixed(2)}px, ${y.toFixed(2)}px, 0) scale(${s.toFixed(4)})`;
      if (c.ilha) {
        const op = 1 - suave(...SAIDA.ilha, p);
        c.el.style.opacity = op.toFixed(3);
        c.el.style.visibility = op < 0.002 ? 'hidden' : ''; // sumiu: não compõe mais
      }
      // véu creme já cobre tudo: camadas de trás param de ser desenhadas
      if (!c.ilha) c.el.style.visibility = veuCheio ? 'hidden' : '';
    }
    if (muro) {
      const y = (SAIDA.muro[0] - SAIDA.muro[1] * p) * altura;
      muro.style.visibility = y >= altura ? 'hidden' : ''; // ainda abaixo da tela: não compõe
      muro.style.transform = `translate3d(${(-cursor.x * CURSOR.x * 1.3).toFixed(2)}px, ${y.toFixed(2)}px, 0)`;
    }
    if (veu) {
      veu.style.opacity = opVeu.toFixed(3);
      veu.style.visibility = opVeu < 0.002 ? 'hidden' : '';
    }
    if (sombra) sombra.style.opacity = (1 - suave(...SAIDA.sombra, p)).toFixed(3);
    if (texto) {
      texto.style.transform = `translate3d(0, ${(-p * SAIDA.textoSobe * altura).toFixed(2)}px, 0)`;
      texto.style.opacity = (1 - suave(...SAIDA.texto, p)).toFixed(3);
      texto.style.visibility = p > SAIDA.texto[1] + 0.02 ? 'hidden' : '';
    }
    const opHud = (1 - suave(...SAIDA.hud, p)).toFixed(3);
    huds.forEach((h) => (h.style.opacity = opHud));
    nav?.classList.toggle('nav--fecho', p > SAIDA.navFecho);
  }

  acordar();
  return { progresso: () => progresso };
}
