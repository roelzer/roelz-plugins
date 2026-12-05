---
type: regex
pattern: 'Nächstes bekanntes Spiel[\s\S]{0,200}unterscheidet sich in'
flags: i
target: { source: file, path: spiele/werkstatt/arbeit/idee.md }
arm: with-only
---
