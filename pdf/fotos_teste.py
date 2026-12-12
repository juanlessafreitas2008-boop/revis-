"""Revisô · fotos de exemplo do teste grátis da landing (public/exemplos/teste-<id>-foto.webp).
Desenha a folha de revisão da escola (impressa, sem respostas) em cima de uma mesa, com letra grande e nítida.
Uso: python3 pdf/fotos_teste.py   (gera as 3 fotos: portugues, matematica, alfabetizacao)"""
import math, random, pathlib
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

AQUI = pathlib.Path(__file__).resolve().parent
SAIDA = AQUI.parent / 'public' / 'exemplos'
F = '/usr/share/fonts/truetype/liberation/LiberationSerif-{}.ttf'
FS = '/usr/share/fonts/truetype/liberation/LiberationSans-{}.ttf'
K = 2                      # desenha em 2x e reduz no fim (texto mais limpo)
W, H = 720, 960            # tamanho final da foto
TINTA = (38, 38, 44)

def fonte(tam, estilo='Regular', sans=False):
    return ImageFont.truetype((FS if sans else F).format(estilo), int(tam * K))

def mesa(seed):
    r = random.Random(seed)
    im = Image.new('RGB', (W * K, H * K), (196, 160, 120))
    d = ImageDraw.Draw(im)
    for _ in range(260):  # veios da madeira
        y = r.uniform(0, H * K); a = r.uniform(-0.04, 0.04); c = r.randint(-22, 14)
        cor = (196 + c, 160 + c, 120 + c)
        d.line([(0, y), (W * K, y + a * W * K)], fill=cor, width=r.randint(2, 9))
    im = im.filter(ImageFilter.GaussianBlur(5))
    luz = Image.new('L', im.size, 0); ld = ImageDraw.Draw(luz)
    ld.ellipse([-W * K * 0.3, -H * K * 0.4, W * K * 1.2, H * K * 0.9], fill=255)
    luz = luz.filter(ImageFilter.GaussianBlur(220))
    claro = ImageEnhance.Brightness(im).enhance(1.12)
    return Image.composite(claro, ImageEnhance.Brightness(im).enhance(0.86), luz)

class Folha:
    def __init__(self, larg=640, alt=1040):
        self.w, self.h = larg * K, alt * K
        self.im = Image.new('RGB', (self.w, self.h), (250, 249, 245))
        self.d = ImageDraw.Draw(self.im)
        self.x0 = 44 * K; self.x1 = self.w - 44 * K; self.y = 40 * K

    def centro(self, txt, f, dy=0, cor=TINTA):
        w = self.d.textlength(txt, font=f)
        self.d.text(((self.w - w) / 2, self.y), txt, font=f, fill=cor)
        self.y += f.size * 1.25 + dy * K

    def cabecalho(self, materia, serie):
        self.centro('ESCOLA MUNICIPAL PROFESSORA ANA LÚCIA', fonte(19, 'Bold'))
        self.centro(f'Revisão de {materia} · {serie}', fonte(16), dy=8)
        f = fonte(15, 'Bold'); y = self.y
        self.d.rectangle([self.x0, y, self.x1, y + 64 * K], outline=TINTA, width=2 * K)
        self.d.text((self.x0 + 10 * K, y + 10 * K), 'Nome:', font=f, fill=TINTA)
        self.d.line([(self.x0 + 66 * K, y + 28 * K), (self.x1 - 12 * K, y + 28 * K)], fill=TINTA, width=K)
        self.d.text((self.x0 + 10 * K, y + 38 * K), 'Turma:', font=f, fill=TINTA)
        self.d.line([(self.x0 + 70 * K, y + 56 * K), (self.x0 + 250 * K, y + 56 * K)], fill=TINTA, width=K)
        self.d.text((self.x0 + 290 * K, y + 38 * K), 'Data:', font=f, fill=TINTA)
        self.d.line([(self.x0 + 340 * K, y + 56 * K), (self.x1 - 12 * K, y + 56 * K)], fill=TINTA, width=K)
        self.y = y + 84 * K

    def texto(self, txt, tam=17.5, estilo='Regular', recuo=0, dy=6, sans=False):
        f = fonte(tam, estilo, sans); x = self.x0 + recuo * K; maxw = self.x1 - x
        linha = ''
        for p in txt.split(' '):
            t = linha + ' ' + p if linha else p
            if self.d.textlength(t, font=f) > maxw and linha:
                self.d.text((x, self.y), linha, font=f, fill=TINTA); self.y += f.size * 1.3; linha = p
            else:
                linha = t
        self.d.text((x, self.y), linha, font=f, fill=TINTA); self.y += f.size * 1.3 + dy * K

    def linhas(self, n=1, recuo=18, gap=30):
        for _ in range(n):
            self.y += gap * K
            self.d.line([(self.x0 + recuo * K, self.y), (self.x1, self.y)], fill=(90, 90, 96), width=K)
        self.y += 14 * K

    def espaco(self, dy): self.y += dy * K

def foto(folha, seed, angulo, nome):
    sombra_folha = folha.im.convert('RGBA')
    rot = sombra_folha.rotate(angulo, resample=Image.BICUBIC, expand=True)
    fundo = mesa(seed).convert('RGBA')
    x = (fundo.width - rot.width) // 2 + 4 * K; y = 56 * K
    sombra = Image.new('RGBA', fundo.size, (0, 0, 0, 0))
    alfa = rot.split()[3].point(lambda a: int(a * 0.42))
    sombra.paste((40, 24, 10, 255), (x + 10 * K, y + 16 * K), alfa)
    sombra = sombra.filter(ImageFilter.GaussianBlur(16 * K))
    fundo = Image.alpha_composite(fundo, sombra)
    fundo.alpha_composite(rot, (x, y))
    # luz da janela: um pouco mais clara em cima à esquerda (sem lavar o texto)
    grad = Image.linear_gradient('L').transpose(Image.FLIP_TOP_BOTTOM).resize(fundo.size)
    fundo = Image.composite(ImageEnhance.Brightness(fundo).enhance(1.03), ImageEnhance.Brightness(fundo).enhance(0.95), grad)
    final = fundo.convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    destino = SAIDA / f'teste-{nome}-foto.webp'
    final.save(destino, 'WEBP', quality=84, method=6)
    print('ok', destino, destino.stat().st_size // 1024, 'KB')

def alternativas(fo, itens, recuo=30):
    for i, t in enumerate(itens):
        fo.texto(f'( {"abcd"[i]} )  {t}', 17, recuo=recuo, dy=2)
    fo.espaco(10)

def portugues():
    fo = Folha(); fo.cabecalho('Língua Portuguesa', '3º ano')
    fo.texto('1. Complete as palavras com LH, NH ou CH.', estilo='Bold')
    fo.texto('a) gali___a        b) ___uva        c) ove___a        d) ara___a', 17.5, recuo=18, dy=14)
    fo.texto('2. Complete com R ou RR.', estilo='Bold')
    fo.texto('a) ca___o        b) ba___ata        c) ga___afa        d) ce___ado', 17.5, recuo=18, dy=14)
    fo.texto('3. Na frase "O menino chutou a bola", qual palavra indica a ação?', estilo='Bold')
    alternativas(fo, ['menino', 'chutou', 'bola'])
    fo.texto('4. Coloque o sinal de pontuação certo no fim de cada frase.', estilo='Bold')
    fo.texto('a) Que dia lindo ___        b) Você vai à escola amanhã ___', 17.5, recuo=18, dy=14)
    fo.texto('5. Escreva o plural das palavras.', estilo='Bold')
    fo.texto('a) flor: ____________        b) pão: ____________', 17.5, recuo=18, dy=14)
    fo.texto('6. Sublinhe os substantivos da frase: "A professora leu um livro para a turma."', estilo='Bold')
    fo.espaco(6)
    fo.texto('7. Escreva uma frase usando a palavra CHUVA.', estilo='Bold')
    fo.linhas(2)
    foto(fo, 11, 1.1, 'portugues')

def matematica():
    fo = Folha(); fo.cabecalho('Matemática', '4º ano')
    fo.texto('1. Arme e efetue as contas.', estilo='Bold')
    fo.texto('a) 245 × 3 =            b) 168 ÷ 4 =            c) 1.320 + 485 =', 17.5, recuo=18, dy=40)
    fo.texto('2. Uma caixa tem 12 lápis. Quantos lápis há em 6 caixas?', estilo='Bold')
    fo.linhas(1)
    fo.texto('3. Ana repartiu 96 figurinhas entre 8 amigos, em partes iguais. Quantas figurinhas cada amigo ganhou?', estilo='Bold')
    fo.linhas(1)
    fo.texto('4. Pinte 1/4 da figura.', estilo='Bold')
    x0 = fo.x0 + 18 * K; y0 = fo.y + 4 * K; q = 52 * K
    for i in range(4):
        fo.d.rectangle([x0 + i * q, y0, x0 + (i + 1) * q, y0 + q], outline=TINTA, width=2 * K)
    fo.y = y0 + q + 18 * K
    fo.texto('5. Escreva por extenso o número 3.405.', estilo='Bold')
    fo.linhas(1)
    fo.texto('6. Qual é o resultado de 7 × 8?', estilo='Bold')
    alternativas(fo, ['54', '56', '63'])
    fo.texto('7. Decomponha o número 2.738.', estilo='Bold')
    fo.texto('2.738 = ______ + ______ + ______ + ______', 17.5, recuo=18, dy=8)
    foto(fo, 23, -1.3, 'matematica')

def desenho(d, nome, x, y, s):
    c = TINTA; w = 2 * K
    if nome == 'sol':
        cx, cy, r = x + s / 2, y + s / 2, s * 0.22
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=w)
        for i in range(8):
            a = i * math.pi / 4
            d.line([(cx + math.cos(a) * r * 1.35, cy + math.sin(a) * r * 1.35), (cx + math.cos(a) * r * 1.9, cy + math.sin(a) * r * 1.9)], fill=c, width=w)
    elif nome == 'casa':
        d.rectangle([x + s * .2, y + s * .45, x + s * .8, y + s * .9], outline=c, width=w)
        d.polygon([(x + s * .12, y + s * .47), (x + s * .5, y + s * .12), (x + s * .88, y + s * .47)], outline=c, width=w)
        d.rectangle([x + s * .43, y + s * .65, x + s * .57, y + s * .9], outline=c, width=w)
    elif nome == 'bola':
        d.ellipse([x + s * .2, y + s * .2, x + s * .8, y + s * .8], outline=c, width=w)
        d.arc([x + s * .05, y + s * .2, x + s * .65, y + s * .8], -60, 60, fill=c, width=w)
        d.arc([x + s * .35, y + s * .2, x + s * .95, y + s * .8], 120, 240, fill=c, width=w)
    elif nome == 'peixe':
        d.ellipse([x + s * .12, y + s * .3, x + s * .72, y + s * .7], outline=c, width=w)
        d.polygon([(x + s * .7, y + s * .5), (x + s * .92, y + s * .3), (x + s * .92, y + s * .7)], outline=c, width=w)
        d.ellipse([x + s * .25, y + s * .43, x + s * .3, y + s * .48], fill=c)

def alfabetizacao():
    fo = Folha(); fo.cabecalho('Alfabetização', '1º ano')
    fo.texto('1. Circule as VOGAIS.', 19, estilo='Bold', dy=4)
    fo.texto('A    B    E    D    I    M    O    F    U', 26, estilo='Bold', recuo=30, dy=14, sans=True)
    fo.texto('2. Escreva o nome de cada desenho.', 19, estilo='Bold')
    s = 92 * K; gap = (fo.x1 - fo.x0 - 4 * s) / 3; y0 = fo.y
    for i, n in enumerate(['sol', 'casa', 'bola', 'peixe']):
        x = fo.x0 + i * (s + gap)
        fo.d.rounded_rectangle([x, y0, x + s, y0 + s], 10 * K, outline=(150, 150, 156), width=K)
        desenho(fo.d, n, x, y0, s)
        fo.d.line([(x, y0 + s + 34 * K), (x + s, y0 + s + 34 * K)], fill=TINTA, width=K)
    fo.y = y0 + s + 56 * K
    fo.texto('3. Separe as sílabas.', 19, estilo='Bold')
    fo.texto('BOLA  →  ____ - ____          SAPATO  →  ____ - ____ - ____', 19, recuo=18, dy=14, sans=True)
    fo.texto('4. Complete com a sílaba que falta.', 19, estilo='Bold')
    fo.texto('GA ____          ____ CA          PI ____ CA', 22, recuo=18, dy=6, sans=True)
    fo.texto('(TO)          (VA)          (PO)', 16, recuo=18, dy=14, sans=True)
    fo.texto('5. Ligue as palavras que começam com o mesmo som.', 19, estilo='Bold')
    f = fonte(21, 'Bold', True); y = fo.y + 4 * K
    for i, (a, b) in enumerate([('MACACO', 'SAPO'), ('SOFÁ', 'MESA'), ('PATO', 'PIPOCA')]):
        fo.d.text((fo.x0 + 40 * K, y + i * 40 * K), a, font=f, fill=TINTA)
        fo.d.text((fo.x0 + 330 * K, y + i * 40 * K), b, font=f, fill=TINTA)
        for xx in (fo.x0 + 190 * K, fo.x0 + 312 * K):
            fo.d.ellipse([xx - 4 * K, y + i * 40 * K + 11 * K, xx + 4 * K, y + i * 40 * K + 19 * K], fill=TINTA)
    fo.y = y + 130 * K
    foto(fo, 37, 0.9, 'alfabetizacao')

if __name__ == '__main__':
    portugues(); matematica(); alfabetizacao()

def miniaturas():
    """Miniaturas dos cartões de escolha (carregam com a seção; a foto grande só ao clicar)."""
    for nome in ('portugues', 'matematica', 'alfabetizacao'):
        im = Image.open(SAIDA / f'teste-{nome}-foto.webp').convert('RGB')
        im = im.crop((0, 0, 720, 720)).resize((360, 360), Image.LANCZOS).filter(ImageFilter.UnsharpMask(0.8, 50, 2))
        destino = SAIDA / f'teste-{nome}-mini.webp'
        im.save(destino, 'WEBP', quality=80, method=6)
        print('ok', destino, destino.stat().st_size // 1024, 'KB')

miniaturas() if __name__ == '__main__' else None
