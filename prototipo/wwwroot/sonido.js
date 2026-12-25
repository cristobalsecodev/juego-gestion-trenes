// Sonidos hechos con el navegador, sin grabaciones.
let a, sal, hum, humG, callado = false;
const abrir = () => {
  if (a) { if (a.state === 'suspended') a.resume().catch(() => { }); return true }
  if (!navigator.userActivation?.hasBeenActive) return false;
  try {
    a = new AudioContext(); sal = a.createGain(); sal.gain.value = callado ? 0 : .5; sal.connect(a.destination);
    hum = a.createOscillator(); hum.type = 'sawtooth'; hum.frequency.value = 42; const f = a.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 190; humG = a.createGain(); humG.gain.value = 0; hum.connect(f).connect(humG).connect(sal); hum.start(); ambiente(); return true;
  } catch { return false }
};
const ruido = (t, dur, frec, vol) => { const n = a.sampleRate * dur | 0, b = a.createBuffer(1, n, a.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 3; const s = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain(); s.buffer = b; f.type = 'bandpass'; f.frequency.value = frec; g.gain.value = vol; s.connect(f).connect(g).connect(sal); s.start(a.currentTime + t) };
const tono = (t, dur, frec, vol, tipo = 'sine') => { const o = a.createOscillator(), g = a.createGain(), T = a.currentTime + t; o.type = tipo; o.frequency.value = frec; g.gain.setValueAtTime(0, T); g.gain.linearRampToValueAtTime(vol, T + .03); g.gain.setValueAtTime(vol, T + dur * .7); g.gain.linearRampToValueAtTime(0, T + dur); o.connect(g).connect(sal); o.start(T); o.stop(T + dur) };
export function sonar(q) {
  if (callado || !abrir()) return;
  if (q === 'enganche') { ruido(0, .16, 900, 1.2); ruido(.07, .2, 420, 1) }
  if (q === 'golpe') { ruido(0, .5, 240, 3); ruido(.05, .35, 1100, 1.4) }
  if (q === 'soltar') { ruido(0, .06, 1800, .8); ruido(.1, .5, 3800, .35) }
  if (q === 'aguja') { ruido(0, .07, 700, 1); ruido(.13, .09, 480, 1.2) }
  if (q === 'hecho') { tono(0, .14, 660, .12); tono(.13, .28, 880, .12) }
  if (q === 'mal') tono(0, .3, 160, .25, 'triangle');
  if (q === 'silbato') for (const f of [311, 370, 466]) { tono(0, .5, f, .1, 'triangle'); tono(.7, 1.3, f, .1, 'triangle') }
}
export function motor(kmh, hacia) { if (!a || !humG) return; humG.gain.setTargetAtTime(hacia || kmh > .1 ? .1 + (hacia ? .1 : 0) : .035, a.currentTime, .25); hum.frequency.setTargetAtTime(40 + kmh * 1.6 + (hacia ? 8 : 0), a.currentTime, .3) }
let lluvia = null, tiempoQue = 'despejado';
/** El ruido de fondo del tiempo: la lluvia o el viento. Nevando no se oye nada. */
export function ambiente(que = tiempoQue) {
  tiempoQue = que; const v = { lluvia: [2400, .07], arena: [420, .16] }[que]; if (!a) return; if (!v) { lluvia?.g.gain.setTargetAtTime(0, a.currentTime, 1); return }
  if (!lluvia) { const n = a.sampleRate * 3, b = a.createBuffer(1, n, a.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; const s = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain(); s.buffer = b; s.loop = true; f.type = 'bandpass'; f.Q.value = .5; g.gain.value = 0; s.connect(f).connect(g).connect(sal); s.start(); lluvia = { f, g } }
  lluvia.f.frequency.setTargetAtTime(v[0], a.currentTime, .5); lluvia.g.gain.setTargetAtTime(v[1], a.currentTime, 1);
}
export function silencio(si) { callado = si; if (sal) sal.gain.value = si ? 0 : .5 }
