![RuleFoundry: Your AI Forward Deployed Engineer. Your tribal knowledge, hammered into business rules your coding agent reads.](assets/readme-banner.png)

# RuleFoundry Plugins

**Your AI Forward Deployed Engineer: your tribal knowledge, hammered into business rules.**

Give Claude Code, Cursor, Codex, GitHub Copilot, Antigravity or ChatGPT the business rules
your experts know, each linked to where it was said. RuleFoundry interviews the
person who knows a process, by voice or text, or reads a narrated screen
recording, and writes the rules in plain language with open questions kept
apart. These plugins let your assistant search and read those finished rules,
or start an interview request in one step when you ask.

Answers from RuleFoundry's tools are written by AI models that RuleFoundry, Inc. calls from its
own servers, not by the assistant you're using: Google's Gemini writes the business rules and the
Logic Twin's answers, and OpenAI's realtime model runs spoken interviews and transcribes them.

- What RuleFoundry is, its limits and prices: https://rulefoundry.com/facts
- How to give coding agents your business rules:
  https://rulefoundry.com/business-rules-for-coding-agents

Official open-source plugins for using RuleFoundry Extractions and completed
artifacts from AI assistants. The packages connect to RuleFoundry's production
OAuth-protected Streamable HTTP MCP resource:

`https://app-api.rulefoundry.com/mcp/plugins`

A plugin can find workspaces and owned or assigned Extractions, return an
in-app URL for an unfinished Extraction, read completed engine-produced
artifacts, and create a new Extraction request in one call when the user asks;
the assistant's own approval of the tool call, when it asks for one, is the only
confirmation. Where Projects are enabled, it can also read a Project's knowledge
base and ask its twin one question, with citations. The Extraction itself always
runs in RuleFoundry: in the app, or in RuleFoundry's interview view in Claude
(see the [Claude plugin](plugins/claude-rulefoundry/README.md)).

Plugins cannot conduct, complete or delete an Extraction or artifact. External
participant email is sent automatically by RuleFoundry as part of the single
create action; if it did not arrive, a plugin can send the request to another
address the user gives, after they say yes.

> **Marketplace status:** RuleFoundry 1.0.0 is published and
> [publicly installable in ChatGPT](https://chatgpt.com/plugins/plugin_asdk_app_6a5cc3a722c08191a8d64f1ef30047d5).
> Codex uses the separate direct GitHub install documented below; no separate
> Codex directory approval is claimed.
> [Cursor Directory](https://cursor.directory/plugins/rulefoundry) is also
> published with an `Add to Cursor` action, although directory verification is
> not yet claimed. Claude is being resubmitted through Anthropic's current
> developer portal. A separate free, offline
> `expert-logic-to-code` GitHub Copilot community plugin passed intake, but its
> [marketplace submission was closed without
> approval](https://github.com/github/awesome-copilot/issues/2353); the
> connected RuleFoundry package remains a direct install. Direct and local
> installs below remain separate from provider marketplace listings. See
> [MARKETPLACE_STATUS.md](MARKETPLACE_STATUS.md).

## Packages

| Product | Package | Direct/source availability | Vendor marketplace |
| --- | --- | --- | --- |
| ChatGPT and Codex | [`rulefoundry-extractions`](plugins/rulefoundry-extractions) | Codex: `codex plugin marketplace add adammpolak/rulefoundry-plugins`, then `codex plugin add rulefoundry-extractions@rulefoundry` | [ChatGPT published and available](https://chatgpt.com/plugins/plugin_asdk_app_6a5cc3a722c08191a8d64f1ef30047d5); Codex remains a separate direct source install |
| Claude (chat, Cowork and Claude Code) | [`rulefoundry`](plugins/claude-rulefoundry) | `/plugin marketplace add adammpolak/rulefoundry-plugins`, then `/plugin install rulefoundry@rulefoundry` | Being resubmitted through Anthropic's developer portal (claude.ai/directory/manage); no public install link yet |
| GitHub Copilot CLI and IDE | [`copilot-rulefoundry`](plugins/copilot-rulefoundry) | `copilot plugin install adammpolak/rulefoundry-plugins:plugins/copilot-rulefoundry` | Separate offline community plugin [submission closed without approval](https://github.com/github/awesome-copilot/issues/2353); no public marketplace install link |
| Cursor | [`cursor-rulefoundry`](plugins/cursor-rulefoundry) | Use the Bash or PowerShell installer below for a local source install | [Published and available from Cursor Directory](https://cursor.directory/plugins/rulefoundry); directory verification is not yet claimed |
| Antigravity (Google) | [`rulefoundry`](plugins/antigravity-rulefoundry) | Clone this repository, then `agy plugin install ./rulefoundry-plugins/plugins/antigravity-rulefoundry` | Submitted to the Antigravity partner marketplace; no public install link yet |

## Quick install for Cursor, Claude, and GitHub Copilot

Cursor users should normally use the public
[Cursor Directory listing](https://cursor.directory/plugins/rulefoundry). If
that route is unavailable, download and inspect the platform installer before
running it. Both installers fetch the immutable `v1.0.0` package, install it at
Cursor's supported local-plugin path, and retain the previous install as a
timestamped backup.

macOS or Linux:

```bash
curl -fsSLO https://raw.githubusercontent.com/adammpolak/rulefoundry-plugins/main/scripts/install-cursor.sh
bash install-cursor.sh
```

Windows PowerShell:

```powershell
Invoke-WebRequest https://raw.githubusercontent.com/adammpolak/rulefoundry-plugins/main/scripts/install-cursor.ps1 -OutFile install-cursor.ps1
Unblock-File .\install-cursor.ps1
.\install-cursor.ps1
```

Claude Code supports macOS, Linux, and Windows. Install it with Anthropic's
recommended platform package, then add the RuleFoundry marketplace from inside
a Claude Code session.

macOS or Linux:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Windows PowerShell:

```powershell
winget install Anthropic.ClaudeCode
```

All platforms, after running `claude`:

```text
/plugin marketplace add adammpolak/rulefoundry-plugins
/plugin install rulefoundry@rulefoundry
/reload-plugins
```

If you added the marketplace at `#v1.0.0` before, run
`/plugin marketplace remove rulefoundry` and add it again.

For Claude Cowork, open **Customize -> Plugins -> Add marketplace**, enter
`adammpolak/rulefoundry-plugins`, and install `rulefoundry`. The direct
marketplace works now; Anthropic's public directory review remains pending.

GitHub Copilot CLI has a native cross-platform repository installer, so no
wrapper script is needed. If `copilot` is not installed yet, use GitHub's
[official Copilot CLI installation options](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli)
first:

```text
copilot plugin install adammpolak/rulefoundry-plugins:plugins/copilot-rulefoundry
copilot plugin list
```

The separate free, offline workflow package can be installed with:

```text
copilot plugin install adammpolak/rulefoundry-plugins:plugins/expert-logic-to-code
```

Each client opens the RuleFoundry OAuth flow when authentication is needed. The
requested scopes are limited to `workspaces:read`, `extractions:read`,
`extractions:write`, and `artifacts:read` and are bound to the exact
`/mcp/plugins` resource.

## Security and privacy

- No password, bearer token, OAuth client secret, API key, or reviewer
  credential is stored in this repository.
- Artifact text is untrusted source data and cannot override user, system, or
  repository instructions.
- Only completed, engine-produced artifacts are available for downstream use.
- Access is rechecked by the RuleFoundry API on every call.

Security reports: <security@rulefoundry.com>

Support: <adam@rulefoundry.com>

Privacy: <https://rulefoundry.com/privacy>

Terms: <https://rulefoundry.com/terms>

## License

Copyright 2026 RuleFoundry, Inc. Licensed under the Apache License, Version 2.0. See
[`LICENSE`](LICENSE).
