/* Entrada em camadas (GSAP), ~4 s depois que a ilha, as nuvens e as fontes carregam.
   Cada linha da tabela ENTRADA: [seletor, estado de partida, estado de chegada, momento (s)].
   Peça que não existe no HTML é pulada. autoAlpha = opacidade + visibilidade. */
const camada = (nome) => `[data-camada="${nome}"] > .camada__in`;

export const ENTRADA = [
  [camada('ceu'),       {},                     { autoAlpha: 1, duration: 1.4, ease: 'power2.inOut' }, 0],
  [camada('fundo'),     { y: 40 },              { autoAlpha: 1, y: 0, duration: 2.2 }, 0.3],
  [camada('horizonte'), { y: 70 },              { autoAlpha: 1, y: 0, duration: 2.2 }, 0.45],
  [camada('ilha'),      { y: (alturaPalco) => alturaPalco * 0.2, scale: 0.94 }, { autoAlpha: 1, y: 0, scale: 1, duration: 2.8, ease: 'power3.out' }, 0.6],
  [camada('frente'),    { y: 130 },             { autoAlpha: 1, y: 0, duration: 2.4 }, 0.8],
  ['.sombra-in',        {},                     { autoAlpha: 1, duration: 1.6, ease: 'power1.out' }, 0.9],
  ['.marca__letra',     { yPercent: 115, visibility: 'hidden' }, { yPercent: 0, duration: 1.4, stagger: 0.065 }, 1.15], // nome letra a letra
  ['.marca__sol',       { scale: 0, rotate: -140 }, { scale: 1, rotate: 0, duration: 1.6 }, 1.55],                     // a Nuvi ao lado do nome
  ['.linha > span',     { yPercent: 115, visibility: 'hidden' }, { yPercent: 0, duration: 1.2, stagger: 0.09 }, 1.4],  // parágrafo linha a linha
  ['.chamada__botao',   { y: 18 },              { autoAlpha: 1, y: 0, duration: 1.1 }, 1.7],
  ['.nav__in',          { y: -16 },             { autoAlpha: 1, y: 0, duration: 1.2 }, 1.3],
  ['.hud p',            {},                     { autoAlpha: 1, duration: 0.6, stagger: 0.12, ease: 'power1.out' }, 1.3],
  ['.dica',             {},                     { autoAlpha: 0.85, duration: 1.2, ease: 'power1.out' }, 2.3],
];
const HUD_CONTA = { em: 1.3, dura: 1.9 }; // quando o HUD começa a contar e quanto tempo leva

export function armarEntrada({ gsap, palco, hud, reduzido }) {
  if (reduzido) { hud?.pronto(); return { tocar() {} }; }
  const altura = () => palco.clientHeight;
  const pecas = ENTRADA
    .map(([sel, de, para, em]) => ({
      alvos: [...document.querySelectorAll(sel)].filter((el) => palco.contains(el) || el.closest('.nav')),
      de, para, em,
    }))
    .filter((p) => p.alvos.length);

  // estado inicial aplicado ANTES do primeiro quadro (senão a cena pisca pronta)
  for (const { alvos, de, para } of pecas) {
    const inicial = { ...de };
    for (const k in inicial) if (typeof inicial[k] === 'function') inicial[k] = inicial[k](altura());
    if ('autoAlpha' in para) inicial.autoAlpha = 0;
    gsap.set(alvos, inicial);
  }
  hud?.zerar();

  const linhaDoTempo = gsap.timeline({ paused: true, defaults: { ease: 'expo.out' } });
  for (const { alvos, de, para, em } of pecas) {
    const partida = { ...de };
    for (const k in partida) if (typeof partida[k] === 'function') { const f = partida[k]; partida[k] = () => f(altura()); }
    if ('autoAlpha' in para) partida.autoAlpha = 0;
    const escondido = partida.visibility === 'hidden'; // texto que sobe por máscara fica escondido até a vez dele
    delete partida.visibility;
    linhaDoTempo.fromTo(alvos, partida, { ...para }, em);
    if (escondido) linhaDoTempo.set(alvos, { visibility: 'visible', stagger: para.stagger ?? 0 }, em);
  }
  if (hud) linhaDoTempo.add(() => hud.contar(HUD_CONTA.dura), HUD_CONTA.em);
  return { tocar: () => linhaDoTempo.play(), linha: linhaDoTempo };
}
