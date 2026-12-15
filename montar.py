import re, sys, shutil, pathlib
src = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
if out.exists(): shutil.rmtree(out)
out.mkdir(parents=True)
def fix(t): return re.sub(r'(["(])/(img|favicon)', r'\1\2', t)
# HTML com seções
html = (src/'index.html').read_text()
html = re.sub(r'<!--\s*@secao\s+([\w-]+)\s*-->', lambda m: (src/'src/sections'/f'{m[1]}.html').read_text(), html)
html = html.replace('<script type="module" src="/src/main.js"></script>',
  '<script defer src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>\n    <script type="module" src="js/main.js"></script>')
html = html.replace('href="/src/styles/site.css"', 'href="site.css"')
(out/'index.html').write_text(fix(html))
# CSS achatado
def flat(p):
    t = p.read_text()
    def rep(m):
        alvo = m[1]
        if alvo.startswith('@fontsource'):
            return f"@import url('https://cdn.jsdelivr.net/npm/{alvo.replace('@fontsource-variable/archivo','@fontsource-variable/archivo@5.3.0').replace('@fontsource/ibm-plex-mono','@fontsource/ibm-plex-mono@5.3.0')}');"
        return flat((p.parent/alvo).resolve())
    return re.sub(r"@import\s+'([^']+)';", rep, t)
css = flat(src/'src/styles/site.css')
# fontes de fora: sem travar a pintura (o texto aparece na fonte do sistema e troca quando a fonte chega)
fontes = re.findall(r"@import url\('([^']*)'\);", css)
css = re.sub(r"@import url\([^)]*\);", '', css)
links = '\n    '.join(f'<link rel="stylesheet" href="{u}" media="print" onload="this.media=\'all\'" />' for u in fontes)
html2 = (out/'index.html').read_text().replace('<link rel="stylesheet" href="site.css" />', '<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin />\n    <link rel="stylesheet" href="site.css" />\n    ' + links, 1)
(out/'index.html').write_text(html2)
(out/'site.css').write_text(fix(css))
# versão no nome do CSS: o navegador guarda o site.css por horas; com ?v= novo a cada publicação ele baixa o novo junto com o HTML
import hashlib
v = hashlib.md5(fix(css).encode()).hexdigest()[:8]
(out/'index.html').write_text((out/'index.html').read_text().replace('href="site.css"', f'href="site.css?v={v}"'))
# JS
(out/'js/motion').mkdir(parents=True)
m = (src/'src/main.js').read_text().replace("import gsap from 'gsap';", "const gsap = window.gsap;")
(out/'js/main.js').write_text(m)
for f in (src/'src/motion').glob('*.js'):
    t = f.read_text()
    assert "from 'gsap'" not in t, f
    (out/'js/motion'/f.name).write_text(fix(t))
shutil.copytree(src/'public', out, dirs_exist_ok=True)
print('ok')
