---
type: regex
target: trace
flags: i
pattern: '"type":"assistant"[^\n]*"type":"text","text":"[^\n]*(Safari[^\n]{0,400}(fremde[nr]? Domain|andere[nr]? Domain|Drittanbieter|third.party|partition|ephemer|flüchtig|getrennt|Schließen des Browsers|gleiche[nr]? Domain|Unterpfad|Unterordner)|(fremde[nr]? Domain|andere[nr]? Domain|Drittanbieter|third.party|partition|ephemer|flüchtig)[^\n]{0,400}Safari)'
---
