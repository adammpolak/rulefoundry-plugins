# RuleFoundry for Claude

Get clear, accurate requirements from the people who know, in one conversation instead of rounds
of meetings, notes and follow-ups. RuleFoundry interviews your expert the way an experienced
consultant would: it asks the next useful question, pins down vague terms like "usually" or "large
order", and follows the exceptions until the rules are clear. Every rule links to where it was
said, and anything still unconfirmed stays an open question instead of a guess.

Answers from RuleFoundry's tools are written by AI models that RuleFoundry, Inc. calls from its
own servers, not by the assistant you're using: Google's Gemini writes the business rules and the
Logic Twin's answers, and OpenAI's realtime model runs spoken interviews and transcribes them.

This plugin brings RuleFoundry into Claude (chat, Cowork and Claude Code):

- **Interview me.** Give a topic, such as how you approve refunds. RuleFoundry opens the
  interview beside the chat straight away: talk it through by voice, or type where the microphone
  isn't available, and watch the rules appear.
- **Ask someone else.** Say who and what to cover; RuleFoundry emails them and runs the interview,
  and tells you if the email didn't get through.
- **See your Extractions.** In Claude chat the RuleFoundry library opens as an interactive card.
- **Build from it.** In Claude Code, read a Project's cited rules and implement, test or review code
  against them, with rule IDs next to the code, and send an Extraction for any open question
  instead of guessing.

## What it connects to

The plugin contains skills (instructions) and one remote MCP server reference. It runs no local
code. It connects to RuleFoundry's own MCP server over HTTPS:

`https://app-api.rulefoundry.com/mcp/plugins`

You sign in to RuleFoundry with OAuth (PKCE) and approve four scopes: `workspaces:read`,
`extractions:read`, `extractions:write` and `artifacts:read`. Claude stores the token; the plugin
stores nothing. The tools return only what your RuleFoundry account can access: Extraction
titles, status and links, the business logic of finished Extractions, and a Project's knowledge
base. They never return raw transcripts, passwords or billing data.

What the plugin can change, and when it asks:

- **Creating an Extraction request** takes one call, with no confirmation step of RuleFoundry's
  own. Claude asks your permission before the tool runs, unless you have chosen to always allow
  it. A request for someone else goes only to an address you gave, and sends them one RuleFoundry
  email.
- **Re-sending a request** whose email did not arrive sends it to another address you give, after
  you say yes; the earlier link stops working.
- The plugin deletes nothing.

**Your interview beside the chat.** In Claude chat, creating your own interview opens RuleFoundry's
interview view beside the chat. The view talks to the same RuleFoundry API and to RuleFoundry's
voice connection, and RuleFoundry's interviewer uses OpenAI's Realtime speech model. When the view
opens, the interview begins by voice if your browser lets it play sound, and so asks for your
microphone (your browser asks your permission the first time). Otherwise it waits for one button.
You can type instead of talking. In Claude Code, you get a link that opens the same interview in
your browser.

## Install

In Claude, add RuleFoundry from the directory (**Customize > Plugins**), or in Claude Code:

```text
/plugin marketplace add adammpolak/rulefoundry-plugins
/plugin install rulefoundry@rulefoundry
```

Then run `/mcp`, choose the `rulefoundry` server and sign in to RuleFoundry in the browser.

## Try it

- `Interview me about how I decide which customer refunds to approve.`
- `Send an Extraction to my colleague about how she closes the books each month.`
- `Open my RuleFoundry library.`
- `Read the refund rules from my RuleFoundry Project and implement them in the returns service, with a test per rule.`

Support: [adam@rulefoundry.com](mailto:adam@rulefoundry.com) ·
Privacy: <https://rulefoundry.com/privacy> · Terms: <https://rulefoundry.com/terms>
