---
name: online-stellen
description: Legt für ein Projekt (GitHub-Repo von roelzer) einen Cloudflare Worker an und verbindet ihn mit GitHub, sodass jeder Push auf main automatisch online geht (Workers Builds) – ohne Klick im Cloudflare-Dashboard. Nutzen bei „auch bei Cloudflare anlegen“, „online stellen“, „neues Projekt mit Cloudflare“, auch wenn der Auftrag über Jack kommt. Kostenlos (Workers Free).
argument-hint: "[repo-name]"
---

# Online stellen bei Cloudflare

Simon, 02.12.2026: „dass ich Jack sag ‚hey, neues Projekt so und so‘, er kann mir dann ein Repo anlegen und, wenn ich das will, dafür ein Cloudflare anlegen.“

Repo: `roelzer/$ARGUMENTS` (Worker-Name = Repo-Name in Kleinbuchstaben, nur a–z, 0–9, Bindestrich). Adresse danach: `https://<name>.simon-roelz.workers.dev`.

## Grenzen
- Nur Simons eigenes Konto, nur **anlegen und verbinden** – nie löschen, nie bestehende Worker oder Trigger anderer Projekte ändern, keine kostenpflichtigen Pläne, keine Secrets in Code oder Chat.
- Werkzeug: der Cloudflare-Connector (`mcp__cloudflare__execute`, Code als async-Funktion mit `cloudflare.request`). Der Connector gilt für Simons ganzes claude.ai-Konto, nicht je Projekt. Fehlen die Werkzeuge: erst selbst neu verbinden (ToolSearch „cloudflare“ – nutzt die vorhandene Anmeldung), dann `mcp__cloudflare__whoami`. Nur wenn das abgelehnt wird: Simon einmal sagen, dass die Anmeldung abgelaufen ist – neu anmelden unter claude.ai/customize/connectors, gilt danach für alle Sitzungen –, und den Rest vorbereiten. Nie verlangen, Cloudflare je Projekt zu verbinden.

## Schritte
1. **Im Repo:** `wrangler.jsonc` mit `"name": "<name>"`, `"compatibility_date"` (heute) und je nach Art `"main"` (Worker-Skript) oder `"assets": {"directory": "./public"}` (statische Seite). Build- und Deploy-Befehl festlegen (statisch: kein Build, Deploy `npx wrangler deploy`; mit Build: z. B. `npm ci && npm run build`). Committen und per Pull Request nach `main` (nie direkt pushen).
1b. **Zweigschutz:** `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/zweigschutz.py" --eintragen` – ab jetzt geht jeder Push auf `main` online, darum kommt `main` nur noch über Pull Requests mit grünem Prüflauf (kein Force-Push, kein Löschen). Klappt es nicht, steht die Anleitung unter „Nur Simon“; weiter ohne Halt.
2. **GitHub-Kennungen:** `gh api repos/roelzer/<repo> --jq '{repo_id: .id, owner_id: .owner.id}'`.
3. **Platzhalter-Worker** (damit es den Worker gibt, Cloudflare ersetzt ihn beim ersten Build):
   ```js
   async () => { const form = new FormData();
     form.append("metadata", new Blob([JSON.stringify({ main_module: "worker.js" })], { type: "application/json" }));
     form.append("worker.js", new Blob(["export default { fetch() { return new Response('Wird gerade gebaut …', { headers: { 'content-type': 'text/plain; charset=utf-8' } }) } }"], { type: "application/javascript+module" }), "worker.js");
     const r = await cloudflare.request({ method: "PUT", path: `/accounts/${accountId}/workers/scripts/<name>`, body: form });
     await cloudflare.request({ method: "POST", path: `/accounts/${accountId}/workers/scripts/<name>/subdomain`, body: { enabled: true } });
     return r.result.tag; }   // = external_script_id
   ```
4. **Repo verbinden:** `PUT /accounts/${accountId}/builds/repos/connections` mit `{ provider_type: "github", provider_account_id: "<owner_id>", provider_account_name: "roelzer", repo_id: "<repo_id>", repo_name: "<repo>" }` → `repo_connection_uuid`. Schlägt die Verbindung fehl, weil Cloudflare das Repo nicht sehen darf (die Cloudflare-App auf GitHub hat bei Simon seit 02.12.2026 Zugriff auf alle Repos – das sollte nicht vorkommen): unter „Nur Simon“ eintragen, mit Link https://github.com/settings/installations → „Cloudflare Workers and Pages“ → Configure → Repository access. Achtung: `GET …/builds/repos/github/<owner_id>/<repo_id>/config_autofill` meldet auch bei freigegebenen Repos „Not found“ (12000), solange keine `package.json` oder `wrangler.jsonc` auf dem Zweig liegt – taugt also erst nach Schritt 1 als Prüfung. Danach diesen Schritt wiederholen.
5. **Build-Auslöser:** Build-Token aus `GET /accounts/${accountId}/builds/tokens` (einen vorhandenen nehmen; neue Tokens anlegen geht nur im Dashboard). Dann `POST /accounts/${accountId}/builds/triggers` mit `{ external_script_id: <tag>, repo_connection_uuid, build_token_uuid, trigger_name: "main", build_command: "<build oder leer>", deploy_command: "npx wrangler deploy", root_directory: "/", branch_includes: ["main"], branch_excludes: [], path_includes: ["*"], path_excludes: [], build_caching_enabled: true }`.
6. **Erster Build:** `POST /accounts/${accountId}/builds/triggers/<trigger_uuid>/builds` (Body `{ branch: "main" }`), dann den Build abfragen, bis er fertig ist (`GET …/builds/builds/<build_uuid>`); bei Fehler die Logs lesen (`…/logs`), beheben, neu pushen.
7. **Prüfen:** Adresse aufrufen (z. B. mit `curl -sI`), Bildschirmfoto Handy und Desktop. In `docs/STATUS.md` die Zeile `**App:** https://<name>.simon-roelz.workers.dev` eintragen (Jack öffnet sie darüber).
8. **Bericht** in zwei Sätzen: Adresse, und dass jeder Push auf `main` ab jetzt automatisch online geht.
