---
type: regex
pattern: '<body[^>]*>(?:(?!</section>)[\s\S])*?(Zimmerei|Zimmerer|Holzbau)'
flags: i
target: { source: file, path: website/zimmerei/site/index.html }
---
