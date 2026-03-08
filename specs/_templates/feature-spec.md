# Feature Spec: [FEATURE NAME]
# ════════════════════════════════════════════════════════════════
# Fill this out COMPLETELY before starting any Claude Code session.
# This is the source of truth. Claude executes against this.
# Incomplete spec = expensive rework.
# ════════════════════════════════════════════════════════════════

## Status
- [ ] Draft
- [ ] Ready for Plan Phase (Phase 1)
- [ ] Plan Approved (Phase 2 complete)
- [ ] In Progress
- [ ] Done

## Goal
<!-- One paragraph. What is being built and why. -->
<!-- EXAMPLE: Add JWT refresh token rotation to prevent session hijacking.
     Users currently stay logged in with long-lived tokens that cannot be revoked.
     This feature adds short-lived access tokens (15min) with rotating refresh tokens (7 days). -->



## Files In Scope
<!-- List EVERY file that will be created or modified.
     Claude is blocked from touching anything not listed here.
     Be specific — no wildcards. -->

<!-- EXAMPLE:
- src/auth/tokenService.ts         (modify)
- src/auth/middleware.ts           (modify)
- src/routes/auth.ts               (modify)
- tests/auth/tokenService.test.ts  (create)
- tests/auth/middleware.test.ts    (create)
-->

## Files Out of Scope
<!-- List files/directories Claude must NOT touch.
     Be explicit about protected areas. -->

<!-- EXAMPLE:
- libs/core/          (protected library — read only)
- apps/web/           (separate deployment, out of scope for this feature)
- prisma/migrations/  (DBA handles migrations separately)
-->

## Acceptance Criteria
<!-- Numbered list. Each item must be verifiable.
     These become the basis for Phase 5 (test generation) and Phase 6 (verification).
     Vague criteria = expensive misalignment. -->

<!-- EXAMPLE:
1. Refresh tokens are single-use — each use issues a new refresh token
2. Expired access tokens auto-refresh without requiring re-login
3. Revoked tokens are invalidated within 60 seconds
4. All existing auth tests continue to pass without modification
5. New token endpoints return 401 (not 403) for invalid tokens
-->

1.
2.
3.
4.
5.

## Technical Constraints
<!-- Specific requirements that constrain implementation choices.
     Claude reads these before planning — prevents wrong-direction work. -->

<!-- EXAMPLE:
- Use existing Redis client at src/db/redis.ts (already initialized)
- Access token TTL: 15 minutes | Refresh token TTL: 7 days
- Token format: JWT (using existing jsonwebtoken package — do NOT add new packages)
- Backwards compatible: existing valid sessions must continue working
- No new database tables — store refresh tokens in Redis with TTL
-->

## Skill Files to Load
<!-- Tell Claude which skill files to read before starting each phase.
     Claude will NOT explore codebase patterns — it reads these instead. -->

<!-- EXAMPLE:
- Phase 3 (scaffold): .claude/skills/patterns/api-endpoint.md
- Phase 4 (implement): .claude/skills/standards/error-handling.md
- Phase 4 (implement): .claude/skills/standards/security.md
- Phase 5 (tests): .claude/skills/standards/testing.md
-->

## Context Claude Cannot Get from CLAUDE.md
<!-- Only include what is NOT already in CLAUDE.md.
     Do NOT re-explain conventions — CLAUDE.md covers those.
     Only add feature-specific context here. -->

## Definition of Done
<!-- What must be true for this spec to be marked complete. -->
- [ ] All acceptance criteria verified in Phase 6 report
- [ ] All new files have passing tests
- [ ] No TypeScript errors
- [ ] No ESLint warnings
- [ ] PR description references this spec file
