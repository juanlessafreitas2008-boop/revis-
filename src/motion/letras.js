/* O nome gigante ("Revisô"):
   - dividirEmLetras: troca o texto de .marca__linha por um <span class="marca__letra"> por letra (a entrada sobe uma a uma);
     o que não é texto (a nuvenzinha .marca__sol) fica onde está.
   - ajustarNome: se o nome não couber na coluna, diminui a fonte até caber (e refaz ao redimensionar). */
export function dividirEmLetras(linha) {
  if (!linha) return [];
  for (const no of [...linha.childNodes]) {
    if (no.nodeType !== Node.TEXT_NODE) continue;
    const texto = no.textContent.replace(/\s+/g, ' ').trim();
    const frag = document.createDocumentFragment();
    for (const ch of texto) {
      const span = document.createElement('span');
      span.className = 'marca__letra';
      span.textContent = ch === ' ' ? ' ' : ch;
      frag.append(span);
    }
    no.replaceWith(frag);
  }
  return linha.querySelectorAll('.marca__letra');
}

export function ajustarNome(marca) {
  const linha = marca?.querySelector('.marca__linha');
  if (!linha) return () => {};
  const ajustar = () => {
    marca.style.fontSize = '';
    const disponivel = linha.clientWidth;
    const necessario = linha.scrollWidth;
    if (necessario > disponivel + 1) {
      marca.style.fontSize = `${(parseFloat(getComputedStyle(marca).fontSize) * disponivel * 0.99) / necessario}px`;
    }
  };
  ajustar();
  let espera;
  addEventListener('resize', () => { clearTimeout(espera); espera = setTimeout(ajustar, 120); });
  return ajustar;
}
