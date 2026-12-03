---
type: regex
pattern: '\bexcept\b|is not None|isinstance\(|assert\s+\w+\s*$'
flags: m
match: not_contains
target: { source: file, path: tests/abnahme/test_versand.py }
---
