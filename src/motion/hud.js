/* HUD (os textos pequenos nos cantos do hero). Lê os números do HTML: <span data-hud="hora|agora|hoje">.
   O valor escrito é o de chegada; data-de é de onde a contagem começa.
   No Revisô: hora = relógio da cena (anda em tempo real); hoje = "100 vagas" (só conta de 0 até 100). */
const paraMinutos = (txt) => { const [h, m] = String(txt).split(':').map(Number); return (h || 0) * 60 + (m || 0); };
const paraHora = (min) => { const t = ((Math.floor(min) % 1440) + 1440) % 1440; return `${String(Math.floor(t / 60)).padStart(2, '0')}:${String(t % 60).padStart(2, '0')}`; };
const paraNumero = (txt) => Number(String(txt).trim().replace(/\./g, '').replace(',', '.')) || 0;
const casasDecimais = (txt) => (String(txt).split(',')[1] ?? '').trim().length;
const formatar = (n, casas) => n.toFixed(casas).replace('.', ',');

export function criarHud(palco, gsap) {
  const ler = (nome) => {
    const el = palco.querySelector(`[data-hud="${nome}"]`);
    return el ? { el, texto: el.textContent.trim(), de: el.dataset.de } : null;
  };
  const hora = ler('hora'), agora = ler('agora'), hoje = ler('hoje');
  const chegada = { min: hora ? paraMinutos(hora.texto) : 0, kw: agora ? paraNumero(agora.texto) : 0, kwh: hoje ? paraNumero(hoje.texto) : 0 };
  const partida = { min: hora ? paraMinutos(hora.de ?? hora.texto) : 0, kw: agora ? paraNumero(agora.de ?? 0) : 0, kwh: hoje ? paraNumero(hoje.de ?? 0) : 0 };
  const atual = { ...chegada };
  const escrever = (campo, txt) => campo && campo.el.textContent !== txt && (campo.el.textContent = txt);
  const desenhar = () => {
    if (hora) escrever(hora, paraHora(atual.min));
    if (agora) escrever(agora, formatar(atual.kw, casasDecimais(agora.texto)));
    if (hoje) escrever(hoje, formatar(atual.kwh, casasDecimais(hoje.texto)));
  };
  // depois da entrada: o relógio anda; se existir "agora", ele oscila e "hoje" soma
  function manterVivo() {
    const inicio = performance.now();
    const base = atual.kwh;
    let somado = 0, ultimo = inicio;
    setInterval(() => {
      const t = performance.now();
      const seg = (t - inicio) / 1000;
      atual.min = chegada.min + seg / 60;
      if (agora) {
        atual.kw = chegada.kw * (1 + (0.06 * Math.sin(seg / 17) + 0.05 * Math.sin(seg / 5.3)) / 4.1);
        somado += (atual.kw * (t - ultimo)) / 3.6e6;
        atual.kwh = base + somado;
      }
      ultimo = t;
      desenhar();
    }, 1000);
  }
  return {
    pronto() { desenhar(); manterVivo(); },                 // movimento reduzido: já aparece com os valores
    zerar() { Object.assign(atual, partida); desenhar(); }, // antes da entrada
    contar(duracao = 1.8) {
      gsap.fromTo(atual, { ...partida }, { ...chegada, duration: duracao, ease: 'power2.out', onUpdate: desenhar, onComplete: () => { desenhar(); manterVivo(); } });
    },
  };
}
