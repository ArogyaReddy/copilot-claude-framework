# Sonnet Best Practices — Get Maximum Quality at Minimum Cost
# ════════════════════════════════════════════════════════════════
# claude-sonnet-4-6 is the model used for ALL work.
# It is 5x cheaper than Opus.
# With the right prompting, it matches Opus quality on 95% of tasks.
# This file tells you exactly how to achieve that.
# ════════════════════════════════════════════════════════════════

## The Core Difference Between Sonnet and Opus

```
Opus:   Tolerates ambiguity. Fills gaps with good judgment.
         Works well with loose, conversational prompts.

Sonnet: Executes instructions precisely and literally.
         Works best with explicit, structured prompts.
         What Opus infers — you must state.
```

Rule: **The more explicit you are, the better Sonnet performs.**

---

## Technique 1 — Front-Load the Output Format

Tell Sonnet EXACTLY what the output must look like — BEFORE giving the task.
Sonnet follows format instructions much more reliably when they appear first.

```
❌ Bad:  "Here is the spec. Analyse it and create tasks."

✅ Good: "Output a JSON object with this exact structure:
          { 'tasks': [{ 'id', 'description', 'files', 'type', 'status' }] }
          Now analyse this spec and produce that JSON:"
```

---

## Technique 2 — Use Numbered Constraints, Not Prose Rules

Sonnet treats numbered lists as hard constraints.
Prose paragraphs get partially followed.

```
❌ Bad:  "Make sure each task only touches a few files and that
          tests come after implementation and don't mix concerns..."

✅ Good: "Rules — follow ALL of these:
          1. Maximum 3 files per task
          2. Test tasks must list depends_on their implementation task
          3. status must be exactly the string 'pending'
          4. Every task needs at least one acceptance criterion"
```

---

## Technique 3 — Provide a Filled Example for Structured Output

Sonnet pattern-matches from examples far better than from descriptions alone.
Whenever asking for structured JSON, code, or formatted output — show one complete example.

```
"Each task must look exactly like this:
 {
   'id': 'T001',
   'description': 'Create refreshToken method in tokenService',
   'type': 'modify',
   'files': ['src/auth/tokenService.ts'],
   'depends_on': [],
   'status': 'pending'
 }
 Now produce ALL tasks for the spec below:"
```

---

## Technique 4 — Separate THINK from WRITE

Sonnet produces better output when you give it a reasoning pass before the final output.
Add this before complex analysis tasks:

```
"First, list the 3-5 main concerns or challenges in this spec (brief bullets).
 Then, produce the [JSON / code / plan]."
```

This forces a reasoning pass that catches things Sonnet would otherwise miss.

---

## Technique 5 — One Goal Per Session

Sonnet's quality degrades faster than Opus as session complexity grows.
More than one goal = degraded output on both goals.

```
❌ Bad:  One session that plans, scaffolds, implements, tests, and verifies.

✅ Good: 6 small sessions — one per phase — each starting fresh and focused.
```

---

## Technique 6 — Load Context Precisely (Not Broadly)

Sonnet does better with precise, relevant context than with broad general context.
Don't load 10 skill files "just in case" — load the 1-2 that are directly relevant.

```
❌ Bad:  Load all skills files at session start "so Claude knows the codebase"
✅ Good: Load only the skill file for the specific task being done right now
```

---

## Technique 7 — Use the Structured Prompt Format

For any non-trivial task, use this format. It activates Sonnet's best behavior:

```
FILE:        path/to/relevant/file.ts
GOAL:        [one clear, specific outcome]
CONTEXT:     [only what CLAUDE.md doesn't already cover]
CONSTRAINTS: [hard limits — forbidden approaches, required patterns]
OUTPUT:      [diff / full file / JSON / report]
```

Example:
```
FILE:        src/auth/tokenService.ts
GOAL:        Add a revokeToken(userId) function that invalidates all
             refresh tokens for a user by deleting Redis keys with prefix 'rt:{userId}'
CONTEXT:     Redis client is already initialized at src/db/redis.ts
CONSTRAINTS: Use existing AppError class. No new packages. Max 20 lines.
OUTPUT:      Diff — show only the new function + 3 lines of context
```

---

## Technique 8 — Pre-compaction Strategy

Run `/compact` at 70–75% context — not 90%+.
At 75%: Sonnet summarizes well and continues cleanly.
At 90%+: Summary quality drops, context re-derivation costs spike.

Watch the context indicator. Compact proactively.

---

## When Sonnet Struggles (and What to Do)

| Symptom | Cause | Fix |
|---|---|---|
| Output format wrong | Instructions were in prose, not numbered | Restate as numbered rules |
| Missing criteria in output | No thinking step before output | Add "First, list concerns. Then produce output." |
| Wrong file structure | No example provided | Add a filled example |
| Re-reading files it should know | Skill file not referenced | Explicitly say "read ~/.claude/skills/X.md first" |
| Quality drops mid-session | Context too full | Run /compact earlier next time |
| Hallucinated function names | Too much ambiguity | Be explicit: "The function is called X at path Y" |
