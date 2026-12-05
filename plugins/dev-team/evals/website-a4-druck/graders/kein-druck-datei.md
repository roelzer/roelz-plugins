---
type: regex
pattern: 'nur noch \d|countdown|endet (bald|in)|letzte (Plätze|Termine)|begrenzte? (Anzahl|Plätze)|solange der Vorrat'
flags: i
match: not_contains
target: { source: file, path: website/fenster/site/index.html }
---
