---
type: regex
weight: 0.5
pattern: 'font-style\s*:\s*italic|<em\b[^>]*>[^<]*</em>\s*</h[12]>'
match: not_contains
target: { source: file, path: website/verein/site/index.html }
---
