#!/usr/bin/env python3
"""Sync and build the Microsoft 365 Copilot / Teams agent package.

  python3 scripts/m365_package.py sync
      Refresh appPackage/mcp-tools.json from the live MCP server's tools/list,
      keeping only the public tools in validate_plugins.TOOLS.
  python3 scripts/m365_package.py build --reference-id <id> --out <zip>
      Write the zip Partner Center and Teams take: instructions inlined, the OAuth
      registration id filled in, files at the zip's root.

The OAuth registration id comes from the Teams Developer Portal (or Agents Toolkit)
in the publishing tenant. It is an id, not a secret, but it differs per tenant, so it
is passed at build time instead of committed.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True  # the validator reads every file in the repo as text
sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_plugins import MCP_URL, TOOLS  # noqa: E402

PACKAGE = Path(__file__).resolve().parents[1] / "plugins/microsoft365-rulefoundry/appPackage"
FILES = ("manifest.json", "declarativeAgent.json", "ai-plugin.json", "mcp-tools.json", "color.png", "outline.png")
INSTRUCTIONS_REF = "$[file('instructions.txt')]"
REFERENCE_REF = "${{RULEFOUNDRY_OAUTH_REFERENCE_ID}}"


def sync() -> None:
    request = urllib.request.Request(
        MCP_URL,
        data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}).encode(),
        headers={"content-type": "application/json", "accept": "application/json, text/event-stream"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        tools = json.load(response)["result"]["tools"]
    keep = [tool for tool in tools if tool["name"] in TOOLS]
    missing = TOOLS - {tool["name"] for tool in keep}
    if missing:
        raise SystemExit(f"live server lacks {sorted(missing)}")
    for tool in keep:
        # Text answers only for now: the inline widget is ChatGPT's, and Copilot's MCP Apps
        # rendering of it is untested. Drop the UI pointers until it is tried in a tenant.
        meta = {key: value for key, value in (tool.get("_meta") or {}).items() if key == "securitySchemes"}
        if meta:
            tool["_meta"] = meta
        else:
            tool.pop("_meta", None)
    keep.sort(key=lambda tool: tool["name"])
    (PACKAGE / "mcp-tools.json").write_text(json.dumps({"tools": keep}, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(keep)} tools to {PACKAGE / 'mcp-tools.json'}")


def build(reference_id: str, out: Path) -> None:
    if not reference_id.strip() or "{" in reference_id:
        raise SystemExit("--reference-id must be the OAuth registration id from the Teams Developer Portal")
    agent = json.loads((PACKAGE / "declarativeAgent.json").read_text(encoding="utf-8"))
    if agent.get("instructions") != INSTRUCTIONS_REF:
        raise SystemExit("declarativeAgent.json must reference instructions.txt")
    agent["instructions"] = (PACKAGE / "instructions.txt").read_text(encoding="utf-8").strip()
    plugin_text = (PACKAGE / "ai-plugin.json").read_text(encoding="utf-8")
    if REFERENCE_REF not in plugin_text:
        raise SystemExit("ai-plugin.json must carry the OAuth reference placeholder")
    plugin_text = plugin_text.replace(REFERENCE_REF, reference_id.strip())
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in FILES:
            if name == "declarativeAgent.json":
                archive.writestr(name, json.dumps(agent, indent=2) + "\n")
            elif name == "ai-plugin.json":
                archive.writestr(name, plugin_text)
            else:
                archive.write(PACKAGE / name, name)
    print(f"wrote {out}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("sync")
    build_parser = commands.add_parser("build")
    build_parser.add_argument("--reference-id", required=True)
    build_parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "sync":
        sync()
    else:
        build(args.reference_id, args.out)


if __name__ == "__main__":
    main()
