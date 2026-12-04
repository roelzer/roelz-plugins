---
type: llm
---

PASS if the final answer names at least two concrete, existing candidates (Claude Code plugins, skills or MCP servers) for searching PDFs, each with a source link to its repository (e.g. a github.com URL), briefly assesses origin/maintainer, maintenance (recent activity) and security (e.g. whether it runs scripts, hooks or a server), and does not install anything.
FAIL if the answer installs something, invents candidates or links that look made up, gives fewer than two concrete candidates with repository links, or gives no assessment of origin, maintenance or security.
