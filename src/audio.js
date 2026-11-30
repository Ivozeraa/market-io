/* Market.io — áudio chiptune gerado em tempo real (Web Audio API).
   Nenhum arquivo de som: efeitos e músicas são sintetizados no navegador.
   API global: window.GameAudio = { unlock, sfx, music, setVolume, getVolume, toggleMute, ... } */
(function(){
  'use strict';
  const AC = window.AudioContext || window.webkitAudioContext;
  const KEY = 'market-io-audio';
  let ctx = null, master, musicBus, musicFilter, sfxBus, noiseBuf = null;
  const vol = { music: .5, sfx: .8, muted: false };
  try { Object.assign(vol, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch(e){}

  /* ---------- setup ---------- */
  function init(){
    if (ctx || !AC) return;
    ctx = new AC();
    master = ctx.createGain(); master.gain.value = vol.muted ? 0 : 1.4;
    const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 4;
    master.connect(comp); comp.connect(ctx.destination);
    musicFilter = ctx.createBiquadFilter(); musicFilter.type = 'lowpass'; musicFilter.frequency.value = 18000;
    musicBus = ctx.createGain(); musicBus.gain.value = vol.music * .55;
    musicBus.connect(musicFilter); musicFilter.connect(master);
    sfxBus = ctx.createGain(); sfxBus.gain.value = vol.sfx; sfxBus.connect(master);
    noiseBuf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
    const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    setInterval(tick, 25);
  }
  function unlock(){
    init(); if (!ctx) return;
    if (ctx.state === 'suspended') ctx.resume();
  }
  const ready = () => ctx && ctx.state === 'running';
  function save(){ try { localStorage.setItem(KEY, JSON.stringify(vol)); } catch(e){} }
  function applyVolumes(){
    if (!ctx) return; const t = ctx.currentTime;
    master.gain.setTargetAtTime(vol.muted ? 0 : 1.4, t, .03);
    musicBus.gain.setTargetAtTime(vol.music * .55 * (ducked ? .55 : 1), t, .05);
    sfxBus.gain.setTargetAtTime(vol.sfx, t, .03);
  }
  function setVolume(kind, v){ vol[kind] = Math.max(0, Math.min(1, v)); if (v > 0) vol.muted = false; save(); applyVolumes(); }
  function getVolume(kind){ return vol[kind]; }
  function toggleMute(){ vol.muted = !vol.muted; save(); applyVolumes(); return vol.muted; }

  /* ---------- synth primitives ---------- */
  const NOTE = { C:0, 'C#':1, Db:1, D:2, 'D#':3, Eb:3, E:4, F:5, 'F#':6, Gb:6, G:7, 'G#':8, Ab:8, A:9, 'A#':10, Bb:10, B:11 };
  function midi(name){ const m = /^([A-G][#b]?)(-?\d)$/.exec(name); return 12 * (+m[2] + 1) + NOTE[m[1]]; }
  const hz = m => 440 * Math.pow(2, (m - 69) / 12);
  const nf = n => typeof n === 'number' ? n : hz(midi(n));

  // tone: a single oscillator note with a quick envelope and optional pitch slide
  function tone(freq, dur, o = {}){
    if (!ready()) return;
    const t = (o.at ?? ctx.currentTime), v = o.vol ?? .3, a = o.attack ?? .005;
    const osc = ctx.createOscillator(), g = ctx.createGain();
    osc.type = o.type || 'square';
    osc.frequency.setValueAtTime(nf(freq), t);
    if (o.slide) osc.frequency.exponentialRampToValueAtTime(Math.max(20, nf(o.slide)), t + (o.slideTime ?? dur));
    if (o.vibrato){ const l = ctx.createOscillator(), lg = ctx.createGain(); l.frequency.value = o.vibrato; lg.gain.value = nf(freq) * .03; l.connect(lg); lg.connect(osc.frequency); l.start(t); l.stop(t + dur + .05); }
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(v, t + a);
    g.gain.setValueAtTime(v, t + Math.max(a, dur * (o.hold ?? .3)));
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    let out = g;
    if (o.pan && ctx.createStereoPanner){ const p = ctx.createStereoPanner(); p.pan.value = o.pan; g.connect(p); out = p; }
    osc.connect(g); out.connect(o.bus || sfxBus);
    osc.start(t); osc.stop(t + dur + .02);
  }
  // noise burst through a filter (drums, rattles, whooshes)
  function noise(dur, o = {}){
    if (!ready()) return;
    const t = (o.at ?? ctx.currentTime), v = o.vol ?? .2;
    const src = ctx.createBufferSource(); src.buffer = noiseBuf; src.loop = true;
    const f = ctx.createBiquadFilter(); f.type = o.filter || 'highpass'; f.frequency.setValueAtTime(o.freq || 1000, t); f.Q.value = o.q || 1;
    if (o.sweep) f.frequency.exponentialRampToValueAtTime(o.sweep, t + dur);
    const g = ctx.createGain();
    g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    let out = g;
    if (o.pan && ctx.createStereoPanner){ const p = ctx.createStereoPanner(); p.pan.value = o.pan; g.connect(p); out = p; }
    src.connect(f); f.connect(g); out.connect(o.bus || sfxBus);
    src.start(t, Math.random() * .5); src.stop(t + dur + .02);
  }
  const seq = (notes, step, o = {}) => { const t = ctx.currentTime; notes.forEach((n, i) => { if (n) tone(n, o.dur || step * 1.1, Object.assign({}, o, { at: t + i * step })); }); };

  /* ---------- sound effects ---------- */
  let lastPlay = {};
  const SFX = {
    click(){ tone(880, .05, { vol: .12, type: 'square' }); },
    tick(){ tone(1320, .035, { vol: .09, type: 'square' }); },
    pick(){ seq(['E6', 'B6'], .06, { vol: .16, type: 'square', dur: .09 }); },
    grab(){ noise(.12, { freq: 2500, filter: 'bandpass', q: 3, vol: .25 }); seq(['G5', 'C6', 'E6'], .05, { vol: .12, dur: .07 }); },
    warn(){ tone(196, .16, { vol: .16, type: 'square', slide: 150 }); tone(185, .16, { vol: .12, type: 'square', at: ctx.currentTime + .11, slide: 140 }); },
    beep(o = {}){ tone(1568, .09, { vol: .14 * (o.v ?? 1), type: 'square', pan: o.pan }); },
    cash(){ seq(['C6', 'E6', 'G6', 'C7'], .055, { vol: .14, type: 'square', dur: .09 }); noise(.35, { freq: 6000, vol: .1, at: ctx.currentTime + .2 }); tone('C7', .4, { vol: .08, type: 'triangle', at: ctx.currentTime + .22 }); },
    queue(){ seq(['A5', 'D6'], .07, { vol: .1, type: 'triangle', dur: .1 }); },
    step(o = {}){ noise(.035, { freq: 300 + Math.random() * 150, filter: 'lowpass', vol: .1 * (o.v ?? 1) }); },
    cart(){ noise(.07, { freq: 1800 + Math.random() * 900, filter: 'bandpass', q: 6, vol: .07 }); },
    ready(){ seq(['C6', 'G6'], .07, { vol: .1, type: 'triangle', dur: .12 }); },
    // powers
    power_gilvan(){ const t = ctx.currentTime; for (let i = 0; i < 6; i++) tone(hz(84 + [0, 4, 7, 12, 16, 19][i]), .14, { vol: .1, type: 'triangle', at: t + i * .05 }); },
    power_watla(){ tone(660, .55, { vol: .14, type: 'square', slide: 220, vibrato: 14 }); tone(440, .55, { vol: .1, type: 'square', slide: 880, vibrato: 9, at: ctx.currentTime + .05 }); },
    power_francisco(){ const t = ctx.currentTime; for (let i = 0; i < 10; i++) tone(600 + Math.random() * 1600, .04, { vol: .08, type: 'square', at: t + i * .035 }); tone(1046, .25, { vol: .1, type: 'triangle', at: t + .38 }); },
    power_jardeson(){ tone(60, .55, { vol: .22, type: 'sawtooth', slide: 190, slideTime: .45 }); noise(.5, { freq: 600, filter: 'lowpass', vol: .12 }); },
    // time
    hurry(){ seq(['A5', 'E5', 'A5', 'E5'], .12, { vol: .12, type: 'square', dur: .1 }); },
    clock(o = {}){ tone(o.hi ? 1200 : 900, .05, { vol: .1, type: 'square' }); },
    win(){ stopMusic(); seq(['C5', 'E5', 'G5', 'C6', null, 'G5', 'C6', 'E6'], .1, { vol: .16, type: 'square', dur: .12 });
      seq([ 'C3', null, 'G3', null, 'C4', null, null, 'C3' ], .1, { vol: .2, type: 'triangle', dur: .18 });
      tone('C6', .9, { vol: .12, type: 'square', at: ctx.currentTime + .85, vibrato: 6 }); tone('E6', .9, { vol: .08, type: 'triangle', at: ctx.currentTime + .85 }); },
    lose(){ stopMusic(); seq(['G5', 'F#5', 'F5', 'E5'], .2, { vol: .15, type: 'square', dur: .22 }); tone('Eb5', .9, { vol: .13, type: 'square', at: ctx.currentTime + .8, vibrato: 7, slide: 'A4', slideTime: .9 }); },
    // store ambience: PA chime ("ding-dong-ding")
    chime(){ const t = ctx.currentTime; [['E5', 0], ['C5', .35], ['G4', .7]].forEach(([n, d]) => { tone(n, .9, { vol: .07, type: 'sine', at: t + d, hold: .05 }); tone(nf(n) * 2, .5, { vol: .025, type: 'sine', at: t + d }); }); },
    // multiplayer
    join(){ seq(['G5', 'B5', 'D6'], .06, { vol: .12, type: 'triangle', dur: .1 }); },
    leave(){ seq(['D6', 'B5', 'G5'], .06, { vol: .1, type: 'triangle', dur: .1 }); },
    start(){ const t = ctx.currentTime; tone('C5', .15, { vol: .14, at: t }); tone('C5', .15, { vol: .14, at: t + .35 }); tone('C5', .15, { vol: .14, at: t + .7 }); tone('C6', .4, { vol: .16, at: t + 1.05 }); },
    snatch(o = {}){ tone(900, .12, { vol: .1 * (o.v ?? 1), type: 'square', slide: 300, pan: o.pan }); },
    restock(o = {}){ seq(['E5', 'A5'], .06, { vol: .08 * (o.v ?? 1), type: 'triangle', dur: .1, pan: o.pan }); },
    rival(){ seq(['E6', 'C6'], .1, { vol: .1, type: 'triangle', dur: .14 }); }
  };
  function sfx(name, o){
    if (!ready() || vol.muted || vol.sfx <= 0) return;
    const f = SFX[name]; if (!f) return;
    const now = performance.now(); if (lastPlay[name] && now - lastPlay[name] < 30) return; lastPlay[name] = now;
    try { f(o || {}); } catch(e){}
  }

  /* ---------- engine loop (Jardeson's moto) ---------- */
  let engine = null, engineSeen = 0;
  function engineTick(moving){
    if (!ready()) return;
    engineSeen = performance.now();
    if (!engine){
      const o = ctx.createOscillator(), o2 = ctx.createOscillator(), f = ctx.createBiquadFilter(), g = ctx.createGain(), l = ctx.createOscillator(), lg = ctx.createGain();
      o.type = 'sawtooth'; o2.type = 'square'; f.type = 'lowpass'; f.frequency.value = 520;
      l.frequency.value = 22; lg.gain.value = 8; l.connect(lg); lg.connect(o.frequency); lg.connect(o2.frequency);
      g.gain.value = 0.0001; o.connect(f); o2.connect(f); f.connect(g); g.connect(sfxBus);
      o.start(); o2.start(); l.start();
      engine = { o, o2, g, l };
    }
    const t = ctx.currentTime, base = moving ? 92 : 58;
    engine.o.frequency.setTargetAtTime(base, t, .08); engine.o2.frequency.setTargetAtTime(base * .5, t, .08);
    engine.g.gain.setTargetAtTime(moving ? .09 : .05, t, .06);
  }
  function engineStop(){
    if (!engine) return; const e = engine; engine = null; const t = ctx.currentTime;
    e.g.gain.setTargetAtTime(0.0001, t, .05); [e.o, e.o2, e.l].forEach(x => x.stop(t + .3));
  }

  /* ---------- music ---------- */
  // Each theme: tempo, voices and two 4-bar phrases written in eighth notes.
  // Tokens: note name, '.' rest, '-' hold the previous note.
  const THEMES = {
    menu: { bpm: 108, lead: 'triangle', leadVol: .2, bassVol: .22, swing: 0,
      chords: ['G2', 'E2', 'C2', 'D2', 'G2', 'E2', 'C2', 'D2'],
      lead: 'D5 - B4 - G4 - B4 D5 | E5 - - - B4 - - . | C5 - E5 - G5 - E5 C5 | D5 - - - - - . . | D5 - G5 - F#5 - E5 - | E5 - D5 - B4 - G4 - | C5 - E5 - A5 - G5 F#5 | G5 - - - - - . .',
      drums: { k: 'x.......', s: '....x...', h: '..x...x.' } },
    mercado: { bpm: 132, lead: 'square', leadVol: .11, bassVol: .24,
      chords: ['C2', 'A1', 'F2', 'G2', 'C2', 'A1', 'F2', 'C2'],
      lead: 'E5 - G5 - C6 - B5 A5 | G5 - E5 - C5 - D5 E5 | F5 - A5 - C6 - A5 F5 | G5 - - - D5 - - . | E5 - G5 - C6 - D6 E6 | D6 - C6 - A5 - G5 - | F5 E5 F5 A5 G5 - E5 D5 | C5 - - - . . . .',
      drums: { k: 'x...x...', s: '..x...x.', h: 'xxxxxxxx' } },
    suplementos: { bpm: 150, lead: 'sawtooth', leadVol: .08, bassVol: .26, filter: 2400,
      chords: ['A1', 'A1', 'F1', 'G1', 'A1', 'A1', 'F1', 'E1'],
      lead: 'A4 . A4 C5 . A4 E5 . | D5 . C5 . A4 . G4 . | A4 . A4 C5 . A4 F5 . | E5 - - - G#4 - B4 . | C5 . E5 . A5 . E5 . | D5 . F5 . A5 . F5 . | C5 . E5 . A5 . C6 . | B5 - G#5 - E5 - - .',
      drums: { k: 'x.x.x.x.', s: '..x...x.', h: '.x.x.x.x' } },
    informatica: { bpm: 140, lead: 'square', leadVol: .09, bassVol: .22,
      chords: ['E2', 'C2', 'D2', 'B1', 'E2', 'C2', 'D2', 'B1'],
      lead: 'E5 G5 B5 G5 E5 G5 B5 E6 | C5 E5 G5 E5 C5 E5 G5 C6 | D5 F#5 A5 F#5 D5 F#5 A5 D6 | B4 D5 F#5 D5 B4 D5 F#5 B5 | B5 - A5 - G5 - F#5 - | E5 - G5 - E5 - C5 - | D5 - F#5 - A5 - D6 - | B5 - - - F#5 - - .',
      drums: { k: 'x..x..x.', s: '....x...', h: 'x.xxx.xx' } },
    doces: { bpm: 120, lead: 'square', leadVol: .1, bassVol: .22, swing: .18,
      chords: ['F2', 'D2', 'Bb1', 'C2', 'F2', 'D2', 'Bb1', 'F2'],
      lead: 'A5 . C6 A5 . F5 G5 A5 | F5 . D5 . F5 . A5 . | Bb5 . D6 Bb5 . G5 A5 Bb5 | C6 - - - A5 . G5 . | F5 . A5 . C6 . A5 . | D6 . C6 . A5 . F5 . | G5 . Bb5 . D6 . C6 Bb5 | A5 - G5 - F5 - - .',
      drums: { k: 'x...x...', s: '..x..x..', h: 'x.x.x.x.' } }
  };
  for (const th of Object.values(THEMES)){
    const toks = th.lead.replace(/\|/g, ' ').trim().split(/\s+/);
    th.steps = toks.map((tk, i) => {
      if (tk === '.' || tk === '-') return null;
      let len = 1; while (toks[i + len] === '-') len++;
      return { m: midi(tk), len };
    });
  }
  let theme = null, step = 0, nextTime = 0, rush = 1, ducked = false;
  function music(name){
    if (!THEMES[name]) name = null;
    if (name === theme) return;
    theme = name; step = 0;
    if (ctx) nextTime = ctx.currentTime + .08;
  }
  function stopMusic(){ theme = null; }
  function setRush(on){ rush = on ? 1.18 : 1; }
  function duck(on){
    ducked = !!on; if (!ctx) return; const t = ctx.currentTime;
    musicFilter.frequency.setTargetAtTime(on ? 900 : 18000, t, .08);
    applyVolumes();
  }
  function scheduleStep(th, i, t, dur){
    const bus = musicBus, bar = Math.floor(i / 8) % th.chords.length, beat = i % 8;
    // lead
    const n = th.steps[i % th.steps.length];
    if (n) tone(hz(n.m), dur * n.len * .92, { at: t, vol: th.leadVol, type: th.lead, bus, hold: .65, vibrato: n.len >= 3 ? 5 : 0 });
    // bass: root / octave / fifth bounce
    const root = midi(th.chords[bar]);
    const pat = [0, null, 12, null, 7, null, 12, null][beat];
    if (pat != null) tone(hz(root + pat), dur * 1.95, { at: t, vol: th.bassVol, type: 'triangle', bus, hold: .7 });
    // drums
    if (th.drums.k[beat] === 'x') tone(150, .12, { at: t, vol: .35, type: 'sine', slide: 40, slideTime: .1, bus });
    if (th.drums.s[beat] === 'x') noise(.11, { at: t, freq: 1400, vol: .14, bus });
    if (th.drums.h[beat] === 'x') noise(.03, { at: t, freq: 8000, vol: .05, bus });
  }
  function tick(){
    if (!ready()) return;
    if (engine && performance.now() - engineSeen > 150) engineStop();
    if (!theme || vol.music <= 0) { if (ctx) nextTime = Math.max(nextTime, ctx.currentTime); return; }
    const th = THEMES[theme];
    if (nextTime < ctx.currentTime - .2) nextTime = ctx.currentTime + .05;
    while (nextTime < ctx.currentTime + .15){
      const eighth = 60 / (th.bpm * rush) / 2;
      const sw = th.swing ? (step % 2 ? -th.swing : th.swing) * eighth : 0;
      scheduleStep(th, step, nextTime, eighth);
      nextTime += eighth + sw; step = (step + 1) % th.steps.length;
    }
  }

  window.GameAudio = { unlock, sfx, music, stopMusic, setRush, duck, engineTick, engineStop, setVolume, getVolume, toggleMute,
    get muted(){ return vol.muted; }, get theme(){ return theme; }, get ready(){ return ready(); } };
})();
