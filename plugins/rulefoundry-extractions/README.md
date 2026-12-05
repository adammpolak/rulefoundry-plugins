# RuleFoundry Extractions

RuleFoundry Extractions is the public RuleFoundry plugin for Codex. It connects to the OAuth-protected MCP endpoint at:

`https://app-api.rulefoundry.com/mcp/plugins`

Marketplace status: **RuleFoundry is published and publicly installable in
ChatGPT** from the [public RuleFoundry plugin
page](https://chatgpt.com/plugins/plugin_asdk_app_6a5cc3a722c08191a8d64f1ef30047d5).
The direct installation below is the separate Codex source-install path; no
separate Codex directory approval is claimed.

The plugin can list permitted Extractions, return the RuleFoundry app URL for unfinished sessions, read finalized artifacts, and create one self or external-participant request in one call when the user asks. The host's own approval of the tool call, when it asks for one, is the only confirmation. External participant notification is automatic during creation. Repeating the same request (the same values within ten minutes, or the same optional idempotency key) returns the same request and cannot send a second email, and app-equivalent input limits and external-request throttles prevent abusive sends. Creating a request does not consume quota. The plugin cannot begin, conduct, resume, complete or delete a session or artifact, or change one, except to send a request whose invitation email did not arrive to another address the user gives, after they say yes.

OAuth is bound to this exact resource, requires it explicitly during authorization and token exchange, and requests only `workspaces:read`, `extractions:read`, `extractions:write`, and `artifacts:read`.

## Install

Add the RuleFoundry marketplace and install the plugin:

```bash
codex plugin marketplace add adammpolak/rulefoundry-plugins --ref rulefoundry-extractions-v1.2.0
codex plugin add rulefoundry-extractions@rulefoundry
```

Then start a new chat and complete RuleFoundry OAuth when prompted.

## Local validation

```bash
python3 ~/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py plugins/rulefoundry-extractions
```

For an authenticated client smoke test, install the package, complete RuleFoundry OAuth, and start a fresh chat. Useful prompts:

- `Get the test-data generation logic from Dan and turn it into edge-case fixtures for this repo.`
- `Use April's reasoning logic to build a classification skill for our MCP server.`
- `Use Maya's pricing approval rules to write implementation logic and acceptance tests.`
- `Ask Priya to capture the enterprise-renewal exception rules we need before automating the workflow.` (creates it in one call; the host's own tool approval, if any, is the only confirmation)
- `Continue this unfinished Extraction.` (must return the RuleFoundry app URL and explain the boundary)

## ChatGPT

The ChatGPT listing is submitted to OpenAI separately and connects to the same
production MCP endpoint. This package is the Codex install: its skill is written
for any assistant, while ChatGPT's listing describes ChatGPT's own write
confirmation and its interview panel beside the chat. The package contains no
credentials or static OAuth client secret.
