// Fahrt rückwärts. Alles hängt an einem Wert, der Scrollweite u (in Bildschirmhöhen); zurückscrollen spielt rückwärts.
// Die Wand baut sich selbst aus den Fotos unter .b-arbeiten und füllt jeden Bildschirm, auch das Handy hochkant.
// Ohne .b-ziel endet die Fahrt auf der Wand, .b-zielsatz bleibt dann weg (wenn es keine Zeichnung, keinen Plan und kein Foto vom Haus gibt).
(function () {
  var EINSTELLUNGEN = {
    spalten: 3.2, spaltenHandy: 1.9,   // so viele Fotos passen auf der Wand nebeneinander auf den Schirm
    form: 1.5, formHandy: 0.86,        // Seitenverhältnis der Fotos auf der Wand
    fuge: 0.05,                        // Abstand, Anteil der Fotobreite
    fokus: [0.5, 0.45],                // Mitte dessen, was vom ersten Foto auf der Wand bleibt (0 bis 1)
    wand: [0.05, 0.75], ziel: [1, 1.7], // von wann bis wann die Kamera fährt; dazwischen und danach steht sie
    zielLage: [0.5, 0.4]               // wo das Fenster des Zielbilds am Ende steht (Anteil des Schirms)
  };
  var E = EINSTELLUNGEN, $ = function (q) { return fahrt.querySelector(q); };
  var fahrt = document.querySelector(".b-fahrt"), arbeiten = [].slice.call(document.querySelectorAll(".b-arbeiten img"));
  if (!fahrt || !arbeiten.length || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var buehne = $(".b-buehne"), held = $(".b-held"), titel = $(".b-titel"), wort = $(".b-wandwort"), satz = $(".b-zielsatz"), ziel = $(".b-ziel[data-fenster]");
  var F = ziel && ziel.dataset.fenster.split(/[ ,]+/).map(Number), zb = ziel && ziel.querySelector("img");
  var ende = ziel ? E.ziel[1] + 0.25 : E.wand[1] + 0.5;
  var fenster = document.createElement("div"), wand = document.createElement("div");
  fenster.className = "b-fenster"; wand.className = "b-wand"; fenster.setAttribute("aria-hidden", "true");
  fenster.appendChild(wand); buehne.insertBefore(fenster, held);
  if (ziel) fenster.before(ziel);
  if (zb) { zb.loading = "eager"; if (!zb.complete) zb.addEventListener("load", messen); } // erst mit Bildmaßen stimmt das Fenster
  fahrt.style.setProperty("--b-laenge", ende + 1); fahrt.classList.add("b-faehrt");
  if (!ziel && satz) satz.style.display = "none";

  var w, h, c, ch, T0, T1, ex, ey, fw, fh, rest, oben, u = -1, letzte = 0, laeuft = false;
  var weich = function (a, b, x) { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
  var zwischen = function (a, b, k) { return Math.min(b, Math.max(a, k)); };

  function messen() {
    w = buehne.clientWidth; h = buehne.clientHeight; oben = fahrt.getBoundingClientRect().top + scrollY;
    var hoch = w < h; c = w / (hoch ? E.spaltenHandy : E.spalten); ch = c / (hoch ? E.formHandy : E.form);
    // Fenster deckt den Schirm und hat die Form des Rechtecks im Zielbild
    if (ziel) {
      var bw = zb.naturalWidth || +zb.getAttribute("width"), bh = zb.naturalHeight || +zb.getAttribute("height");
      T0 = Math.max(w / F[2], h / F[3]); T1 = Math.min(T0, Math.max(w / bw, h / bh));
      var mx = F[0] + F[2] / 2, my = F[1] + F[3] / 2;
      ex = zwischen(w - (bw - mx) * T1, mx * T1, w * E.zielLage[0]); ey = zwischen(h - (bh - my) * T1, my * T1, h * E.zielLage[1]);
      ziel.style.width = bw * T1 + "px"; ziel.style.height = bh * T1 + "px";
      fw = F[2] * T0; fh = F[3] * T0;
    } else { fw = w; fh = h; }
    fenster.style.width = fw + "px"; fenster.style.height = fh + "px";
    // Was vom ersten Foto übrig bleibt: Ausschnitt mit der Form der Wandfotos
    var s = Math.max(c / w, ch / h); rest = { s: s, w: c / s, h: ch / s };
    rest.x = zwischen(0, w - rest.w, w * E.fokus[0] - rest.w / 2); rest.y = zwischen(0, h - rest.h, h * E.fokus[1] - rest.h / 2);
    wandBauen(); u = -1; bild(stand());
  }
  function wandBauen() {
    var g = c * E.fuge, sx = Math.ceil((fw / 2 - c / 2) / (c + g)), sy = Math.ceil((fh / 2 - ch / 2) / (ch + g)), plaetze = [], x, y;
    for (y = -sy; y <= sy; y++) for (x = -sx; x <= sx; x++) if (x || y) plaetze.push([x, y]);
    // die Mitte zuerst: dort stehen lauter verschiedene Arbeiten, erst weit außen wiederholen sie sich
    plaetze.sort(function (a, b) { return Math.hypot(a[0] * c, a[1] * ch) - Math.hypot(b[0] * c, b[1] * ch); });
    wand.textContent = "";
    var belegt = {}, n = arbeiten.length;
    plaetze.forEach(function (p, i) {
      // nie zweimal dasselbe Foto nebeneinander, solange es genug verschiedene gibt
      var nachbarn = [], j = i % n, v, dx, dy;
      for (dx = -1; dx <= 1; dx++) for (dy = -1; dy <= 1; dy++) nachbarn.push(belegt[(p[0] + dx) + "," + (p[1] + dy)]);
      for (v = 0; v < n && nachbarn.indexOf(j) >= 0; v++) j = (j + 1) % n;
      belegt[p[0] + "," + p[1]] = j;
      var b = new Image(); b.decoding = "async"; b.alt = ""; b.src = arbeiten[j].currentSrc || arbeiten[j].src;
      b.style.cssText = "max-width:none;max-height:none;width:" + c + "px;height:" + ch + "px;left:" + (p[0] * (c + g) - c / 2) + "px;top:" + (p[1] * (ch + g) - ch / 2) + "px"; wand.appendChild(b);
    });
  }
  function zeige(el, a) { if (!el) return; el.style.opacity = a; el.style.visibility = a > 0.01 ? "" : "hidden"; }
  function bild(neu) {
    if (neu === u) return; u = neu;
    var k = weich(E.wand[0], E.wand[1], u), S = Math.exp(Math.log(rest.s) * k); // gleichmäßig für das Auge
    // erstes Foto: wird kleiner und bekommt dabei die Form der Wandfotos
    var rx = rest.x * k, ry = rest.y * k, rw = w + (rest.w - w) * k, rh = h + (rest.h - h) * k, Z = 1, cx = w / 2, cy = h / 2;
    if (ziel) {
      var k2 = weich(E.ziel[0], E.ziel[1], u), T = Math.exp(Math.log(T0) * (1 - k2) + Math.log(T1) * k2), q = T0 - T1 < 1e-6 ? k2 : (T0 - T) / (T0 - T1);
      Z = T / T0; cx += (ex - cx) * q; cy += (ey - cy) * q;
      ziel.style.visibility = k2 > 0 ? "" : "hidden";
      ziel.style.transform = "translate(" + (cx - (F[0] + F[2] / 2) * T) + "px," + (cy - (F[1] + F[3] / 2) * T) + "px) scale(" + T / T1 + ")";
      zeige(satz, weich(E.ziel[1] - 0.3, E.ziel[1], u));
    }
    var s = S * Z;
    held.style.transform = "translate(" + (cx - (rx + rw / 2) * s) + "px," + (cy - (ry + rh / 2) * s) + "px) scale(" + s + ")";
    held.style.clipPath = k ? "inset(" + ry + "px " + (w - rx - rw) + "px " + (h - ry - rh) + "px " + rx + "px)" : "";
    held.style.setProperty("--b-dunkel", 1 - weich(E.wand[0], E.wand[0] + 0.4, u));
    fenster.style.visibility = k ? "" : "hidden";
    fenster.style.transform = "translate(" + (cx - fw * Z / 2) + "px," + (cy - fh * Z / 2) + "px) scale(" + Z + ")";
    wand.style.transform = "scale(" + S / rest.s + ")";
    zeige(titel, 1 - weich(0.03, 0.3, u));
    zeige(wort, weich(E.wand[1] - 0.25, E.wand[1], u) * (ziel ? 1 - weich(E.ziel[0], E.ziel[0] + 0.2, u) : 1));
  }
  function stand() { return Math.min(ende, Math.max(0, (scrollY - oben) / h)); }
  function lauf(t) {
    var soll = stand(), dt = Math.min(60, t - letzte || 16); letzte = t;
    var neu = u + (soll - u) * (1 - Math.exp(-dt / 110)); if (Math.abs(soll - neu) < 0.0008) neu = soll;
    bild(neu); if (neu !== soll) requestAnimationFrame(lauf); else { laeuft = false; letzte = 0; }
  }
  function los() { if (!laeuft) { laeuft = true; requestAnimationFrame(lauf); } }
  addEventListener("scroll", los, { passive: true });
  var breite = innerWidth, luft = matchMedia("(pointer: coarse)").matches ? 160 : 0; // Adressleiste am Handy ändert nur die Höhe: nicht neu aufbauen
  addEventListener("resize", function () { if (innerWidth !== breite || Math.abs(innerHeight - h) > luft) { breite = innerWidth; messen(); } });
  addEventListener("load", messen); messen();
})();
