# Feature Spec: JWT Refresh Token Rotation
# ════════════════════════════════════════════════════════════════
# STATUS: Ready for Plan Phase
# This is a COMPLETE EXAMPLE — copy the structure for your specs
# ════════════════════════════════════════════════════════════════

## Status
- [x] Draft
- [x] Ready for Plan Phase (Phase 1)
- [ ] Plan Approved (Phase 2 complete)
- [ ] In Progress
- [ ] Done

## Goal
Add JWT refresh token rotation to the existing auth system to prevent session hijacking.
Users currently stay logged in with long-lived access tokens that cannot be individually revoked.
This feature replaces them with short-lived access tokens (15min) paired with rotating,
single-use refresh tokens (7 days) stored in Redis.

## Files In Scope
- src/auth/tokenService.ts         (modify — add refresh token logic)
- src/auth/middleware.ts           (modify — handle token expiry gracefully)
- src/routes/auth.ts               (modify — add /auth/refresh endpoint)
- src/schemas/auth.schema.ts       (modify — add RefreshTokenInput schema)
- tests/auth/tokenService.test.ts  (create — unit tests for token service)
- tests/auth/middleware.test.ts    (modify — add expiry handling test cases)
- tests/routes/auth.test.ts        (modify — add /auth/refresh integration tests)

## Files Out of Scope
- libs/core/              (protected core library — read only, never modify)
- apps/web/               (frontend handles token refresh via React Query — separate PR)
- prisma/migrations/      (no DB changes — using Redis for token storage)
- src/services/           (no service layer changes)

## Acceptance Criteria
1. Refresh tokens are single-use — each successful use issues a brand new refresh token
2. Expired access tokens trigger automatic silent refresh when a valid refresh token exists
3. Revoked refresh tokens (via logout) are invalidated within 60 seconds across all instances
4. A new POST /auth/refresh endpoint accepts { refreshToken } and returns { accessToken, refreshToken, expiresIn }
5. The /auth/refresh endpoint returns 401 (not 403) for invalid, expired, or already-used tokens
6. All existing auth tests continue to pass without modification

## Technical Constraints
- Use the existing Redis client at src/lib/redis.ts — already initialized, do NOT create a new one
- Access token TTL: 900 seconds (15 minutes)
- Refresh token TTL: 604800 seconds (7 days)
- Token format: JWT signed with the existing JWT_SECRET environment variable
- Use the existing jsonwebtoken package — do NOT install new packages
- Backwards compatible: existing valid sessions must continue working during rollout
- Store refresh tokens in Redis as: key = `refresh:${userId}:${tokenId}`, value = hashed token
- Token IDs: use crypto.randomUUID() — already available in Node.js 20

## Skill Files to Load
- Phase 3 (scaffold): .claude/skills/patterns/api-endpoint.md
- Phase 4 (implement): .claude/skills/standards/error-handling.md
- Phase 4 (implement): .claude/skills/standards/security.md
- Phase 5 (tests): .claude/skills/standards/testing.md

## Context Claude Cannot Get from CLAUDE.md
- The existing tokenService exports: `createAccessToken(userId)` and `verifyToken(token)`
- The existing authMiddleware is in src/auth/middleware.ts and sets req.user
- Redis client exports: `redis.setex(key, ttl, value)` and `redis.get(key)` and `redis.del(key)`
- JWT_SECRET is already in .env — do not add new env vars

## Definition of Done
- [ ] All 6 acceptance criteria verified in Phase 6 verification report
- [ ] All new/modified test files have passing tests (npx vitest run)
- [ ] No TypeScript errors (npx tsc --noEmit)
- [ ] No ESLint warnings (npx eslint src/auth/)
- [ ] PR description links to this spec file
