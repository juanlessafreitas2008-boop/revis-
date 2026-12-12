/* Grão de filme: gera UMA vez um ladrilho de ruído em canvas e o expõe como a variável CSS --grao.
   O <div class="grao"> no index.html usa essa textura por cima de tudo (um grão só, nunca por camada).
   Leve: cada ponto já é claro ou escuro com transparência, então a camada não precisa de mix-blend-mode
   (o blend por cima da tela inteira fazia a página recompor a cada quadro e travar). */
export function criarGrao(tamanho = 180) {
  if (!document.querySelector('.grao')) return;
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = tamanho;
  const ctx = canvas.getContext('2d');
  const imagem = ctx.createImageData(tamanho, tamanho);
  const px = imagem.data;
  for (let i = 0; i < px.length; i += 4) {
    const d = (Math.random() + Math.random() - 1) * 0.94; // ruído suave, de -0,94 a 0,94
    const claro = d > 0;
    px[i] = px[i + 1] = px[i + 2] = claro ? 255 : 0;
    px[i + 3] = Math.round(Math.abs(d) * (claro ? 0.13 : 0.1) * 255); // ~ o soft-light de antes a 30 %
  }
  ctx.putImageData(imagem, 0, 0);
  document.documentElement.style.setProperty('--grao', `url(${canvas.toDataURL('image/png')})`);
}
