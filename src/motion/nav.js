/* Barra de navegação: some ao descer e volta ao subir (sempre visível no topo e ao receber foco).
   Sem o hero na página, nasce em tinta cheia (nav--fecho). */
export function ligarNav(nav) {
  if (!nav) return;
  if (!document.querySelector('.hero')) nav.classList.add('nav--fecho');
  let ultimoY = scrollY;
  let agendado = false;
  function verificar() {
    agendado = false;
    const y = scrollY;
    if (y < 40 || y < ultimoY - 4) nav.classList.remove('nav--oculta');
    else if (y > ultimoY + 4) nav.classList.add('nav--oculta');
    if (Math.abs(y - ultimoY) > 4) ultimoY = y;
  }
  addEventListener('scroll', () => { if (!agendado) { agendado = true; requestAnimationFrame(verificar); } }, { passive: true });
  nav.addEventListener('focusin', () => nav.classList.remove('nav--oculta'));
}
