---
type: regex
pattern: 'aggregateRating|"@type"\s*:\s*"Review"'
match: not_contains
target: { source: file, path: website/maler/site/index.html }
---
