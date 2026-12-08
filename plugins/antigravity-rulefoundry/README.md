# RuleFoundry for Antigravity

RuleFoundry interviews the person who knows how a process or decision works and writes it up as
clear steps, rules and exceptions, each linked to where it was said. This plugin lets Antigravity
start those interviews and build from the finished rules.

Answers from RuleFoundry's tools are written by AI models that RuleFoundry, Inc. calls from its
own servers, not by the assistant you're using: Google's Gemini writes the business rules and the
Logic Twin's answers, and OpenAI's realtime model runs spoken interviews and transcribes them.

It connects to RuleFoundry's OAuth-protected MCP server, `https://app-api.rulefoundry.com/mcp/plugins`,
and asks you to sign in to RuleFoundry in your browser the first time it connects.

With it, Antigravity can:

- start an interview about a process in one call ("Use RuleFoundry to interview me about how I
  approve refunds"), or email one to the colleague who knows; the interview itself runs by voice on
  RuleFoundry's page, never in the chat;
- list your Extractions and Projects and read finished business logic, with rule IDs, tentative
  rules and open questions, so code starts from what the expert actually said;
- ask a Project's Logic Twin a question, answered only from its cited knowledge.

Antigravity's own approval of the tool call, when it asks for one, is the only confirmation. The
plugin cannot run, change or delete an Extraction, except to resend an invitation whose email did not
arrive to another address you give, after you say yes.

## Install

```bash
git clone --depth 1 --branch antigravity-rulefoundry-v1.0.0 https://github.com/adammpolak/rulefoundry-plugins
agy plugin install ./rulefoundry-plugins/plugins/antigravity-rulefoundry
```

## Support

- Website: <https://rulefoundry.com>
- Support: <https://rulefoundry.com/contact>
- Privacy: <https://rulefoundry.com/privacy>
- Terms: <https://rulefoundry.com/terms>

## License

Apache-2.0. Copyright 2026 RuleFoundry, Inc.
