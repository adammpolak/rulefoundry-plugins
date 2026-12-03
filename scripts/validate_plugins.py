#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MCP_URL = "https://app-api.rulefoundry.com/mcp/plugins"
# Each package is released on its own version line, the one its marketplace has seen (since
# 2026-11-18, when the Claude plugin moved on without the others). A release raises its pin here,
# in the manifest and in its marketplace entry, in the same change.
VERSIONS = {
    "Codex": "1.0.1",
    "Claude": "1.3.1",
    "Copilot": "1.0.1",
    "expert-logic-to-code": "1.0.0",
    "Cursor": "1.0.1",
}
# server.json follows the version published in the MCP Registry, which never goes back.
REGISTRY_VERSION = "1.4.3"
# The Claude plugin starts an interview in one call (2026-11-29) and must not ask the model to
# confirm first; the others still describe the confirmed create.
ONE_STEP_START = {"claude-rulefoundry"}
CONFIRMED_CREATE = {"rulefoundry-extractions", "copilot-rulefoundry", "cursor-rulefoundry"}
LICENSE = "Apache-2.0"
# The only author, owner, developer and copyright holder these packages may name.
HOLDER = "RuleFoundry, Inc."
# "Copyright", an optional (c) or ©, the year or years, then whoever holds it.
COPYRIGHT = re.compile(
    r"Copyright\s+(?:\(c\)\s*|©\s*)?\d{4}(?:\s*[-–,]\s*\d{4})*\s+(?P<holder>.*)",
    re.IGNORECASE,
)
TOOLS = {
    "rulefoundry_list_workspaces",
    "rulefoundry_list_extractions",
    "rulefoundry_get_extraction",
    "rulefoundry_search_extractions",
    "rulefoundry_list_artifacts",
    "rulefoundry_read_artifact",
    "rulefoundry_create_extraction_request",
}


def load(path: str) -> dict:
    target = ROOT / path
    if not target.is_file():
        raise SystemExit(f"missing required file: {path}")
    return json.loads(target.read_text(encoding="utf-8"))


FAILURES: list[str] = []


def require(value: object, message: str) -> None:
    # Collect rather than stop, so one failure never hides the next.
    if not value:
        FAILURES.append(message)


def identity_fields(node: object, where: str = ""):
    """Yield (location, value) for every author.name, owner.name and developerName."""
    if isinstance(node, dict):
        for key, value in node.items():
            here = f"{where}.{key}" if where else key
            if key in ("author", "owner"):
                # An author given as a bare string has no name field; it must still be the holder.
                yield (f"{here}.name", value.get("name")) if isinstance(value, dict) else (here, value)
            elif key == "developerName":
                yield here, value
            else:
                yield from identity_fields(value, here)
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from identity_fields(value, f"{where}[{index}]")


def holder_of(statement: str) -> str | None:
    match = COPYRIGHT.search(statement)
    return match["holder"].strip() if match else None


def check_identity() -> None:
    manifests = sorted(
        path
        for path in ROOT.rglob("*.json")
        if path.name in {"plugin.json", "marketplace.json"} and ".git" not in path.parts
    )
    require(manifests, "no plugin.json or marketplace.json found")
    for path in manifests:
        name = path.relative_to(ROOT)
        fields = list(identity_fields(json.loads(path.read_text(encoding="utf-8"))))
        if path.name == "plugin.json":
            require(
                any(location == "author.name" for location, _ in fields),
                f"{name}: author.name is missing",
            )
        for location, value in fields:
            require(value == HOLDER, f"{name}: {location} is {value!r}, expected {HOLDER!r}")

    notice = [line.strip() for line in (ROOT / "NOTICE").read_text(encoding="utf-8").splitlines()]
    statements = [
        line for line in notice if re.search(r"copyright|©|\(c\)|developed by", line, re.IGNORECASE)
    ]
    require(
        any(holder_of(line) for line in statements),
        f"NOTICE must carry a copyright line naming {HOLDER!r}",
    )
    for line in statements:
        developer = re.search(r"developed by (.*)$", line, re.IGNORECASE)
        named = holder_of(line) or (developer[1] if developer else None)
        require(named == HOLDER, f"NOTICE line {line!r} must name {HOLDER!r} and no one else")

    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    marker = "APPENDIX: How to apply the Apache License to your work."
    appendix = license_text.split(marker, 1)[1] if marker in license_text else ""
    require(appendix, "LICENSE is missing the Apache License appendix")
    appendix_lines = [
        line.strip() for line in appendix.splitlines() if line.strip().lower().startswith("copyright")
    ]
    require(
        len(appendix_lines) == 1,
        f"LICENSE appendix must hold one copyright line, found {len(appendix_lines)}",
    )
    for line in appendix_lines:
        require(holder_of(line) == HOLDER, f"LICENSE appendix line {line!r} must name {HOLDER!r}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    section = re.search(r"^## License[ \t]*\n(.*?)(?=^## |\Z)", readme, re.MULTILINE | re.DOTALL)
    require(section, "README.md has no License section")
    license_line = " ".join(section[1].split()) if section else ""
    require(
        (holder_of(license_line) or "").startswith(f"{HOLDER} Licensed under "),
        f"README.md License line must read 'Copyright <year> {HOLDER} Licensed under ...',"
        f" found {license_line[:80]!r}",
    )


def check_disclosure(root: Path = ROOT) -> list[str]:
    """Problems with the AI-provider disclosure, as listed in ai-providers.json (empty when it holds).

    Every file in disclosure_files must hold a paragraph with the disclosure marker that names every
    provider marked named_in_disclosure. The list is the one source of truth: change it, then fix
    what this flags.
    """
    path = root / "ai-providers.json"
    if not path.is_file():
        return ["ai-providers.json is missing"]
    data = json.loads(path.read_text(encoding="utf-8"))
    problems: list[str] = []
    providers = data.get("providers") or []
    if not providers:
        problems.append("ai-providers.json lists no providers")
    ids = [provider.get("id") for provider in providers]
    if len(set(ids)) != len(ids):
        problems.append("ai-providers.json has a repeated provider id")
    for provider in providers:
        for field in ("id", "name", "disclosure_name", "role", "verified_in"):
            if not provider.get(field):
                problems.append(f"ai-providers.json: provider {provider.get('id')!r} has no {field}")
        if not isinstance(provider.get("named_in_disclosure"), bool):
            problems.append(f"ai-providers.json: provider {provider.get('id')!r} needs named_in_disclosure true or false")
    verified = data.get("verified") or {}
    if not (verified.get("commit") and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(verified.get("date", "")))):
        problems.append("ai-providers.json: verified needs the commit and the date (YYYY-MM-DD) it was checked against")
    marker = " ".join(str(data.get("disclosure_marker", "")).split()).lower()
    files = data.get("disclosure_files") or []
    if not marker or not files:
        problems.append("ai-providers.json needs disclosure_marker and disclosure_files")
    named = [provider for provider in providers if provider.get("named_in_disclosure") is True]
    if not named:
        problems.append("ai-providers.json names no provider in the disclosure")
    for name in files:
        target = root / name
        if not target.is_file():
            problems.append(f"{name} must carry the AI-provider disclosure but does not exist")
            continue
        paragraphs = [" ".join(block.split()) for block in re.split(r"\n\s*\n", target.read_text(encoding="utf-8"))]
        disclosures = [block for block in paragraphs if marker and marker in block.lower()]
        if not disclosures:
            problems.append(f"{name} has no AI-provider disclosure (a paragraph with {data.get('disclosure_marker')!r})")
            continue
        for provider in named:
            if not any(provider["disclosure_name"] in block for block in disclosures):
                problems.append(
                    f"{name}: the AI-provider disclosure does not name {provider['name']}"
                    f" ({provider['disclosure_name']!r}), which ai-providers.json marks named_in_disclosure"
                )
    return problems


def main() -> None:
    codex = load("plugins/rulefoundry-extractions/.codex-plugin/plugin.json")
    codex_mcp = load("plugins/rulefoundry-extractions/.mcp.json")
    claude = load("plugins/claude-rulefoundry/.claude-plugin/plugin.json")
    claude_mcp = load("plugins/claude-rulefoundry/.mcp.json")
    copilot = load("plugins/copilot-rulefoundry/plugin.json")
    copilot_mcp = load("plugins/copilot-rulefoundry/.mcp.json")
    registry = load("plugins/copilot-rulefoundry/server.json")
    community = load("plugins/expert-logic-to-code/plugin.json")
    cursor = load("plugins/cursor-rulefoundry/.cursor-plugin/plugin.json")
    cursor_mcp = load("plugins/cursor-rulefoundry/mcp.json")
    codex_marketplace = load(".agents/plugins/marketplace.json")
    claude_marketplace = load(".claude-plugin/marketplace.json")
    cursor_marketplace = load(".cursor-plugin/marketplace.json")

    manifests = {
        "Codex": codex,
        "Claude": claude,
        "Copilot": copilot,
        "expert-logic-to-code": community,
        "Cursor": cursor,
    }
    for label, manifest in manifests.items():
        require(
            manifest.get("version") == VERSIONS[label],
            f"{label} plugin version is {manifest.get('version')!r}, expected {VERSIONS[label]!r}",
        )
    claude_entries = [
        entry
        for entry in claude_marketplace.get("plugins", [])
        if entry.get("source") == "./plugins/claude-rulefoundry"
    ]
    require(
        [entry.get("version") for entry in claude_entries] == [claude.get("version")],
        "the Claude marketplace entry's version must match the Claude plugin's",
    )
    require(
        cursor_marketplace.get("metadata", {}).get("version") == cursor.get("version"),
        "the Cursor marketplace version must match the Cursor plugin's",
    )
    for manifest in manifests.values():
        require(manifest.get("license") == LICENSE, "all plugins must use Apache-2.0")
        require(
            manifest.get("repository") == "https://github.com/adammpolak/rulefoundry-plugins",
            "all plugins must identify the public source repository",
        )

    for mcp in (codex_mcp, claude_mcp, copilot_mcp, cursor_mcp):
        server = mcp["mcpServers"]["rulefoundry"]
        require(server["url"] == MCP_URL, "all plugins must use the restricted public MCP resource")

    require(
        set(copilot_mcp["mcpServers"]["rulefoundry"]["tools"]) == TOOLS,
        "Copilot must allowlist exactly the seven public tools",
    )
    require(
        community["name"] == "expert-logic-to-code",
        "community Copilot plugin name is incorrect",
    )
    require(
        community.get("category") == "developer-tools",
        "community Copilot plugin must use the developer-tools category",
    )
    require(
        community.get("skills") == "skills/",
        "community Copilot plugin must expose its local skill",
    )
    require(
        "mcpServers" not in community
        and "homepage" not in community
        and set(community["author"]) == {"name"},
        "community Copilot plugin must not require or promote a remote service",
    )
    community_skill = (
        ROOT
        / "plugins/expert-logic-to-code/skills/expert-logic-to-code/SKILL.md"
    ).read_text(encoding="utf-8")
    for phrase in (
        "stable IDs",
        "Never silently choose business behavior",
        "needs-review",
        "sign up, purchase, or leave Copilot",
    ):
        require(
            phrase.lower() in community_skill.lower(),
            f"community Copilot skill is missing {phrase}",
        )
    require(
        "https://rulefoundry.com" not in community_skill,
        "community Copilot skill must not contain promotional RuleFoundry links",
    )
    require(
        registry["version"] == REGISTRY_VERSION,
        f"MCP Registry version is {registry['version']!r}, expected {REGISTRY_VERSION!r}",
    )
    require(
        registry["remotes"] == [{"type": "streamable-http", "url": MCP_URL}],
        "MCP Registry remote must identify the public endpoint",
    )
    require(codex_marketplace["name"] == "rulefoundry", "Codex marketplace name is incorrect")
    require(claude_marketplace["name"] == "rulefoundry", "Claude marketplace name is incorrect")
    require(cursor_marketplace["name"] == "rulefoundry", "Cursor marketplace name is incorrect")

    skills = sorted(ROOT.glob("plugins/*/skills/use-rulefoundry-extractions/SKILL.md"))
    packages = {skill.relative_to(ROOT).parts[1] for skill in skills}
    require(
        packages == ONE_STEP_START | CONFIRMED_CREATE,
        f"use-rulefoundry-extractions skills found in {sorted(packages)}; each must be listed as"
        " one-step or confirmed",
    )
    for skill in skills:
        text = skill.read_text(encoding="utf-8")
        package = skill.relative_to(ROOT).parts[1]
        phrases = ["idempotencyKey", "does not consume quota", "appUrl", "completed"]
        if package in CONFIRMED_CREATE:
            phrases.append("confirmCreateAndSend: true")
        for phrase in phrases:
            require(phrase.lower() in text.lower(), f"{skill.relative_to(ROOT)} is missing {phrase}")
        if package in ONE_STEP_START:
            require(
                "confirmcreateandsend" not in text.lower(),
                f"{skill.relative_to(ROOT)} starts in one step and must not mention confirmCreateAndSend",
            )

    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            continue
        text = path.read_text(encoding="utf-8")
        stale_license = "Proprie" + "tary"
        require(stale_license not in text, f"stale non-public license in {path.relative_to(ROOT)}")
        private_repo_name = "rulefoundry" + "-app"
        require(private_repo_name not in text, f"private app repository reference in {path.relative_to(ROOT)}")
        for line in text.splitlines():
            holder = holder_of(line)
            require(
                holder is None or holder.startswith(HOLDER),
                f"{path.relative_to(ROOT)}: copyright line {line.strip()!r} must name {HOLDER!r}",
            )

    check_identity()
    for problem in check_disclosure():
        FAILURES.append(problem)

    if FAILURES:
        for message in FAILURES:
            print(f"FAIL: {message}", file=sys.stderr)
        raise SystemExit(f"RuleFoundry public plugin validation failed: {len(FAILURES)} problem(s)")
    print("RuleFoundry public plugin validation passed")


if __name__ == "__main__":
    main()
