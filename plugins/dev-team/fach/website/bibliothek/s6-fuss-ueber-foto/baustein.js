// Das stehende Foto fährt leise zurück, während der Fuß darüberläuft. Ohne JavaScript steht es einfach still.
// EINSTELLUNGEN: gross (Vergrößerung am Anfang), hub (wie weit das Foto nach oben zieht, Anteil der Höhe).
// Am Ende bleibt so viel Vergrößerung, wie der Hub braucht: Nie wird ein Rand sichtbar.
(function () {
  var EINSTELLUNGEN = { gross: 1.18, hub: 0.04 };
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var schluss = document.querySelector(".b-schluss"), bild = schluss.querySelector(".b-foto img"), geplant = false;
  function zeichnen() {
    geplant = false;
    var r = schluss.getBoundingClientRect(), h = innerHeight;
    if (r.top > h || r.bottom < 0) return;
    var p = Math.min(1, Math.max(0, (h - r.top) / (h + Math.min(h, r.height - h))));
    bild.style.transform = "translateY(" + (-p * EINSTELLUNGEN.hub * 100).toFixed(2) + "%) scale(" + (EINSTELLUNGEN.gross - p * (EINSTELLUNGEN.gross - 1 - 2 * EINSTELLUNGEN.hub)).toFixed(4) + ")";
  }
  function planen() { if (!geplant) { geplant = true; requestAnimationFrame(zeichnen); } }
  addEventListener("scroll", planen, { passive: true }); addEventListener("resize", planen); zeichnen();
})();
