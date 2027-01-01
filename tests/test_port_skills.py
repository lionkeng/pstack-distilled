from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
import port_skills as port_module  # noqa: E402


class SourceMetadataTest(unittest.TestCase):
    def test_one_line_description(self) -> None:
        name, description, explicit = port_module._source_metadata(
            [
                "name: beta",
                "description: Explain beta behavior. Use when beta is in scope.",
            ],
            Path("SKILL.md"),
        )
        self.assertEqual(name, "beta")
        self.assertEqual(description, "Explain beta behavior. Use when beta is in scope.")
        self.assertFalse(explicit)

    def test_folded_chomp_description(self) -> None:
        name, description, explicit = port_module._source_metadata(
            [
                "name: Make Bot UI",
                "description: >-",
                "  Use when building a custom UI (page, dashboard, buttons) that should wake a",
                "  Grok Bot over a webhook, when the user must provide a webhook sender key, or",
                "  when exposing that UI on Tailscale.",
            ],
            Path("SKILL.md"),
        )
        self.assertEqual(name, "Make Bot UI")
        self.assertEqual(
            description,
            "Use when building a custom UI (page, dashboard, buttons) that should wake a "
            "Grok Bot over a webhook, when the user must provide a webhook sender key, or "
            "when exposing that UI on Tailscale.",
        )
        self.assertFalse(explicit)

    def test_literal_chomp_description(self) -> None:
        _, description, _ = port_module._source_metadata(
            [
                "name: literal",
                "description: |-",
                "  first line",
                "  second line",
            ],
            Path("SKILL.md"),
        )
        self.assertEqual(description, "first line\nsecond line")

    def test_folded_description_then_explicit_flag(self) -> None:
        _, description, explicit = port_module._source_metadata(
            [
                "name: alpha",
                "description: >-",
                "  Use for /alpha when reviewing.",
                "disable-model-invocation: true",
            ],
            Path("SKILL.md"),
        )
        self.assertEqual(description, "Use for /alpha when reviewing.")
        self.assertTrue(explicit)

    def test_empty_block_scalar_is_rejected(self) -> None:
        with self.assertRaises(port_module.PortError) as raised:
            port_module._source_metadata(
                ["name: empty", "description: >-"],
                Path("SKILL.md"),
            )
        self.assertIn("must be a one-line scalar", str(raised.exception))

    def test_port_skills_writes_folded_description_as_json_scalar(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            source = root / "pstack"
            skill = source / "skills" / "folded"
            skill.mkdir(parents=True)
            (source / "LICENSE").write_text("MIT License\n", encoding="utf-8")
            (skill / "SKILL.md").write_text(
                """---
name: Folded Skill
description: >-
  Use when folding yaml descriptions
  across several source lines.
---

# Folded

Portable body.
""",
                encoding="utf-8",
            )
            output = root / "skills"
            count = port_module.port_skills(source, output, PROJECT_ROOT / "porting" / "rewrites.json")
            self.assertEqual(count, 1)
            generated = (output / "folded" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(
                'description: "Use when folding yaml descriptions across several source lines."',
                generated,
            )

    def test_body_naming_only_a_model_slug_gets_portable_execution(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            skill = root / "pstack" / "skills" / "runner"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                """---
name: runner
description: Run candidates.
---

# Runner

If the line is missing, use `claude-opus-9-xhigh`.
""",
                encoding="utf-8",
            )
            output = root / "skills"
            port_module.port_skills(root / "pstack", output, PROJECT_ROOT / "porting" / "rewrites.json")
            generated = (output / "runner" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("## Portable execution", generated)
            self.assertIn("use `available-model`", generated)


class PotetoPhraseTest(unittest.TestCase):
    def test_companion_plugin_and_loop_phrases_become_portable(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            skill = root / "pstack" / "skills" / "poteto-mode"
            playbooks = skill / "playbooks"
            playbooks.mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\nname: poteto-mode\ndescription: Apply this mode.\n---\n\n# Poteto mode\n\nPortable body.\n",
                encoding="utf-8",
            )
            (playbooks / "opening-a-pr.md").write_text(
                "Run `/deslop` from `cursor-team-kit` over the diff before commit.\n", encoding="utf-8"
            )
            (playbooks / "feature.md").write_text(
                "Drive the real surface through its control skill under `/loop`, with your "
                "configured feature model (default `claude-opus-5-5-xhigh-fast`).\n",
                encoding="utf-8",
            )
            output = root / "skills"
            port_module.port_skills(root / "pstack", output, PROJECT_ROOT / "porting" / "rewrites.json")
            converted = output / "poteto-mode" / "playbooks"
            self.assertEqual(
                (converted / "opening-a-pr.md").read_text(encoding="utf-8"),
                "Apply an available prose-cleanup workflow over the diff before commit.\n",
            )
            self.assertEqual(
                (converted / "feature.md").read_text(encoding="utf-8"),
                "Drive the real surface through its verification harness using the host's "
                "recurring-run capability, with your configured feature model (default `auto`).\n",
            )


class SetupPstackTest(unittest.TestCase):
    def test_each_panel_entry_keeps_its_seat_whatever_model_upstream_names(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            skill = root / "pstack" / "skills" / "setup-pstack"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\nname: setup-pstack\ndescription: Configure models.\n---\n\n# Setup pstack\n\n"
                "```\n"
                "feature, refactoring: claude-opus-5-5-xhigh-fast\n"
                "arena runners: claude-fable-9-high, claude-opus-9-high-fast, gemini-9-xhigh\n"
                "arena cross-judge pool: claude-opus-9-high-fast, gemini-9-xhigh\n"
                "```\n",
                encoding="utf-8",
            )
            output = root / "skills"
            port_module.port_skills(root / "pstack", output, PROJECT_ROOT / "porting" / "rewrites.json")
            generated = (output / "setup-pstack" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("\nfeature, refactoring: auto\n", generated)
            self.assertIn("\narena runners: auto, auto, auto\n", generated)
            self.assertIn("\narena cross-judge pool: auto, auto\n", generated)


class GeneratedRoutingTest(unittest.TestCase):
    def test_generated_skills_route_by_role_without_vendor_names(self) -> None:
        for name in ("setup-pstack", "poteto-mode", "arena", "swarm"):
            with self.subTest(skill=name):
                text = (PROJECT_ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertNotRegex(text, r"Opus|Fable|Gemini|Grok|available-model")
                self.assertIn("`auto`", text)

    def test_worker_rules_stop_at_the_authorization_boundary(self) -> None:
        text = (PROJECT_ROOT / "skills/poteto-mode/worker.md").read_text(encoding="utf-8")
        self.assertIn("an action outside the operator's stated scope or the host's authorization rules", text)

    def test_direct_delegates_read_worker_then_the_full_mode(self) -> None:
        for name in ("SKILL.md", "worker.md"):
            with self.subTest(name=name):
                text = (PROJECT_ROOT / "skills/poteto-mode" / name).read_text(encoding="utf-8")
                self.assertRegex(
                    text,
                    r"first line.*Read <path>/worker\.md before anything else\..*"
                    r"direct playbook delegate.*second line.*Read <path>/SKILL\.md in full",
                )

    def test_how_delegates_one_pass_even_for_narrow_questions(self) -> None:
        text = (PROJECT_ROOT / "skills/how/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("one read-only worker", text)
        self.assertIn("in the current thread only if delegation is unavailable", text)
        self.assertIn("Do not substantially rewrite it", text)
        self.assertNotIn("For a broad question", text)

    def test_no_prose_requires_isolation_before_pruning(self) -> None:
        text = (PROJECT_ROOT / "skills/no-prose/SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("sequentially in the current context", text)
        self.assertIn("3 fresh isolated replicates per condition", text)
        self.assertIn("a fresh context for each trial", text)
        self.assertIn("keep all surviving prose", text)
        self.assertIn("a blinded judge from another vendor", text)
        self.assertIn("stop before Step 4", text)

    def test_arena_cannot_substitute_a_parent_or_inline_judge(self) -> None:
        arena = (PROJECT_ROOT / "skills/arena/SKILL.md").read_text(encoding="utf-8")
        phase = arena.split("## Phase C:")[1].split("## Phase D:")[0]
        self.assertIn("a different vendor from the parent", phase)
        self.assertIn("Skip `auto` and `inherit-parent`", phase)
        self.assertIn("skip Phase C", phase)
        self.assertIn("cross-vendor review was unavailable", phase)
        self.assertNotIn("apply the judge rubric inline", phase)
        setup = (PROJECT_ROOT / "skills/setup-pstack/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Parent aliases cannot judge", setup)
        playbook = (PROJECT_ROOT / "skills/poteto-mode/playbooks/eval.md").read_text(encoding="utf-8")
        self.assertNotIn("independent seat on the parent model", playbook)
        self.assertIn("**arena** Phase C", playbook)

    def test_reflect_reads_only_an_exposed_record(self) -> None:
        text = (PROJECT_ROOT / "skills/reflect/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("If the host explicitly exposes a record of this conversation, use only that record", text)
        self.assertNotIn("Read the whole conversation record", text)


class SkillOverrideTest(unittest.TestCase):
    SOURCE = """---
name: gamma
description: Upstream wording. Use for /gamma.
disable-model-invocation: true
---

# Gamma

Spawn a worker for every question.
"""

    def _write_fixture(self, root: Path, skills: dict) -> "tuple[Path, Path]":
        source = root / "pstack"
        skill = source / "skills" / "gamma"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text(self.SOURCE, encoding="utf-8")
        rewrites = root / "rewrites.json"
        rewrites.write_text(
            json.dumps({"schema_version": 1, "literal": [], "skills": skills}), encoding="utf-8"
        )
        return source, rewrites

    def test_override_replaces_description_and_body_and_ignores_absent_skills(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            source, rewrites = self._write_fixture(
                root,
                {
                    "gamma": {
                        "description": "Answer gamma questions.",
                        "body": [
                            {
                                "from": "Spawn a worker for every question.",
                                "to": "Answer in the current thread.",
                            }
                        ],
                    },
                    "absent": {"description": "Upstream has no skill by this name."},
                },
            )
            output = root / "skills"
            self.assertEqual(port_module.port_skills(source, output, rewrites), 1)
            generated = (output / "gamma" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(
                'description: "Explicit request or pstack routing only. Answer gamma questions."',
                generated,
            )
            self.assertIn("Answer in the current thread.", generated)
            self.assertNotIn("Spawn a worker", generated)
            self.assertFalse((output / "absent").exists())

    def test_override_can_clear_explicit_activation(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            source, rewrites = self._write_fixture(
                root, {"gamma": {"description": "Answer gamma questions.", "explicit": False}}
            )
            output = root / "skills"
            port_module.port_skills(source, output, rewrites)
            generated = (output / "gamma" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn('description: "Answer gamma questions."', generated)
            self.assertNotIn("Explicit request", generated)
            self.assertNotIn("pstack-distilled-activation", generated)

    def test_require_rule_matches_lists_only_unmatched_rules(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            source, rewrites = self._write_fixture(root, {})
            rewrites.write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "literal": [
                            {"from": "every question", "to": "each question"},
                            {"from": "Text upstream dropped", "to": "Replacement"},
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(port_module.PortError) as raised:
                port_module.port_skills(source, root / "skills", rewrites, require_rule_matches=True)
            message = str(raised.exception)
            self.assertIn("rewrites.json literal: 'Text upstream dropped'", message)
            self.assertNotIn("'every question'", message)

    def test_file_rules_edit_a_converted_resource(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            source, rewrites = self._write_fixture(
                root,
                {"gamma": {"files": {"references/notes.md": [{"from": "Ask the sidebar.", "to": "Ask the user."}]}}},
            )
            (source / "skills" / "gamma" / "references").mkdir()
            (source / "skills" / "gamma" / "references" / "notes.md").write_text(
                "Ask the sidebar.\n", encoding="utf-8"
            )
            output = root / "skills"
            port_module.port_skills(source, output, rewrites)
            self.assertEqual(
                (output / "gamma" / "references" / "notes.md").read_text(encoding="utf-8"), "Ask the user.\n"
            )

    def test_file_rule_for_a_missing_file_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            source, rewrites = self._write_fixture(
                root, {"gamma": {"files": {"references/gone.md": [{"from": "a", "to": "b"}]}}}
            )
            with self.assertRaises(port_module.PortError) as raised:
                port_module.port_skills(source, root / "skills", rewrites, require_rule_matches=True)
            self.assertIn("names a missing file: references/gone.md", str(raised.exception))

    def test_partial_fixture_skips_rules_whose_text_or_file_is_absent(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            source, rewrites = self._write_fixture(
                root,
                {
                    "gamma": {
                        "body": [{"from": "Text this fixture lacks.", "to": "Replacement."}],
                        "files": {"references/gone.md": [{"from": "a", "to": "b"}]},
                    }
                },
            )
            output = root / "skills"
            self.assertEqual(port_module.port_skills(source, output, rewrites), 1)
            self.assertIn("Spawn a worker for every question.", (output / "gamma" / "SKILL.md").read_text())

    def test_file_rule_for_skill_md_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            source, rewrites = self._write_fixture(
                root, {"gamma": {"files": {"SKILL.md": [{"from": "a", "to": "b"}]}}}
            )
            with self.assertRaises(port_module.PortError) as raised:
                port_module.port_skills(source, root / "skills", rewrites)
            self.assertIn("other than SKILL.md", str(raised.exception))

    def test_excluded_skill_is_not_ported_or_counted(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            source, rewrites = self._write_fixture(root, {"gamma": {"exclude": True}})
            kept = source / "skills" / "delta"
            kept.mkdir()
            (kept / "SKILL.md").write_text(
                "---\nname: delta\ndescription: Answer delta questions.\n---\n\n# Delta\n\nBody.\n",
                encoding="utf-8",
            )
            output = root / "skills"
            self.assertEqual(port_module.port_skills(source, output, rewrites), 1)
            self.assertFalse((output / "gamma").exists())
            self.assertTrue((output / "delta" / "SKILL.md").is_file())

    def test_exclude_combined_with_edits_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            source, rewrites = self._write_fixture(
                root, {"gamma": {"exclude": True, "description": "Answer gamma questions."}}
            )
            with self.assertRaises(port_module.PortError) as raised:
                port_module.port_skills(source, root / "skills", rewrites)
            self.assertIn("cannot also edit it", str(raised.exception))

    def test_override_with_stale_body_anchor_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pstack-port-test-") as temporary:
            root = Path(temporary)
            source, rewrites = self._write_fixture(
                root,
                {"gamma": {"body": [{"from": "Text upstream rewrote.", "to": "Replacement."}]}},
            )
            with self.assertRaises(port_module.PortError) as raised:
                port_module.port_skills(source, root / "skills", rewrites, require_rule_matches=True)
            self.assertIn("must occur exactly once", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
