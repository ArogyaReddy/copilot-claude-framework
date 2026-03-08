# Sonnet-Only Prompting Guide
# ════════════════════════════════════════════════════════════════
# Your org uses Sonnet for ALL phases.
# Sonnet is excellent — with the right prompting it matches Opus
# quality on structured, well-scoped tasks.
# This file tells you exactly how to compensate.
# ════════════════════════════════════════════════════════════════

## The Core Principle

Opus tolerates ambiguity and fills gaps with good judgment.
Sonnet executes instructions precisely and literally.

This means: **what Opus infers, you must state explicitly.**
A well-structured spec + prompt makes Sonnet as capable as Opus
for 95% of engineering tasks — at 5x lower cost.

---

## The 5 Sonnet Compensation Techniques

### 1. Front-load the output format
Tell Sonnet exactly what the output must look like — BEFORE the task.
Sonnet follows format instructions more reliably when they appear first.

```
BAD:  "Here is the spec. Analyse it and create tasks."
GOOD: "Output a JSON object with this exact structure: { tasks: [...] }
       Each task must have: id, description, files, type, status.
       Now analyse this spec and produce that JSON:"
```

### 2. Use numbered constraints instead of prose rules
Sonnet respects numbered lists as hard constraints.
Prose paragraphs get summarised and partially followed.

```
BAD:  "Make sure each task only touches a few files and that tests
       come after implementation and don't mix concerns..."

GOOD: "Rules — follow all of these exactly:
       1. Maximum 3 files per task
       2. Test tasks must depend_on their implementation task
       3. One acceptance criterion per task minimum
       4. status must be exactly the string 'pending'"
```

### 3. Give a filled example when asking for structured output
Sonnet pattern-matches much better with a concrete example.
For Phase 1 (spec parse), the workflow already includes this.
For your own prompts, always provide one complete example entry.

```
"Each task must look exactly like this example:
 {
   'id': 'T001',
   'description': 'Create refreshToken method in tokenService',
   'type': 'modify',
   'files': ['src/auth/tokenService.ts'],
   'depends_on': [],
   'status': 'pending'
 }
 Now produce all tasks for the spec below:"
```

### 4. Separate THINK from WRITE
Sonnet performs better when you give it a thinking step before output.
Add this before any complex spec analysis:

```
"First, list the main concerns in this spec (3-5 bullet points).
 Then, produce the JSON task list."
```

This forces a reasoning pass before the structured output,
reducing missed criteria and wrong task boundaries.

### 5. Keep each session single-purpose
Sonnet's quality drops faster than Opus as session complexity grows.
More than one goal per session = degraded output on both goals.

```
One session = one phase = one clear output artifact.
Never combine: "implement AND write tests in the same session."
```

---

## Sonnet-Optimised Prompt Templates

### For Phase 1 (Spec Parse) — use the workflow orchestrator
The workflow.py already has the Sonnet-tuned system prompt.
Don't run Phase 1 manually — always use:
```bash
python3 .claude/workflow.py --spec specs/your-feature.md
```

### For a manual implementation session
```
SKILL: Read .claude/skills/patterns/api-endpoint.md before writing any code.

FILE: src/routes/auth.ts, src/controllers/auth.ts, src/services/authService.ts
GOAL: Add POST /auth/refresh endpoint that accepts { refreshToken } and returns { accessToken, refreshToken, expiresIn }
CONSTRAINTS:
  1. Follow the pattern in .claude/skills/patterns/api-endpoint.md exactly
  2. Use authMiddleware from src/middleware/auth.ts
  3. Validate input with Zod schema in src/schemas/auth.schema.ts
  4. Throw AppError (not plain Error) for all error cases
  5. Do not modify any files outside the FILE list above
OUTPUT: One code block per file, with the file path as a comment on line 1
```

### For a manual debugging session
```
FILE: src/auth/tokenService.ts
BUG: refreshToken returns 401 even with a valid, non-expired token
OBSERVED: Token is stored in Redis. Redis GET returns the value. Comparison fails.
SUSPECTED: Hash comparison using !== instead of crypto.timingSafeEqual
CONSTRAINTS:
  1. Do not change the token storage format
  2. Do not modify any file except tokenService.ts
  3. Fix only the comparison logic — no scope creep
OUTPUT: Diff of changed lines only
```

### For a manual test generation session
```
FILE: tests/auth/tokenService.test.ts (CREATE)
GOAL: Write tests for src/auth/tokenService.ts that verify these acceptance criteria:
  1. Refresh tokens are single-use
  2. Expired refresh tokens return 401
  3. Valid refresh returns new access + refresh token pair
PATTERN: Follow .claude/skills/standards/testing.md exactly
CONSTRAINTS:
  1. Use Vitest + vi.mock()
  2. Mock Redis — do not hit real Redis in unit tests
  3. Minimum: happy path + 2 error cases per criterion
OUTPUT: Complete test file
```

---

## What Sonnet Does Equally Well as Opus

For these tasks, you will not notice any quality difference:

- Implementing a well-defined spec with clear acceptance criteria
- Following explicit patterns from skill files
- Writing tests for known interfaces
- Scaffolding file structures from a task list
- Debugging with a specific file and suspected cause
- Refactoring within a defined scope

## Where to Add Extra Precision for Sonnet

Spend 2-3 extra minutes making these more explicit:

| Phase | What to add |
|---|---|
| Spec writing | Number every acceptance criterion; list exact file paths |
| Task planning | Use the workflow.py — the prompt is already tuned |
| Implementation prompts | Always reference the skill file; number your constraints |
| Test generation | List each acceptance criterion explicitly in the prompt |
| Verification | Give Sonnet the acceptance criteria as a numbered checklist to tick off |

---

## The Bottom Line

Sonnet at full precision = Opus at medium ambiguity.
Your specs, CLAUDE.md files, skill files, and structured prompts
are the precision layer. Invest in those and Sonnet delivers the same results.
