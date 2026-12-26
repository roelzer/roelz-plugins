// Name dehnt sich. Zeilen: je <span class="b-zeile"> eine; jede wird genau auf die Breite gesetzt.
// Lange Namen auf zwei Zeilen verteilen, höchstens etwa 9 Buchstaben je Zeile, sonst wirkt es am Handy klein.
// Am Laptop rücken die Zeilen von selbst nebeneinander, damit der Name in den Bildschirm passt.
// EINSTELLUNGEN: flach (Höhe vor dem Ankommen), dehnung (wie weit unter dem Zeiger), reichweite (in Buchstabenbreiten), traege (0..1, größer = schneller),
// hoechstens (Höhe aller Zeilen zusammen, Anteil des Bildschirms: Bei sehr kurzen Namen bleiben Adresse und Telefon sichtbar)
(function () {
  var EINSTELLUNGEN = { flach: 0.12, dehnung: 0.55, reichweite: 1.6, traege: 0.16, hoechstens: 0.5 };
  var kasten = document.querySelector(".b-name"), wort = kasten.querySelector(".b-wort");
  var ruhig = matchMedia("(prefers-reduced-motion: reduce)").matches, teile = [], zeiger = null, laeuft = false, da = false, quer = false;
  wort.classList.add("b-an"); wort.setAttribute("role", "img");
  wort.setAttribute("aria-label", wort.getAttribute("aria-label") || wort.textContent.replace(/\s+/g, " ").trim());
  wort.querySelectorAll(".b-zeile").forEach(function (z) {
    var t = z.textContent.trim(); z.textContent = ""; z.setAttribute("aria-hidden", "true");
    Array.from(t).forEach(function (b) { var i = document.createElement("i"); i.textContent = b; z.appendChild(i); teile.push({ el: i, zeile: z, h: 1, x: 0, b: 1 }); });
  });
  // Farbkante statt Zeilenkasten: So stößt der Name unten genau an und die Dehnung bleibt im eigenen Platz.
  var stift = document.createElement("canvas").getContext("2d");
  function setzen() {
    var s = getComputedStyle(wort), breit = wort.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight);
    var zeilen = Array.from(wort.querySelectorAll(".b-zeile"));
    quer = zeilen.length > 1 && innerWidth > innerHeight; wort.classList.toggle("b-quer", quer);
    zeilen.forEach(function (z) { z.style.fontSize = "100px"; });
    var summe = zeilen.reduce(function (a, z) { return a + z.offsetWidth; }, 0), luft = quer ? (parseFloat(getComputedStyle(wort).columnGap) || 0) * (zeilen.length - 1) : 0;
    var groessen = zeilen.map(function (z) { return Math.min(100 * (breit - luft) / (quer ? summe : z.offsetWidth), innerHeight * EINSTELLUNGEN.hoechstens / 0.75 / (quer ? 1 : zeilen.length)); });
    zeilen.forEach(function (z, nr) {
      z.style.fontSize = groessen[nr] + "px";
      stift.font = s.fontWeight + " 100px " + s.fontFamily; var m = stift.measureText(z.textContent);
      var hoch = m.actualBoundingBoxAscent / 100, tief = Math.max(0, m.actualBoundingBoxDescent / 100);
      var halb = (0.8 - (m.fontBoundingBoxAscent + m.fontBoundingBoxDescent) / 100) / 2, linie = halb + m.fontBoundingBoxAscent / 100;
      z.style.marginTop = (hoch * (ruhig ? 1.12 : 1 + EINSTELLUNGEN.dehnung * (nr && !quer ? 0.35 : 1)) - linie) + "em";
      z.style.marginBottom = (tief + 0.04 - (0.8 - linie)) + "em";
      z.querySelectorAll("i").forEach(function (i) { i.style.transformOrigin = "50% " + (linie * 100 / 0.8).toFixed(1) + "%"; });
    });
    teile.forEach(function (t) { t.x = t.el.offsetLeft + t.el.offsetWidth / 2; t.b = t.el.offsetWidth; });
  }
  function bild() {
    var r = wort.getBoundingClientRect(), h = innerHeight, unruhig = false, sicht = r.top < h && r.bottom > 0;
    var p = Math.min(1, Math.max(0, (h - r.top) / Math.max(1, Math.min(r.height, h) * 0.95)));
    teile.forEach(function (t, nr) {
      var a = Math.min(1, Math.max(0, p * 1.6 - 0.6 * nr / Math.max(1, teile.length - 1))); a = a * a * (3 - 2 * a);
      var ziel = EINSTELLUNGEN.flach + (1 - EINSTELLUNGEN.flach) * a;
      if (zeiger && zeiger.zeile === t.zeile) {
        var d = Math.abs(zeiger.x - r.left - t.x) / (t.b * EINSTELLUNGEN.reichweite);
        if (d < 1) ziel += a * EINSTELLUNGEN.dehnung * (quer || t.zeile === teile[0].zeile ? 1 : 0.35) * (0.5 + 0.5 * Math.cos(Math.PI * d));
      }
      t.h += (ziel - t.h) * EINSTELLUNGEN.traege;
      if (Math.abs(ziel - t.h) > 0.002) unruhig = true; else t.h = ziel;
      t.el.style.transform = "scaleY(" + t.h.toFixed(4) + ")";
    });
    laeuft = sicht && unruhig; if (laeuft) requestAnimationFrame(bild);
  }
  function wecken() { if (da && !laeuft) { laeuft = true; requestAnimationFrame(bild); } }
  function start() {
    setzen(); addEventListener("resize", function () { setzen(); wecken(); });
    if (ruhig) return;
    wort.style.position = "relative"; setzen(); teile.forEach(function (t) { t.h = EINSTELLUNGEN.flach; }); da = true;
    addEventListener("scroll", wecken, { passive: true });
    wort.addEventListener("pointermove", function (e) {
      var naechste = null, best = 1e9;
      wort.querySelectorAll(".b-zeile").forEach(function (z) { var k = z.getBoundingClientRect(), d = Math.abs((k.top + k.bottom) / 2 - e.clientY); if (d < best) { best = d; naechste = z; } });
      zeiger = { x: e.clientX, zeile: naechste }; wecken();
    });
    ["pointerleave", "pointercancel"].forEach(function (n) { wort.addEventListener(n, function () { zeiger = null; wecken(); }); });
    wecken();
  }
  if (document.fonts) document.fonts.ready.then(start); else start();
})();
