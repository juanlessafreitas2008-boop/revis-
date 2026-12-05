import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { defineConfig } from 'vite';

/* Plugin "secoes": troca cada <!-- @secao nome --> do index.html pelo conteúdo de src/sections/nome.html
   (no dev e no build). Para mudar a ordem das seções ou tirar uma, mexa nessa lista no index.html. */
const secoes = () => ({
  name: 'secoes',
  transformIndexHtml: {
    order: 'pre',
    handler: (html) => html.replace(/<!--\s*@secao\s+([\w-]+)\s*-->/g, (_, nome) =>
      readFileSync(resolve(__dirname, 'src/sections', `${nome}.html`), 'utf8')),
  },
  handleHotUpdate({ file, server }) {
    if (file.includes('/src/sections/') && file.endsWith('.html')) server.ws.send({ type: 'full-reload' });
  },
});

export default defineConfig({
  base: './', // o dist/ abre em qualquer pasta da hospedagem
  plugins: [secoes()],
  server: { port: 5190 },
  preview: { port: 5190 },
});
