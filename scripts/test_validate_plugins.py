#!/usr/bin/env python3
"""Negative controls for the validator's AI-provider disclosure and skill checks (run in CI).

Each fixture copies the real ai-providers.json and disclosure files into a temporary folder and
breaks one thing; the check must report it. The real repository must pass.
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_plugins import (  # noqa: E402
    ONE_STEP_PHRASE,
    ONE_STEP_START,
    ROOT,
    TOOLS,
    TWO_STEP_PHRASES,
    check_disclosure,
    check_m365,
    check_skills,
)


class DisclosureCheck(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.data = json.loads((ROOT / "ai-providers.json").read_text(encoding="utf-8"))
        shutil.copy(ROOT / "ai-providers.json", self.tmp / "ai-providers.json")
        for name in self.data["disclosure_files"]:
            (self.tmp / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, self.tmp / name)

    def edit(self, name: str, old: str, new: str) -> None:
        path = self.tmp / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_the_repository_passes(self) -> None:
        self.assertEqual(check_disclosure(ROOT), [])
        self.assertEqual(check_disclosure(self.tmp), [])

    def test_every_named_provider_is_required_in_every_file(self) -> None:
        named = [p for p in self.data["providers"] if p["named_in_disclosure"]]
        self.assertTrue(named)
        for name in self.data["disclosure_files"]:
            for provider in named:
                with self.subTest(file=name, provider=provider["name"]):
                    self.setUp()
                    self.edit(name, provider["disclosure_name"], "a model provider")
                    problems = check_disclosure(self.tmp)
                    self.assertTrue(any(name in p and provider["name"] in p for p in problems), problems)

    def test_a_file_without_the_disclosure_fails(self) -> None:
        name = self.data["disclosure_files"][-1]
        self.edit(name, self.data["disclosure_marker"], "written by people")
        self.assertTrue(any("has no AI-provider disclosure" in p for p in check_disclosure(self.tmp)))

    def test_a_listed_file_that_is_missing_fails(self) -> None:
        self.data["disclosure_files"].append("plugins/not-here/README.md")
        (self.tmp / "ai-providers.json").write_text(json.dumps(self.data), encoding="utf-8")
        self.assertTrue(any("does not exist" in p for p in check_disclosure(self.tmp)))

    def test_a_new_named_provider_must_be_disclosed(self) -> None:
        self.data["providers"].append({
            "id": "example", "name": "Example AI", "disclosure_name": "Example AI", "named_in_disclosure": True,
            "role": "A provider added to the list but not yet to the disclosure.", "verified_in": "fixture",
        })
        (self.tmp / "ai-providers.json").write_text(json.dumps(self.data), encoding="utf-8")
        problems = check_disclosure(self.tmp)
        self.assertEqual(len([p for p in problems if "Example AI" in p]), len(self.data["disclosure_files"]))

    def test_a_provider_not_named_need_not_appear(self) -> None:
        unnamed = [p for p in self.data["providers"] if not p["named_in_disclosure"]]
        self.assertTrue(unnamed)
        for provider in unnamed:
            for name in self.data["disclosure_files"]:
                self.assertNotIn(provider["disclosure_name"], (self.tmp / name).read_text(encoding="utf-8"))
        self.assertEqual(check_disclosure(self.tmp), [])


class SkillCheck(unittest.TestCase):
    """The one-step start and Copilot's allowlist: each broken copy must fail, the real tree pass."""

    PACKAGES = sorted(ONE_STEP_START)

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        for package in self.PACKAGES:
            self.copy(f"plugins/{package}/skills/use-rulefoundry-extractions/SKILL.md")
        self.copy("plugins/copilot-rulefoundry/.mcp.json")

    def copy(self, name: str) -> None:
        (self.tmp / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, self.tmp / name)

    def skill(self, package: str) -> Path:
        return self.tmp / f"plugins/{package}/skills/use-rulefoundry-extractions/SKILL.md"

    def append(self, package: str, text: str) -> None:
        path = self.skill(package)
        path.write_text(path.read_text(encoding="utf-8") + "\n" + text + "\n", encoding="utf-8")

    def test_the_repository_passes(self) -> None:
        self.assertEqual(check_skills(ROOT), [])
        self.assertEqual(check_skills(self.tmp), [])

    def test_every_two_step_phrase_fails_in_every_skill(self) -> None:
        # The sentence these skills carried before 1.1.0, and each of the app's forbidden phrases.
        sentences = [
            "Immediately before the tool call, show and confirm the exact topic, optional description,"
            " and participant.",
            "Pass these values with `confirmCreateAndSend: true`.",
            "Call `rulefoundry_prepare_extraction_request` first.",
            "Creating takes two steps.",
        ]
        self.assertEqual(len(sentences), len(TWO_STEP_PHRASES))
        for package in self.PACKAGES:
            for sentence in sentences:
                with self.subTest(package=package, sentence=sentence):
                    self.setUp()
                    self.append(package, sentence)
                    problems = check_skills(self.tmp)
                    self.assertTrue(any(package in p and "must not say" in p for p in problems), problems)

    def test_a_skill_without_the_one_call_create_fails(self) -> None:
        for package in self.PACKAGES:
            with self.subTest(package=package):
                self.setUp()
                path = self.skill(package)
                flat = " ".join(path.read_text(encoding="utf-8").split())
                self.assertIn(ONE_STEP_PHRASE, flat)
                path.write_text(flat.replace(ONE_STEP_PHRASE, "Creating it takes a call"), encoding="utf-8")
                self.assertTrue(any(package in p and ONE_STEP_PHRASE in p for p in check_skills(self.tmp)))

    def test_a_package_not_listed_fails(self) -> None:
        name = "plugins/new-host-rulefoundry/skills/use-rulefoundry-extractions/SKILL.md"
        (self.tmp / name).parent.mkdir(parents=True)
        shutil.copy(self.skill("copilot-rulefoundry"), self.tmp / name)
        self.assertTrue(any("new-host-rulefoundry" in p for p in check_skills(self.tmp)))

    def test_a_missing_skill_fails(self) -> None:
        self.skill("cursor-rulefoundry").unlink()
        self.assertTrue(any("ONE_STEP_START" in p for p in check_skills(self.tmp)))

    def allowlist(self, tools: list[str]) -> None:
        path = self.tmp / "plugins/copilot-rulefoundry/.mcp.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["mcpServers"]["rulefoundry"]["tools"] = tools
        path.write_text(json.dumps(data), encoding="utf-8")

    def test_copilot_cannot_lose_a_tool_its_skill_uses(self) -> None:
        for tool in sorted(TOOLS):
            with self.subTest(tool=tool):
                self.setUp()
                self.allowlist(sorted(TOOLS - {tool}))
                problems = check_skills(self.tmp)
                self.assertTrue(any("allowlist exactly" in p and tool in p for p in problems), problems)
                self.assertTrue(any(f"names {tool}," in p for p in problems), problems)

    def test_copilot_cannot_allow_a_tool_outside_the_public_set(self) -> None:
        self.allowlist(sorted(TOOLS | {"rulefoundry_begin_extraction_session"}))
        self.assertTrue(any("rulefoundry_begin_extraction_session" in p for p in check_skills(self.tmp)))

    def test_a_new_tool_in_the_copilot_skill_needs_the_allowlist(self) -> None:
        self.append("copilot-rulefoundry", "Call `rulefoundry_open_library` to show the library.")
        problems = check_skills(self.tmp)
        self.assertTrue(any("names rulefoundry_open_library" in p for p in problems), problems)


class M365Check(unittest.TestCase):
    PACKAGE = "plugins/microsoft365-rulefoundry/appPackage"

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        shutil.copytree(ROOT / self.PACKAGE, self.tmp / self.PACKAGE)

    def rewrite(self, name: str, change) -> None:
        path = self.tmp / self.PACKAGE / name
        data = json.loads(path.read_text(encoding="utf-8"))
        change(data)
        path.write_text(json.dumps(data), encoding="utf-8")

    def test_the_repository_passes(self) -> None:
        self.assertEqual(check_m365(ROOT), [])
        self.assertEqual(check_m365(self.tmp), [])

    def test_mismatched_names_fail(self) -> None:
        self.rewrite("declarativeAgent.json", lambda d: d.update(name="RuleFoundry Agent"))
        self.assertTrue(any("names must match" in p for p in check_m365(self.tmp)))

    def test_a_developer_name_that_is_not_the_publisher_name_fails(self) -> None:
        self.rewrite("manifest.json", lambda d: d["developer"].update(name="RuleFoundry, Inc."))
        self.assertTrue(any("developer.name" in p for p in check_m365(self.tmp)))

    def test_a_missing_tool_fails(self) -> None:
        self.rewrite("mcp-tools.json", lambda d: d["tools"].pop())
        self.assertTrue(any("mcp-tools.json" in p for p in check_m365(self.tmp)))

    def test_a_create_tool_marked_read_only_fails(self) -> None:
        def mark(data):
            for tool in data["tools"]:
                if tool["name"] == "rulefoundry_create_extraction_request":
                    tool["annotations"]["readOnlyHint"] = True
        self.rewrite("mcp-tools.json", mark)
        self.assertTrue(any("readOnlyHint" in p for p in check_m365(self.tmp)))

    def test_a_url_in_a_starter_fails(self) -> None:
        self.rewrite(
            "declarativeAgent.json",
            lambda d: d["conversation_starters"][0].update(text="See https://rulefoundry.com"),
        )
        self.assertTrue(any("https://" in p for p in check_m365(self.tmp)))

    def test_too_few_starters_fail(self) -> None:
        self.rewrite("declarativeAgent.json", lambda d: d.update(conversation_starters=d["conversation_starters"][:2]))
        self.assertTrue(any("conversation starters" in p for p in check_m365(self.tmp)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
