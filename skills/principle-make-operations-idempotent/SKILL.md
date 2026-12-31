---
name: "principle-make-operations-idempotent"
description: "Explicit request or pstack routing only. Design retryable commands and processing loops to converge after partial execution."
license: MIT
metadata:
  pstack-distilled-origin: "cursor/plugins/pstack/skills/principle-make-operations-idempotent"
  pstack-distilled-activation: "explicit"
---
# Make Operations Idempotent

Design every state-changing operation to converge to the correct state however many times it runs and wherever the previous run stopped.

Derive each step from the state that exists, not from what the previous run meant to do. Read the current state, compare it to the goal, and apply only the difference.

Anything a run leaves behind (a lock, a temporary file, a half-written record, a claimed job) must be recognizable as stale by the next run, by evidence that holds wherever the previous run could have stopped. Write to a temporary path and rename it into place.

The test: what happens if this runs twice? What if the previous run crashed at every possible point? If the answer depends on what was left behind, add a reconciliation step.
