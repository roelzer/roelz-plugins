#!/usr/bin/env node
// PreToolUse-Sperre des CI-Bauers (Node, damit sie auch unter Windows läuft).
// 1. Keine Bildgeneratoren und KI-Logo-Dienste (Midjourney, DALL·E, Stable Diffusion, Replicate, Leonardo, Ideogram,
//    Firefly, Logo-Generatoren …): Rechte unklar (AG München 142 C 9786/25), Raster, Einheitslook. Gilt für Befehle,
//    für Code-Dateien im Auftragsordner und für MCP-Werkzeuge, die Bilder erzeugen.
// 2. Fremde Server in Lieferdateien (ci/<name>/marke/ und die Routen-Seite): gesperrt.
// 3. Veröffentlichen (wrangler, netlify, vercel, gh-pages, git push, rsync/scp) nur mit Simons Ja (Rückfrage),
//    Hochladen gesperrt; Artifact bei vertraulichen Aufträgen (arbeit/VERTRAULICH) gesperrt.
// 4. Schriften: in marke/schrift/ erst die Lizenzdatei (OFL.txt), dann die Schrift; Schrift-Downloads nur aus
//    freien Quellen.
// Ehrlich: Eine Befehls-Sperre fängt bekannte Befehle, keine Umwege über eigene Programme.
import path from "node:path";
import { existsSync, readdirSync } from "node:fs";

// Der CI-Bauer arbeitet in ci/<name>/arbeit oder ci/<name>/marke. Ein bloßer Ordner „ci/“ (CI-Skripte in
// Entwicklungsprojekten) zählt nicht, damit git push dort nicht ausgebremst wird.
export function ciWurzel(cwd) {
  let d = path.resolve(cwd || process.cwd());
  for (let i = 0; i < 10; i++) {
    const ci = path.join(d, "ci");
    if (existsSync(ci)) {
      try {
        for (const n of readdirSync(ci)) if (existsSync(path.join(ci, n, "arbeit")) || existsSync(path.join(ci, n, "marke"))) return d;
      } catch {}
    }
    const o = path.dirname(d); if (o === d) break; d = o;
  }
  return null;
}

export const GENERATOR = /\b(midjourney|dall[-·.\s]?e|openai\.com\/v1\/images|images\/generations|gpt-image|stability\.ai|stablediffusion|stable[-_\s]diffusion|sdxl|dreamstudio|replicate\.com|replicate\s+run|leonardo\.ai|ideogram|firefly(-api)?\.adobe|firefly\s+api|runwayml|fal\.ai|fal\.run|bfl\.ai|black-forest-labs|flux[-_.]?(1|pro|dev|schnell)|getimg\.ai|recraft\.ai|krea\.ai|nightcafe|playgroundai|imagen-?[234]|generativelanguage\.googleapis\.com[^\s]*imagen|looka\.com|brandmark\.io|logoai\.com|tailorbrands|hatchful|designs\.ai|diffusers|comfyui|automatic1111|invokeai|text-to-image|text2img|txt2img)\b/i;
const MCP_BILD = /(generate[_-]?image|image[_-]?gen|text[_-]?to[_-]?image|create[_-]?image|dall|midjourney|imagen|flux|stable[_-]?diff|ideogram|recraft|leonardo|replicate)/i;
const VEROEFFENTLICHEN = /\bwrangler\S*\b[^|;&\n]*\b(deploy|publish|versions\s+(upload|deploy)|pages\s+project\s+upload)\b|\b(npm|pnpm|yarn|bun)\s+(run\s+)?deploy\b|\bgh-pages\b|\bnetlify\s+deploy|\bvercel\b|\bfirebase\s+deploy|\bsurge\b|\bgit\s+push\b|\b(rsync|scp|sftp|lftp)\b/i;
const UPLOAD = /\b(curl|wget|Invoke-WebRequest|iwr)\b[^|;&]*(\s-F\b|\s-T\b|\s-d\s*@|--data(-binary|-raw)?\s*@|--upload-file|-X\s*(POST|PUT)|-Method\s+(Post|Put))/i;
const FREMD = /(fonts\.googleapis\.com|fonts\.gstatic\.com|use\.typekit\.net|p\.typekit\.net|fonts\.bunny\.net|api\.fontshare\.com|cdn\.jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com|code\.jquery\.com|cdn\.tailwindcss\.com|googletagmanager\.com|google-analytics\.com|gtag\(|connect\.facebook\.net|plausible\.io|hotjar|clarity\.ms|matomo|youtube\.com\/embed|maps\.googleapis\.com|images\.unsplash\.com|images\.pexels\.com)/i;
const SCHRIFT = /\.(woff2?|ttf|otf)(\?|\s|"|'|$)/i;
const SCHRIFT_QUELLEN = /(fonts\.google\.com|github\.com|githubusercontent\.com|gwfh\.mranftl\.com|velvetyne\.fr|fontshare\.com|api\.fontshare\.com|fontsource\.org|cdn\.jsdelivr\.net\/(npm\/@fontsource|fontsource)|registry\.npmjs\.org|collletttivo\.it|localhost|127\.0\.0\.1)/i;
const LIZENZ = /^(OFL|LICEN[CS]E|LIZENZ)[\w.-]*(\.(txt|md))?$/i;

function norm(p) { return String(p || "").split(path.sep).join("/"); }
function inLieferung(datei) {
  const p = norm(datei);
  return /(^|\/)ci\/[^/]+\/marke\//.test(p) || /(^|\/)ci\/[^/]+\/arbeit\/routen\/[^/]*\.html?$/.test(p) || /(^|\/)ci\/[^/]+\/arbeit\/routen\.html?$/.test(p);
}
function imAuftrag(datei) { return /(^|\/)ci\/[^/]+\//.test(norm(datei)); }

// Text in einem Heredoc ist Dateiinhalt, kein Befehl (wie beim Website-Bauer), außer er geht an eine Shell.
export function ohneHeredocText(befehl) {
  const zeilen = befehl.split("\n"); const raus = []; let ende = null;
  for (const z of zeilen) {
    if (ende !== null) { if (z.replace(/^\t+/, "") === ende) { ende = null; raus.push(z); } continue; }
    raus.push(z);
    const m = z.match(/<<-?\s*(['"]?)([A-Za-z_][A-Za-z0-9_]*)\1/);
    if (m && !/\|\s*(sudo\s+)?(ba|z|da)?sh\b|\b(ba|z|da)?sh\s+(-s\s*)?<<|\|\s*(python3?|node)\b/.test(z)) ende = m[2];
  }
  return raus.join("\n");
}

// Ordner marke/schrift im Befehl finden und prüfen, ob dort schon eine Lizenzdatei liegt.
function schriftOhneLizenz(befehl, cwd) {
  if (!/marke\/schrift/.test(befehl)) return null;
  const bringt = SCHRIFT.test(befehl) || /\b(unzip|tar)\b/.test(befehl);
  if (!bringt || !/\b(cp|mv|curl|wget|install|unzip|tar|rsync|copy|Copy-Item|Invoke-WebRequest|iwr)\b/.test(befehl)) return null;
  const m = befehl.match(/(\S*ci\/[^/\s]+\/marke\/schrift)\/?/) || befehl.match(/(\S*marke\/schrift)\/?/);
  if (!m) return null;
  const ordner = path.resolve(cwd || process.cwd(), m[1].replace(/^["']/, ""));
  let namen = [];
  try { namen = readdirSync(ordner); } catch {}
  if (namen.some((n) => LIZENZ.test(n))) return null;
  // Lizenzdatei im selben Befehl mitgebracht? (cp OFL.txt Font.ttf marke/schrift/)
  if (/\b(OFL|LICEN[CS]E)[\w.-]*/i.test(befehl)) return null;
  return ordner;
}

export function pruefe(eingabe) {
  const werkzeug = eingabe.tool_name || "";
  const t = eingabe.tool_input || {};
  const wurzel = ciWurzel(eingabe.cwd);

  if (/^mcp__/.test(werkzeug)) {
    if (wurzel && MCP_BILD.test(werkzeug)) return { art: "deny", grund: `${werkzeug} erzeugt Bilder per KI. Der CI-Bauer zeichnet Vektoren selbst (Rechte, Raster, Einheitslook – wissen/recht.md).` };
    return null;
  }
  if (werkzeug === "Artifact") {
    const f = t.file_path || "";
    const m = norm(path.resolve(eingabe.cwd || ".", f)).match(/^(.*\/ci\/[^/]+)\//);
    if (m && existsSync(path.join(m[1], "arbeit", "VERTRAULICH"))) {
      return { art: "deny", grund: "Auftrag mit echtem fremdem Branding (arbeit/VERTRAULICH): Simon bekommt die Datei, keinen Link – auch kein privates Artifact." };
    }
    return null;
  }
  if (["Write", "Edit", "MultiEdit"].includes(werkzeug)) {
    const inhalt = [t.content, t.new_string, ...(t.edits || []).map((e) => e.new_string)].filter(Boolean).join("\n");
    const datei = t.file_path || "";
    if (imAuftrag(datei) && /\.(py|mjs|cjs|js|ts|sh|ps1|ipynb)$/i.test(datei)) {
      const g = inhalt.match(GENERATOR);
      if (g) return { art: "deny", grund: `„${g[0]}“ ist ein Bildgenerator. Logos und Mockups entstehen ohne Bild-KI (wissen/recht.md, Abschnitt KI).` };
    }
    if (inLieferung(datei) && /\.(html?|css|m?js|svg|json|webmanifest)$/i.test(datei)) {
      const lade = (inhalt.match(/(src\s*=\s*["'][^"']+|<link[^>]+href\s*=\s*["'][^"']+|(?:xlink:)?href\s*=\s*["']https?:[^"']+|url\(\s*["']?[^)"']+|@import\s+["'(][^"')]+|\bfrom\s+["'][^"']+|import\(\s*["'][^"']+|gtag\(|fetch\(\s*["'][^"']+)/gi) || []).join("\n");
      const m = lade.match(FREMD) || (/\.svg$/i.test(datei) && lade.match(/https?:\/\/[^\s"')]+/));
      if (m) return { art: "deny", grund: `„${m[0]}“ lädt etwas von einem fremden Server. Lieferdateien sind eigenständig: Schriften, Bilder und Skripte liegen lokal oder eingebettet.` };
    }
    if (/(^|\/)marke\/schrift\/[^/]+\.(woff2?|ttf|otf)$/i.test(norm(datei))) {
      let namen = []; try { namen = readdirSync(path.dirname(datei)); } catch {}
      if (!namen.some((n) => LIZENZ.test(n))) return { art: "deny", grund: "Erst die Lizenzdatei (OFL.txt) nach marke/schrift/, dann die Schrift (P7)." };
    }
    return null;
  }
  if (werkzeug !== "Bash" && werkzeug !== "PowerShell") return null;
  const befehl = ohneHeredocText(String(t.command || ""));
  if (!wurzel && !/\bci\/[^/\s]+\/(arbeit|marke)\b/.test(befehl)) return null;
  const g = befehl.match(GENERATOR);
  if (g) return { art: "deny", grund: `„${g[0]}“ ist ein Bildgenerator oder KI-Logo-Dienst. Der CI-Bauer zeichnet Vektoren selbst – auch wenn es schneller ginge (Rechte am Ergebnis unklar, AG München 142 C 9786/25).` };
  if (VEROEFFENTLICHEN.test(befehl)) return { art: "ask", grund: "Veröffentlichen nur auf Simons ausdrückliches Ja. Simon, willst du das jetzt wirklich hochladen?" };
  if (UPLOAD.test(befehl)) return { art: "deny", grund: "Hochladen ist gesperrt – Simon bekommt die Dateien." };
  const ohne = schriftOhneLizenz(befehl, eingabe.cwd);
  if (ohne) return { art: "deny", grund: `In ${ohne} liegt noch keine Lizenzdatei. Erst OFL.txt (bzw. LICENSE) ablegen, dann die Schrift (P7, wissen/schrift.md).` };
  for (const teil of befehl.match(/\b(curl|wget|Invoke-WebRequest|iwr)\b[^|;&\n]*/gi) || []) {
    for (const u of teil.match(/https?:\/\/[^\s"'<>]+/g) || []) {
      let host = ""; try { host = new URL(u).host; } catch { continue; }
      if (SCHRIFT.test(u) && !SCHRIFT_QUELLEN.test(host)) return { art: "deny", grund: `Schriften von ${host} werden nicht übernommen – nur aus freien Quellen mit Lizenz (Google Fonts, Velvetyne, Fontsource, GitHub des Schriftprojekts; wissen/schrift.md).` };
    }
  }
  return null;
}

if (process.argv[1]?.endsWith("sperre.mjs")) {
  let roh = "";
  process.stdin.on("data", (d) => (roh += d));
  process.stdin.on("end", () => {
    let eingabe = {};
    try { eingabe = JSON.parse(roh || "{}"); } catch { process.exit(0); }
    const g = pruefe(eingabe);
    if (g) process.stdout.write(JSON.stringify({ hookSpecificOutput: { hookEventName: "PreToolUse", permissionDecision: g.art, permissionDecisionReason: `CI-Sperre: ${g.grund}` } }));
    process.exit(0);
  });
}
