from __future__ import annotations

import json
import re
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RENDER_TEST = PROJECT_ROOT / "skills/statechart/scripts/test/lean-render.test.ts"
LOCKS = PROJECT_ROOT / "tests/runtime/statechart-deps"
INSTALL_CALL = re.compile(r"\binstall\(\s*((?:\"[^\"]+\"\s*,?\s*)+)\)")


def _installs() -> dict[str, dict[str, str]]:
    """Map each cache folder the render test fills to the exact packages it asks npm for."""
    installs: dict[str, dict[str, str]] = {}
    for call in INSTALL_CALL.finditer(RENDER_TEST.read_text(encoding="utf-8")):
        cache_name, _check_package, *specs = re.findall(r'"([^"]+)"', call.group(1))
        installs[cache_name] = dict(spec.rpartition("@")[::2] for spec in specs)
    return installs


class LeanRenderDependencyLockTest(unittest.TestCase):
    """CI fills the render test's cache from these locks, so the test runs no npm install."""

    def test_every_package_the_render_test_installs_has_a_checked_in_lock(self) -> None:
        installs = _installs()
        self.assertTrue(installs, f"{RENDER_TEST} no longer calls install(); update this test")
        locked = {path.name for path in LOCKS.iterdir() if path.is_dir()}
        self.assertEqual(
            locked,
            set(installs),
            "each install() in lean-render.test.ts needs a folder of the same name with "
            "package.json and bun.lock, and no other folder may remain",
        )
        for cache_name, packages in installs.items():
            with self.subTest(cache=cache_name):
                manifest = json.loads((LOCKS / cache_name / "package.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["dependencies"], packages)
                lock = (LOCKS / cache_name / "bun.lock").read_text(encoding="utf-8")
                for name, version in packages.items():
                    self.assertIn(f'"{name}@{version}"', lock)


if __name__ == "__main__":
    unittest.main()
