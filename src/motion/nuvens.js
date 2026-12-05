/* Nuvens do hero: cada <img> dentro de [data-nuvens] vira uma caixa .nuvem que deriva para a direita em loop (animação CSS).
   A posição vem dos atributos do HTML (ver comentário no topo de hero.html):
   data-tela (computador | celular), data-x, data-y, data-largura, data-espelhada, data-opacidade.
   A camada define data-vel (unidades/s) e data-blur. Só aparecem as nuvens da tela atual. */
const FOLGA_ESQUERDA = 90; // px antes da borda esquerda onde a nuvem começa
const UNIDADE = {
  computador: (largura, altura) => Math.min(largura, altura * 1.9) / 100,
  celular: (largura, altura) => Math.max(largura, altura * 0.62) / 100,
};
const telaAtual = () => (innerWidth <= 760 ? 'celular' : 'computador');

export function prepararNuvens(palco) {
  const nuvens = [];
  for (const camada of palco.querySelectorAll('[data-nuvens]')) {
    const vel = Number(camada.dataset.vel) || 0.5;
    const blur = Number(camada.dataset.blur) || 0;
    for (const img of camada.querySelectorAll(':scope > img')) {
      const caixa = document.createElement('div');
      caixa.className = img.hasAttribute('data-espelhada') ? 'nuvem nuvem--flip' : 'nuvem';
      if (img.dataset.opacidade) caixa.style.opacity = img.dataset.opacidade;
      img.before(caixa);
      caixa.append(img);
      img.decoding = 'async';
      img.draggable = false;
      const d = img.dataset;
      nuvens.push({
        el: caixa, img,
        tela: d.tela || 'computador',
        x: Number(d.x) || 0,
        y: Number(d.y) || 0.5,
        w: Number(d.largura) || 20,
        proporcao: () => (Number(img.getAttribute('height')) || img.naturalHeight || 1) /
                         (Number(img.getAttribute('width')) || img.naturalWidth || 1),
        vel, blur,
      });
    }
  }

  let tela = null;
  function posicionar() {
    tela = telaAtual();
    const larg = palco.clientWidth;
    const alt = palco.clientHeight;
    const u = UNIDADE[tela](larg, alt);
    for (const n of nuvens) {
      n.el.hidden = n.tela !== tela;
      if (n.el.hidden) continue;
      const w = n.w * u;
      const h = w * n.proporcao();
      const de = -w - FOLGA_ESQUERDA;          // começa fora da tela, à esquerda
      const percurso = larg + w + 180;         // até sair pela direita
      const duracao = percurso / (n.vel * u);  // segundos
      const fase = ((((n.x * larg - de) / percurso) % 1) + 1) % 1; // onde a nuvem está no começo
      const s = n.el.style;
      s.width = `${w}px`;
      s.height = `${h}px`;
      s.top = `${n.y * alt - h / 2}px`;
      s.setProperty('--de', `${de}px`);
      s.setProperty('--ate', `${de + percurso}px`);
      s.setProperty('--x', `${n.x * larg}px`);
      s.setProperty('--dur', `${duracao.toFixed(2)}s`);
      s.setProperty('--atraso', `${(-fase * duracao).toFixed(2)}s`); // atraso negativo: começa no lugar certo
      s.setProperty('--blur', `${((n.blur * u) / 14).toFixed(2)}px`);
    }
  }
  posicionar();
  let espera;
  addEventListener('resize', () => { clearTimeout(espera); espera = setTimeout(posicionar, 120); });
  return { imagens: () => nuvens.filter((n) => n.tela === tela).map((n) => n.img) };
}
