/* Grão de filme: gera UMA vez um ladrilho de ruído em canvas e o expõe como a variável CSS --grao.
   O <div class="grao"> no index.html usa essa textura por cima de tudo (um grão só, nunca por camada). */
export function criarGrao(tamanho = 180) {
  if (!document.querySelector('.grao')) return;
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = tamanho;
  const ctx = canvas.getContext('2d');
  const imagem = ctx.createImageData(tamanho, tamanho);
  const px = imagem.data;
  for (let i = 0; i < px.length; i += 4) {
    const cinza = 128 + (Math.random() + Math.random() - 1) * 120; // ruído com distribuição suave
    px[i] = px[i + 1] = px[i + 2] = cinza;
    px[i + 3] = 255;
  }
  ctx.putImageData(imagem, 0, 0);
  document.documentElement.style.setProperty('--grao', `url(${canvas.toDataURL('image/png')})`);
}
