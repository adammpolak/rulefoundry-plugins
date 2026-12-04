# RuleFoundry Extractions for GitHub Copilot

Marketplace status: this connected package remains a direct GitHub install. The
original marketplace submission was rejected, then the same
[`awesome-copilot` issue #2353](https://github.com/github/awesome-copilot/issues/2353)
was updated to a separate free, offline `expert-logic-to-code` community
plugin. Its intake passed and the issue reopened, but a maintainer then closed
it without `/approve`, an `approved` label, or a generated marketplace PR.
Neither package has a public default-marketplace install path.

This is a current-format GitHub Copilot plugin for browsing RuleFoundry
Extractions and using completed, engine-produced artifacts as cited source
material. It is not a legacy GitHub Copilot Extension or GitHub Marketplace App.

The bundled Streamable HTTP server is:

`https://app-api.rulefoundry.com/mcp/plugins`

The plugin can list permitted Extractions, return status and RuleFoundry app
links, read finalized artifacts, and create one self or external-participant
request in one call when the user asks. It cannot begin, conduct, resume, complete or delete an Extraction or artifact, or change
one, except to send a request whose invitation email did not arrive to another address the
user gives, after they say yes. RuleFoundry sends an external
participant notification automatically in that one create action, and request
creation does not consume quota. Repeating the same request (the same values
within ten minutes, or the same optional idempotency key) returns the same
request and cannot send a second email; app-equivalent input bounds and
per-user/recipient throttles apply.

## Install and authenticate

For local package validation:

```powershell
copilot plugin install .\plugins\copilot-rulefoundry
copilot plugin list
copilot mcp get rulefoundry
```

For a direct install on macOS, Linux, or Windows, use Copilot CLI's native
GitHub-subdirectory installer. Install
[Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli)
first if the `copilot` command is not already available:

```text
copilot plugin install adammpolak/rulefoundry-plugins:plugins/copilot-rulefoundry
copilot plugin list
```

Only if a revised submission is later accepted into the default
`awesome-copilot` marketplace:

```text
copilot plugin install rulefoundry-extractions@awesome-copilot
```

Start a fresh Copilot session. If the server shows `needs-auth`, run
`/mcp auth rulefoundry`, sign in to RuleFoundry in the browser, and approve the
four plugin scopes: `workspaces:read`, `extractions:read`, `extractions:write`,
and `artifacts:read`. No bearer token, OAuth client secret, or reviewer credential
belongs in this package.

Remote OAuth is for interactive Copilot CLI and IDE use. GitHub Copilot's cloud
coding agent does not currently support OAuth-authenticated remote MCP servers,
so this package must not claim cloud-agent compatibility or add a static token
fallback.

## Try it

- `List the Extractions I can access. Separate workspace Extractions from ones assigned to me.`
- `Find completed Extractions about approval rules and show the available artifacts.`
- `Use the completed artifact I select as context for this implementation plan and cite its URI.`
- `Show the unfinished Extraction I select with its status and app link only. Do not continue it or use it as source truth.`
- `Create an Extraction request for missing approval logic with me as the participant.` (creates it in one call; the host's own tool approval, if any, is the only confirmation)

The only server tools bundled in `.mcp.json` are:

- `rulefoundry_list_workspaces`
- `rulefoundry_list_extractions`
- `rulefoundry_get_extraction`
- `rulefoundry_search_extractions`
- `rulefoundry_list_artifacts`
- `rulefoundry_read_artifact`
- `rulefoundry_create_extraction_request`
- `rulefoundry_update_extraction_request_email`
- `rulefoundry_ask_twin`
- `rulefoundry_read_project_knowledge`

`rulefoundry_update_extraction_request_email` sends a request whose invitation email did not
arrive to an address the user gives, after they say yes. The last two are read-only Project
tools that the server advertises only where Projects are enabled: one question to a Project's
twin, answered from its knowledge base (`/kb`) with citations, and a direct read of that
knowledge base (cited rules, conflicts and open questions).

## Distribution files

- `plugin.json` is the Copilot plugin manifest.
- `.mcp.json` pins the production plugin MCP resource and the ten allowed
  tools.
- `skills/use-rulefoundry-extractions/SKILL.md` defines selection, citation, and
  unfinished-session guardrails.
- `server.json` is the official MCP Registry descriptor for this public remote
  server. Publishing it is a separate manual registry action.

The community default-marketplace route reviews this external plugin from the
public GitHub source and immutable release tag. The plugin never includes a
static token fallback.

Support: [adam@rulefoundry.com](mailto:adam@rulefoundry.com)
Privacy: <https://rulefoundry.com/privacy>
Terms: <https://rulefoundry.com/terms>
