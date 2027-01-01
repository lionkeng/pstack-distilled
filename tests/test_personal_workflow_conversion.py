from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PersonalWorkflowContractTest(unittest.TestCase):
    def test_generated_personal_workflow_can_finish_outside_git(self) -> None:
        text = (ROOT / "skills/automate-me/SKILL.md").read_text()
        for required in ("owning repository", "personal-local", "known checkpoint", "mtime", "validate", "previous file", "Save the skill locally", "no commit or PR"):
            self.assertIn(required, text)
        self.assertNotIn("Work in a worktree off main. Commit and open a PR.", text)
        self.assertNotIn("(`git log -1 --format=%cI <path>`)", text)


if __name__ == "__main__":
    unittest.main()
