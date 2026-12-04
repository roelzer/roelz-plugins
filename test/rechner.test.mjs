import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const {
  WASSER_TABELLE, berechne, wasserStoffwerte, reibungszahl, reibungszahlColebrook,
  reibungszahlSwameeJain, EingabeFehler, DURCHFLUSS_EINHEITEN,
} = createRequire(import.meta.url)('../src/rechner.js');

const nah = (ist, soll, relTol, text) =>
  assert.ok(Math.abs(ist - soll) <= relTol * Math.abs(soll), `${text}: ist ${ist}, soll ${soll}`);

// Referenzwerte: unabhängig per Fixpunkt-Iteration (Python) gerechnet und gegen
// Literatur geprüft (Prandtl-Kármán glattes Rohr Re=1e5 → 0,0180; Moody Re=1e6, k/D=1e-3 → 0,0199).
test('Colebrook-White trifft Referenzwerte', () => {
  for (const [re, e, soll] of [
    [1e5, 0, 0.017990], [1e5, 1e-4, 0.018514], [1e6, 1e-3, 0.019943],
    [1e4, 1e-2, 0.043127], [4000, 0, 0.039907],
  ]) nah(reibungszahlColebrook(re, e), soll, 1e-4, `CW Re=${re} k/D=${e}`);
});

test('Colebrook-Lösung erfüllt die Gleichung selbst', () => {
  for (const [re, e] of [[5000, 0.02], [3e7, 1e-6], [2e5, 0.005]]) {
    const f = reibungszahlColebrook(re, e);
    const rechts = -2 * Math.log10(e / 3.7 + 2.51 / (re * Math.sqrt(f)));
    nah(1 / Math.sqrt(f), rechts, 1e-10, `Residuum Re=${re}`);
  }
});

test('Swamee-Jain trifft Formelwerte und liegt nahe Colebrook', () => {
  nah(reibungszahlSwameeJain(1e5, 1e-4), 0.018452, 1e-4, 'SJ');
  nah(reibungszahlSwameeJain(1e6, 1e-3), 0.020029, 1e-4, 'SJ');
  // Im Gültigkeitsbereich Abweichung < 3 %
  for (const re of [1e4, 1e5, 1e6, 1e7]) for (const e of [1e-5, 1e-4, 1e-3, 1e-2]) {
    nah(reibungszahlSwameeJain(re, e), reibungszahlColebrook(re, e), 0.03, `SJ≈CW Re=${re} k/D=${e}`);
  }
});

test('Strömungsbereiche und stetiger Übergang', () => {
  assert.equal(reibungszahl(2000, 0).bereich, 'laminar');
  nah(reibungszahl(2000, 0).lambda, 64 / 2000, 1e-12, 'laminar 64/Re');
  assert.equal(reibungszahl(2300, 1e-3).bereich, 'uebergang');
  assert.equal(reibungszahl(4000, 1e-3).bereich, 'turbulent');
  nah(reibungszahl(2300, 1e-3).lambda, 64 / 2300, 1e-12, 'Übergang Anfang');
  nah(reibungszahl(3999.999, 1e-3).lambda, reibungszahlColebrook(4000, 1e-3), 1e-5, 'Übergang Ende');
  const mitte = reibungszahl(3150, 0).lambda;
  nah(mitte, (64 / 2300 + reibungszahlColebrook(4000, 0)) / 2, 1e-12, 'Übergang Mitte');
});

test('Stoffwerte: Tabellenpunkte und Interpolation', () => {
  const s20 = wasserStoffwerte(20);
  nah(s20.dichte, 998.21, 1e-9, 'ρ(20)');
  nah(s20.dynViskositaet, 1.0016e-3, 1e-9, 'μ(20)');
  nah(s20.kinViskositaet, 1.0016e-3 / 998.21, 1e-9, 'ν(20)');
  nah(wasserStoffwerte(0).dichte, 999.84, 1e-9, 'ρ(0)');
  nah(wasserStoffwerte(100).dynViskositaet, 0.2816e-3, 1e-9, 'μ(100)');
  nah(wasserStoffwerte(62).dichte, 983.20 + 0.4 * (980.55 - 983.20), 1e-9, 'ρ(62)');
  nah(wasserStoffwerte(62).dynViskositaet, (0.4660 + 0.4 * (0.4329 - 0.4660)) * 1e-3, 1e-9, 'μ(62)');
  assert.throws(() => wasserStoffwerte(-1), EingabeFehler);
  assert.throws(() => wasserStoffwerte(101), EingabeFehler);
  assert.throws(() => wasserStoffwerte(NaN), EingabeFehler);
});

test('Referenzfall 1: 10 m³/h, DN 50, 100 m, k=0,045 mm, 20 °C', () => {
  const r = berechne({ durchfluss: 10 * DURCHFLUSS_EINHEITEN['m3/h'], durchmesser: 0.05, laenge: 100, rauheit: 0.045e-3, temperatur: 20 });
  nah(r.geschwindigkeit, 1.414711, 1e-6, 'v');
  nah(r.reynolds, 70496.12, 1e-6, 'Re');
  nah(r.reibungszahl, 0.0226931, 1e-5, 'λ');
  nah(r.druckverlustPa, 45336.73, 1e-5, 'Δp Pa');
  nah(r.druckverlustMbar, 453.3673, 1e-5, 'Δp mbar');
  nah(r.druckgefaellePaProM, 453.3673, 1e-5, 'R Pa/m');
  assert.equal(r.bereich, 'turbulent');
  assert.ok(r.reibungszahlSwameeJain > 0);
});

test('Referenzfall 2: 2 l/s, 40 mm, 25 m, k=0,007 mm, 60 °C', () => {
  const r = berechne({ durchfluss: 2 * DURCHFLUSS_EINHEITEN['l/s'], durchmesser: 0.04, laenge: 25, rauheit: 0.007e-3, temperatur: 60 });
  nah(r.geschwindigkeit, 1.591549, 1e-6, 'v');
  nah(r.reynolds, 134318.6, 1e-6, 'Re');
  nah(r.reibungszahl, 0.0179791, 1e-5, 'λ');
  nah(r.druckverlustPa, 13992.67, 1e-5, 'Δp');
});

test('Referenzfall laminar = Hagen-Poiseuille', () => {
  const r = berechne({ durchfluss: 0.1 * DURCHFLUSS_EINHEITEN['l/min'], durchmesser: 0.01, laenge: 10, rauheit: 0, temperatur: 20 });
  assert.equal(r.bereich, 'laminar');
  nah(r.reynolds, 211.4884, 1e-6, 'Re');
  nah(r.druckverlustPa, 68.01476, 1e-6, 'Δp');
  assert.equal(r.reibungszahlSwameeJain, null);
});

test('Physik: Δp proportional zur Länge, steigt mit Durchfluss und Rauheit', () => {
  const basis = { durchfluss: 0.002, durchmesser: 0.05, laenge: 50, rauheit: 0.1e-3, temperatur: 10 };
  const a = berechne(basis), b = berechne({ ...basis, laenge: 100 });
  nah(b.druckverlustPa, 2 * a.druckverlustPa, 1e-12, 'Δp ~ L');
  assert.ok(berechne({ ...basis, durchfluss: 0.003 }).druckverlustPa > a.druckverlustPa);
  assert.ok(berechne({ ...basis, rauheit: 0.5e-3 }).druckverlustPa > a.druckverlustPa);
  assert.ok(berechne({ ...basis, temperatur: 80 }).reynolds > a.reynolds);
});

test('Hinweise: Übergangsbereich und hohe Geschwindigkeit', () => {
  // Re ≈ 3000 bei 20 °C, D=20 mm → v = 3000·ν/D
  const nu = wasserStoffwerte(20).kinViskositaet;
  const Q = 3000 * nu / 0.02 * Math.PI * 0.02 ** 2 / 4;
  const r = berechne({ durchfluss: Q, durchmesser: 0.02, laenge: 1, rauheit: 0, temperatur: 20 });
  assert.equal(r.bereich, 'uebergang');
  assert.ok(r.hinweise.some(h => h.includes('Übergangsbereich')));
  const schnell = berechne({ durchfluss: 0.01, durchmesser: 0.05, laenge: 1, rauheit: 0, temperatur: 20 });
  assert.ok(schnell.hinweise.some(h => h.includes('3 m/s')));
});

test('Ungültige Eingaben werden mit Feldname abgelehnt', () => {
  const ok = { durchfluss: 0.001, durchmesser: 0.05, laenge: 10, rauheit: 0, temperatur: 20 };
  for (const [feld, wert] of [
    ['durchfluss', 0], ['durchfluss', -1], ['durchmesser', 0], ['laenge', ''],
    ['rauheit', -0.001], ['rauheit', 0.03], ['temperatur', 120], ['durchfluss', 'abc'],
  ]) {
    assert.throws(() => berechne({ ...ok, [feld]: wert }),
      (e) => e instanceof EingabeFehler && e.feld === feld, `${feld}=${wert}`);
  }
});

test('Stofftabelle: physikalisch plausibel und weitere Festwerte (IAPWS)', () => {
  assert.equal(WASSER_TABELLE.length, 21);
  WASSER_TABELLE.forEach(([t], i) => assert.equal(t, 5 * i));
  for (let i = 1; i < WASSER_TABELLE.length; i++) {
    assert.ok(WASSER_TABELLE[i][2] < WASSER_TABELLE[i - 1][2], `μ fällt bei ${WASSER_TABELLE[i][0]} °C`);
    if (WASSER_TABELLE[i][0] > 5) assert.ok(WASSER_TABELLE[i][1] < WASSER_TABELLE[i - 1][1], `ρ fällt bei ${WASSER_TABELLE[i][0]} °C`);
  }
  // Dichtemaximum bei ca. 4 °C
  assert.ok(WASSER_TABELLE[1][1] > WASSER_TABELLE[0][1] && WASSER_TABELLE[1][1] > WASSER_TABELLE[2][1]);
  for (const [t, rho, mu] of [[10, 999.70, 1.3059], [40, 992.22, 0.6527], [80, 971.79, 0.3540], [85, 968.61, 0.3330]]) {
    nah(wasserStoffwerte(t).dichte, rho, 2e-4, `ρ(${t})`);
    nah(wasserStoffwerte(t).dynViskositaet, mu * 1e-3, 1e-3, `μ(${t})`);
  }
  assert.ok(berechne({ durchfluss: 0.001, durchmesser: 0.05, laenge: 1, rauheit: 0, temperatur: 99.8 })
    .hinweise.some((h) => h.includes('siedet')));
});
