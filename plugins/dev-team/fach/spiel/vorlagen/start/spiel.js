// Nur diese Datei (und die Farben in index.html) gehört dem Spiel. Beispiel: Glühwürmchen antippen. Alles ersetzen.
const F = { nacht: "#1d2b53", wiese: "#1f5f4a", hell: "#ffe066", falter: "#b8a1d9", tinte: "#0f1733" };
Spiel({
  name: "Beispiel", hinweis: "Tipp die Lichter an!",
  tune: { tempo: { name: "Tempo", value: 70, min: 30, max: 160, step: 5 }, nachsicht: { name: "Trefferfläche", value: 34, min: 20, max: 60, step: 2 }, dauer: { name: "Rundenlänge", value: 40, min: 20, max: 90, step: 5 } },
  neu(S) { S.welt = { tiere: [], serie: 0 }; for (let i = 0; i < 5; i++) this.dazu(S); },
  dazu(S) { const gut = S.r() < .75; S.welt.tiere.push({ x: S.zw(40, S.b - 40), y: S.zw(S.h * .25, S.h * .8), a: S.zw(0, 6.28), gut, da: 0, p: S.zw(0, 6) }); },
  schritt(S, dt) {
    const w = S.welt;
    for (const t of w.tiere) { t.da = Math.min(1, t.da + dt * 3); t.a += S.zw(-2, 2) * dt * 3; const v = S.t.tempo * (1 + S.zeit / 60); t.x += Math.cos(t.a) * v * dt; t.y += Math.sin(t.a) * v * dt; if (t.x < 25 || t.x > S.b - 25) { t.a = Math.PI - t.a; t.x = Kurve.klemme(t.x, 25, S.b - 25); } if (t.y < S.h * .16 || t.y > S.h * .84) { t.a = -t.a; t.y = Kurve.klemme(t.y, S.h * .16, S.h * .84); } }
    const rest = Math.max(0, S.t.dauer - S.zeit); S.extra = Math.ceil(rest) + " s"; if (!rest) S.ende("Die Sonne geht auf");
  },
  druck(S, p) {
    const w = S.welt, i = w.tiere.findIndex((t) => Math.hypot(t.x - p.x, t.y - p.y) < S.t.nachsicht); if (i < 0) { w.serie = 0; return; }
    const t = w.tiere.splice(i, 1)[0]; if (t.gut) { w.serie++; S.punkte += 1 + (w.serie >= 5); S.feedback(w.serie % 5 ? "mittel" : "gross", t.x, t.y, { farbe: F.hell, text: w.serie >= 5 ? "+2" : "+1", hoeher: 1 + Math.min(w.serie, 8) * .06 }); } else { w.serie = 0; S.punkte = Math.max(0, S.punkte - 2); S.feedback("mittel", t.x, t.y, { farbe: F.falter, text: "Falter!", ton: "daneben" }); }
    S.nach(.4, () => this.dazu(S));
  },
  bot: (S) => S.welt.tiere.find((t) => t.gut) || null,
  zeichne(g, S, z) {
    Zeichnen.kulisse(g, S, "nacht", (k, b, h) => { const v = k.createLinearGradient(0, 0, 0, h); v.addColorStop(0, F.nacht); v.addColorStop(1, "#3b5b7a"); k.fillStyle = v; k.fillRect(0, 0, b, h); k.fillStyle = F.wiese; k.beginPath(); k.moveTo(0, h * .86); k.quadraticCurveTo(b * .5, h * .78, b, h * .88); k.lineTo(b, h); k.lineTo(0, h); k.fill(); });
    for (const t of S.welt.tiere) Zeichnen.stempel(g, t.gut ? "licht" : "falter", 90, 90, (k) => {
      if (t.gut) { const v = k.createRadialGradient(0, 0, 2, 0, 0, 44); v.addColorStop(0, "#fff8d0"); v.addColorStop(.25, F.hell); v.addColorStop(1, "rgba(255,224,102,0)"); k.fillStyle = v; k.fillRect(-45, -45, 90, 90); }
      else { const p = new Path2D("M0 -4C-14 -30 -36 -18 -26 2C-34 18 -10 24 0 6C10 24 34 18 26 2C36 -18 14 -30 0 -4Z"); Zeichnen.koerper(k, p, F.falter, { kontur: F.tinte }); }
    }, t.x, t.y, { gross: Kurve.feder(t.da), hoch: t.gut ? 1 : .75 + .25 * Math.sin(z * 14 + t.p) });
  },
});
