---
name: "principle-build-the-lever"
description: "Explicit request or pstack routing only. Build reusable automation when a task benefits from repeatable edits or verification."
license: MIT
metadata:
  pstack-distilled-origin: "cursor/plugins/pstack/skills/principle-build-the-lever"
  pstack-distilled-activation: "explicit"
---
# Build the Lever

When the work isn't trivial, build the tool that does it (a codemod, script, generator, or rerunnable check) instead of doing it by hand. The bar is triviality, not repetition. Skip the tool only for a couple of obvious edits.

- Do the first unit by hand, then build the tool and prove it by rerunning it on that unit. Make it safe to rerun.
- A deterministic tool beats fan-out. When you do fan out, write the recipe, the verification contract, and the fences as one skill the delegates read and cannot edit.
- Applying this produces a file. No script, codemod, generator, or delegate skill in the diff means you didn't apply it. Commit it when the work outlives the session.
- Build the smallest script that does or proves the job, never a framework.
