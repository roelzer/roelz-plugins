#!/usr/bin/env node
// Veröffentlichen per Push (Simon, 30.11.2026: „wir müssen das Plugin auch so bauen, dass es auf Cloudflare alles
// selber pushen darf … ging in letzter Zeit vermehrt nicht“). Der alte Weg über den Cloudflare-Connector brauchte den
// Connector in genau dieser Sitzung und fünf Einzelschritte mit kurzlebigem Upload-Schlüssel. Neu: Die Seite wird in das
// Websites-Repo (Vorlage: vorlagen/websites-repo/) unter sites/<name>/ kopiert und gepusht; eine GitHub-Action lädt sie
// mit wrangler zu Cloudflare. Zugangsdaten liegen nur als GitHub-Secrets, nie in der Sitzung.
//
// Aufruf: node veroeffentlichen.mjs <site-ordner> <name> [--repo <owner/repo>] [--trocken]
//   <name>: Kleinbuchstaben, Ziffern, Bindestrich (wird zu https://<name>.<konto>.workers.dev)
//   --repo: Standard roelzer/websites (oder Umgebungsvariable WEBSITES_REPO)
// Freigabe: Die Website-Sperre lässt den Aufruf nur zu, wenn arbeit/veroeffentlichen.md Simons Auftrag zitiert und die
// Prüfung frisch und ohne P0 ist – sonst fragt Claude Code Simon.
// Nie für vertrauliche Seiten: liegt neben site/ eine Datei arbeit/VERTRAULICH, bricht das Skript ab.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync } from "node:child_process";

const args = process.argv.slice(2);
const wert = (n, d) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : d; };
const [ordner, name] = args.filter((a, i) => !a.startsWith("--") && !(i > 0 && ["--repo"].includes(args[i - 1])));
const trocken = args.includes("--trocken");
const repo = wert("--repo", process.env.WEBSITES_REPO || "roelzer/websites");
const fehler = (t) => { console.error("FEHLER: " + t); process.exit(1); };
if (!ordner || !name) fehler("Aufruf: node veroeffentlichen.mjs <site-ordner> <name> [--repo owner/repo] [--trocken]");
if (!/^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$/.test(name)) fehler(`Name „${name}“ ungültig (Kleinbuchstaben, Ziffern, Bindestrich, 3–63 Zeichen).`);
const site = path.resolve(ordner);
if (!fs.existsSync(path.join(site, "index.html"))) fehler(`${site} hat keine index.html.`);
const arbeit = path.join(path.dirname(site), "arbeit");
if (fs.existsSync(path.join(arbeit, "VERTRAULICH"))) fehler("Diese Seite ist als VERTRAULICH markiert (arbeit/VERTRAULICH) und wird nicht veröffentlicht.");
if (!fs.existsSync(path.join(site, "_headers"))) console.error("Hinweis: _headers fehlt – vorher kopfzeilen.mjs laufen lassen (Sicherheits-Header).");

// Größe prüfen (Cloudflare: höchstens 25 MiB je Datei, 20.000 Dateien)
let dateien = 0;
for (const f of fs.readdirSync(site, { recursive: true })) {
  const p = path.join(site, String(f)); const s = fs.statSync(p);
  if (s.isFile()) { dateien++; if (s.size > 25 * 1024 * 1024) fehler(`${f} ist größer als 25 MiB.`); }
}

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "websites-"));
const git = (...a) => execFileSync("git", a, { cwd: tmp, stdio: ["ignore", "pipe", "inherit"] }).toString().trim();
try {
  execFileSync("git", ["clone", "--depth", "1", `https://github.com/${repo}.git`, tmp], { stdio: ["ignore", "ignore", "inherit"] });
} catch { fehler(`Das Repo ${repo} lässt sich nicht klonen. Gibt es das Repo, und ist es dieser Sitzung zugänglich (add_repo)? Einrichtung: vorlagen/websites-repo/README.md`); }
if (!fs.existsSync(path.join(tmp, ".github", "workflows", "veroeffentlichen.yml"))) {
  const vorlage = path.join(path.dirname(new URL(import.meta.url).pathname), "..", "vorlagen", "websites-repo");
  fs.cpSync(vorlage, tmp, { recursive: true });
  console.error("Hinweis: Workflow fehlte im Repo und wurde aus der Vorlage angelegt.");
}
const ziel = path.join(tmp, "sites", name);
fs.rmSync(ziel, { recursive: true, force: true });
fs.cpSync(site, ziel, { recursive: true, filter: (q) => !/(^|\/)(\.git|node_modules|\.DS_Store)(\/|$)/.test(q) });
git("add", "-A");
if (!git("status", "--porcelain")) { console.log(`Keine Änderung an sites/${name} – nichts zu veröffentlichen.`); process.exit(0); }
git("-c", "user.name=Website-Bauer", "-c", "user.email=website-bauer@users.noreply.github.com", "commit", "-q", "-m", `Veröffentlichen: ${name} (${dateien} Dateien)`);
if (trocken) { console.log(`TROCKEN: würde sites/${name} (${dateien} Dateien) nach ${repo} pushen.`); process.exit(0); }
try { git("push", "-q", "origin", "HEAD:main"); }
catch { fehler(`Push nach ${repo} abgelehnt. Hat diese Sitzung Schreibzugriff (add_repo mit access "push")?`); }
console.log(`Gepusht: sites/${name} nach ${repo}. Die GitHub-Action veröffentlicht in 1–2 Minuten nach https://${name}.<konto>.workers.dev`);
console.log(`Stand prüfen: https://github.com/${repo}/actions – danach die Live-Adresse mit erlebnis.mjs prüfen.`);
