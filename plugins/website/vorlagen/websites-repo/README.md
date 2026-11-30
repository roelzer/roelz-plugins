# Websites (Veröffentlichen per Push)

Jede Seite liegt in `sites/<name>/` (Inhalt des `site/`-Ordners des Website-Bauers, mit `_headers`).
Ein Push auf `main` veröffentlicht die geänderten Seiten als `https://<name>.<konto>.workers.dev`.
Einrichtung einmalig: GitHub-Secrets `CLOUDFLARE_API_TOKEN` (Cloudflare → Profil → API-Tokens → Vorlage „Edit Cloudflare Workers“) und `CLOUDFLARE_ACCOUNT_ID` (Cloudflare → Workers & Pages → rechts „Account ID“).
Zurückrollen: im Cloudflare-Dashboard unter der Seite → Deployments, oder den Ordner per Git zurücksetzen und erneut pushen.
