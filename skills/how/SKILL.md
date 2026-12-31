---
name: "how"
description: "Explains subsystem behavior, runtime flow, or module ownership when asked how code works. Use why for historical rationale."
license: MIT
metadata:
  pstack-distilled-origin: "cursor/plugins/pstack/skills/how"
---
# How

## Portable execution

Use the host's native planning, user-interaction, and delegation capabilities.
When delegation or parallel execution is unavailable, perform the same
independent roles sequentially in the current context and then synthesize.
When model selection is unavailable, use the current model. Treat model-role
names as capability labels, not vendor identifiers. Access conversation
history only when the host explicitly exposes it; otherwise use the current
conversation and durable repository artifacts.


Explore the codebase to answer "how does X work?" questions.

If the scope is ambiguous, state your interpretation and explore. The user can redirect.

## 1. Explain

Explore and explain in one read-only pass in the current thread. For a broad question, give one read-only delegated worker the user's question and this brief instead:

> You are writing an architectural explanation for a senior engineer. Explore the codebase and write an explanation that a senior engineer unfamiliar with this area could read and walk away with a solid mental model. They should understand the architecture well enough to start working in it confidently. You have read-only access to the codebase.

## 2. Present

Present the explanation. For a delegated worker's output, light edits for clarity or context from the conversation are fine. Do not substantially rewrite it.
