"""Revisô · gera PDFs com o MESMO modelo do app (public/app/pdf/modelo.js).
Uso:
  python3 gerar_pdf.py conteudo/exemplo-revisao.json            -> as duas versões, na pasta saida/
  python3 gerar_pdf.py conteudo/exemplo-plano.json simples      -> só a versão simples
O JSON tem {"tipo": "revisao" | "plano" | "material", "dados": {...}} (veja os exemplos em conteudo/).
Fontes: usa as do node_modules (npm install) se existirem; se não, as do computador."""
import sys, json, base64, asyncio, pathlib
from playwright.async_api import async_playwright

AQUI = pathlib.Path(__file__).resolve().parent
MODELO = AQUI.parent / 'public' / 'app' / 'pdf'

def fontes():
    nm = AQUI.parent / 'node_modules'
    arq = [('Archivo', '@fontsource-variable/archivo/files/archivo-latin-wdth-normal.woff2', '100 900', 'font-stretch:62% 125%;'),
           ('IBM Plex Mono', '@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2', '400', ''),
           ('IBM Plex Mono', '@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2', '500 600', '')]
    css = ''
    for fam, p, peso, extra in arq:
        f = nm / p
        if f.exists():
            css += f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{base64.b64encode(f.read_bytes()).decode()}) format('woff2');font-weight:{peso};{extra}}}"
    return f'<style>{css}</style>' if css else ''

async def gerar(arquivo, versoes):
    pedido = json.loads(pathlib.Path(arquivo).read_text(encoding='utf-8'))
    saida = AQUI / 'saida'; saida.mkdir(exist_ok=True)
    nome = pathlib.Path(arquivo).stem
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        await pg.goto((MODELO / 'vazio.html').as_uri())
        for v in versoes:
            html = await pg.evaluate('([t, d, o]) => ReviPDF.documento(t, d, o)',
                                     [pedido['tipo'], pedido['dados'], {'versao': v, 'base': MODELO.as_uri() + '/', 'fontes': fontes()}])
            tmp = MODELO / f'_tmp_{v}.html'
            tmp.write_text(html, encoding='utf-8')
            doc = await b.new_page()
            await doc.goto(tmp.as_uri())
            await doc.wait_for_function('window.__pronto === true', timeout=20000)
            destino = saida / f'{nome}-{v}.pdf'
            await doc.pdf(path=str(destino), format='A4', print_background=True, prefer_css_page_size=True)
            await doc.close(); tmp.unlink()
            print('ok', destino)
        await b.close()

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    vs = sys.argv[2:] or ['personalizada', 'simples']
    asyncio.run(gerar(sys.argv[1], vs))
