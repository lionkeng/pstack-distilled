---
name: "how"
description: "Explicit request or pstack routing only. Explains subsystem behavior, runtime flow, or module ownership when asked how code works. Use why for historical rationale."
license: MIT
metadata:
  pstack-distilled-origin: "cursor/plugins/pstack/skills/how"
  pstack-distilled-activation: "explicit"
---
# How

## Portable execution

Use the host's native planning, user-interaction, and delegation capabilities.
If parallel execution is unavailable, run workers one at a time.
If delegation is unavailable, work inline unless a step requires isolation
or independent review. For such a step, follow its fallback. If it names
none, do not run the step inline. Report that it did not run.
If model selection is unavailable, use the current model only for roles
that permit it. Treat model-role names as capability labels, not vendor
identifiers. Access conversation history only when the host explicitly
exposes it. Otherwise use the current conversation and durable repository artifacts.


Explore the codebase to answer "how does X work?" questions.

If the scope is ambiguous, state your interpretation and explore. The user can redirect.

## 1. Explain

Give one read-only worker the user's question and the brief below. Have that worker explore and explain in one pass. Follow the same brief in the current thread only if delegation is unavailable.

> You are writing an architectural explanation for a senior engineer. Explore the codebase and write an explanation that a senior engineer unfamiliar with this area could read and walk away with a solid mental model. They should understand the architecture well enough to start working in it confidently. You have read-only access to the codebase.

## 2. Present

Present the explanation. For a delegated worker's output, light edits for clarity or context from the conversation are fine. Do not substantially rewrite it.
