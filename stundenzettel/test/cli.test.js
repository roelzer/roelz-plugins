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
