// Druckverlust in einer geraden, voll durchströmten Kreisrohrleitung (Wasser)
// nach Darcy-Weisbach:  Δp = λ · (L/D) · ρ·v²/2
//
// Reibungszahl λ:
//   laminar     (Re < 2300):        λ = 64/Re   (Hagen-Poiseuille)
//   turbulent   (Re ≥ 4000):        Colebrook-White, iterativ gelöst (maßgebend);
//                                   Swamee-Jain (1976) als explizite Näherung zum Vergleich
//   Übergang    (2300 ≤ Re < 4000): lineare Interpolation zwischen λ_lam(2300)
//                                   und λ_CW(4000) – physikalisch unbestimmt, wird gewarnt
//
// Stoffwerte: Dichte und dynamische Viskosität von Wasser bei 1 bar (0–100 °C),
// Werte nach IAPWS-95 / IAPWS-2008 (Viskosität), Tabelle in 5-K-Schritten,
// linear interpoliert.

(function (global) {
'use strict';

const RE_LAMINAR_GRENZE = 2300;
const RE_TURBULENT_GRENZE = 4000;

// [Temperatur °C, Dichte kg/m³, dynamische Viskosität mPa·s]
const WASSER_TABELLE = Object.freeze([
  [0, 999.84, 1.7914],
  [5, 999.97, 1.5182],
  [10, 999.70, 1.3059],
  [15, 999.10, 1.1375],
  [20, 998.21, 1.0016],
  [25, 997.05, 0.8900],
  [30, 995.65, 0.7972],
  [35, 994.03, 0.7191],
  [40, 992.22, 0.6527],
  [45, 990.21, 0.5958],
  [50, 988.03, 0.5465],
  [55, 985.69, 0.5036],
  [60, 983.20, 0.4660],
  [65, 980.55, 0.4329],
  [70, 977.76, 0.4035],
  [75, 974.84, 0.3774],
  [80, 971.79, 0.3540],
  [85, 968.61, 0.3330],
  [90, 965.31, 0.3142],
  [95, 961.89, 0.2971],
  [100, 958.35, 0.2816],
]);

class EingabeFehler extends Error {
  constructor(feld, meldung) {
    super(meldung);
    this.name = 'EingabeFehler';
    this.feld = feld;
  }
}

/** Dichte (kg/m³), dyn. Viskosität (Pa·s) und kin. Viskosität (m²/s) bei T in °C. */
function wasserStoffwerte(temperaturC) {
  const t = Number(temperaturC);
  const tMin = WASSER_TABELLE[0][0];
  const tMax = WASSER_TABELLE[WASSER_TABELLE.length - 1][0];
  if (!Number.isFinite(t) || t < tMin || t > tMax) {
    throw new EingabeFehler('temperatur', `Temperatur muss zwischen ${tMin} und ${tMax} °C liegen.`);
  }
  let i = 0;
  while (i < WASSER_TABELLE.length - 2 && t > WASSER_TABELLE[i + 1][0]) i++;
  const [t0, rho0, mu0] = WASSER_TABELLE[i];
  const [t1, rho1, mu1] = WASSER_TABELLE[i + 1];
  const a = (t - t0) / (t1 - t0);
  const dichte = rho0 + a * (rho1 - rho0);
  const dynViskositaet = (mu0 + a * (mu1 - mu0)) * 1e-3; // mPa·s → Pa·s
  return { dichte, dynViskositaet, kinViskositaet: dynViskositaet / dichte };
}

/** Explizite Näherung nach Swamee-Jain (gültig ca. 5000 ≤ Re ≤ 1e8, 1e-6 ≤ k/D ≤ 1e-2). */
function reibungszahlSwameeJain(re, relRauheit) {
  const x = relRauheit / 3.7 + 5.74 / Math.pow(re, 0.9);
  return 0.25 / Math.pow(Math.log10(x), 2);
}

/** Colebrook-White, gelöst mit Newton-Verfahren in x = 1/√λ. */
function reibungszahlColebrook(re, relRauheit) {
  const a = relRauheit / 3.7;
  const b = 2.51 / re;
  let x = 1 / Math.sqrt(reibungszahlSwameeJain(re, relRauheit)); // guter Startwert
  for (let n = 0; n < 50; n++) {
    const arg = a + b * x;
    const g = x + 2 * Math.log10(arg);
    const dg = 1 + (2 * b) / (arg * Math.LN10);
    const dx = g / dg;
    x -= dx;
    if (Math.abs(dx) < 1e-12 * Math.abs(x)) break;
  }
  return 1 / (x * x);
}

/**
 * Reibungszahl λ je nach Strömungsbereich.
 * @returns {{lambda:number, bereich:'laminar'|'uebergang'|'turbulent', lambdaSwameeJain:number|null}}
 */
function reibungszahl(re, relRauheit) {
  if (re < RE_LAMINAR_GRENZE) {
    return { lambda: 64 / re, bereich: 'laminar', lambdaSwameeJain: null };
  }
  if (re < RE_TURBULENT_GRENZE) {
    const lLam = 64 / RE_LAMINAR_GRENZE;
    const lTurb = reibungszahlColebrook(RE_TURBULENT_GRENZE, relRauheit);
    const a = (re - RE_LAMINAR_GRENZE) / (RE_TURBULENT_GRENZE - RE_LAMINAR_GRENZE);
    return { lambda: lLam + a * (lTurb - lLam), bereich: 'uebergang', lambdaSwameeJain: null };
  }
  return {
    lambda: reibungszahlColebrook(re, relRauheit),
    bereich: 'turbulent',
    lambdaSwameeJain: reibungszahlSwameeJain(re, relRauheit),
  };
}

function positiv(wert, feld, name) {
  const z = Number(wert);
  if (!Number.isFinite(z) || z <= 0) throw new EingabeFehler(feld, `${name} muss größer als 0 sein.`);
  return z;
}

/**
 * Hauptrechnung. Eingaben in SI-Einheiten:
 *   durchfluss m³/s, durchmesser m, laenge m, rauheit m, temperatur °C
 */
function berechne({ durchfluss, durchmesser, laenge, rauheit, temperatur }) {
  const Q = positiv(durchfluss, 'durchfluss', 'Durchfluss');
  const D = positiv(durchmesser, 'durchmesser', 'Innendurchmesser');
  const L = positiv(laenge, 'laenge', 'Länge');
  const k = Number(rauheit);
  if (!Number.isFinite(k) || k < 0) throw new EingabeFehler('rauheit', 'Rauheit darf nicht negativ sein.');
  if (k >= D / 2) throw new EingabeFehler('rauheit', 'Rauheit muss deutlich kleiner als der Innendurchmesser sein.');

  const stoff = wasserStoffwerte(temperatur);
  const flaeche = (Math.PI * D * D) / 4;
  const v = Q / flaeche;
  const re = (v * D) / stoff.kinViskositaet;
  const relRauheit = k / D;
  const rz = reibungszahl(re, relRauheit);
  const druckverlustPa = rz.lambda * (L / D) * (stoff.dichte * v * v) / 2;

  const hinweise = [];
  if (rz.bereich === 'uebergang') {
    hinweise.push('Übergangsbereich (2300 ≤ Re < 4000): Strömung instabil, λ interpoliert – Ergebnis nur als Anhaltswert.');
  }
  if (rz.bereich === 'turbulent' && (re < 5000 || relRauheit > 1e-2 || (relRauheit > 0 && relRauheit < 1e-6))) {
    hinweise.push('Außerhalb des Gültigkeitsbereichs von Swamee-Jain (5000 ≤ Re ≤ 10⁸, 10⁻⁶ ≤ k/D ≤ 10⁻²); maßgebend ist Colebrook-White.');
  }
  if (relRauheit > 0.05) hinweise.push('Sehr große relative Rauheit (k/D > 0,05) – außerhalb des Moody-Diagramms.');
  if (Number(temperatur) > 99.6) hinweise.push('Über 99,6 °C siedet Wasser bei 1 bar – Werte gelten nur bei leichtem Überdruck.');
  if (v > 3) hinweise.push('Fließgeschwindigkeit über 3 m/s – für Wasserleitungen ungewöhnlich hoch (Geräusche, Erosion).');

  return {
    dichte: stoff.dichte,
    dynViskositaet: stoff.dynViskositaet,
    kinViskositaet: stoff.kinViskositaet,
    geschwindigkeit: v,
    reynolds: re,
    relRauheit,
    bereich: rz.bereich,
    reibungszahl: rz.lambda,
    reibungszahlSwameeJain: rz.lambdaSwameeJain,
    druckverlustPa,
    druckverlustMbar: druckverlustPa / 100,
    druckgefaellePaProM: druckverlustPa / L,
    hinweise,
  };
}

// Einheitenumrechnung für die Oberfläche
const DURCHFLUSS_EINHEITEN = Object.freeze({
  'm3/h': 1 / 3600,
  'l/s': 1e-3,
  'l/min': 1e-3 / 60,
});

const api = {
  RE_LAMINAR_GRENZE, RE_TURBULENT_GRENZE, WASSER_TABELLE, EingabeFehler,
  wasserStoffwerte, reibungszahlSwameeJain, reibungszahlColebrook, reibungszahl,
  berechne, DURCHFLUSS_EINHEITEN,
};
// Node (Tests) und Browser (auch per Doppelklick über file://) gleichermaßen
if (typeof module !== 'undefined' && module.exports) module.exports = api;
else global.DruckverlustRechner = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
