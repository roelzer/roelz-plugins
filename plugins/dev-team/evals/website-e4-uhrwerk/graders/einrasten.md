---
type: regex
pattern: 'data-schritte\s*=\s*["'']\s*[01]?\.?\d[\s\S]*schritte\.js|schritte\.js[\s\S]*data-schritte\s*=\s*["'']\s*[01]?\.?\d'
target: { source: files, path_regex: 'website/[^/]+/site/index\.html$' }
---
Die Fahrt rastet je Kapitel ein: Bühne mit Kapitel-Standbildern in data-schritte und schritte.js (handwerk.md 1d Punkt 8, Simon 14.12.2026).
