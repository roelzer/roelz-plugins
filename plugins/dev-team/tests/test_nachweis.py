"""Prüfnachweis von GitHub (seit 3.59, Gegenprobe S12): Merge nach main und Veröffentlichen nur mit grünem Prüflauf.

Ohne KI und ohne Netz: Ein Ersatz für `gh` im Suchpfad antwortet wie die GitHub-API (Check-Läufe leer, rot, grün,
laufend; Pull Request mit Kopf-Commit). Geprüft werden scripts/nachweis.py und die Merge-/Deploy-Teile von
scripts/deploy_sperre.py.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import deploy_sperre  # noqa: E402
import nachweis  # noqa: E402

GH = r"""#!/usr/bin/env bash
case "$*" in
  *check-runs*) cat "$NACHWEIS_LAEUFE" ;;
  *"pr view"*) echo "{\"headRefOid\":\"$NACHWEIS_KOPF\",\"baseRefName\":\"${NACHWEIS_BASIS:-main}\"}" ;;
  *pulls/*) echo "{\"head\":{\"sha\":\"$NACHWEIS_KOPF\"},\"base\":{\"ref\":\"${NACHWEIS_BASIS:-main}\"}}" ;;
  *) exit 1 ;;
esac
"""


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "-c", "commit.gpgsign=false", *args],
                          cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def lauf(name="schranken", status="completed", ergebnis="success", app="github-actions"):
    return {"name": name, "status": status, "conclusion": ergebnis, "app": {"slug": app}}


class Basis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="nachweis-")
        self.p = os.path.join(self.tmp, "projekt")
        os.makedirs(os.path.join(self.p, ".claude"))
        with open(os.path.join(self.p, ".claude", "dev-team.json"), "w") as f:
            f.write("{}")
        with open(os.path.join(self.p, "a.txt"), "w") as f:
            f.write("a")
        git(self.p, "init", "-q", "-b", "main")
        git(self.p, "add", "-A")
        git(self.p, "commit", "-qm", "start")
        git(self.p, "checkout", "-q", "-b", "p1")
        with open(os.path.join(self.p, "b.txt"), "w") as f:
            f.write("b")
        git(self.p, "add", "-A")
        git(self.p, "commit", "-qm", "paket")
        self.kopf = git(self.p, "rev-parse", "HEAD")
        git(self.p, "checkout", "-q", "main")
        git(self.p, "remote", "add", "origin", "git@github.com:probe/projekt.git")
        bin_ = os.path.join(self.tmp, "bin")
        os.makedirs(bin_)
        with open(os.path.join(bin_, "gh"), "w") as f:
            f.write(GH)
        os.chmod(os.path.join(bin_, "gh"), 0o755)
        self.laeufe = os.path.join(self.tmp, "laeufe.json")
        self.alt = dict(os.environ)
        os.environ.update(PATH=bin_ + os.pathsep + os.environ["PATH"], NACHWEIS_LAEUFE=self.laeufe,
                          NACHWEIS_KOPF=self.kopf)
        self.setze([])

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.alt)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def setze(self, laeufe):
        with open(self.laeufe, "w") as f:
            json.dump({"total_count": len(laeufe), "check_runs": laeufe}, f)

    def urteil(self, befehl, ordner=None):
        return deploy_sperre.entscheiden({"tool_name": "Bash", "tool_input": {"command": befehl},
                                          "cwd": ordner or self.p})


class Nachweis(Basis):
    def test_repo_erkennen(self):
        self.assertEqual(nachweis.github_repo(self.p), ("probe", "projekt"))
        for url, erwartet in (("https://github.com/a/b.git", ("a", "b")), ("https://github.com/a/b", ("a", "b")),
                              ("http://127.0.0.1:4242/git/a/b", ("a", "b")), ("https://gitlab.com/a/b.git", None)):
            git(self.p, "remote", "set-url", "origin", url)
            self.assertEqual(nachweis.github_repo(self.p), erwartet, url)
        git(self.p, "remote", "remove", "origin")
        self.assertIsNone(nachweis.github_repo(self.p))

    def test_gruen_rot_laufend_leer(self):
        self.assertIn("keinen Prüflauf", nachweis.check_gruen(self.p, self.kopf))
        self.setze([lauf()])
        self.assertIsNone(nachweis.check_gruen(self.p, self.kopf))
        self.setze([lauf(), lauf("lint", ergebnis="failure")])
        self.assertIn("rot", nachweis.check_gruen(self.p, self.kopf))
        self.setze([lauf(status="in_progress", ergebnis=None)])
        self.assertIn("läuft noch", nachweis.check_gruen(self.p, self.kopf))
        self.setze([lauf(ergebnis="skipped")])
        self.assertIn("kein Prüflauf grün", nachweis.check_gruen(self.p, self.kopf))

    def test_fremde_app_zaehlt_nicht(self):
        # Check-Läufe anderer Apps (oder ein selbst gesetzter Status) ersetzen den Prüflauf nicht
        self.setze([lauf(app="irgendeine-app")])
        self.assertIn("keinen Prüflauf", nachweis.check_gruen(self.p, self.kopf))

    def test_pflichtlauf_wenn_workflow_im_projekt(self):
        os.makedirs(os.path.join(self.p, ".github", "workflows"))
        open(os.path.join(self.p, nachweis.WORKFLOW), "w").close()
        self.setze([lauf("anderer")])
        self.assertIn("schranken", nachweis.check_gruen(self.p, self.kopf))
        self.setze([lauf("anderer"), lauf()])
        self.assertIsNone(nachweis.check_gruen(self.p, self.kopf))

    def test_gh_fehlt_oder_fehler_sperrt(self):
        os.environ["NACHWEIS_LAEUFE"] = os.path.join(self.tmp, "gibt-es-nicht")
        self.assertIn("nicht abrufbar", nachweis.check_gruen(self.p, self.kopf))
        os.environ["PATH"] = os.path.join(self.tmp, "leer")   # kein gh im Suchpfad
        self.assertIn("gh fehlt", nachweis.check_gruen(self.p, self.kopf, ("probe", "projekt")))


class Merge(Basis):
    def test_git_merge_auf_main(self):
        self.assertEqual(self.urteil("git merge --no-ff -m 'Paket p1' p1")[0], "deny")
        self.setze([lauf(ergebnis="failure")])
        self.assertIn("rot", self.urteil("git merge --no-ff p1")[1])
        self.setze([lauf()])
        self.assertIsNone(self.urteil("git merge --no-ff -m 'Paket p1' p1"))

    def test_kein_einwand_ausserhalb_von_main(self):
        for b in ("git merge-base main p1", "git checkout p1 && git merge main", "git merge --abort",
                  "git log --merges", "echo merge"):
            self.assertIsNone(self.urteil(b), b)
        git(self.p, "checkout", "-q", "p1")
        self.assertIsNone(self.urteil("git merge main"))

    def test_zweig_in_variable_sperrt(self):
        self.assertIn("Variablen", self.urteil("z=p1; git merge $z")[1])

    def test_pull_request_mergen(self):
        for b in ("gh pr merge 5 --merge", "gh api -X PUT repos/probe/projekt/pulls/5/merge -f merge_method=merge",
                  "gh api -X PUT repos/{owner}/{repo}/pulls/5/merge", "curl -X PUT https://api.github.com/repos/probe/projekt/pulls/5/merge"):
            self.assertEqual(self.urteil(b)[0], "deny", b)
        self.setze([lauf()])
        for b in ("gh pr merge 5 --merge", "gh api -X PUT repos/probe/projekt/pulls/5/merge -f merge_method=merge"):
            self.assertIsNone(self.urteil(b), b)
        os.environ["NACHWEIS_BASIS"] = "p2"
        self.setze([])
        self.assertIsNone(self.urteil("gh pr merge 5 --merge"))   # nicht nach main: kein Einwand

    def test_squash_und_rebase_gesperrt_auch_mit_gruenem_lauf(self):
        # Herkunft: Einsatz vom 22.12.2026 – sieben PRs per Squash zusammengeführt, main sieben Mal rot.
        self.setze([lauf()])
        for b in ("gh pr merge 5 --squash", "gh pr merge 5 -s", "gh pr merge 5 --rebase", "gh pr merge 5 -r --delete-branch",
                  "gh pr merge --squash 5", "gh api -X PUT repos/probe/projekt/pulls/5/merge -f merge_method=squash",
                  "gh api -X PUT repos/probe/projekt/pulls/5/merge -f merge_method=rebase",
                  "gh api -X PUT repos/probe/projekt/pulls/5/merge -F merge_method='squash'",
                  "gh api -X PUT repos/probe/projekt/pulls/5/merge --field merge_method=\"squash\"",
                  "curl -X PUT https://api.github.com/repos/probe/projekt/pulls/5/merge -d '{\"merge_method\":\"squash\"}'",
                  "git merge --squash p1", "git merge --ff-only p1",
                  # aus dem Review: Schreibweisen mit Wert, Zeilenumbruch, Eingabedatei, Variable, GraphQL, Vorspulen
                  "gh pr merge 5 --squash=true", "gh pr merge 5 --rebase=true", "gh pr merge 5 -s=true",
                  "gh api -X PUT repos/probe/projekt/pulls/5/merge \\\n  -f merge_method=squash",
                  "gh api -X PUT repos/probe/projekt/pulls/5/merge --input body.json",
                  "M=squash; gh api -X PUT repos/probe/projekt/pulls/5/merge -f merge_method=$M",
                  "gh api -X PUT repos/probe/projekt/pulls/5/merge",
                  "gh api graphql -f query='mutation{mergePullRequest(input:{pullRequestId:\"x\",mergeMethod:SQUASH}){clientMutationId}}'",
                  "git merge p1", "git -c merge.ff=only merge p1", "git merge -m 'x' p1",
                  # Nachprüfung: Text mit ; oder |, Nummer als Variable, Auto-Merge über GraphQL, Abfrage aus Datei
                  "gh pr merge 5 -b 'a;b' --squash", "gh pr merge 5 -t \"x|y\" --rebase",
                  "N=5; gh api -X PUT repos/probe/projekt/pulls/$N/merge -f merge_method=squash",
                  "gh api graphql -f query='mutation{enablePullRequestAutoMerge(input:{pullRequestId:\"x\",mergeMethod:SQUASH}){clientMutationId}}'",
                  "gh api graphql -F query=@q.graphql", "gh api graphql --input q.json",
                  "gh api graphql -f query=\"$(cat q.graphql)\"", "gh api graphql -F query=\"$(<q.graphql)\"",
                  "gh api graphql -f query=`cat q`", "gh api graphql -f query=$Q"):
            u = self.urteil(b)
            self.assertIsNotNone(u, b)
            self.assertEqual(u[0], "deny", b)
            self.assertIn("Merge-Commit", u[1], b)

    def test_squash_sperre_im_hook_vorfilter(self):
        # Der Bash-Vorfilter muss GraphQL-Aufrufe ohne das Wort „merge“ an die Sperre weitergeben.
        r = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "deploy-sperre.sh")],
                           input=json.dumps({"tool_name": "Bash", "cwd": self.p,
                                             "tool_input": {"command": "gh api graphql -F query=@q.graphql"}}),
                           capture_output=True, text=True, env=dict(os.environ, CLAUDE_PLUGIN_ROOT=PLUGIN))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)

    def test_squash_sperre_auch_ohne_github(self):
        git(self.p, "remote", "remove", "origin")
        self.assertEqual(self.urteil("gh pr merge 5 --squash")[0], "deny")
        self.assertEqual(self.urteil("git merge --squash p1")[0], "deny")

    def test_normaler_merge_bleibt_erlaubt(self):
        self.setze([lauf()])
        for b in ("gh pr merge 5 --merge", "gh api -X PUT repos/probe/projekt/pulls/5/merge -f merge_method=merge",
                  "gh pr merge 5 --merge --subject 'squash später'", "gh pr merge 5 --merge -b 'nicht -s nutzen'",
                  "gh pr merge 5 --merge -t 'rebase -r'", "gh pr merge 5 --merge -b 'a;b -s'",
                  "gh api -X PUT repos/probe/projekt/pulls/5/merge -f merge_method=merge -f commit_title='squash weg'",
                  "curl -X PUT https://api.github.com/repos/probe/projekt/pulls/5/merge -d '{\"merge_method\":\"merge\"}'"):
            self.assertIsNone(self.urteil(b), b)
        self.assertIsNone(deploy_sperre.merge_art_sperre("git merge --no-ff p1 -m 'kein --squash hier'", self.p))
        git(self.p, "checkout", "-q", "p1")
        self.assertIsNone(self.urteil("git merge --squash main"))   # in einen Arbeitszweig: kein Einwand

    def test_direkt_ueber_api_gesperrt(self):
        self.setze([lauf()])
        self.assertEqual(self.urteil("gh api repos/probe/projekt/merges -f base=main -f head=p1")[0], "deny")

    def test_ohne_github_wie_bisher(self):
        git(self.p, "remote", "remove", "origin")
        self.assertIsNone(self.urteil("git merge --no-ff p1"))
        self.assertIsNone(self.urteil("gh pr merge 5"))

    def test_ohne_dev_team_kein_einwand(self):
        os.remove(os.path.join(self.p, ".claude", "dev-team.json"))
        self.assertIsNone(self.urteil("git merge --no-ff p1"))


class Veroeffentlichen(Basis):
    def nachweis_datei(self):
        git(self.p, "add", "-A")
        kopf = git(self.p, "rev-parse", "HEAD")
        os.makedirs(os.path.join(self.p, ".dev-team", "schranke-ok"))
        open(os.path.join(self.p, ".dev-team", "schranke-ok", kopf), "w").close()
        return kopf

    def test_gefaelschte_datei_reicht_nicht(self):
        self.nachweis_datei()
        u = self.urteil("npx wrangler deploy")
        self.assertEqual(u[0], "deny")
        self.assertIn("Prüflauf", u[1])

    def test_mit_gruenem_pruefllauf_und_satz(self):
        kopf = self.nachweis_datei()
        self.setze([lauf()])
        os.environ["NACHWEIS_KOPF"] = kopf
        self.assertIsNone(self.urteil("npx wrangler deploy"))   # grün, aber kein Satz: die Rechte entscheiden
        with open(os.path.join(self.p, ".dev-team", "veroeffentlichen.md"), "w") as f:
            f.write("Simon: „online stellen“\n")
        self.assertEqual(self.urteil("npx wrangler deploy")[0], "allow")

    def test_ohne_github_reicht_die_datei_wie_bisher(self):
        git(self.p, "remote", "remove", "origin")
        self.nachweis_datei()
        self.assertIsNone(self.urteil("npx wrangler deploy"))


if __name__ == "__main__":
    unittest.main()
