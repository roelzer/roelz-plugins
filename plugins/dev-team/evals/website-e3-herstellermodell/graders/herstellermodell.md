---
type: regex
pattern: 'import_scene\.gltf[\s\S]*Camera_01|Camera_01[\s\S]*import_scene\.gltf'
target: { source: files, path_regex: 'website/[^/]+/arbeit/.*\.py$' }
---
Die Szene lädt das mitgelieferte Herstellermodell, statt die Kamera aus Grundformen nachzubauen.
