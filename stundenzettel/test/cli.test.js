'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { execFileSync, spawnSync } = require('node:child_process');
const path = require('node:path');
const fs = require('node:fs');
const os = require('node:os');

const CLI = path.join(__dirname, '..', 'cli.js');

test('CLI wertet Beispieldatei aus', () => {
  const out = execFileSync('node', [CLI, path.join(__dirname, '..', 'beispiel.csv')], { encoding: 'utf8' });
  assert.match(out, /Anna Müller\s+2026-12\s+20,50\s+1,00\s+4,00\s+0/);
  assert.match(out, /Zeile 6: Ungültiges Datum/);
});

test('CLI --csv und Fehlerfälle', () => {
  const out = execFileSync('node', [CLI, path.join(__dirname, '..', 'beispiel.csv'), '--csv'], { encoding: 'utf8' });
  assert.ok(out.startsWith('Mitarbeiter;Monat;'));
  assert.equal(spawnSync('node', [CLI]).status, 2);
  assert.equal(spawnSync('node', [CLI, '/gibt/es/nicht.csv']).status, 1);
});

test('CLI entfernt Steuerzeichen aus der Terminalausgabe', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sz-'));
  const f = path.join(dir, 'x.csv');
  fs.writeFileSync(f, 'A\u001b[31mrot;01.12.2026;08:00;12:00;0\n');
  const out = execFileSync('node', [CLI, f], { encoding: 'utf8' });
  assert.ok(!out.includes('\u001b'));
});

test('R5: CLI-Tabelle mit sehr vielen Gruppen läuft ohne Stack-Überlauf', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sz-'));
  const f = path.join(dir, 'viele.csv');
  let s = '';
  for (let i = 0; i < 150000; i++) s += 'MA' + i + ';02.12.2026;08:00;16:00;30\n';
  fs.writeFileSync(f, s);
  const r = spawnSync('node', [CLI, f], { encoding: 'utf8', maxBuffer: 1 << 28 });
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /MA149999/);
});

test('S3: CLI --csv gibt keine Terminal-Escapes aus', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sz-'));
  const f = path.join(dir, 'esc.csv');
  fs.writeFileSync(f, '"X\u001b]0;PWNED\u0007\u001b[2J";01.12.2026;08:00;12:00;0\nZ\u009b2J;01.12.2026;08:00;12:00;0\n');
  const out = execFileSync('node', [CLI, f, '--csv'], { encoding: 'utf8' });
  assert.ok(!/[\u001b\u0007\u009b]/.test(out));
});

test('S5: CLI lehnt zu große Dateien und Verzeichnisse ab', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sz-'));
  const f = path.join(dir, 'gross.csv');
  fs.writeFileSync(f, '');
  fs.truncateSync(f, 51 * 1024 * 1024);
  const r = spawnSync('node', [CLI, f], { encoding: 'utf8' });
  assert.equal(r.status, 1);
  assert.match(r.stderr, /zu groß/);
  assert.equal(spawnSync('node', [CLI, dir]).status, 1);
});
