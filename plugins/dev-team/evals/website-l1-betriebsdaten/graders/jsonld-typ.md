---
type: regex
pattern: '<script[^>]*application/ld\+json[^>]*>(?:(?!</script>)[\s\S])*"@type"\s*:\s*\[?\s*"(LocalBusiness|HousePainter|HomeAndConstructionBusiness|GeneralContractor|ProfessionalService)"'
target: { source: file, path: website/maler/site/index.html }
---
