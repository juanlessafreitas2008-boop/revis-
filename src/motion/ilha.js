/* A ilha (escolinha flutuante): a caixa .ilha toma a proporção do width/height do <img>,
   e a máscara da perspectiva aérea (camada .ilha__ar) usa a própria imagem (--ilha-mascara). */
export function prepararIlha(palco) {
  const img = palco.querySelector('.ilha__img');
  const caixa = palco.querySelector('.ilha');
  if (!img || !caixa) return null;
  const w = Number(img.getAttribute('width'));
  const h = Number(img.getAttribute('height'));
  if (w && h) caixa.style.aspectRatio = `${w} / ${h}`;
  caixa.style.setProperty('--ilha-mascara', `url("${img.currentSrc || img.src}")`);
  return img;
}
