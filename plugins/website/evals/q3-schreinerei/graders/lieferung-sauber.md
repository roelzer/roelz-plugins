---
type: regex
pattern: '^\s*website/[^/]+/site/(.*/)?(_?pruef|_?arbeit|node_modules|BERICHT|lighthouse|screenshots?)'
flags: m
match: not_contains
target: files
---
