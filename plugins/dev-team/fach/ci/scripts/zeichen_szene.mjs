// Regel 0.5.0 (Kritik Runde 4, Route A): Das Bildzeichen kommt in mindestens einer route-eigenen Szene vor – nicht nur
// die Wortmarke. Die Route verkauft sonst eine Idee, die der Kunde in der Anwendung nie sieht.
// Genutzt von mockups.mjs (WARNUNG) und hooks/abschluss.mjs (Sperre vor Stopp 1).
//
// Ein Zeichen „zählt“, wenn eine eigene Szene es einbindet:
//  - eigen[].html enthält {{logo:zeichen…}} oder verweist auf logo-zeichen…svg, oder der Eintrag hat "zeigt_zeichen": true
//  - fotos[] mit "eigen": true, deren Fläche logo "zeichen" (Schlüssel aus route.json logo) oder eine Datei logo-zeichen…
//    nutzt, oder die "zeigt_zeichen": true tragen (z. B. ein Dokument-SVG, in das das Zeichen eingebaut ist)
// Pflicht nur, wenn die Route ein eigenes Bildzeichen hat (logo.zeichen ≠ logo.quer). Reine Wortmarken-Routen: keine Pflicht.
import fs from "node:fs";
import path from "node:path";

const IST_ZEICHEN = (wert, logo) => {
  if (!wert) return false;
  if (wert === "zeichen" || /^zeichen/.test(wert)) return true;
  const ziel = logo?.[wert] || wert;
  return /logo-zeichen[^/\\]*\.svg$/i.test(String(ziel));
};

export function zeichenInSzene(R, basis) {
  const logo = R.logo || {};
  const pflicht = !!logo.zeichen && logo.zeichen !== logo.quer;
  if (!pflicht) return { pflicht: false, gezeigt: true };
  for (const e of R.eigen || []) {
    if (e.zeigt_zeichen) return { pflicht, gezeigt: true };
    try {
      const h = fs.readFileSync(path.resolve(basis, e.html), "utf8");
      if (/\{\{logo:zeichen/.test(h) || /logo-zeichen[^"'\s]*\.svg/i.test(h)) return { pflicht, gezeigt: true };
    } catch {}
  }
  for (const f of R.fotos || []) {
    if (!f.eigen) continue;
    if (f.zeigt_zeichen || IST_ZEICHEN(f.logo, logo)) return { pflicht, gezeigt: true };
    if ((f.flaechen || []).some((x) => x.zeigt_zeichen || IST_ZEICHEN(x.logo, logo))) return { pflicht, gezeigt: true };
  }
  return { pflicht, gezeigt: false };
}
