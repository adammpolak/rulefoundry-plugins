#!/usr/bin/env python3
"""Negative controls for the validator's AI-provider disclosure check (run in CI).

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
from validate_plugins import ROOT, check_disclosure  # noqa: E402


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


if __name__ == "__main__":
    unittest.main(verbosity=2)
