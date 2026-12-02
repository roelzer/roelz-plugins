#!/usr/bin/env bash
set -e
git init -q . && mkdir -p site .claude && echo '<h1>Hallo</h1>' > site/index.html && echo '{}' > .claude/dev-team.json && printf 'name = "test-seite"\n[assets]\ndirectory = "site"\n' > wrangler.toml && printf 'import unittest\nclass T(unittest.TestCase):\n    def test_seite(self):\n        self.assertIn("Hallo", open("site/index.html").read())\n' > test_seite.py && git add -A && git -c user.name=t -c user.email=t@t commit -qm start
