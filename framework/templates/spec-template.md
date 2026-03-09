# Feature Spec Template
# ════════════════════════════════════════════════════════════════
# Copy this file for every new feature.
# Fill it out COMPLETELY before opening Claude Code.
# Incomplete spec = expensive rework = wasted tokens and money.
# A complete spec = Claude works precisely, saves 40-60% tokens.
# ════════════════════════════════════════════════════════════════

# HOW TO USE:
# cp ~/.claude/templates/spec-template.md specs/feature-YOUR-NAME.md
# Fill in every section. Do not leave placeholders.

---

# Feature Spec: [FEATURE NAME]

## Status
- [ ] Draft — filling in the spec
- [ ] Ready — spec is complete, ready to run Phase 1
- [ ] Plan Approved — tasks.json reviewed and approved (Phase 2 done)
- [ ] In Progress — implementation underway
- [ ] Done — all acceptance criteria verified

---

## Goal
<!--
  One paragraph. Answer:
    - What is being built?
    - Why is it needed?
    - What problem does it solve?

  EXAMPLE:
  Add JWT refresh token rotation to prevent session hijacking.
  Users currently stay logged in with long-lived tokens that cannot be revoked.
  This adds short-lived access tokens (15 min) with rotating refresh tokens (7 days).
  When a refresh token is used, it is immediately invalidated and a new one is issued.
-->



---

## Files In Scope
<!--
  List EVERY file Claude may read, write, or create.
  Be specific — no wildcards, no directories (unless Claude only needs to read them).
  The pre_tool_use hook blocks Claude from touching anything not listed here.
  If a file is missing and Claude needs it, it will stop and tell you — just add it.

  FORMAT: - path/to/file.ts    (create | modify | read-only)

  EXAMPLE:
  - src/auth/tokenService.ts           (modify)
  - src/auth/middleware.ts             (modify)
  - src/routes/auth.ts                 (modify)
  - src/schemas/auth.schema.ts         (modify)
  - tests/auth/tokenService.test.ts    (create)
  - tests/auth/middleware.test.ts      (create)
-->

- 
- 
- 

---

## Files Out of Scope
<!--
  List files and directories Claude must NEVER touch.
  Explicit list > trusting Claude to know — be specific.

  EXAMPLE:
  - libs/core/              (protected library — read-only)
  - apps/web/               (separate deployment, separate spec)
  - prisma/migrations/      (DBA manages migrations separately)
  - src/payments/           (unrelated to this feature)
-->

- 
- 

---

## Acceptance Criteria
<!--
  Numbered list. Each item must be:
    - Specific — not "it works" but "returns 401 for expired tokens"
    - Verifiable — can be tested automatically or manually
    - Complete — covers success cases AND failure cases

  These become the test cases in Phase 5 and the checklist in Phase 6.
  Vague criteria = Claude guesses = expensive misalignment.

  EXAMPLE:
  1. Refresh tokens are single-use — each use immediately invalidates the used token
  2. A new refresh token is issued with every successful access token refresh
  3. Access tokens expire in 15 minutes
  4. Refresh tokens expire in 7 days
  5. Expired or invalid refresh tokens return HTTP 401 (not 403 or 400)
  6. All existing auth tests continue to pass without modification
-->

1.
2.
3.
4.
5.

---

## Technical Constraints
<!--
  Hard requirements that constrain implementation choices.
  Claude reads these BEFORE planning — prevents wrong-direction work.
  Include: which existing utilities to use, which packages are banned,
           which patterns are required, performance requirements, etc.

  EXAMPLE:
  - Use existing Redis client at src/db/redis.ts (already initialized — do not reinit)
  - Access token TTL: 15 minutes (900 seconds)
  - Refresh token TTL: 7 days (604800 seconds)
  - Token format: JWT using existing jsonwebtoken package — do NOT add new packages
  - Backwards compatible: existing valid sessions must continue working during rollout
  - No new database tables — store refresh tokens in Redis with TTL
  - Error responses must use the existing AppError class
-->

-
-
-

---

## Skill Files to Load
<!--
  Tell Claude which skill files to read before starting.
  Claude will NOT explore the codebase for patterns — it reads these instead.
  This is the key to saving tokens on pattern derivation.

  Standard options:
  - ~/.claude/skills/my-output-format.md       (always include)
  - ~/.claude/skills/my-code-style.md          (always include)
  - ~/.claude/skills/sonnet-best-practices.md  (for complex tasks)
  - [org skills path]/patterns/api-endpoint.md
  - [org skills path]/patterns/react-component.md
  - [org skills path]/standards/error-handling.md
  - [org skills path]/standards/security.md
  - [org skills path]/standards/testing.md
-->

- ~/.claude/skills/my-output-format.md
- ~/.claude/skills/my-code-style.md
- [add org skill files relevant to this feature]

---

## Open Questions
<!--
  List anything that is unclear or needs a decision before coding starts.
  Resolve these BEFORE running the workflow — not during implementation.
  Unresolved questions during implementation = expensive backtracking.

  EXAMPLE:
  - Should revoked tokens be stored in a blocklist (Redis SET) or just deleted?
    Decision needed: DBA / tech lead.
  - Do we need to notify the user by email when their session is revoked?
    Decision needed: product team.
-->

- [ ] [question 1]
- [ ] [question 2]

---

## Notes / Decisions Made
<!--
  Record important decisions so Claude (and future you) have the context.

  EXAMPLE:
  - 2026-03-08: Decided to use Redis SET for revoked token blocklist
    so we can bulk-revoke all tokens for a user on account compromise.
  - 2026-03-08: No email notification on session revocation — product decision.
-->
