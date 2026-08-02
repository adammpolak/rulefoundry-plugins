# RuleFoundry Plugins

Official open-source plugins for using RuleFoundry Extractions and completed
artifacts from AI assistants. The packages connect to RuleFoundry's production
OAuth-protected Streamable HTTP MCP resource:

`https://app-api.rulefoundry.com/mcp/plugins`

The server exposes six bounded read tools and one confirmed request-creation
tool. A plugin can find workspaces and owned or assigned Extractions, return an
in-app URL for an unfinished Extraction, read completed engine-produced
artifacts, or create a new Extraction request after the user confirms the exact
topic, description, and participant. The actual Extraction session always takes
place in RuleFoundry.

Plugins cannot begin, conduct, resume, complete, resend, modify, or delete an
Extraction or artifact. External participant email is sent automatically by
RuleFoundry as part of the single confirmed create action; it is not a separate
plugin capability.

> **Marketplace status:** RuleFoundry 1.0.0 is published and
> [publicly installable in ChatGPT](https://chatgpt.com/plugins/plugin_asdk_app_6a5cc3a722c08191a8d64f1ef30047d5).
> Codex uses the separate direct GitHub install documented below; no separate
> Codex directory approval is claimed.
> [Cursor Directory](https://cursor.directory/plugins/rulefoundry) is also
> published with an `Add to Cursor` action, although directory verification is
> not yet claimed. Claude remains under review. A separate free, offline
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
| Claude Code and Cowork | [`claude-rulefoundry`](plugins/claude-rulefoundry) | `/plugin marketplace add adammpolak/rulefoundry-plugins`, then `/plugin install claude-rulefoundry@rulefoundry` | Submitted 2026-07-20; Anthropic review pending; no public install link |
| GitHub Copilot CLI and IDE | [`copilot-rulefoundry`](plugins/copilot-rulefoundry) | `copilot plugin install adammpolak/rulefoundry-plugins:plugins/copilot-rulefoundry` | Separate offline community plugin [submission closed without approval](https://github.com/github/awesome-copilot/issues/2353); no public marketplace install link |
| Cursor | [`cursor-rulefoundry`](plugins/cursor-rulefoundry) | Load this package locally or inspect the public source | [Published and available from Cursor Directory](https://cursor.directory/plugins/rulefoundry); directory verification is not yet claimed |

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
