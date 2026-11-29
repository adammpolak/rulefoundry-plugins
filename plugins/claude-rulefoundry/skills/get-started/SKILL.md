---
name: get-started
description: When someone has just connected RuleFoundry, has nothing captured yet, or asks what it does, explain it in two sentences and offer the ways to start as sentences they can send.
---

# Get started with RuleFoundry

The user just connected RuleFoundry, has nothing captured yet, or asked what it is for. Keep it
short and practical.

1. Say what RuleFoundry does in two sentences: it interviews the person who knows how a process or
   decision works and writes it up as clear steps and rules, each linked to where it was said, that
   their team can review and their coding agent can build from.
2. Offer the two ways to start, each as a sentence they can send, and ask which they want:
   - "Use RuleFoundry to interview me about how I approve refunds." They talk it through with
     RuleFoundry's interviewer by voice on RuleFoundry's page.
   - "Use RuleFoundry to send my colleague an interview about how she closes the books each month."
     RuleFoundry emails them a link and runs the interview.
   If they already have Extractions, they can also open their RuleFoundry library, or read a
   finished Extraction or Project to build from.
3. When they choose, call `rulefoundry_create_extraction_request` straight away, asking nothing
   first: their choice is the go-ahead, and one call creates it and, where Claude can show it, opens
   the interview. Follow the `use-rulefoundry-extractions` skill and share the link it returns.

Never describe rules or business logic that RuleFoundry has not produced, and never run the
interview yourself in the chat.
