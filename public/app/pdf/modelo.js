/* Revisô · modelo único dos PDFs.
   Usado pelo app (botões "PDF personalizado" e "PDF simples") e pelo gerador em lote (pdf/gerar_pdf.py).
   ReviPDF.documento(tipo, dados, opcoes) devolve um HTML completo que se divide em páginas A4 sozinho
   e avisa quando terminou (window.__pronto = true e o evento "pdf-pronto").
     tipo:   "revisao" (família) · "plano" (aula pronta) · "material" (prova, lista, plano, apostila, roteiro do professor)
     opcoes: { versao: "personalizada" | "simples", base: URL da pasta pdf/ (texturas), fontes: CSS das fontes, imprimir: true/false }
   Personalizada = colagem (papel, jornal, estrelas, ondas e a Nuvi). Simples = papel branco com a Nuvi (família) ou ABNT (professor). */
(function (raiz) {
  "use strict";
  var MARINHO = "#16213f", ROSA = "#e0708c";
  var HOLO = ["#7FE7F2", "#C9A8FF", "#FF9ECF", "#FFD59A"];
  var NUVEM = "M-30 24C-46 24-48 2-33 -1C-35-19-14-27-5-15C1-33 27-32 28-10C44-11 48 12 33 19C31 24 27 24 22 24Z";
  var FONTES_WEB =
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&family=IBM+Plex+Mono:wght@400;500;600&display=swap">';

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function f1(n) { return Math.round(n * 10) / 10; }
  // sorteio com semente: o mesmo material sai sempre com o mesmo desenho
  function sorteio(texto) {
    var s = 2166136261;
    for (var i = 0; i < texto.length; i++) s = Math.imul(s ^ texto.charCodeAt(i), 16777619);
    return function () {
      s ^= s << 13; s ^= s >>> 17; s ^= s << 5;
      return ((s >>> 0) % 100000) / 100000;
    };
  }

  /* ---------- desenhos ---------- */
  var DEFS =
    '<svg width="10" height="10" style="position:absolute;left:-99px" aria-hidden="true"><defs>' +
    '<linearGradient id="holo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="' + HOLO[0] + '"/><stop offset=".38" stop-color="' + HOLO[1] + '"/><stop offset=".7" stop-color="' + HOLO[2] + '"/><stop offset="1" stop-color="' + HOLO[3] + '"/></linearGradient>' +
    '<linearGradient id="holoH" x1="0" x2="1"><stop offset="0" stop-color="' + HOLO[0] + '"/><stop offset=".35" stop-color="' + HOLO[1] + '"/><stop offset=".7" stop-color="' + HOLO[2] + '"/><stop offset="1" stop-color="' + HOLO[3] + '"/></linearGradient>' +
    '<linearGradient id="e1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#C9A8FF"/><stop offset=".55" stop-color="#7d8fd6"/><stop offset="1" stop-color="#3c4f8f"/></linearGradient>' +
    '<linearGradient id="e2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="' + HOLO[0] + '"/><stop offset=".5" stop-color="' + HOLO[1] + '"/><stop offset="1" stop-color="' + HOLO[2] + '"/></linearGradient>' +
    '<filter id="somb" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="1.5" dy="3" stdDeviation="2.5" flood-color="#16213f" flood-opacity=".28"/></filter>' +
    "</defs></svg>";

  function nuvi(cls) {
    return '<svg class="' + (cls || "") + '" viewBox="-52 -52 104 104" aria-hidden="true">' +
      '<path d="' + NUVEM + '" fill="' + MARINHO + '" transform="translate(3 4)"/>' +
      '<path d="' + NUVEM + '" fill="url(#holo)" stroke="' + MARINHO + '" stroke-width="4.5" stroke-linejoin="round"/>' +
      '<path d="M-28 6C-30-6-20-12-12-8" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".85"/>' +
      '<circle cx="-9" cy="6" r="3.2" fill="' + MARINHO + '"/><circle cx="9" cy="6" r="3.2" fill="' + MARINHO + '"/>' +
      '<path d="M-5 13Q0 17 5 13" fill="none" stroke="' + MARINHO + '" stroke-width="2.6" stroke-linecap="round"/></svg>';
  }
  function nuvemNumero(n) {
    return '<div class="qn"><svg viewBox="-52 -52 104 104" aria-hidden="true"><path d="' + NUVEM + '" fill="url(#holo)" stroke="' + MARINHO + '" stroke-width="5" stroke-linejoin="round"/></svg><span>' + n + "</span></div>";
  }
  function nuviLendo() {
    return '<svg class="nuvi-grande" viewBox="-60 -60 130 125" aria-hidden="true">' +
      '<path d="' + NUVEM + '" fill="' + MARINHO + '" transform="translate(3 4)"/>' +
      '<path d="' + NUVEM + '" fill="url(#holo)" stroke="' + MARINHO + '" stroke-width="3.6" stroke-linejoin="round"/>' +
      '<path d="M-28 6C-30-6-20-12-12-8" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" opacity=".85"/>' +
      '<path d="M-13 3q4 3 8 0M5 3q4 3 8 0" fill="none" stroke="' + MARINHO + '" stroke-width="2.4" stroke-linecap="round"/>' +
      '<ellipse cx="-14" cy="9" rx="3.4" ry="2" fill="#FF9ECF" opacity=".8"/><ellipse cx="14" cy="9" rx="3.4" ry="2" fill="#FF9ECF" opacity=".8"/>' +
      '<path d="M-3 12Q0 15 3 12" fill="none" stroke="' + MARINHO + '" stroke-width="2.2" stroke-linecap="round"/>' +
      '<g transform="translate(6 22) rotate(-12)"><rect x="-22" y="-12" width="44" height="30" rx="3" fill="#cfe2f5" stroke="' + MARINHO + '" stroke-width="2.6"/>' +
      '<line x1="0" y1="-12" x2="0" y2="18" stroke="' + MARINHO + '" stroke-width="2"/>' +
      '<path d="M-17 -5h12M-17 1h12M-17 7h9M5 -5h12M5 1h12M5 7h8" stroke="' + MARINHO + '" stroke-width="1.4" stroke-linecap="round" opacity=".55"/></g>' +
      '<path d="M-24 22q-4 6 2 10M30 16q6 4 2 11" fill="#FFD59A" stroke="' + MARINHO + '" stroke-width="2.4" stroke-linecap="round"/>' +
      '<g transform="translate(26 -18) rotate(38)"><rect x="-3" y="-16" width="6" height="26" fill="#FFD59A" stroke="' + MARINHO + '" stroke-width="2"/><path d="M-3 10l3 7 3-7z" fill="#fff6ec" stroke="' + MARINHO + '" stroke-width="2" stroke-linejoin="round"/><rect x="-3" y="-20" width="6" height="5" rx="1.5" fill="' + ROSA + '" stroke="' + MARINHO + '" stroke-width="2"/></g></svg>';
  }

  function pontasEstrela(cx, cy, r, rot) {
    var p = [];
    for (var i = 0; i < 10; i++) {
      var a = ((rot - 90 + i * 36) * Math.PI) / 180, rr = i % 2 === 0 ? r : r * 0.47;
      p.push(f1(cx + rr * Math.cos(a)) + "," + f1(cy + rr * Math.sin(a)));
    }
    return p.join(" ");
  }
  function estrelas() {
    function uma(cx, cy, r, rot, g) {
      return '<polygon points="' + pontasEstrela(cx, cy, r + 5, rot) + '" fill="#fffaf2" stroke="#fffaf2" stroke-width="7" stroke-linejoin="round" filter="url(#somb)"/>' +
        '<polygon points="' + pontasEstrela(cx, cy, r, rot) + '" fill="url(#' + g + ')" stroke="' + MARINHO + '" stroke-width="2.4" stroke-linejoin="round"/>' +
        '<polygon points="' + pontasEstrela(cx, cy, r * 0.78, rot) + '" fill="none" stroke="#fff" stroke-width="1.6" stroke-dasharray="4 3.5" stroke-linejoin="round" opacity=".9"/>' +
        '<path d="M' + f1(cx - r * 0.35) + " " + f1(cy - r * 0.2) + " q" + f1(r * 0.15) + " " + f1(-r * 0.25) + " " + f1(r * 0.4) + " " + f1(-r * 0.28) + '" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" opacity=".8"/>';
    }
    return '<svg class="estrelas" viewBox="0 0 220 230" aria-hidden="true">' + uma(128, 82, 66, 8, "e1") + uma(52, 172, 44, -14, "e2") + "</svg>";
  }

  function espiral(cx, cy, r, voltas, sentido) {
    var pts = [], n = 70;
    for (var i = 0; i <= n; i++) {
      var t = i / n, a = sentido * (t * voltas * 2 * Math.PI) + Math.PI, rr = r * (1 - t * 0.92);
      pts.push(f1(cx + rr * Math.cos(a)) + " " + f1(cy + rr * Math.sin(a)));
    }
    return "M" + pts.join(" L");
  }
  function crista(cx, cy, r, c, base) {
    return "M" + f1(cx + r + c) + " " + base + " C" + f1(cx + r + c * 0.45) + " " + base + ", " + f1(cx + r * 1.25) + " " + f1(cy - r * 0.15) + ", " + f1(cx + r * 0.1) + " " + f1(cy - r) +
      " A" + r + " " + r + " 0 0 0 " + f1(cx - r) + " " + cy + " A" + r + " " + r + " 0 0 0 " + cx + " " + f1(cy + r) +
      " C" + f1(cx + r * 0.5) + " " + f1(cy + r * 1.7) + ", " + f1(cx - r * 0.6) + " " + f1(base - r * 0.3) + ", " + f1(cx - r * 1.6) + " " + base + " Z";
  }
  function ondas(R) {
    var camadas = [
      ["#b9c9e9", [[700, 78, 48, 160], [520, 120, 42, 150], [360, 170, 32, 120]]],
      ["#6d8ac3", [[770, 120, 50, 120], [600, 150, 46, 150], [430, 195, 36, 140], [260, 225, 28, 120]]],
      ["#2e447c", [[700, 205, 44, 160], [520, 228, 36, 150], [340, 248, 30, 140], [150, 262, 24, 130], [-10, 270, 22, 110]]],
    ];
    var base = 300, out = "";
    camadas.forEach(function (cm) {
      var cor = cm[0], cr = cm[1], corpos = "", linhas = "", brilho = "";
      cr.forEach(function (q, i) {
        var x = q[0], y = q[1], r = q[2], c = q[3];
        corpos += '<path d="' + crista(x, y, r, c, base) + '"/>';
        linhas += '<path d="' + espiral(x, y, r * 0.78, 2.2, -1) + '"/>';
        for (var j = 0; j < 3; j++) {
          var o = 10 + j * 11;
          linhas += '<path d="M' + Math.round(x + r * 0.2 + o * 0.3) + " " + Math.round(y - r + o * 0.9) + " C" + Math.round(x + r * 1.1 + o) + " " + Math.round(y - r * 0.5 + o) + ", " + Math.round(x + r + c * 0.5) + " " + (base - 20 - j * 10) + ", " + Math.round(x + r + c * 0.95) + " " + (base - 6 - j * 8) + '"/>';
        }
        for (var k = 0; k < 4; k++) {
          var a = ((200 + k * 22) * Math.PI) / 180, ex = x + r * 1.02 * Math.cos(a), ey = y + r * 1.02 * Math.sin(a);
          linhas += '<path d="M' + f1(ex) + " " + f1(ey) + " q" + f1(-r * 0.18) + " " + f1(-r * 0.05) + " " + f1(-r * 0.2) + " " + f1(r * 0.14) + '"/>';
        }
        if (i % 2 === 0)
          brilho += '<path d="M' + Math.round(x + r * 0.25) + " " + Math.round(y - r * 0.92) + " C" + Math.round(x + r * 0.9) + " " + Math.round(y - r * 0.75) + ", " + Math.round(x + r * 1.25) + " " + Math.round(y - r * 0.2) + ", " + Math.round(x + r * 1.5) + " " + Math.round(y + r * 0.5) + '" stroke="url(#holoH)" stroke-width="4.5" fill="none" stroke-linecap="round" opacity=".9"/>';
      });
      out += '<g fill="' + cor + '" stroke="' + MARINHO + '" stroke-width="2.4" stroke-linejoin="round">' + corpos + "</g>" +
        '<g fill="none" stroke="#f2f6ff" stroke-width="1.7" stroke-linecap="round" opacity=".9">' + linhas + "</g>" + brilho;
    });
    var gotas = "";
    for (var g = 0; g < 12; g++)
      gotas += '<circle cx="' + Math.round(420 + R() * 370) + '" cy="' + Math.round(45 + R() * 65) + '" r="' + f1(1.6 + R() * 2) + '" fill="#fff" stroke="' + MARINHO + '" stroke-width="1.2"/>';
    return '<svg class="ondas" viewBox="0 0 800 267" preserveAspectRatio="xMidYMax meet" aria-hidden="true"><g transform="translate(0 -33)">' + out + gotas + "</g></svg>";
  }

  // ondinhas de canto (materiais da biblioteca): pequenas, só no canto de baixo à direita
  function ondinha() {
    var cam = [["#b9c9e9", [[230, 42, 24, 60]]], ["#6d8ac3", [[270, 64, 22, 40], [160, 76, 19, 60]]], ["#2e447c", [[250, 88, 19, 60], [140, 97, 15, 60], [45, 104, 13, 50]]]];
    var out = "";
    cam.forEach(function (cm) {
      var corpos = "", lin = "";
      cm[1].forEach(function (q) {
        corpos += '<path d="' + crista(q[0], q[1], q[2], q[3], 112) + '"/>';
        lin += '<path d="' + espiral(q[0], q[1], q[2] * 0.75, 2, -1) + '"/>';
      });
      out += '<g fill="' + cm[0] + '" stroke="' + MARINHO + '" stroke-width="1.8" stroke-linejoin="round">' + corpos + '</g><g fill="none" stroke="#f2f6ff" stroke-width="1.3" stroke-linecap="round">' + lin + "</g>";
    });
    return '<svg class="ondinha" viewBox="0 0 300 110" preserveAspectRatio="xMaxYMax meet" aria-hidden="true">' + out + "</svg>";
  }
  function estrelinha(cls, g) {
    return '<svg class="' + cls + '" viewBox="0 0 100 100" aria-hidden="true"><polygon points="' + pontasEstrela(50, 52, 40, 8) + '" fill="url(#' + (g || "e2") + ')" stroke="' + MARINHO + '" stroke-width="3" stroke-linejoin="round"/><polygon points="' + pontasEstrela(50, 52, 30, 8) + '" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="4 3.5" stroke-linejoin="round"/></svg>';
  }

  function rasgado(R, amp) {
    var pts = [];
    function lado(x0, y0, x1, y1, n) {
      for (var i = 0; i < n; i++) {
        var t = i / n, x = x0 + (x1 - x0) * t, y = y0 + (y1 - y0) * t, d = (R() * 2 - 1) * amp;
        if (x0 === x1) x += d; else y += d;
        pts.push(f1(x) + "% " + f1(y) + "%");
      }
    }
    lado(0.6, 0.4, 99.4, 0.4, 40); lado(99.4, 0.4, 99.4, 99.5, 40); lado(99.4, 99.5, 0.6, 99.5, 40); lado(0.6, 99.5, 0.6, 0.4, 40);
    return "polygon(" + pts.join(",") + ")";
  }
  var PALAVRAS = ("a escola de bairro abriu as portas cedo e as crianças chegaram com cadernos novos professora conta que a turma " +
    "estudou o ciclo da água no pátio chuva nuvem rio mar sol vapor gota frio calor semana de provas leitura em voz alta merenda " +
    "biblioteca recreio caderno lápis borracha mapa cidade tempo hoje previsão de chuva para a tarde feira de ciências exposição " +
    "dos alunos ganhou prêmio").split(" ");
  function jornal(R, cols, palavras, titulo) {
    var html = "";
    for (var c = 0; c < cols; c++) {
      var t = "";
      if (titulo && c % 2 === 0) {
        var n = 3 + Math.floor(R() * 3), h = [];
        for (var i = 0; i < n; i++) h.push(PALAVRAS[Math.floor(R() * PALAVRAS.length)]);
        t += "<b>" + h.join(" ") + ".</b>";
      }
      var w = [];
      for (var k = 0; k < palavras; k++) w.push(PALAVRAS[Math.floor(R() * PALAVRAS.length)]);
      html += "<div>" + t + w.join(" ") + ".</div>";
    }
    return '<div class="jornal-txt">' + html + "</div>";
  }

  /* ---------- páginas (moldes) ---------- */
  function moldeColagem(R, o) {
    return '<div class="pg">' +
      '<div class="jornal j1" style="clip-path:' + rasgado(R, 0.8) + '">' + jornal(R, 5, 170, true) + "</div>" +
      '<div class="jornal j2" style="clip-path:' + rasgado(R, 0.9) + '">' + jornal(R, 2, 300, false) + "</div>" +
      '<div class="bloco b1" style="clip-path:' + rasgado(R, 0.7) + '"></div>' +
      '<div class="bloco b2" style="clip-path:' + rasgado(R, 0.9) + '"></div>' +
      '<div class="jornal j3" style="clip-path:' + rasgado(R, 1.2) + '">' + jornal(R, 3, 90, true) + "</div>" +
      '<div class="folha-s"><div class="folha-somb a"></div><div class="folha-somb b"></div><div class="folha"><div class="miolo"></div></div></div>' +
      (o.estrelas ? estrelas() : "") + ondas(R) + (o.nuvi ? nuviLendo() : "") +
      '<p class="rod">Revisô · ' + esc(o.rodape) + ' · <span class="pn"></span></p></div>';
  }
  function moldeBranco(o) {
    return '<div class="pg branco"><div class="miolo"></div><p class="rod">' + nuvi() + "Revisô · " + esc(o.rodape) + ' · <span class="pn"></span></p></div>';
  }
  function moldeEditorial(o) {
    return '<div class="pg edit"><div class="ed-topo"><span>Revisô · <b>' + esc(o.esq) + "</b></span><span>" + esc(o.dir) + "</span></div>" +
      estrelinha("ed-estrela") + '<div class="miolo"></div>' + ondinha() +
      '<p class="rod">' + nuvi() + 'Revisô · <span class="pn"></span></p></div>';
  }
  function moldeABNT() {
    return '<div class="pg abnt"><span class="pn"></span><div class="miolo"></div><p class="rod">Revisô · material no padrão ABNT</p></div>';
  }

  /* ---------- blocos de conteúdo ---------- */
  var LETRAS = "abcde";
  function questao(i, q) {
    var c = '<p class="qt">' + esc(q.enunciado) + (q.linha ? " ______________________." : "") + "</p>";
    var alts = q.alternativas || [];
    if (alts.length) c += '<ol class="alt">' + alts.map(function (a, j) { return "<li><span>" + LETRAS[j] + "</span>" + esc(a) + "</li>"; }).join("") + "</ol>";
    else if (q.itens && q.itens.length) c += '<ul class="cx">' + q.itens.map(function (a) { return '<li><span class="bx"></span>' + esc(a) + "</li>"; }).join("") + "</ul>";
    else if (!q.linha) c += '<div class="pauta">' + new Array((q.linhas || 2) + 1).join("<i></i>") + "</div>";
    return '<section class="q' + (q.fig ? " q-fig" : "") + '">' + nuvemNumero(i) + "<div>" + c + "</div>" + (q.fig ? '<span class="qfig">' + figura(q.fig) + "</span>" : "") + "</section>";
  }
  function respostaDe(q) {
    var alts = q.alternativas || [];
    if (alts.length && q.correta != null && alts[q.correta] != null) return "(" + LETRAS[q.correta] + ") " + alts[q.correta];
    return q.resposta || "Resposta pessoal.";
  }
  function cabecalho(tag) {
    return '<header class="cab"><div class="marca">' + nuvi() + 'Revisô</div><p class="tag">' + esc(tag) + "</p></header>";
  }
  function bnccTxt(b) { b = [].concat(b || []).filter(Boolean); return b.length ? "BNCC " + b.join(", ") : ""; }
  function blocosQuestoes(qs) { return (qs || []).map(function (q, i) { return questao(i + 1, q); }); }

  function revisao(d, o) {
    var bl = [];
    var bn = bnccTxt(d.bncc);
    bl.push(cabecalho(["Revisão nova", d.serie, d.materia].filter(Boolean).join(" · ")) +
      "<h1>" + esc(d.titulo) + "</h1>" +
      (d.subtitulo || bn ? '<p class="sub">' + esc(d.subtitulo || "") + (d.subtitulo && bn ? " · " : "") + (bn ? '<span class="bncc">' + esc(bn) + "</span>" : "") + "</p>" : "") +
      '<div class="dados"><span>Nome <i>' + esc(d.nome || "") + '</i></span><span class="d">Data <i></i></span></div>');
    bl = bl.concat(blocosQuestoes(d.questoes));
    bl.push('<p class="fim">Muito bem! Confira suas respostas com um adulto.</p>');
    if (d.gabarito !== false && (d.questoes || []).length) {
      bl.push({ quebra: "gab", html: cabecalho("Para quem corrige") + "<h1>Gabarito</h1>" + '<p class="sub">' + esc([d.titulo, d.serie, d.materia].filter(Boolean).join(" · ")) + "</p>" });
      bl = bl.concat(d.questoes.map(function (q, i) { return '<div class="gab"><b>' + (i + 1) + "</b><span>" + esc(respostaDe(q)) + "</span></div>"; }));
    }
    return bl;
  }

  function lista(xs) { return "<ul>" + (xs || []).map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul>"; }
  function plano(a, o) {
    var bl = [];
    registrar(a.desenhos);
    var num = a.numero != null ? String(a.numero).padStart(2, "0") : "";
    var chips = [a.serie, a.materia, a.duracao, a.dinamica ? "Dinâmica: " + a.dinamica : ""].filter(Boolean).map(function (c) { return "<span>" + esc(c) + "</span>"; }).join("") +
      (bnccTxt(a.bncc) ? '<span class="bncc">' + esc(bnccTxt(a.bncc)) + "</span>" : "");
    bl.push(cabecalho(["Plano de aula", a.serie, a.materia].filter(Boolean).join(" · ")) +
      '<div class="topo">' + (num ? '<span class="big">' + num + "</span>" : "") + '<div><h1 class="h1p">' + esc(a.titulo) + '</h1><div class="chips">' + chips + "</div></div></div>" +
      '<div class="dados"><span>Escola <i>' + esc(a.escola || "") + '</i></span><span class="d">Prof.(a) <i>' + esc(a.professor || "") + "</i></span></div>");
    bl.push('<div class="duas"><div class="cx2"><p class="rot">Objetivos</p>' + lista(a.objetivos) + '</div><div class="cx2"><p class="rot">Materiais</p>' + lista(a.materiais) + "</div></div>");
    if (a.preparo) bl.push('<div class="cx2" style="margin-top:3mm"><p class="rot">Antes da aula</p><p>' + esc(a.preparo) + "</p></div>");
    (a.etapas || []).forEach(function (s, i) {
      var et = '<div class="et"><div class="et__m"><b>' + esc(s.min) + '</b><small>MIN</small></div><div><b>' + esc(s.nome) + ".</b> " + esc(s.texto) + "</div></div>" +
        (s.fig && a.desenhos && a.desenhos[s.fig] ? '<div class="fig fig-g">' + figura(s.fig) + (s.legenda ? "<p>" + esc(s.legenda) + "</p>" : "") + "</div>" : "");
      bl.push(i === 0 ? '<h2 class="h2p"><i></i>Desenvolvimento</h2>' + et : et);
    });
    var tres = [["Avaliação", a.avaliacao], ["Adaptação e inclusão", a.adaptacao], ["Tarefa de casa", a.casa]].filter(function (x) { return x[1]; });
    if (tres.length) bl.push('<div class="tres">' + tres.map(function (x) { return '<div class="cx2"><p class="rot">' + x[0] + "</p><p>" + esc(x[1]) + "</p></div>"; }).join("") + "</div>");
    bl.push('<p class="ref">Referência: BRASIL. Ministério da Educação. <b>Base Nacional Comum Curricular</b>. Brasília: MEC, 2018.</p>');
    return bl;
  }
  function material(d, o) {
    var bl = [];
    var aluno = /Prova|Lista/.test(d.tipo || "");
    var chips = [d.serie, d.materia].filter(Boolean).map(function (c) { return "<span>" + esc(c) + "</span>"; }).join("") +
      (bnccTxt(d.habilidades) ? '<span class="bncc">' + esc(bnccTxt(d.habilidades)) + "</span>" : "");
    bl.push(cabecalho([d.tipo || "Material", d.serie, d.materia].filter(Boolean).join(" · ")) +
      '<h1 class="h1p" style="font-size:22pt">' + esc(d.titulo) + '</h1><div class="chips">' + chips + "</div>" +
      (aluno ? '<div class="dados"><span>Nome <i></i></span><span class="d">Data <i></i></span></div>' : '<div class="dados"><span>Escola <i>' + esc(d.escola || "") + '</i></span><span class="d">Prof.(a) <i>' + esc(d.professor || "") + "</i></span></div>"));
    (d.secoes || []).forEach(function (s) {
      (s.paragrafos || []).forEach(function (p, i) {
        bl.push((i === 0 ? '<h2 class="h2p"><i></i>' + esc(s.titulo) + "</h2>" : "") + '<p class="par">' + esc(p) + "</p>");
      });
    });
    if ((d.questoes || []).length) {
      var qs = blocosQuestoes(d.questoes);
      qs[0] = '<h2 class="h2p"><i></i>Questões</h2>' + qs[0];
      bl = bl.concat(qs);
    }
    if ((d.referencias || []).length) bl.push('<p class="ref">Referências: ' + d.referencias.map(esc).join(" ") + "</p>");
    return bl;
  }

  /* ---------- fichas da Nuvi (Leituras, Livros, Projetos) ---------- */
  /* ---------- datas comemorativas: figuras desenhadas (sem direitos autorais), caça-palavras, cruzadinha e ligar ---------- */
  var M_ = "#16213f";
  var FIGURAS = {
    mascara: '<svg viewBox="0 0 200 110"><path d="M20 40 Q100 5 180 40 Q185 80 140 85 Q115 88 100 70 Q85 88 60 85 Q15 80 20 40Z" fill="#c9a8ff" stroke="' + M_ + '" stroke-width="4"/><ellipse cx="62" cy="52" rx="20" ry="13" fill="#fff" stroke="' + M_ + '" stroke-width="4"/><ellipse cx="138" cy="52" rx="20" ry="13" fill="#fff" stroke="' + M_ + '" stroke-width="4"/><path d="M25 30 L5 8 M40 22 L30 0 M175 30 L195 8 M160 22 L170 0" stroke="#e0708c" stroke-width="5" stroke-linecap="round"/><circle cx="100" cy="30" r="7" fill="#f6c86e" stroke="' + M_ + '" stroke-width="3"/></svg>',
    confete: '<svg viewBox="0 0 200 110">' + [[20,20,"#e0708c"],[60,60,"#f6c86e"],[100,25,"#94dbe3"],[140,70,"#c9a8ff"],[180,30,"#e0708c"],[40,90,"#94dbe3"],[120,95,"#f6c86e"],[170,90,"#a8e0a0"],[85,60,"#a8e0a0"]].map(function (c, i) { return i % 2 ? '<circle cx="' + c[0] + '" cy="' + c[1] + '" r="8" fill="' + c[2] + '" stroke="' + M_ + '" stroke-width="2.5"/>' : '<rect x="' + (c[0] - 7) + '" y="' + (c[1] - 4) + '" width="14" height="8" rx="2" fill="' + c[2] + '" stroke="' + M_ + '" stroke-width="2.5" transform="rotate(' + (i * 37) + " " + c[0] + " " + c[1] + ')"/>'; }).join("") + '<path d="M10 60 Q40 40 70 60 T130 60 T190 60" fill="none" stroke="' + M_ + '" stroke-width="3" stroke-dasharray="2 6" stroke-linecap="round"/></svg>',
    bandeirinhas: '<svg viewBox="0 0 200 90"><path d="M5 15 Q100 45 195 15" fill="none" stroke="' + M_ + '" stroke-width="3"/>' + ["#e0708c","#f6c86e","#94dbe3","#c9a8ff","#a8e0a0","#e0708c","#f6c86e","#94dbe3"].map(function (c, i) { var x = 14 + i * 23, y = 15 + Math.sin((x / 200) * Math.PI) * 30 * 0.95; return '<path d="M' + x + " " + y + " l20 0 l0 30 l-10 -9 l-10 9z" + '" fill="' + c + '" stroke="' + M_ + '" stroke-width="2.5" stroke-linejoin="round"/>'; }).join("") + "</svg>",
    fogueira: '<svg viewBox="0 0 200 120"><path d="M100 20 C130 50 140 70 125 92 C120 75 110 70 105 60 C102 75 92 82 88 95 C70 80 72 50 100 20Z" fill="#f5b47c" stroke="' + M_ + '" stroke-width="4" stroke-linejoin="round"/><path d="M100 55 C112 70 112 85 104 95 C96 88 92 78 100 55Z" fill="#f6c86e" stroke="' + M_ + '" stroke-width="3"/><path d="M45 110 L155 88 M45 88 L155 110" stroke="' + M_ + '" stroke-width="12" stroke-linecap="round"/><path d="M45 110 L155 88 M45 88 L155 110" stroke="#c9864e" stroke-width="7" stroke-linecap="round"/></svg>',
    milho: '<svg viewBox="0 0 200 120"><g transform="rotate(-20 100 60)"><ellipse cx="100" cy="55" rx="22" ry="45" fill="#f6c86e" stroke="' + M_ + '" stroke-width="4"/>' + [0,1,2,3,4,5].map(function (r) { return '<path d="M80 ' + (25 + r * 12) + " H120" + '" stroke="' + M_ + '" stroke-width="1.5" opacity=".5"/>'; }).join("") + '<path d="M100 105 C70 95 62 60 70 35 C80 60 92 80 100 105Z M100 105 C130 95 138 60 130 35 C120 60 108 80 100 105Z" fill="#a8e0a0" stroke="' + M_ + '" stroke-width="4" stroke-linejoin="round"/></g></svg>',
    pandeiro: '<svg viewBox="0 0 200 120"><circle cx="100" cy="60" r="48" fill="#f6c86e" stroke="' + M_ + '" stroke-width="5"/><circle cx="100" cy="60" r="36" fill="#fff8ef" stroke="' + M_ + '" stroke-width="3"/>' + [0,1,2,3,4,5,6,7].map(function (i) { var a = i / 8 * 6.283; return '<ellipse cx="' + (100 + 42 * Math.cos(a)) + '" cy="' + (60 + 42 * Math.sin(a)) + '" rx="6" ry="4" fill="#c9a8ff" stroke="' + M_ + '" stroke-width="2"/>'; }).join("") + '<path d="M150 20 l8 -8 M158 30 l10 -4 M42 100 l-8 8" stroke="#e0708c" stroke-width="4" stroke-linecap="round"/></svg>',
    serpentina: '<svg viewBox="0 0 200 110"><path d="M10 80 C30 20 50 100 70 40 S110 90 130 30 S170 90 190 20" fill="none" stroke="' + M_ + '" stroke-width="9" stroke-linecap="round"/><path d="M10 80 C30 20 50 100 70 40 S110 90 130 30 S170 90 190 20" fill="none" stroke="#94dbe3" stroke-width="5" stroke-linecap="round"/><path d="M20 30 C40 60 60 0 80 25 S120 10 140 60" fill="none" stroke="' + M_ + '" stroke-width="9" stroke-linecap="round"/><path d="M20 30 C40 60 60 0 80 25 S120 10 140 60" fill="none" stroke="#e0708c" stroke-width="5" stroke-linecap="round"/></svg>',
    sanfona: '<svg viewBox="0 0 200 120"><rect x="20" y="25" width="45" height="75" rx="8" fill="#e0708c" stroke="' + M_ + '" stroke-width="4"/><rect x="135" y="25" width="45" height="75" rx="8" fill="#e0708c" stroke="' + M_ + '" stroke-width="4"/><path d="M65 30 L80 100 L95 30 L110 100 L125 30 L135 100 M65 100 L80 30 L95 100 L110 30 L125 100 L135 30" fill="none" stroke="' + M_ + '" stroke-width="3" stroke-linejoin="round"/>' + [0,1,2,3].map(function (i) { return '<circle cx="35" cy="' + (42 + i * 15) + '" r="4" fill="#fff" stroke="' + M_ + '" stroke-width="2"/><circle cx="50" cy="' + (42 + i * 15) + '" r="4" fill="#fff" stroke="' + M_ + '" stroke-width="2"/>'; }).join("") + '<rect x="150" y="38" width="18" height="50" rx="3" fill="#fff" stroke="' + M_ + '" stroke-width="2.5"/></svg>',
    peixe: '<svg viewBox="0 0 200 110"><path d="M40 55 C70 15 140 15 160 55 C140 95 70 95 40 55Z" fill="#94dbe3" stroke="' + M_ + '" stroke-width="4"/><path d="M40 55 L12 30 L18 55 L12 80Z" fill="#c9a8ff" stroke="' + M_ + '" stroke-width="4" stroke-linejoin="round"/><circle cx="135" cy="48" r="7" fill="#fff" stroke="' + M_ + '" stroke-width="3"/><circle cx="137" cy="48" r="3" fill="' + M_ + '"/><path d="M80 40 Q90 55 80 70 M100 38 Q110 55 100 72" fill="none" stroke="' + M_ + '" stroke-width="2.5"/><path d="M175 20 V45" stroke="' + M_ + '" stroke-width="2"/><path d="M175 45 q8 6 0 12" fill="none" stroke="' + M_ + '" stroke-width="3"/></svg>',
    estrela: '<svg viewBox="0 0 200 120"><path d="M100 10 L118 48 L160 52 L128 80 L138 115 L100 96 L62 115 L72 80 L40 52 L82 48Z" fill="#f6c86e" stroke="' + M_ + '" stroke-width="5" stroke-linejoin="round"/></svg>',
    chapeu: '<svg viewBox="0 0 200 110"><ellipse cx="100" cy="80" rx="90" ry="20" fill="#f6c86e" stroke="' + M_ + '" stroke-width="4"/><path d="M55 78 Q60 20 100 20 Q140 20 145 78" fill="#f6c86e" stroke="' + M_ + '" stroke-width="4"/><path d="M58 64 Q100 74 142 64" fill="none" stroke="#e0708c" stroke-width="8"/><path d="M70 40 L80 55 M100 28 L100 45 M130 40 L120 55" stroke="#c9864e" stroke-width="2.5" stroke-linecap="round"/></svg>'
  };
  function registrar(ds) { for (var k in ds || {}) if (!FIGURAS[k]) FIGURAS[k] = ds[k]; }
  function figura(nome, contorno) {
    var f = FIGURAS[nome] || "";
    return contorno ? f.replace(/fill="#(?!fff\b)[0-9a-fA-F]{3,6}"/g, 'fill="#fff"').replace(/stroke="#(?!16213f)[0-9a-fA-F]{6}" stroke-width="(5|7)"/g, 'stroke="#fff" stroke-width="$1"') : f;
  }
  /* caça-palavras: a mesma lista dá sempre a mesma grade (para o gabarito bater) */
  function cacaGrade(palavras, tam) {
    var semente = 0, s = palavras.join("");
    for (var i = 0; i < s.length; i++) semente = (semente * 31 + s.charCodeAt(i)) >>> 0;
    function rnd() { semente = (semente * 1103515245 + 12345) >>> 0; return semente / 4294967296; }
    var ws = palavras.map(function (w) { return w.toUpperCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^A-Z]/g, ""); });
    tam = Math.max(tam || 10, Math.max.apply(null, ws.map(function (w) { return w.length; })));
    var g = [], r, c;
    for (r = 0; r < tam; r++) { g.push([]); for (c = 0; c < tam; c++) g[r].push(""); }
    var dirs = [[0, 1], [1, 0], [1, 1]];
    ws.forEach(function (w) {
      for (var t = 0; t < 400; t++) {
        var d = dirs[Math.floor(rnd() * dirs.length)], r0 = Math.floor(rnd() * (tam - d[0] * (w.length - 1))), c0 = Math.floor(rnd() * (tam - d[1] * (w.length - 1))), ok = true;
        for (var k = 0; k < w.length; k++) { var x = g[r0 + d[0] * k][c0 + d[1] * k]; if (x && x !== w[k]) { ok = false; break; } }
        if (!ok) continue;
        for (k = 0; k < w.length; k++) g[r0 + d[0] * k][c0 + d[1] * k] = w[k];
        return;
      }
    });
    var AL = "ABCDEFGHIJLMNOPRSTUV";
    for (r = 0; r < tam; r++) for (c = 0; c < tam; c++) if (!g[r][c]) g[r][c] = AL[Math.floor(rnd() * AL.length)];
    return g;
  }
  function blocoData(b, tit) {
    if (b.t === "figura") return '<div class="fig' + (b.grande ? " fig-g" : "") + '">' + figura(b.nome) + (b.legenda ? "<p>" + esc(b.legenda) + "</p>" : "") + "</div>";
    if (b.t === "figuras") return '<div class="figs">' + (b.nomes || []).map(function (n) { return figura(n); }).join("") + "</div>";
    if (b.t === "colorir") return tit(b.titulo || "Para colorir") + '<p class="qt">' + esc(b.enunciado || "Pinte o desenho com as cores que quiser.") + '</p><div class="colorir">' + figura(b.nome, true) + "</div>";
    if (b.t === "cacapalavras") {
      var g = cacaGrade(b.palavras || [], b.tamanho);
      return tit(b.titulo || "Caça-palavras") + (b.enunciado ? '<p class="qt">' + esc(b.enunciado) + "</p>" : "") + '<div class="caca"><table>' + g.map(function (l) { return "<tr>" + l.map(function (x) { return "<td>" + x + "</td>"; }).join("") + "</tr>"; }).join("") + '</table><ul>' + (b.palavras || []).map(function (w) { return '<li><span class="bx"></span>' + esc(w) + "</li>"; }).join("") + "</ul></div>";
    }
    if (b.t === "cruzadinha") return tit(b.titulo || "Cruzadinha") + (b.enunciado ? '<p class="qt">' + esc(b.enunciado) + "</p>" : "") + '<div class="cruz">' + (b.itens || []).map(function (x, i) {
      var w = String(x.resposta || "").toUpperCase().replace(/[^A-ZÀ-Ú]/g, "");
      return '<div class="cruz__l"><p><b>' + (i + 1) + ".</b> " + esc(x.dica) + "</p><span>" + new Array(w.length + 1).join("<i></i>") + "</span></div>";
    }).join("") + "</div>";
    if (b.t === "ligar") {
      var dir = (b.direita || []).slice();
      return tit(b.titulo || "Ligue") + (b.enunciado ? '<p class="qt">' + esc(b.enunciado) + "</p>" : "") + '<div class="ligar"><ul>' + (b.esquerda || []).map(function (x) { return "<li>" + esc(x) + "<i></i></li>"; }).join("") + "</ul><ul>" + dir.map(function (x) { return "<li><i></i>" + esc(x) + "</li>"; }).join("") + "</ul></div>";
    }
    return null;
  }
  function respostaExtra(b) {
    if (b.t === "cacapalavras") return "Caça-palavras: " + (b.palavras || []).join(", ");
    if (b.t === "cruzadinha") return "Cruzadinha: " + (b.itens || []).map(function (x, i) { return i + 1 + ") " + x.resposta; }).join(" · ");
    if (b.t === "ligar") return "Ligue: " + (b.esquerda || []).map(function (x, i) { return x + " → " + (b.pares ? b.pares[i] : ""); }).join(" · ");
    return "";
  }
  function ficha(d) {
    registrar(d.desenhos);
    var bl = [], n = 0;
    function tit(x) { return x ? '<h2 class="h2p"><i></i>' + esc(x) + "</h2>" : ""; }
    bl.push(cabecalho([d.colecao, d.faixa].filter(Boolean).join(" · ")) + "<h1>" + esc(d.titulo) + "</h1>" +
      (d.resumo ? '<p class="sub">' + esc(d.resumo) + "</p>" : "") +
      '<div class="dados"><span>Nome <i>' + esc(d.nome || "") + '</i></span><span class="d">Data <i></i></span></div>');
    (d.blocos || []).forEach(function (b) {
      var it = b.itens || [];
      switch (b.t) {
        case "texto":
          (b.paragrafos || []).forEach(function (p, i) { bl.push((i === 0 ? tit(b.titulo) : "") + '<p class="ler">' + esc(p) + "</p>"); });
          break;
        case "silabas":
          bl.push(tit(b.titulo) + '<div class="sil">' + it.map(function (x) { return "<span>" + esc(x) + "</span>"; }).join("") + "</div>");
          break;
        case "palavras":
          bl.push(tit(b.titulo) + '<div class="pal">' + it.map(function (x) { return "<span>" + esc(x) + "</span>"; }).join("") + "</div>");
          break;
        case "frases":
          bl.push(tit(b.titulo) + '<ul class="fra">' + it.map(function (x) { return '<li><span class="bx"></span>' + esc(x) + "</li>"; }).join("") + "</ul>");
          break;
        case "questao":
          bl.push((b.titulo ? tit(b.titulo) : "") + questao(++n, b));
          break;
        case "desenho":
          bl.push('<div class="des"><p class="qt">' + esc(b.enunciado) + '</p><div class="des__box" style="height:' + (b.altura || 45) + 'mm"></div></div>');
          break;
        case "passos":
          bl.push(tit(b.titulo || "Passo a passo") + '<ol class="pas">' + it.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ol>");
          break;
        case "lista":
          bl.push('<div class="cx2 lst"><p class="rot">' + esc(b.titulo || "") + "</p>" + lista(it) + "</div>");
          break;
        case "dica":
          bl.push('<div class="dica"><p class="rot">' + esc(b.titulo || "Para o adulto") + "</p><p>" + esc(b.texto) + "</p></div>");
          break;
        case "subtitulo":
          bl.push(tit(b.texto));
          break;
        case "tabela":
          bl.push(blocoApostila({ t: "tabela", titulo: b.titulo, cab: b.cab, linhas: b.linhas }));
          break;
        default:
          var x = blocoData(b, tit);
          if (x) bl.push(x);
      }
    });
    /* Kit de atividades: gabarito no fim (as fichas da Nuvi não têm) */
    var qs = (d.blocos || []).filter(function (b) { return b.t === "questao"; });
    if (d.gabarito === true && (qs.length || (d.blocos || []).some(respostaExtra))) {
      bl.push({ quebra: "gab", html: cabecalho("Para quem corrige") + "<h1>Gabarito</h1>" + '<p class="sub">' + esc([d.titulo, d.serie, d.materia].filter(Boolean).join(" · ")) + (bnccTxt(d.bncc) ? ' · <span class="bncc">' + esc(bnccTxt(d.bncc)) + "</span>" : "") + "</p>" });
      bl = bl.concat(qs.map(function (q, i) { return '<div class="gab"><b>' + (i + 1) + "</b><span>" + esc(respostaDe(q)) + "</span></div>"; }));
      (d.blocos || []).forEach(function (b) { var r = respostaExtra(b); if (r) bl.push('<div class="gab"><b>✓</b><span>' + esc(r) + "</span></div>"); });
    }
    return bl;
  }

  /* ---------- apostila (biblioteca do aluno): capa, sumário, capítulos, prática e gabarito ---------- */
  var TIPO_EX = { multipla: "Marque a alternativa", vf: "Verdadeiro ou falso", completar: "Complete", aberta: "Responda", desafio: "Desafio" };
  function blocoApostila(b) {
    switch (b.t) {
      case "h": return '<h2 class="h2p"><i></i>' + esc(b.x) + "</h2>";
      case "p": return '<p class="par">' + esc(b.x) + "</p>";
      case "saiba": return '<div class="saiba"><span class="ic">!</span><b>' + esc(b.titulo || "Você sabia?") + "</b>" + esc(b.x) + "</div>";
      case "tabela":
        return '<table class="tab"><caption>' + esc(b.titulo || "") + "</caption><tr>" + (b.cab || []).map(function (c) { return "<th>" + esc(c) + "</th>"; }).join("") + "</tr>" +
          (b.linhas || []).map(function (l) { return "<tr>" + l.map(function (c) { return "<td>" + esc(c) + "</td>"; }).join("") + "</tr>"; }).join("") + "</table>";
      case "passos": return '<div class="cx2 lst"><p class="rot">' + esc(b.titulo || "Passo a passo") + '</p><ol class="pas">' + (b.itens || []).map(function (i) { return "<li>" + esc(i) + "</li>"; }).join("") + "</ol></div>";
      case "experimento":
        return '<div class="exp"><div class="exp__h">' + esc(b.titulo) + '</div><div class="exp__c"><div><p class="rot">Você vai precisar</p>' + lista(b.materiais) + '</div><div><p class="rot">Como fazer</p><ol class="pas">' +
          (b.passos || []).map(function (i) { return "<li>" + esc(i) + "</li>"; }).join("") + "</ol></div></div>" + (b.pergunta ? '<div class="exp__q">' + esc(b.pergunta) + "</div>" : "") + "</div>";
    }
    return "";
  }
  function exercicioApostila(i, x) {
    var c = '<p class="rot">' + (TIPO_EX[x.t] || "") + '</p><p class="qt" style="padding-top:0">' + esc(x.e) + "</p>";
    if (x.t === "multipla") c += '<ol class="alt">' + (x.a || []).map(function (a, j) { return "<li><span>" + LETRAS[j] + "</span>" + esc(a) + "</li>"; }).join("") + "</ol>";
    else if (x.t === "vf") c += '<ul class="cx">' + (x.itens || []).map(function (it) { return '<li><span class="bx"></span>' + esc(it[0]) + "</li>"; }).join("") + "</ul>";
    else c += '<div class="pauta">' + new Array(x.t === "completar" ? 2 : 3).join("<i></i>") + "</div>";
    return '<section class="q">' + nuvemNumero(i) + "<div>" + c + "</div></section>";
  }
  function respostaApostila(x) {
    if (x.t === "multipla") return "(" + LETRAS[x.c] + ") " + (x.r || (x.a || [])[x.c] || "");
    if (x.t === "vf") return (x.itens || []).map(function (it, k) { return k + 1 + ") " + it[1]; }).join(" · ");
    return x.r || "";
  }
  function apostila(d, tema) {
    var bl = [], caps = d.capitulos || [];
    var num = String(d.serie || "").replace(/\D/g, "").padStart(2, "0") || "01";
    var ed = tema === "editorial";
    if (ed) {
      bl.push({ cheia: "capa", html: '<div class="capa">' + '<div class="marca">' + nuvi() + "Revisô</div>" + '<span class="etq">' + esc(d.etapa || "") + "</span>" +
        '<span class="cnum">' + num + '</span><div class="circ">' + nuvi("cnuvi") + "</div>" + estrelinha("cest1", "e1") + estrelinha("cest2") + '<div class="circ2"></div>' +
        '<div class="ctxt"><p class="mono">' + esc(d.serie || "") + ' · Apostila de estudo</p><p class="cmat">' + esc(d.materia || "") + '</p><p class="ctit">' + esc(d.titulo || "") + "</p></div>" + ondas(sorteio(d.titulo || "x")) + "</div>" });
    } else {
      bl.push(cabecalho(["Apostila", d.serie, d.materia].filter(Boolean).join(" · ")) + "<h1>" + esc(d.titulo) + '</h1><p class="sub">' + esc(d.subtitulo || "") + "</p>" +
        '<div class="dados"><span>Nome <i>' + esc(d.nome || "") + '</i></span><span class="d">Turma <i></i></span></div>');
    }
    bl.push({ quebra: "n", html: '<h2 class="h2p"><i></i>O que tem nesta apostila</h2>' });
    caps.forEach(function (c, k) {
      bl.push('<div class="sumit"><span>' + String(k + 1).padStart(2, "0") + "</span><div><b>" + esc(c.titulo) + "</b><small>" + esc((c.bncc || []).map(function (b) { return [].concat(b)[0]; }).join(" · ")) + "</small></div></div>");
    });
    bl.push('<div class="sumit"><span style="color:' + ROSA + '">✓</span><div><b>Gabarito</b><small>Respostas de todos os exercícios</small></div></div>');
    if (d.apresentacao) bl.push('<div class="apres">' + nuvi() + "<p>" + esc(d.apresentacao) + "</p></div>");
    caps.forEach(function (c, k) {
      var n = String(k + 1).padStart(2, "0");
      var apr = "<ul>" + (c.aprender || []).map(function (a) { return "<li>" + esc(a) + "</li>"; }).join("") + "</ul>";
      var bn = (c.bncc || []).map(function (b) { b = [].concat(b); return esc(b[0]) + (b[1] ? ": " + esc(b[1]) : ""); }).join(" · ");
      if (ed) bl.push({ cheia: "abre", html: '<div class="abre"><div class="metade"></div><span class="anum">' + n + '</span><div class="acirc">' + nuviLendo() + "</div>" + estrelinha("aest", "e1") + '<div class="apt"></div>' +
        '<div class="abloco"><p class="mono">Capítulo ' + n + " · " + esc(d.materia || "") + " · " + esc(d.serie || "") + "</p><h1>" + esc(c.titulo) + '</h1><div class="aapr"><b>Neste capítulo você vai aprender</b>' + apr + "</div></div>" +
        (bn ? '<div class="abncc">BNCC · ' + bn + "</div>" : "") + ondinha() + "</div>" });
      else bl.push({ quebra: "n", html: '<p class="rot">Capítulo ' + n + '</p><h1 class="h1p" style="font-size:22pt">' + esc(c.titulo) + '</h1><div class="cx2 lst"><p class="rot">Neste capítulo você vai aprender</p>' + apr + "</div>" + (bn ? '<p class="ref">BNCC · ' + bn + "</p>" : "") });
      (c.blocos || []).forEach(function (b, i) { bl.push(ed && i === 0 ? { quebra: "n", html: blocoApostila(b) } : blocoApostila(b)); });
      bl.push({ quebra: "n", html: '<div class="prat"><span>' + n + "</span><div><b>Hora de praticar</b><small>Capítulo " + n + " · " + esc(c.titulo) + "</small></div></div>" });
      (c.exercicios || []).forEach(function (x, i) { bl.push(exercicioApostila(i + 1, x)); });
    });
    bl.push({ quebra: "n", html: '<h2 class="h2p"><i></i>Gabarito</h2>' });
    caps.forEach(function (c, k) {
      bl.push('<div class="gabc"><h4>' + String(k + 1).padStart(2, "0") + " · " + esc(c.titulo) + "</h4>" + (c.exercicios || []).map(function (x, i) { return "<p><b>" + (i + 1) + ".</b> " + esc(respostaApostila(x)) + "</p>"; }).join("") + "</div>");
    });
    if (ed) bl.push({ cheia: "fim", html: '<div class="fimp">' + estrelinha("fest1", "e1") + estrelinha("fest2") + '<div class="ft"><h1>Parabéns por chegar até aqui!</h1><p>Continue estudando com a Revisô: tire foto das revisões da escola e gere versões novas, ou use o modo Estude mais para praticar.</p></div><div class="fmarca">' + nuvi() + "Revisô</div>" + ondas(sorteio("fim")) + "</div>" });
    return bl;
  }

  /* ---------- ABNT (versão simples do professor) ---------- */
  function abntIdent(linhas) {
    return '<table class="ident">' + linhas.map(function (l) {
      return "<tr>" + l.map(function (c) { return "<td" + (l.length === 1 ? ' colspan="2"' : "") + "><b>" + esc(c[0]) + ":</b> " + esc(c[1] || "") + "</td>"; }).join("") + "</tr>";
    }).join("") + "</table>";
  }
  /* cabeçalho que o professor escolheu (Perfil → Meu cabeçalho); sem ele, fica o de sempre */
  function cabecalhoABNT(d, ident, aluno) {
    var c = d.cab;
    if (!c || !c.modelo) return null;
    var L = c.linhas || {}, la = [];
    if (aluno) {
      if (L.nome !== false) la.push("Nome: ________________________________");
      if (L.numero) la.push("Nº: _____");
      if (L.data !== false) la.push("Data: ___/___/____");
    }
    var linhaAluno = la.length ? '<p class="cab-al">' + la.join("&nbsp;&nbsp;&nbsp;") + "</p>" : "";
    var escola = esc(d.escola || c.escola || "NOME DA ESCOLA");
    var slogan = c.slogan ? '<p class="cab-sl">' + esc(c.slogan) + "</p>" : "";
    var turma = [c.turma, c.turno, c.periodo].filter(Boolean).join(" · ");
    var instr = aluno && c.instrucoes ? '<p class="cab-in"><b>Instruções:</b> ' + esc(c.instrucoes) + "</p>" : "";
    if (c.modelo === "imagem" && c.imagem) return '<div class="cab-p"><img class="cab-img" src="' + c.imagem + '" alt="">' + linhaAluno + "</div>" + instr;
    if (c.modelo === "simples") return '<div class="cab-p cab-s"><p><b>' + escola + "</b><span>" + esc(turma || d.serie || "") + "</span></p>" + linhaAluno + "</div>" + instr;
    if (c.modelo === "prova") {
      var logo = c.logo ? '<img src="' + c.logo + '" alt="">' : "";
      return '<table class="cab-t"><tr><td class="cab-lg">' + logo + '</td><td class="cab-m"><p class="cab-e">' + escola + "</p>" + slogan +
        (c.rede ? '<p class="cab-r">' + esc(c.rede) + "</p>" : "") + '<p class="cab-r">Prof.(a) ' + esc(d.professor || "") + " · " + esc(d.materia || "") + (turma ? " · " + esc(turma) : "") + "</p></td>" +
        (aluno && L.nota !== false ? '<td class="cab-n">NOTA<i></i></td>' : "") + "</tr>" + (la.length ? '<tr><td colspan="3">' + la.join("&nbsp;&nbsp;&nbsp;") + "</td></tr>" : "") + "</table>" + instr;
    }
    var id = ident.slice();
    if (turma) id.splice(1, 0, [["Turma", turma]]);
    return '<p class="esc">' + escola + "</p>" + slogan + abntIdent(id) + linhaAluno + instr;
  }
  function abntLista(xs) {
    xs = xs || [];
    return "<ul>" + xs.map(function (x, i) { return "<li>" + esc(x) + (i === xs.length - 1 ? "." : ";") + "</li>"; }).join("") + "</ul>";
  }
  var REF_BNCC = "BRASIL. Ministério da Educação. <b>Base Nacional Comum Curricular</b>. Brasília: MEC, 2018.";
  function planoABNT(a) {
    var bl = [];
    var idP = [[["Professor(a)", a.professor], ["Componente", a.materia]], [["Ano/série", a.serie], ["Duração", a.duracao]], [["Habilidade da BNCC", [].concat(a.bncc || []).join(", ")]]];
    bl.push((cabecalhoABNT(a, idP, false) || '<p class="esc">' + esc(a.escola || "NOME DA ESCOLA") + "</p>" + abntIdent(idP)) +
      "<h1>Plano de aula: " + esc(a.titulo) + "</h1>");
    bl.push("<h2>1 Objetivos</h2>" + abntLista(a.objetivos));
    bl.push("<h2>2 Recursos didáticos</h2>" + abntLista(a.materiais));
    (a.etapas || []).forEach(function (s, i) {
      var p = "<p><b>" + (i + 1) + ". " + esc(s.nome) + " (" + esc(s.min) + " min).</b> " + esc(s.texto) + "</p>";
      bl.push(i === 0 ? "<h2>3 Desenvolvimento</h2>" + p : p);
    });
    var n = 4;
    [["Avaliação", a.avaliacao], ["Adaptação e inclusão", a.adaptacao], ["Tarefa de casa", a.casa]].forEach(function (x) {
      if (x[1]) bl.push("<h2>" + n++ + " " + x[0] + "</h2><p>" + esc(x[1]) + "</p>");
    });
    bl.push('<div class="refs"><h2>Referências</h2><p>' + REF_BNCC + "</p></div>");
    return bl;
  }
  function materialABNT(d) {
    var bl = [];
    var aluno = /Prova|Lista/.test(d.tipo || "");
    var idM = [[["Professor(a)", d.professor], ["Componente", d.materia]], [["Ano/série", d.serie], ["Tipo", d.tipo]]].concat(
      (d.habilidades || []).length ? [[["Habilidades da BNCC", d.habilidades.join(", ")]]] : []);
    bl.push((cabecalhoABNT(d, idM, aluno) || '<p class="esc">' + esc(d.escola || "NOME DA ESCOLA") + "</p>" +
      abntIdent(idM.concat(aluno ? [[["Aluno(a)", ""], ["Data", "___/___/____"]]] : []))) +
      "<h1>" + esc(d.titulo) + "</h1>");
    var n = 1;
    (d.secoes || []).forEach(function (s) {
      var num = n++;
      (s.paragrafos || []).forEach(function (p, i) { bl.push((i === 0 ? "<h2>" + num + " " + esc(s.titulo) + "</h2>" : "") + "<p>" + esc(p) + "</p>"); });
    });
    (d.questoes || []).forEach(function (q, i) {
      var alts = q.alternativas || [];
      bl.push((i === 0 ? "<h2>" + n++ + " Questões</h2>" : "") + '<p class="q-abnt"><b>' + (i + 1) + ".</b> " + esc(q.enunciado) + "</p>" +
        (alts.length ? '<p class="alt-abnt">' + alts.map(function (a, j) { return "(" + LETRAS[j] + ") " + esc(a); }).join("<br>") + "</p>" : '<p class="alt-abnt">______________________________________________</p>'));
    });
    if (d.gabarito && (d.questoes || []).length)
      bl.push({ quebra: "gab", html: "<h1>Gabarito</h1>" + d.questoes.map(function (q, i) { return '<p class="q-abnt"><b>' + (i + 1) + ".</b> " + esc(respostaDe(q)) + "</p>"; }).join("") });
    var refs = (d.referencias || []).length ? d.referencias.map(esc) : [REF_BNCC];
    bl.push('<div class="refs"><h2>Referências</h2>' + refs.map(function (r) { return "<p>" + r + "</p>"; }).join("") + "</div>");
    return bl;
  }

  /* ---------- estilos ---------- */
  function css(base) {
    return "@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}" +
      "html{-webkit-print-color-adjust:exact;print-color-adjust:exact}" +
      "body{font-family:Archivo,Inter,'DejaVu Sans',sans-serif;color:" + MARINHO + ";font-size:11pt;line-height:1.45}" +
      "@media screen{html{background:#8a8f9e}body{padding:12px 0}.pg{margin:0 auto 12px;box-shadow:0 4px 20px rgba(0,0,0,.25)}}" +
      ".pg{width:210mm;height:297mm;position:relative;overflow:hidden;break-after:page;background:linear-gradient(170deg,#d9d2ee 0%,#c7d6ef 45%,#b9cbe9 100%)}" +
      ".pg:last-child{break-after:auto}" +
      ".jornal{position:absolute;background:#ecebe6 url(" + base + "jornal.jpg) center/cover;overflow:hidden}" +
      ".jornal-txt{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:3mm;padding:3mm;font-family:'DejaVu Serif',Georgia,serif;font-size:5.2pt;line-height:1.28;color:#4a4a4a;text-align:justify}" +
      ".jornal-txt b{display:block;font-size:7.5pt;line-height:1.1;margin-bottom:1.5mm;color:#222}" +
      ".j1{right:-4mm;top:-3mm;width:118mm;height:70mm;transform:rotate(180deg)}.j2{left:-6mm;top:22mm;width:26mm;height:190mm;transform:rotate(180deg)}.j3{right:-3mm;top:178mm;width:20mm;height:58mm;transform:rotate(2deg)}" +
      ".bloco{position:absolute}.b1{right:-6mm;top:60mm;width:24mm;height:130mm;background:linear-gradient(180deg,#8fa7d4,#a9a3d6)}.b2{left:-5mm;top:205mm;width:22mm;height:60mm;background:#9cb1dc}" +
      ".folha-s{position:absolute;left:10mm;top:11mm;right:12mm;bottom:12mm}" +
      ".folha-somb{position:absolute;inset:0;border-radius:1.5mm;background:rgba(22,33,63,.13)}.folha-somb.a{transform:translate(1.2mm,2.4mm)}.folha-somb.b{transform:translate(.6mm,1.2mm)}" +
      ".folha{position:absolute;inset:0;border-radius:1.2mm;background:#fbf5ec url(" + base + "papel.jpg) center/cover}" +
      ".miolo{position:absolute;left:17mm;right:15mm;top:20mm;bottom:64mm;overflow:hidden}" +
      ".estrelas{position:absolute;left:-2mm;top:-1mm;width:46mm;z-index:3}" +
      ".ondas{position:absolute;left:0;bottom:0;width:210mm;height:70mm;z-index:2}" +
      ".nuvi-grande{position:absolute;left:5mm;bottom:9mm;width:50mm;z-index:4}" +
      ".rod{position:absolute;right:9mm;bottom:3.5mm;z-index:5;font:500 7pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;letter-spacing:.06em;color:#fff}.rod svg{display:none}" +
      /* conteúdo */
      ".cab{display:flex;gap:3mm;align-items:center;margin-bottom:5mm}" +
      ".marca{display:flex;align-items:center;gap:1.6mm;font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-size:12pt}.marca svg{width:9mm;height:9mm}" +
      ".tag{font:500 7.5pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;letter-spacing:.08em;text-transform:uppercase;background:" + MARINHO + ";color:#fff6ec;padding:1.2mm 2.6mm;border-radius:10mm}" +
      "h1{font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-size:30pt;line-height:1;letter-spacing:-.02em}" +
      ".sub{margin-top:2mm;font-size:10pt;color:#3c4a6e}" +
      ".bncc{font:500 8pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;background:#cfe2f5;padding:.6mm 1.8mm;border-radius:2mm;white-space:nowrap}" +
      ".dados{display:flex;gap:6mm;margin:6mm 0;font-size:9.5pt;font-weight:600}.dados span{display:flex;align-items:end;gap:2mm;flex:1}.dados .d{flex:0 0 46mm}" +
      ".dados i{flex:1;border-bottom:1.2pt dashed #8a93ad;min-height:4mm;font-style:normal;font-weight:500}" +
      ".q{display:grid;grid-template-columns:12mm 1fr;gap:3mm;margin-bottom:5.2mm}" +
      ".qn{position:relative;width:12mm;height:12mm}.qn svg{width:12mm;height:12mm}" +
      ".qn span{position:absolute;inset:0;display:grid;place-items:center;padding-top:1.4mm;font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-size:11pt}" +
      ".qt{font-size:11pt;font-weight:500;padding-top:2.2mm}" +
      ".alt{list-style:none;display:grid;grid-template-columns:1fr 1fr;gap:1.6mm 4mm;margin-top:2.2mm}" +
      ".alt li{display:flex;align-items:center;gap:2mm;font-size:10pt;background:rgba(255,255,255,.55);border:.8pt solid rgba(22,33,63,.18);border-radius:3mm;padding:1.4mm 2.4mm}" +
      ".alt li span{flex:none;width:5.2mm;height:5.2mm;border-radius:50%;border:1.1pt solid " + MARINHO + ";display:grid;place-items:center;font:600 7.5pt 'IBM Plex Mono','DejaVu Sans Mono',monospace}" +
      ".cx{list-style:none;margin-top:2.2mm;display:grid;gap:1.8mm}.cx li{display:flex;align-items:center;gap:2.4mm;font-size:10pt}" +
      ".bx{flex:none;width:7mm;height:5.6mm;border:1.1pt solid " + MARINHO + ";border-radius:1.4mm;background:rgba(255,255,255,.6)}" +
      ".pauta{margin-top:2mm;display:grid;gap:5.5mm;padding-top:3mm}.pauta i{display:block;border-bottom:1pt solid #9aa3bb}" +
      ".fim{margin-top:4mm;font-weight:600;font-size:10pt;color:#5b4a8c;padding-left:15mm}" +
      ".gab{display:grid;grid-template-columns:9mm 1fr;align-items:center;font-size:10.5pt;background:rgba(255,255,255,.55);border-radius:3mm;padding:2mm 3mm;margin-top:2.4mm}" +
      ".gab b{font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;color:" + ROSA + ";font-size:12pt}" +
      "" +
      ".topo{display:flex;gap:4mm;align-items:center;margin-bottom:4mm}" +
      ".big{font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-stretch:70%;font-size:54pt;line-height:.8;color:" + ROSA + ";letter-spacing:-.04em}" +
      ".h1p{font-size:19pt;line-height:1.05;text-transform:uppercase}" +
      ".chips{display:flex;flex-wrap:wrap;gap:1.5mm;margin-top:2mm}.chips span{font:500 7.5pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;background:#cfe2f5;border-radius:2mm;padding:.6mm 2mm}" +
      ".topo+.dados,.chips+.dados{margin:4mm 0}" +
      ".duas{display:grid;grid-template-columns:1fr 1fr;gap:3mm}.tres{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm;margin-top:4mm}" +
      ".cx2{background:rgba(207,226,245,.6);border-radius:3mm;padding:3mm 3.5mm;font-size:9.5pt;line-height:1.4}.cx2 ul{margin-left:4mm}" +
      ".rot{font:600 7pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;letter-spacing:.08em;text-transform:uppercase;color:" + ROSA + ";margin-bottom:1.2mm}" +
      ".h2p{display:flex;align-items:center;gap:2.5mm;font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-size:13pt;text-transform:uppercase;margin:5mm 0 1.5mm}" +
      ".h2p i{width:4mm;height:4mm;border-radius:50%;background:" + ROSA + "}" +
      ".et{display:grid;grid-template-columns:13mm 1fr;gap:3mm;align-items:baseline;padding:2mm 0;border-bottom:.7pt solid rgba(22,33,63,.18);font-size:10pt}" +
      ".et__m b{font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-size:15pt;line-height:1}.et__m small{display:block;font:500 6pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;color:#4a5472}" +
      ".par{font-size:10.5pt;margin-bottom:2.5mm;text-align:justify}" +
      ".ref{margin-top:3mm;font:7pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;color:#4a5472}" +
      /* fichas: letra grande para quem está aprendendo a ler */
      ".ler{font-size:13.5pt;line-height:1.75;margin-bottom:3mm}" +
      ".sil{display:flex;flex-wrap:wrap;gap:3.5mm;margin:2mm 0 4mm}.sil span{min-width:20mm;padding:2.5mm 4mm;border-radius:4mm;background:#fff;border:1.3pt solid " + MARINHO + ";box-shadow:0 1.2mm 0 " + MARINHO + ";font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-size:22pt;line-height:1;text-align:center}" +
      ".pal{display:flex;flex-wrap:wrap;gap:2.5mm;margin:2mm 0 4mm}.pal span{font-weight:700;font-size:14pt;padding:1.6mm 3.6mm;border-radius:3mm;background:#cfe2f5}" +
      ".fra{list-style:none;display:grid;gap:2.5mm;margin:2mm 0 4mm}.fra li{display:flex;align-items:center;gap:3mm;font-size:14pt;font-weight:600}" +
      ".fig{text-align:center;margin:2mm 0 4mm}.fig svg{width:46mm;height:auto}.fig.fig-g svg{width:88mm;max-height:70mm}.fig p{font-size:9pt;opacity:.75}" +
      ".figs{display:flex;justify-content:space-around;align-items:center;gap:4mm;margin:1mm 0 4mm}.figs svg{width:34mm;height:auto}" +
      ".colorir{text-align:center;margin:2mm 0 5mm;padding:4mm;border:1.4pt dashed #8a93ad;border-radius:4mm;background:#fff}.colorir svg{width:120mm;height:auto}" +
      ".q.q-fig{grid-template-columns:12mm 1fr 28mm}.qfig svg{width:28mm;height:auto}" +
      ".caca{display:flex;gap:6mm;align-items:flex-start;margin:2mm 0 5mm}.caca table{border-collapse:collapse;background:#fff}.caca td{width:6mm;height:6mm;border:.8pt solid #9aa3bd;text-align:center;font-weight:800;font-size:9.5pt}.caca ul{list-style:none;display:grid;gap:2mm;font-weight:700}.caca li{display:flex;gap:2mm;align-items:center}" +
      ".cruz{display:grid;gap:3mm;margin:2mm 0 5mm}.cruz__l p{margin:0 0 1mm}.cruz__l span{display:flex;gap:1mm}.cruz__l i{width:7mm;height:7mm;border:1pt solid " + MARINHO + ";background:#fff;border-radius:1mm}" +
      ".ligar{display:flex;justify-content:space-between;gap:20mm;margin:2mm 0 5mm}.ligar ul{list-style:none;display:grid;gap:4mm;flex:1}.ligar li{display:flex;align-items:center;gap:3mm;justify-content:space-between;font-weight:600;padding:2mm 3mm;border-radius:3mm;background:#fff;border:1pt solid #cfd6e6}.ligar i{width:3.5mm;height:3.5mm;border-radius:50%;background:" + MARINHO + ";flex:none}" +
      ".des{margin:2mm 0 5mm}.des__box{margin-top:2mm;border:1.4pt dashed #8a93ad;border-radius:4mm;background:rgba(255,255,255,.55)}" +
      ".pas{margin:1mm 0 4mm 6mm;display:grid;gap:2mm;font-size:11pt}.pas li{padding-left:1mm}.pas li::marker{font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;color:" + ROSA + "}" +
      ".lst{margin:2mm 0 4mm}.dica{margin:2mm 0 4mm;padding:3mm 4mm;border-radius:3mm;background:rgba(224,112,140,.12);font-size:10pt}" +
      /* editorial misto (materiais da biblioteca): estrutura editorial + Nuvi, estrelas e ondinha no canto */
      ".pg.edit{background:#fbf7f1}.edit .miolo{left:17mm;right:17mm;top:24mm;bottom:26mm}" +
      ".ed-topo{position:absolute;left:17mm;right:17mm;top:11mm;display:flex;justify-content:space-between;font:500 7.5pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;letter-spacing:.06em;text-transform:uppercase;border-bottom:1.4pt solid " + MARINHO + ";padding-bottom:2mm;color:#3a4560}.ed-topo b{color:" + ROSA + "}" +
      ".ed-estrela{position:absolute;right:6mm;top:3mm;width:9mm;transform:rotate(12deg)}" +
      ".ondinha{position:absolute;right:0;bottom:0;width:62mm;height:23mm}" +
      ".edit .rod{left:17mm;right:auto;bottom:8mm;display:flex;align-items:center;gap:2mm;color:#3a4560;letter-spacing:.04em}.edit .rod svg{display:block;width:6mm;height:6mm}" +
      ".pg.cheia{background:#fbf7f1}.pg.cheia>div,.pg.cheia>div>div{position:absolute;inset:0}" +
      ".capa{background:#cfe2f5;overflow:hidden}.capa .marca{position:absolute;left:16mm;top:12mm}.capa .etq{position:absolute;right:16mm;top:13mm;font:500 8pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;letter-spacing:.06em;text-transform:uppercase}" +
      ".cnum{position:absolute;left:12mm;top:22mm;font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-stretch:62%;font-size:280pt;line-height:.8;letter-spacing:-.04em;color:" + MARINHO + "}" +
      ".capa .circ{position:absolute;right:-28mm;top:58mm;width:140mm;height:140mm;border-radius:50%;background:" + MARINHO + "}.cnuvi{position:absolute;left:18%;top:22%;width:58%;height:58%}" +
      ".cest1{position:absolute;right:96mm;top:62mm;width:26mm;transform:rotate(-10deg)}.cest2{position:absolute;right:20mm;top:44mm;width:16mm;transform:rotate(14deg)}" +
      ".capa .circ2{position:absolute;right:60mm;top:176mm;width:28mm;height:28mm;border-radius:50%;background:" + ROSA + "}" +
      ".ctxt{position:absolute;left:16mm;right:16mm;bottom:78mm}.ctxt .mono{font:500 9pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;letter-spacing:.08em;text-transform:uppercase}" +
      ".cmat{font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-stretch:70%;font-size:52pt;line-height:.9;text-transform:uppercase}.ctit{font-size:19pt;margin-top:3mm}" +
      ".capa .ondas,.fimp .ondas{height:62mm}" +
      ".abre{background:" + MARINHO + ";color:#fff;overflow:hidden}.abre .metade{position:absolute;right:0;top:0;bottom:0;width:44%;background:#24335a}" +
      ".anum{position:absolute;left:12mm;top:14mm;font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-stretch:62%;font-size:230pt;line-height:.8;color:#cfe2f5;letter-spacing:-.04em}" +
      ".acirc{position:absolute;right:18mm;top:36mm;width:86mm;height:86mm;border-radius:50%;background:#cfe2f5;border:6mm solid " + MARINHO + "}.acirc .nuvi-grande{position:absolute;left:14%;top:16%;width:72%;bottom:auto}" +
      ".aest{position:absolute;right:14mm;top:26mm;width:22mm;transform:rotate(12deg)}.apt{position:absolute;right:16mm;top:128mm;width:16mm;height:16mm;border-radius:50%;background:" + ROSA + "}" +
      ".abloco{position:absolute;left:14mm;right:14mm;top:148mm}.abloco .mono{font:500 8.5pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;letter-spacing:.08em;text-transform:uppercase;color:#9cc3e6;margin-bottom:5mm}" +
      ".abloco h1{color:#fff;font-stretch:72%;text-transform:uppercase;font-size:34pt;line-height:.95;max-width:125mm}" +
      ".aapr{margin-top:8mm;max-width:120mm}.aapr b{display:block;font:500 8.5pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;letter-spacing:.06em;text-transform:uppercase;color:" + ROSA + ";margin-bottom:2mm}" +
      ".aapr ul{list-style:none}.aapr li{padding:2mm 0 2mm 8mm;border-top:1px solid rgba(255,255,255,.18);position:relative;font-size:11pt}.aapr li::before{content:'';position:absolute;left:0;top:3.6mm;width:3.6mm;height:3.6mm;border-radius:50%;background:#cfe2f5}" +
      ".abncc{position:absolute;left:14mm;right:70mm;bottom:12mm;font:7.5pt/1.4 'IBM Plex Mono','DejaVu Sans Mono',monospace;color:#9cc3e6;border-top:1px solid rgba(255,255,255,.18);padding-top:2.5mm}" +
      ".abre .ondinha{width:58mm;height:22mm}" +
      ".fimp{background:" + MARINHO + ";color:#fff;overflow:hidden}.ft{position:absolute;left:18mm;right:18mm;top:44mm}.ft h1{color:#fff;font-stretch:72%;font-size:38pt;text-transform:uppercase;line-height:.95}.ft p{margin-top:6mm;max-width:120mm;color:#d6e2f2;font-size:12pt}" +
      ".fest1{position:absolute;right:30mm;top:20mm;width:30mm}.fest2{position:absolute;right:68mm;top:34mm;width:16mm}.fmarca{position:absolute;left:18mm;top:150mm;display:flex;gap:3mm;align-items:center;font-weight:900;font-size:16pt}.fmarca svg{width:14mm;height:14mm}" +
      /* blocos da apostila */
      ".saiba{margin:4mm 0;padding:4.5mm 5mm 4.5mm 24mm;background:" + MARINHO + ";color:#fff;border-radius:5mm;position:relative;font-size:10.5pt}.saiba .ic{position:absolute;left:5mm;top:50%;transform:translateY(-50%);width:14mm;height:14mm;border-radius:50%;background:" + ROSA + ";display:grid;place-items:center;font-weight:900;font-size:18pt}" +
      ".saiba b{display:block;font:500 8pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;letter-spacing:.06em;text-transform:uppercase;color:#cfe2f5;margin-bottom:1mm}" +
      ".tab{width:100%;border-collapse:collapse;margin:2mm 0 4mm;font-size:9.5pt}.tab caption{text-align:left;font:600 7.5pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;letter-spacing:.06em;text-transform:uppercase;color:" + ROSA + ";padding-bottom:1.5mm}" +
      ".tab th{background:" + MARINHO + ";color:#fff;text-align:left;padding:2mm 2.5mm}.tab td{padding:2mm 2.5mm;border-bottom:1px solid #c9d3e3;vertical-align:top}.tab tr:nth-child(even) td{background:#eef4fb}" +
      ".exp{margin:4mm 0;border:1.6pt solid " + MARINHO + ";border-radius:5mm;overflow:hidden;font-size:9.8pt}.exp__h{background:" + ROSA + ";color:#fff;padding:2.5mm 5mm;font-weight:800}.exp__c{display:grid;grid-template-columns:1fr 1.5fr;gap:5mm;padding:4mm 5mm}.exp__c ul{margin-left:4mm}.exp__q{background:#eef4fb;padding:2.5mm 5mm;font-weight:600}" +
      ".sumit{display:grid;grid-template-columns:26mm 1fr;align-items:center;border-bottom:1px solid #c9d3e3;padding:2.4mm 0}.sumit span{font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-stretch:62%;font-size:36pt;line-height:1;color:#9cc3e6}.sumit b{font-size:13pt;display:block}.sumit small{font:7.5pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;color:#4a5472}" +
      ".apres{margin:6mm 0;padding:5mm;background:#cfe2f5;border-radius:5mm;display:grid;grid-template-columns:22mm 1fr;gap:5mm;align-items:center;font-size:10.5pt}.apres svg{width:22mm;height:22mm}" +
      ".prat{display:flex;align-items:flex-end;gap:4mm;border-bottom:1.4pt solid " + MARINHO + ";padding-bottom:2.5mm;margin-bottom:5mm}.prat span{font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-stretch:62%;font-size:44pt;line-height:.8;color:" + ROSA + "}.prat b{display:block;font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-size:20pt;text-transform:uppercase;line-height:1}.prat small{font:7.5pt 'IBM Plex Mono','DejaVu Sans Mono',monospace;color:#4a5472}" +
      ".gabc{margin-bottom:4mm}.gabc h4{font-family:Archivo,'Archivo Black',sans-serif;font-weight:900;font-size:11pt;text-transform:uppercase;border-bottom:1pt solid " + MARINHO + ";padding-bottom:1mm;margin-bottom:1.5mm}.gabc p{font-size:9pt;margin-bottom:.6mm}" +
      ".branco .saiba{background:none;color:inherit;border:1.2pt solid " + MARINHO + "}.branco .saiba b{color:" + ROSA + "}.branco .tab th{background:none;color:inherit;border-bottom:1.2pt solid " + MARINHO + "}.branco .tab tr:nth-child(even) td,.branco .exp__q,.branco .apres{background:none}.branco .exp__h{background:none;color:inherit;border-bottom:1pt solid " + MARINHO + "}" +
      /* simples da família: papel branco com a Nuvi */
      ".pg.branco{background:#fff}.branco .miolo{left:18mm;right:18mm;top:16mm;bottom:22mm}" +
      ".branco .sil span{box-shadow:none}.branco .pal span{background:none;border:1pt solid #cfd6e6}.branco .dica{background:none;border:1pt solid #e8c3ce}.branco .des__box{background:none}" +
      ".branco .alt li,.branco .gab{background:none}.branco .bx{background:none}.branco .cx2{background:none;border:1pt solid #cfd6e6}" +
      ".branco .rod{left:18mm;right:18mm;bottom:9mm;display:flex;align-items:center;gap:2mm;border-top:.8pt solid #dfe3ee;padding-top:2.5mm;color:#6b7591}.branco .rod svg{display:block;width:6mm;height:6mm}" +
      /* ABNT: margens 3/2 cm, Arial 12, espaço 1,5, NBR 6023 */
      ".pg.abnt{background:#fff;color:#000;font-family:Arial,'Liberation Sans',Arimo,sans-serif;font-size:12pt;line-height:1.5;text-align:justify}" +
      ".abnt .miolo{left:30mm;right:20mm;top:30mm;bottom:20mm}" +
      ".abnt .pn{position:absolute;right:20mm;top:20mm;font-size:10pt}" +
      ".abnt .rod{left:30mm;right:auto;bottom:8mm;color:#777;font:8pt Arial,'Liberation Sans',sans-serif;letter-spacing:0}" +
      ".abnt .esc{text-align:center;font-weight:bold;text-transform:uppercase}" +
      ".abnt .cab-sl{text-align:center;text-indent:0;font-style:italic;font-size:10pt;margin:0}.abnt .cab-al{text-indent:0;margin:6pt 0}.abnt .cab-in{text-indent:0;border:.6pt solid #000;padding:2pt 6pt;font-size:10pt;margin:0 0 12pt}" +
      ".abnt .cab-t{width:100%;border-collapse:collapse;margin:0 0 8pt;font-size:10pt;line-height:1.3}.abnt .cab-t td{border:.6pt solid #000;padding:3pt 6pt;vertical-align:middle}" +
      ".abnt .cab-lg{width:22mm;text-align:center}.abnt .cab-lg img{max-width:18mm;max-height:18mm}.abnt .cab-n{width:24mm;text-align:center;font-size:9pt}.abnt .cab-n i{display:block;height:12mm;border:.6pt solid #000;margin-top:2pt}" +
      ".abnt .cab-t p{text-indent:0;margin:0;text-align:center}.abnt .cab-e{font-weight:bold;text-transform:uppercase}.abnt .cab-r{font-size:9pt}" +
      ".abnt .cab-s{border-bottom:1.2pt solid #000;margin-bottom:10pt}.abnt .cab-s p{text-indent:0;display:flex;justify-content:space-between;gap:8pt}.abnt .cab-img{display:block;width:100%;max-height:40mm;object-fit:contain;margin-bottom:4pt}" +
      ".abnt .ident{margin:12pt 0 18pt;border-collapse:collapse;width:100%}.abnt .ident td{border:.6pt solid #000;padding:2pt 6pt;vertical-align:top}" +
      ".abnt h1{font:bold 12pt/1.5 Arial,'Liberation Sans',sans-serif;text-transform:uppercase;text-align:center;margin:0 0 18pt;letter-spacing:0}" +
      ".abnt h2{font:bold 12pt/1.5 Arial,'Liberation Sans',sans-serif;text-transform:uppercase;margin:18pt 0 6pt}" +
      ".abnt p{text-indent:1.25cm;margin:0 0 6pt}.abnt ul{margin:0 0 6pt 1.75cm}" +
      ".abnt .q-abnt{text-indent:0}.abnt .alt-abnt{text-indent:0;margin-left:1cm}" +
      ".abnt .refs h2{text-align:center}.abnt .refs p{text-indent:0;text-align:left;line-height:1;margin-bottom:12pt}";
  }

  /* ---------- montagem e paginação ---------- */
  function paginador(imprimir) {
    return "<script>(function(){" +
      "function pronto(){var fonte=document.getElementById('fonte'),pgs=[],miolo=null;" +
      "function nova(t){var m=document.getElementById('m-'+t)||document.getElementById('m-n')||document.getElementById('m-1');var p=m.content.firstElementChild.cloneNode(true);document.body.appendChild(p);pgs.push(p);miolo=p.querySelector('.miolo');}" +
      "var forca=false,vazia=true;" +
      "function cheia(b){var m=document.getElementById('m-cheia');var p=m.content.firstElementChild.cloneNode(true);document.body.appendChild(p);pgs.push(p);p.appendChild(b);forca=true;}" +
      "Array.prototype.slice.call(fonte.children).forEach(function(b){" +
      "if(b.dataset.cheia){cheia(b);return;}" +
      "if(vazia){nova('1');vazia=false;forca=false;}" +
      "else if(forca||(b.dataset.quebra&&miolo.children.length)){nova(b.dataset.quebra||'n');forca=false;}" +
      "miolo.appendChild(b);" +
      "if(miolo.scrollHeight>miolo.clientHeight+1&&miolo.children.length>1){b.remove();nova('n');miolo.appendChild(b);}});" +
      "if(!pgs.length)nova('1');" +
      "pgs.forEach(function(p,i){var n=p.querySelector('.pn');if(n)n.textContent=p.classList.contains('abnt')?(i+1):(i+1)+'/'+pgs.length;});" +
      "fonte.remove();window.__pronto=true;document.dispatchEvent(new Event('pdf-pronto'));" +
      (imprimir ? "setTimeout(function(){try{window.focus();window.print();}catch(e){}},80);" : "") + "}" +
      "var imgs=[].slice.call(document.querySelectorAll('img'));" +
      "Promise.all([document.fonts?document.fonts.ready:0].concat(['papel.jpg','jornal.jpg'].map(function(f){return new Promise(function(ok){var i=new Image();i.onload=i.onerror=ok;i.src=document.body.dataset.base+f;});}))).then(function(){setTimeout(pronto,30)});" +
      "})();<\/script>";
  }

  function documento(tipo, dados, opcoes) {
    var o = opcoes || {};
    var versao = o.versao === "simples" ? "simples" : "personalizada";
    var base = o.base || "";
    var R = sorteio((dados && dados.titulo) || "Revisô");
    var prof = tipo === "plano" || tipo === "material";
    var tema = versao === "personalizada" ? (tipo === "apostila" || o.estilo === "biblioteca" ? "editorial" : "colagem") : prof ? "abnt" : "branco";
    var rodape = tipo === "apostila" ? "apostila de estudo" : tipo === "revisao" ? "revisão nova a partir da foto" : tipo === "plano" ? "plano de aula pela BNCC" : tipo === "ficha" ? (dados.colecao || "Aprenda com a Nuvi") : "material pela BNCC";
    var blocos;
    if (tipo === "revisao") blocos = revisao(dados, o);
    else if (tipo === "ficha") blocos = ficha(dados);
    else if (tipo === "apostila") blocos = apostila(dados, tema);
    else if (tipo === "plano") blocos = tema === "abnt" ? planoABNT(dados) : plano(dados, o);
    else blocos = tema === "abnt" ? materialABNT(dados) : material(dados, o);

    var moldes;
    if (tema === "colagem")
      moldes = { "1": moldeColagem(R, { estrelas: true, nuvi: true, rodape: rodape }), n: moldeColagem(R, { estrelas: false, nuvi: true, rodape: rodape }), gab: moldeColagem(R, { estrelas: true, nuvi: false, rodape: rodape }) };
    else if (tema === "editorial") {
      var esq = dados.materia || (tipo === "plano" ? "Plano de aula" : ""), dir = [dados.serie, tipo === "apostila" ? "Apostila" : dados.titulo].filter(Boolean).join(" · ");
      moldes = { "1": moldeEditorial({ esq: esq, dir: dir }), cheia: '<div class="pg cheia"></div>' };
    } else if (tema === "branco") moldes = { "1": moldeBranco({ rodape: rodape }) };
    else moldes = { "1": moldeABNT() };
    var tpl = Object.keys(moldes).map(function (k) { return '<template id="m-' + k + '">' + moldes[k] + "</template>"; }).join("");
    var fonte = blocos.map(function (b) {
      if (typeof b === "string") return "<div>" + b + "</div>";
      if (b.cheia) return '<div data-cheia="' + b.cheia + '">' + b.html + "</div>";
      return '<div data-quebra="' + b.quebra + '">' + b.html + "</div>";
    }).join("");
    var titulo = (dados && dados.titulo ? dados.titulo + " · " : "") + "Revisô";
    return '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>' + esc(titulo) + "</title>" +
      (o.fontes != null ? o.fontes : FONTES_WEB) + "<style>" + css(base) + "</style></head>" +
      '<body data-base="' + esc(base) + '">' + DEFS + tpl + '<div id="fonte" style="position:absolute;left:-9999px;width:178mm">' + fonte + "</div>" +
      paginador(!!o.imprimir) + "</body></html>";
  }

  raiz.ReviPDF = { documento: documento, figura: figura, registrar: registrar, figuras: function () { return Object.keys(FIGURAS); }, cacaGrade: cacaGrade, versao: "2026-12-14" };
})(typeof window !== "undefined" ? window : this);
