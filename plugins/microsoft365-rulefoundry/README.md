# RuleFoundry for Microsoft 365 Copilot and Teams

A declarative agent for Microsoft 365 Copilot, listed in the Microsoft 365 Agent Store that
Teams, Copilot chat and Outlook share. It connects to the same OAuth-protected MCP resource as
the other packages (`https://app-api.rulefoundry.com/mcp/plugins`) and lists its ten public
tools statically in `appPackage/mcp-tools.json`.

**Status:** not yet submitted. The Partner Center publisher account exists (publisher name
"RuleFoundry"), with its business verification still in review. Left to do: the OAuth client
registration in that tenant, and a test in Copilot, which needs a Copilot licence.

`developer.name` in the manifest is "RuleFoundry", not "RuleFoundry, Inc.": it must match the
publisher name on the store listing, or Microsoft's validation fails it.

## Files

| File | What it is |
|---|---|
| `appPackage/manifest.json` | The app manifest (schema 1.25) that points at the agent |
| `appPackage/declarativeAgent.json` | Name, description, conversation starters, the action |
| `appPackage/instructions.txt` | The agent's instructions, inlined at build time (8,000 characters at most) |
| `appPackage/ai-plugin.json` | The `RemoteMCPServer` runtime and its OAuth reference |
| `appPackage/mcp-tools.json` | The tools, synced from the live server |
| `appPackage/color.png`, `outline.png` | 192 px colour and 32 px white outline icons |

## Build

```bash
python3 scripts/m365_package.py sync                       # refresh mcp-tools.json from the live server
python3 scripts/m365_package.py build --reference-id <id> --out dist/rulefoundry-m365.zip
python3 scripts/validate_plugins.py                        # names, tools, starters, banned words
```

`<id>` is the OAuth client registration id from the Teams Developer Portal (Tools, OAuth
client registration) in the publishing tenant. Its redirect is
`https://teams.microsoft.com/api/platform/v1.0/oAuthRedirect`, and the authorization and
token endpoints are RuleFoundry's (`/.well-known/oauth-authorization-server` on the API).

The inline widget that ChatGPT shows is left out for now: answers are text with links until
Copilot's MCP Apps rendering of it has been tried in a tenant.
