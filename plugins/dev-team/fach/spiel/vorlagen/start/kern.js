// Spiel-Kern: alles, was jedes kleine Browserspiel braucht und was man nicht je Spiel neu schreiben soll.
// Fester Zeitschritt, fester Zufall (?seed=N), Berührung + Tastatur, Ton im Code, Wackeln/Partikel/Zeitlupe, Pause bei verstecktem Tab,
// Neustart mit einem Tipper, Bestenliste nur auf dem Gerät, Schieber mit ?tune, Prüf-Schnittstelle für spielpruefen.mjs.
// Nur spiel.js schreiben. Was hier fehlt, dort ergänzen; hier nur ändern, wenn der Kern selbst falsch ist.
//
// spiel.js ruft einmal Spiel({...}) auf:
//   name, hinweis (eine Zeile, bis zur ersten Berührung sichtbar), tune {…{value,min,max,step,name}}, breite (Spiel-Einheiten, Standard 400)
//   neu(S)               Runde aufsetzen (S.welt = {...})
//   schritt(S, dt)       Logik, dt immer 1/60 s. S.punkte, S.ende("Titel", "Warum, mit Tipp") beendet die Runde
//   zeichne(g, S, z)     g = Canvas 2D in Spiel-Einheiten; z = Sekunden seit Start der Seite (für Leerlauf-Bewegung)
//   druck/zug/los(S, p)  Finger auf, bewegt, ab. p = {x,y,sx,sy,dx,dy,vx,vy,dauer}: s = Startpunkt, d = Weg seit Start, v = Tempo je s
//   bot(S)               was ein aufmerksamer Mensch jetzt täte: {x,y} tippen, {x,y,x2,y2} wischen, {x,y,halt:true} halten, null warten.
//                        Damit misst „spiel.mjs probe“ in Sekunden, ob Sechsjährige durchkommen und Erwachsene gefordert sind
//   taste(S, t)          "links" "rechts" "hoch" "runter" "tipp"; S.taste.links usw. = gerade gehalten
// Nützlich in S: S.b, S.h (Feld in Einheiten), S.zeit, S.t (Stellschrauben-Werte), S.r() 0..1, S.zw(a,b), S.eins(liste)
//   S.feedback("klein"|"mittel"|"gross", x, y, {farbe, text, form})   Ton + Partikel + Wackeln + Hitstop in einem
//   S.ton(name)          "plopp" "treffer" "gut" "super" "daneben" "ende" "start", oder {f:440,bis:880,d:.2,art:"square",laut:.3}
//   S.nach(s, fn)        später in Spielzeit
"use strict";
const Zeichnen = {
  // Einmal in ein Bild malen, dann nur noch stempeln: teure Formen mit Verlauf, Schatten und Kontur bleiben schnell.
  _bilder: new Map(),
  stempel(g, name, b, h, malen, x, y, { dreh = 0, gross = 1, breit = 1, hoch = 1, sicht = 1 } = {}) {
    const m = g.getTransform(), f = Math.min(4, Math.max(1, Math.ceil(Math.hypot(m.a, m.b) * Math.max(1, gross) * 2) / 2)), k = `${name}|${f}`;
    let c = this._bilder.get(k);
    if (!c) {
      c = document.createElement("canvas"); c.width = Math.ceil(b * f); c.height = Math.ceil(h * f);
      const s = c.getContext("2d"); s.scale(f, f); s.translate(b / 2, h / 2); s.lineJoin = s.lineCap = "round"; malen(s); this._bilder.set(k, c);
    }
    g.save(); g.translate(x, y); if (dreh) g.rotate(dreh); g.scale(gross * breit, gross * hoch); g.globalAlpha *= sicht;
    g.drawImage(c, -b / 2, -h / 2, b, h); g.restore();
  },
  // Körper mit Licht von links oben: Grundfarbe, Schattenseite, Glanzkante, Kontur. pfad = Path2D
  koerper(g, pfad, farbe, { kontur = "", dicke = 3, licht = .28, schatten = .3, b = 60, h = 60 } = {}) {
    g.save(); g.fillStyle = farbe; g.fill(pfad); g.clip(pfad);
    const v = g.createRadialGradient(-b * .22, -h * .28, 0, 0, 0, Math.max(b, h) * .72);
    v.addColorStop(0, `rgba(255,255,255,${licht})`); v.addColorStop(.45, "rgba(255,255,255,0)"); v.addColorStop(1, `rgba(20,10,40,${schatten})`);
    g.fillStyle = v; g.fillRect(-b, -h, b * 2, h * 2); g.restore();
    if (kontur) { g.strokeStyle = kontur; g.lineWidth = dicke; g.lineJoin = "round"; g.stroke(pfad); }
  },
  bodenschatten(g, x, y, b, sicht = .25) { g.fillStyle = `rgba(15,10,35,${sicht})`; g.beginPath(); g.ellipse(x, y, b / 2, b / 7, 0, 0, 7); g.fill(); },
  // Hintergrund nur einmal malen (bei Größenänderung neu)
  kulisse(g, S, name, malen) {
    const m = g.getTransform(), k = `kulisse:${name}`, mass = `${g.canvas.width}x${g.canvas.height}`; let c = this._bilder.get(k);
    if (!c || c.mass !== mass) {
      c = document.createElement("canvas"); c.width = g.canvas.width; c.height = g.canvas.height; c.mass = mass;
      const s = c.getContext("2d"); s.scale(c.width / S.b, c.height / S.h); s.lineJoin = s.lineCap = "round"; malen(s, S.b, S.h); this._bilder.set(k, c);
    }
    g.drawImage(c, 0, 0, S.b, S.h);
  },
  text(g, t, x, y, { px = 24, farbe = "#fff", rand = "", dicke = 5, dick = 800, ausrichtung = "center" } = {}) {
    g.font = `${dick} ${px}px ${getComputedStyle(document.body).fontFamily}`; g.textAlign = ausrichtung; g.textBaseline = "middle"; g.lineJoin = "round";
    if (rand) { g.strokeStyle = rand; g.lineWidth = dicke; g.strokeText(t, x, y); } g.fillStyle = farbe; g.fillText(t, x, y);
  },
};
const Kurve = { raus: (t) => 1 - (1 - t) ** 3, feder: (t) => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2, weich: (t) => t * t * (3 - 2 * t), klemme: (v, a, b) => Math.max(a, Math.min(b, v)) };

function Spiel(def) {
  const frage = new URLSearchParams(location.search), DT = 1 / 60, saat = +(frage.get("seed") || 0) || (Math.random() * 2 ** 31) | 0;
  document.body.insertAdjacentHTML("afterbegin", `<main id="buehne"><canvas id="feld" tabindex="0" data-spielflaeche aria-label="${def.name}"></canvas>
    <div id="oben"><div class="schild" id="stand" aria-live="off">0</div><div class="schild" id="extra" hidden></div><div class="luecke"></div>
    <button id="ruhe" aria-label="Wackeln und Blitze" aria-pressed="true"><svg viewBox="0 0 24 24"><path class="an" d="M3 12h3l2-6 4 12 3-9 2 3h4"/><path class="aus" d="M3 12h18"/></svg></button>
    <button id="tonknopf" aria-label="Ton" aria-pressed="true"><svg viewBox="0 0 24 24"><path d="M4 9.5v5h3.5L12 19V5L7.5 9.5z"/><path class="an" d="M15.5 9a4.5 4.5 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11"/><path class="aus" d="M16 9.5l5 5m0-5l-5 5"/></svg></button></div>
    <div id="hinweis"></div><div id="ende" role="dialog" aria-label="Runde vorbei"><div class="karte"><div class="titel"></div><div class="warum"></div><div class="zahl"></div><div class="best"></div><button>Nochmal</button><div class="klein">Bestwert nur auf diesem Gerät.</div></div></div></main>`);
  const $ = (q) => document.querySelector(q), feld = $("#feld"), g = feld.getContext("2d"), hinweis = $("#hinweis"), karte = $("#ende");
  const merk = { lies(k, s) { try { return JSON.parse(localStorage.getItem(`${def.name}:${k}`)) ?? s; } catch { return s; } }, setze(k, v) { try { localStorage.setItem(`${def.name}:${k}`, JSON.stringify(v)); } catch {} } };
  let zufall = saat, uhr = 0, stopp = 0, wackel = 0, letzte = 0, rest = 0, angehalten = false, spaeter = [], teile = [], texte = [], endeSeit = 0, tonAn = merk.lies("ton", true), effekte = merk.lies("effekte", !matchMedia("(prefers-reduced-motion:reduce)").matches);
  const S = { modus: "start", punkte: 0, best: merk.lies("best", 0), zeit: 0, b: 400, h: 800, welt: {}, taste: {}, t: {}, extra: "",
    r() { zufall = (zufall + 0x6d2b79f5) | 0; let t = Math.imul(zufall ^ (zufall >>> 15), 1 | zufall); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; },
    zw: (a, b) => a + S.r() * (b - a), eins: (l) => l[Math.floor(S.r() * l.length)], nach: (s, fn) => spaeter.push({ s, fn }), ton, feedback, ende };
  for (const [k, v] of Object.entries(def.tune || {})) Object.defineProperty(S.t, k, { enumerable: true, get: () => v.value });

  // ---------- Ton
  let ohr = null, laut = null;
  function wach() {
    try {
      if (!ohr) { ohr = new (window.AudioContext || window.webkitAudioContext)(); laut = ohr.createGain(); laut.gain.value = tonAn ? .5 : 0; const k = ohr.createDynamicsCompressor(); laut.connect(k); k.connect(ohr.destination); if (navigator.audioSession) navigator.audioSession.type = "playback"; }
      if (ohr.state !== "running") ohr.resume();
    } catch {}
  }
  const TOENE = { plopp: [{ f: 300, bis: 620, d: .09, art: "sine", laut: .5 }], treffer: [{ f: 520, bis: 780, d: .1, art: "triangle", laut: .5 }, { rausch: 1800, d: .06, laut: .25 }],
    gut: [{ f: 659, d: .1, art: "triangle", laut: .4 }, { f: 988, d: .16, art: "triangle", laut: .4, ab: .08 }], super: [523, 659, 784, 1047].map((f, i) => ({ f, d: .16, art: "triangle", laut: .4, ab: i * .07 })),
    daneben: [{ f: 210, bis: 110, d: .18, art: "sawtooth", laut: .22 }], start: [{ f: 392, d: .09, art: "triangle", laut: .35 }, { f: 587, d: .14, art: "triangle", laut: .35, ab: .09 }],
    ende: [440, 349, 262].map((f, i) => ({ f, d: .24, art: "triangle", laut: .35, ab: i * .16 })), ...(def.toene || {}) };
  function ton(was, hoeher = 1) {
    if (!ohr || !tonAn || ohr.state !== "running") return;
    for (const n of typeof was === "string" ? TOENE[was] || [] : [].concat(was)) {
      const t = ohr.currentTime + (n.ab || 0), h = ohr.createGain(), d = n.d || .15; h.gain.setValueAtTime(0, t); h.gain.linearRampToValueAtTime(n.laut ?? .3, t + .006); h.gain.exponentialRampToValueAtTime(.0008, t + d); h.connect(laut);
      if (n.rausch) { const p = ohr.createBuffer(1, Math.ceil(ohr.sampleRate * d), ohr.sampleRate), w = p.getChannelData(0); for (let i = 0; i < w.length; i++) w[i] = Math.random() * 2 - 1; const q = ohr.createBufferSource(), f = ohr.createBiquadFilter(); f.type = "bandpass"; f.frequency.value = n.rausch; q.buffer = p; q.connect(f); f.connect(h); q.start(t); }
      else { const o = ohr.createOscillator(); o.type = n.art || "sine"; o.frequency.setValueAtTime(n.f * hoeher, t); if (n.bis) o.frequency.exponentialRampToValueAtTime(n.bis * hoeher, t + d); o.connect(h); o.start(t); o.stop(t + d + .02); }
    }
  }

  // ---------- Gefühl
  function feedback(stufe, x, y, { farbe = "#fff", text = "", form = "kreis", ton: klang, hoeher = 1 } = {}) {
    const w = { klein: [5, 0, 0, "plopp"], mittel: [12, 5, .03, "treffer"], gross: [26, 11, .06, "super"] }[stufe] || [5, 0, 0, "plopp"];
    if (klang !== null) ton(klang || w[3], hoeher);
    if (text) texte.push({ x, y, text, t: 0, px: stufe === "gross" ? 40 : 26, farbe });
    if (effekte) { wackel = Math.max(wackel, w[1]); stopp = Math.max(stopp, w[2]); }
    for (let i = 0, n = effekte ? w[0] : Math.ceil(w[0] / 3); i < n; i++) { const a = Math.random() * 7, v = 60 + Math.random() * (stufe === "gross" ? 300 : 170); teile.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 60, t: 0, d: .4 + Math.random() * .4, r: 2.5 + Math.random() * 4.5, farbe: Array.isArray(farbe) ? farbe[i % farbe.length] : farbe, form, w: Math.random() * 6 }); }
    if (teile.length > 260) teile.splice(0, teile.length - 260);
  }

  // ---------- Runde
  function neueRunde() { S.modus = "spiel"; S.punkte = 0; S.zeit = 0; S.extra = ""; spaeter = []; teile = []; texte = []; stopp = wackel = 0; karte.classList.remove("da"); def.neu(S); }
  function los() { neueRunde(); ton("start"); feld.focus({ preventScroll: true }); }
  function ende(titel = "Runde vorbei", warum = "") {
    if (S.modus !== "spiel") return; S.modus = "ende"; endeSeit = performance.now(); const rekord = S.punkte > S.best; if (rekord) { S.best = S.punkte; merk.setze("best", S.best); navigator.storage?.persist?.().catch(() => {}); }
    ton(rekord ? "super" : "ende"); karte.querySelector(".titel").textContent = titel; karte.querySelector(".warum").textContent = warum; karte.querySelector(".zahl").textContent = S.punkte; karte.querySelector(".best").textContent = rekord ? "Neuer Bestwert!" : `Bestwert ${S.best}`; karte.classList.add("da");
  }
  function schritt() {
    if (S.modus !== "spiel") return; S.zeit += DT;
    for (const s of spaeter) s.s -= DT; const faellig = spaeter.filter((s) => s.s <= 0); spaeter = spaeter.filter((s) => s.s > 0); for (const s of faellig) s.fn();
    if (S.modus === "spiel") def.schritt(S, DT);
  }
  function effektSchritt(dt) { wackel = Math.max(0, wackel - dt * 34); for (const p of teile) { p.t += dt; p.vy += 520 * dt; p.x += p.vx * dt; p.y += p.vy * dt; } teile = teile.filter((p) => p.t < p.d); for (const t of texte) t.t += dt; texte = texte.filter((t) => t.t < .9); }

  // ---------- Bild
  let stand = "", ex = "";
  function mass() {
    const r = feld.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2); feld.width = Math.round(r.width * d); feld.height = Math.round(r.height * d);
    const kurz = def.breite || 400; if (r.width <= r.height) { S.b = kurz; S.h = kurz * r.height / r.width; } else { S.h = kurz * (def.quer || 1.5); S.b = S.h * r.width / r.height; } def.groesse?.(S);
  }
  function male() {
    const f = feld.width / S.b; g.setTransform(f, 0, 0, f, 0, 0); g.save();
    if (wackel > 0) g.translate(Math.sin(uhr * 91) * wackel * .6, Math.cos(uhr * 77) * wackel * .6);
    def.zeichne(g, S, uhr);
    for (const p of teile) { const k = 1 - p.t / p.d; g.save(); g.translate(p.x, p.y); g.rotate(p.w + p.t * 6); g.fillStyle = p.farbe; g.globalAlpha = Math.min(1, k * 2); const r = p.r * (.4 + .6 * k); if (p.form === "blatt") { g.beginPath(); g.ellipse(0, 0, r * 1.7, r * .8, 0, 0, 7); g.fill(); } else if (p.form === "eck") g.fillRect(-r, -r, r * 2, r * 2); else { g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); } g.restore(); }
    for (const t of texte) { g.globalAlpha = Math.min(1, (.9 - t.t) * 4); const k = Kurve.feder(Math.min(1, t.t * 5)); Zeichnen.text(g, t.text, Kurve.klemme(t.x, 40, S.b - 40), t.y - 20 - t.t * 46, { px: t.px * k, farbe: Array.isArray(t.farbe) ? t.farbe[0] : t.farbe, rand: "rgba(20,15,40,.85)" }); } g.globalAlpha = 1;
    g.restore();
    if (stand !== String(S.punkte)) $("#stand").textContent = stand = String(S.punkte);
    if (ex !== S.extra) { const e = $("#extra"); e.textContent = ex = S.extra; e.hidden = !ex; }
  }
  function lauf(jetzt) {
    requestAnimationFrame(lauf); if (angehalten) { letzte = jetzt; return; }
    const dt = Math.min(.1, (jetzt - letzte) / 1000 || 0); letzte = jetzt; uhr += dt; effektSchritt(dt);
    if (stopp > 0) stopp -= dt; else { rest += dt; while (rest >= DT) { schritt(); rest -= DT; } } male();
  }

  // ---------- Eingabe: Die Geste startet überall; die erste Berührung startet die Runde und zählt schon als Spielzug.
  let finger = null; const ort = (e) => { const r = feld.getBoundingClientRect(); return { x: (e.clientX - r.left) / r.width * S.b, y: (e.clientY - r.top) / r.height * S.h }; };
  const punkt = (e) => { const o = ort(e), j = performance.now(); finger.spur.push({ ...o, j }); while (finger.spur.length > 2 && j - finger.spur[0].j > 110) finger.spur.shift(); const a = finger.spur[0], d = Math.max(.016, (j - a.j) / 1000); return { ...o, sx: finger.x, sy: finger.y, dx: o.x - finger.x, dy: o.y - finger.y, vx: (o.x - a.x) / d, vy: (o.y - a.y) / d, dauer: (j - finger.j) / 1000 }; };
  function beginn() { wach(); hinweis.classList.add("weg"); if (S.modus === "start") los(); }
  feld.addEventListener("pointerdown", (e) => { if (e.button > 0) return; beginn(); if (S.modus !== "spiel" || finger) return; try { feld.setPointerCapture(e.pointerId); } catch {} finger = { id: e.pointerId, ...ort(e), j: performance.now(), spur: [] }; def.druck?.(S, punkt(e)); });
  feld.addEventListener("pointermove", (e) => { if (finger?.id === e.pointerId && S.modus === "spiel") def.zug?.(S, punkt(e)); });
  for (const n of ["pointerup", "pointercancel"]) feld.addEventListener(n, (e) => { wach(); if (finger?.id !== e.pointerId) return; const p = punkt(e); finger = null; if (S.modus === "spiel") def.los?.(S, p); });
  const TASTEN = { ArrowLeft: "links", a: "links", ArrowRight: "rechts", d: "rechts", ArrowUp: "hoch", w: "hoch", ArrowDown: "runter", s: "runter", " ": "tipp", Enter: "tipp" };
  addEventListener("keydown", (e) => { const t = TASTEN[e.key]; if (!t || e.target.closest?.("button,input")) return; e.preventDefault(); beginn(); if (S.modus === "ende") { if (t === "tipp" && !e.repeat && performance.now() - endeSeit > 300) los(); return; } S.taste[t] = true; if (!e.repeat) def.taste?.(S, t); });
  addEventListener("keyup", (e) => { const t = TASTEN[e.key]; if (t) S.taste[t] = false; });
  // Der Knopf startet nach 300 ms neu, ein Tipper daneben erst nach 0,7 s: Wer wild tippt, sieht noch, warum es vorbei war.
  karte.addEventListener("click", (e) => { wach(); if (performance.now() - endeSeit > (e.target.closest("button") ? 300 : 700)) los(); });
  const knopf = (id, wert, tun) => { const k = $(id); k.setAttribute("aria-pressed", wert); k.onclick = () => { const n = k.getAttribute("aria-pressed") !== "true"; k.setAttribute("aria-pressed", n); tun(n); }; };
  knopf("#tonknopf", tonAn, (n) => { tonAn = n; merk.setze("ton", n); wach(); if (laut) laut.gain.value = n ? .5 : 0; }); knopf("#ruhe", effekte, (n) => { effekte = n; merk.setze("effekte", n); });
  document.addEventListener("visibilitychange", () => { angehalten = document.hidden; finger = null; S.taste = {}; if (ohr) document.hidden ? ohr.suspend() : ohr.resume(); });
  if (frage.has("tune")) { const p = document.createElement("div"); p.id = "tune"; for (const [k, v] of Object.entries(def.tune || {})) { const l = document.createElement("label"); l.innerHTML = `<span></span><input type="range" min="${v.min}" max="${v.max}" step="${v.step}" value="${v.value}">`; const s = () => (l.firstChild.textContent = `${v.name || k}: ${v.value}`); l.lastChild.oninput = (e) => { v.value = +e.target.value; s(); }; s(); p.append(l); } $("#buehne").append(p); }

  // ---------- Prüf-Schnittstelle (spielpruefen.mjs) und Start
  window.game = { step(ms) { for (let i = Math.max(1, Math.round(ms / 1000 / DT)); i-- > 0;) schritt(); effektSchritt(Math.min(.1, ms / 1000)); male(); }, zustand: S, spielflaeche: () => { const r = feld.getBoundingClientRect(); return { w: r.width, h: r.height }; } };
  // Runden im Zeitraffer mit einem Spieler, der spät reagiert (s) und daneben greift (Spiel-Einheiten)
  window.game.probe = ({ runden = 12, reaktion = .5, zittern = 14, grenze = 240, wild = false } = {}) => {
    const liste = [], [tonVorher, bestVorher] = [tonAn, S.best]; tonAn = false; angehalten = true;
    const q = (a, x, y) => ({ x, y, sx: a.x, sy: a.y, dx: x - a.x, dy: y - a.y, vx: (x - a.x) / .14, vy: (y - a.y) / .14, dauer: .14 });
    for (let n = 0; n < runden; n++) {
      zufall = 1000 + n * 77; neueRunde(); let warte = reaktion, halten = null; const w = () => (S.r() + S.r() - 1) * zittern;
      while (S.modus === "spiel" && S.zeit < grenze) {
        schritt(); if ((warte -= DT) > 0) continue; warte = reaktion * (.7 + S.r() * .6); const z = wild ? { x: S.r() * S.b, y: S.h * (.2 + S.r() * .7), ...(S.r() < .5 ? { x2: S.r() * S.b, y2: S.h * (.2 + S.r() * .7) } : {}) } : def.bot(S);
        if (halten && !z?.halt) { def.los?.(S, q(halten, halten.x, halten.y)); halten = null; } if (!z) continue;
        const a = { x: z.x + w(), y: z.y + w() };
        if (z.halt) { if (halten) def.zug?.(S, q(halten, a.x, a.y)); else def.druck?.(S, q(a, a.x, a.y)); halten = a; continue; }
        def.druck?.(S, q(a, a.x, a.y)); if (S.modus === "spiel" && z.x2 != null) def.zug?.(S, q(a, z.x2 + w(), z.y2 + w())); if (S.modus === "spiel") def.los?.(S, z.x2 != null ? q(a, z.x2 + w(), z.y2 + w()) : q(a, a.x, a.y));
      }
      liste.push({ punkte: S.punkte, zeit: S.zeit, ende: S.modus === "ende" });
    }
    tonAn = tonVorher; angehalten = false; S.best = bestVorher; merk.setze("best", bestVorher); neueRunde(); return liste;
  };
  window.game.hatBot = !!def.bot;
  window.render_game_to_text = () => JSON.stringify({ modus: S.modus, punkte: S.punkte, zeit: +S.zeit.toFixed(2), ...(def.bericht?.(S) || {}) });
  document.title = def.name; hinweis.textContent = def.hinweis || ""; mass(); new ResizeObserver(mass).observe(feld); neueRunde(); S.modus = "start"; document.fonts?.ready.then(() => Zeichnen._bilder.clear()); requestAnimationFrame(lauf);
  return S;
}
