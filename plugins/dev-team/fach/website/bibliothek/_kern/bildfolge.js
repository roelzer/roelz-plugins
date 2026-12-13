// Vorab gerenderte Kamerafahrt auf einem 2D-Canvas abspielen (Technik der Apple-Produktseiten, 3d-leistung.md).
// Eigener Code, keine Fremdbibliothek. Daten aus scripts/bildfolge.py (fahrt.json, d/0001.webp …, h/…, poster.jpg).
//
// Einbinden:
//   <canvas class="fahrt" data-bildfolge="fahrt/fahrt.json"></canvas>     (in der sticky .buehne)
//   <noscript><img src="fahrt/poster.jpg" alt="…"></noscript>
//   <script src="js/bildfolge.js"></script>
//   Bildfolge.laden(document.querySelector(".fahrt")).then(function (f) {
//     Schritte.start({ fortschritt: function (s, p) { f.zeige(p); } });   // oder scroll.js: fortschritt(el, f.zeige)
//   });
// Hochkant (Handy) nimmt die Handy-Folge, quer die Laptop-Folge. Reduzierte Bewegung oder „Daten sparen“: nur das
// Standbild. Geladen wird grob nach fein (erst Anfang und Ende, dann jedes 16., 8., … Bild), gezeichnet wird das
// nächste schon geladene Bild – die Fahrt ist sofort bedienbar und wird beim Laden nur feiner.
(function () {
  "use strict";
  function ruhig() { return matchMedia("(prefers-reduced-motion: reduce)").matches; }
  function sparen() { var c = navigator.connection; return !!(c && (c.saveData || /2g/.test(c.effectiveType || ""))); }

  function reihenfolge(n) {
    var l = [0, n - 1], gesehen = {}; gesehen[0] = gesehen[n - 1] = true;
    for (var s = 16; s >= 1; s = s / 2) for (var i = 0; i < n; i += s) if (!gesehen[i]) { gesehen[i] = true; l.push(i); }
    return l;
  }

  window.Bildfolge = {
    laden: function (canvas, url) {
      url = url || canvas.dataset.bildfolge;
      var basis = url.replace(/[^/]*$/, ""), ctx = canvas.getContext("2d");
      function nurStandbild() {   // fahrt.json fehlt oder ist kaputt: wenigstens das Standbild zeigen
        var p = new Image(), r = canvas.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2);
        p.onload = function () {
          canvas.width = Math.round(r.width * d); canvas.height = Math.round(r.height * d);
          var s = Math.max(canvas.width / p.naturalWidth, canvas.height / p.naturalHeight);
          ctx.drawImage(p, (canvas.width - p.naturalWidth * s) / 2, (canvas.height - p.naturalHeight * s) / 2, p.naturalWidth * s, p.naturalHeight * s);
        };
        p.src = basis + "poster.jpg";
        return { zeige: function () {}, info: null, standbild: true };
      }
      return fetch(url).then(function (r) { if (!r.ok) throw new Error("fahrt.json " + r.status); return r.json(); }).then(function (info) {
        var hoch = innerHeight > innerWidth && info.handy, muster = hoch ? info.handy : info.desktop;
        var bilder = new Array(info.bilder), ziel = 0, gezeichnet = -1, geplant = false, W = 0, H = 0;
        function messen() {
          var d = Math.min(devicePixelRatio || 1, 2), r = canvas.getBoundingClientRect();
          W = canvas.width = Math.round(r.width * d); H = canvas.height = Math.round(r.height * d); gezeichnet = -1; planen();
        }
        function naechstes(i) {
          for (var k = 0; k < info.bilder; k++) {
            if (bilder[i - k] && bilder[i - k].fertig) return i - k;
            if (bilder[i + k] && bilder[i + k].fertig) return i + k;
          }
          return -1;
        }
        function zeichnen() {
          geplant = false;
          var i = naechstes(ziel);
          if (i < 0 || i === gezeichnet) return;
          var b = bilder[i], s = Math.max(W / b.naturalWidth, H / b.naturalHeight);   // wie object-fit: cover
          var w = b.naturalWidth * s, h = b.naturalHeight * s;
          ctx.drawImage(b, (W - w) / 2, (H - h) / 2, w, h);
          gezeichnet = i;
        }
        function planen() { if (!geplant) { geplant = true; requestAnimationFrame(zeichnen); } }
        function hole(i, danach) {
          var b = new Image();
          b.decoding = "async";
          b.onload = function () { b.fertig = true; planen(); if (danach) danach(); };
          b.onerror = function () { if (danach) danach(); };
          b.src = basis + muster.replace("%04d", String(i + 1).padStart(4, "0"));
          bilder[i] = b;
          return b;
        }
        if (ruhig() || sparen()) {   // nur das Standbild, keine Fahrt
          var p = new Image(); p.onload = function () { p.fertig = true; bilder[0] = p; ziel = 0; messen(); };
          p.src = basis + info.poster;
          addEventListener("resize", messen);
          return { zeige: function () {}, info: info, standbild: true };
        }
        var plan = reihenfolge(info.bilder), offen = 0, pos = 0;
        function weiter() {   // höchstens 6 Bilder gleichzeitig laden
          while (offen < 6 && pos < plan.length) {
            offen++;
            hole(plan[pos++], function () { offen--; weiter(); });
          }
        }
        weiter();
        messen();
        addEventListener("resize", messen);
        return {
          info: info,
          zeige: function (p) { ziel = Math.round(Math.min(1, Math.max(0, p)) * (info.bilder - 1)); planen(); }
        };
      }).catch(nurStandbild);
    }
  };
})();
