# My Structured Prompt Template
# ════════════════════════════════════════════════════════════════
# Copy this template when starting any non-trivial task.
# Fill in every field. Empty fields = wasted tokens from ambiguity.
# The more precise your prompt, the less Claude has to guess.
# ════════════════════════════════════════════════════════════════

## The Template

```
FILE:        [path/to/the/primary/file.ts — the main file being changed]
GOAL:        [One sentence. What is the exact outcome? What will be true when done?]
CONTEXT:     [Only facts that CLAUDE.md + skills don't already cover.
              If CLAUDE.md already explains it, don't repeat it here.]
CONSTRAINTS: [Hard limits. Forbidden approaches. Required patterns.
              Example: "use existing Redis client — no new packages"
              Example: "max 30 lines — no new dependencies"
              Example: "backwards compatible — existing callers must not break"]
OUTPUT:      [What format do you want back?
              Options: diff / full file / JSON / report / explanation]
```

---

## Filled Examples

### Example 1 — Adding a function to an existing service

```
FILE:        src/auth/tokenService.ts
GOAL:        Add revokeAllTokens(userId: string): Promise<void> that deletes
             all Redis keys matching pattern 'rt:{userId}:*'
CONTEXT:     Redis client is at src/db/redis.ts, already initialized.
             Key pattern for refresh tokens: 'rt:{userId}:{tokenId}'
CONSTRAINTS: Use existing AppError for errors. No new packages.
             Must not break existing createToken or validateToken functions.
OUTPUT:      Diff — new function only + 3 lines context around insertion point
```

---

### Example 2 — Creating a new API endpoint

```
FILE:        src/routes/auth.ts  (modify) + src/services/passwordReset.ts (create)
GOAL:        Add POST /auth/forgot-password endpoint that sends a password
             reset email if the user exists. Always returns 200 (no user enumeration).
CONTEXT:     Email service is at src/lib/email.ts with sendEmail(to, subject, html).
             Reset tokens should be stored in Redis with 1hr TTL.
CONSTRAINTS: Auth middleware NOT required on this route (it's pre-login).
             Use Zod schema for request body validation.
             Use existing AppError class — no plain Error throws.
OUTPUT:      Full files for both — route file + service file
```

---

### Example 3 — Reviewing / explaining existing code

```
FILE:        src/auth/middleware.ts
GOAL:        Explain what this middleware does and identify any security gaps.
CONTEXT:     This is the auth middleware used on all protected routes.
CONSTRAINTS: Focus on security issues only — not style or refactoring.
OUTPUT:      Bullet list — max 8 items. Flag critical issues with ⚠.
```

---

### Example 4 — Fixing a bug

```
FILE:        src/services/userService.ts (line ~45)
GOAL:        Fix the race condition in createUser that causes duplicate email errors
             under concurrent requests even though we check for existing email first.
CONTEXT:     We use Prisma with PostgreSQL. The check-then-insert is not atomic.
CONSTRAINTS: Do not change the function signature. No new packages.
OUTPUT:      Diff — show only the fix + surrounding context
```

---

### Example 5 — Writing tests

```
FILE:        tests/auth/tokenService.test.ts (create)
GOAL:        Write unit tests for tokenService.ts covering:
             1. createToken returns valid access + refresh tokens
             2. validateToken returns payload for valid token
             3. validateToken throws AppError(401) for expired token
             4. revokeAllTokens deletes all Redis keys for the user
CONTEXT:     Using Vitest. Redis is mocked with vi.mock('../../src/db/redis').
CONSTRAINTS: Use Arrange/Act/Assert pattern. No real Redis or DB calls.
             Mock setup in beforeEach. clearAllMocks in afterEach.
OUTPUT:      Full test file
```

---

## Common Mistakes to Avoid in Prompts

| Mistake | Better Way |
|---|---|
| "Fix the auth service" | "Fix the race condition in createUser at src/services/userService.ts line ~45" |
| "Make it better" | "Reduce the cyclomatic complexity of validateToken — target: under 5 branches" |
| "Add tests" | "Add tests for revokeAllTokens: happy path + token-not-found case + Redis-error case" |
| "Review this code" | "Review for security vulnerabilities only — ignore style/formatting issues" |
| No OUTPUT specified | Always specify: diff / full file / bullets / JSON / explanation |
