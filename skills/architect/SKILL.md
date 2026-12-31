---
name: "architect"
description: "Explicit request or pstack routing only. Design types, interfaces, and module structure before implementation."
license: MIT
metadata:
  pstack-distilled-origin: "cursor/plugins/pstack/skills/architect"
  pstack-distilled-activation: "explicit"
---
# Architect

Before writing code, trace every system the change touches, then sketch two different shapes for it (types, signatures, module boundaries) and pick the one where each piece of state has one owner, each task has one way to do it, and callers need to know least. Redesign instead of patching if workarounds repeat.

For a large or contested design, run the **arena** skill instead of sketching alone.
