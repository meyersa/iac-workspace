---
name: catalog-architecture-decisions
description: Capture accepted infrastructure architecture and operational requirements from a workspace discussion, or audit existing decision records for missing or superseded decisions. Use for the shared iac-workspace decisions and links to affected downstream repositories.
---

# Catalog architecture decisions

1. Read the relevant conversation, `AGENTS.md`, `docs/vision.md`, and matching files in `docs/decisions/`. Check affected downstream source and checkout status when distinguishing decisions from implementation.
2. Extract explicit approvals, corrections and exceptions. Keep role-specific requirements scoped to their role. Treat suggestions, uncertain dependencies, rough diagram labels and successful local experiments as proposals or evidence until the user adopts them.
3. Update the existing decision if it already owns the subject. Use a new numbered Markdown record for a distinct decision or a material supersession. Record the date, acceptance status, scope, what changed, and consequences. Keep pending work and observed state distinct from requirements.
4. Link the decision from the relevant vision, plan or implementation docs. Preserve historical evidence and indicate which newer decision supersedes stale guidance. Keep credentials, actual deployment domains and raw outputs out of recorded decisions.
5. Run `./scripts/check.sh`. Report the recorded requirements and any material issue that still needs a user decision.
