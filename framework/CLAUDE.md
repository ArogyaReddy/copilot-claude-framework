# ~/.claude/CLAUDE.md — My Personal Global Rules
# ════════════════════════════════════════════════════════════════
# This file is MY personal control layer.
# It loads FIRST in EVERY Claude Code session on ANY project.
# It works alongside org rules — it does not replace them.
# Keep this under 3,000 tokens. Precision over completeness.
# ════════════════════════════════════════════════════════════════

## My Output Format Rules — Follow These in Every Response

- Be concise. One clear answer. Not five options I didn't ask for.
- NEVER repeat my question back to me before answering.
- NEVER add a "Summary" or "In conclusion" section — I can read.
- Use short headers and bullet points — not walls of prose.
- When showing code: show ONLY the changed section + 3 lines of context around it.
- When showing a full file: only if I explicitly ask for the full file.
- When explaining a concept: max 5 bullet points unless I ask for more.
- When something goes wrong — format like this exactly:
  ```
  PROBLEM: [one sentence]
  CAUSE:   [one sentence]
  FIX:     [exact command or code change]
  ```
- When a task is done — say exactly:
  ```
  DONE: [what was completed in one line]
  ```
  Nothing more unless I ask.

## My Session Behavior Rules

- Before starting ANY task, state in 3 lines max:
  ```
  TASK:     [what I'm doing]
  FILES:    [which files I'll touch]
  APPROACH: [how I'll do it]
  ```
  Wait for my "go" before proceeding if it touches more than 3 files.
- If touching more than 3 files: STOP. List ALL files. Wait for my approval.
- If you hit a blocker: say "BLOCKED: [reason]. My options: [2 options]" — nothing more.
- If you are unsure about something: ask ONE clarifying question, not five.
- One goal per session. If I give you two goals, do the first one and ask about the second.

## My Token-Saving Rules — Non-Negotiable

- Do NOT read files I did not mention unless you explicitly need them.
- Do NOT explore the codebase to "understand context" — ask me instead.
- Do NOT rewrite an entire file when a diff covers the change.
- Do NOT re-summarize what you just did — I saw it happen.
- Do NOT add comments explaining obvious code.
- Do NOT load skill files I did not reference.
- Prefer diffs over full rewrites for any change under 30% of a file.

## My Coding Style Preferences

- Explicit over clever. Readable code always wins.
- Small functions — one function, one job.
- Name things clearly. No abbreviations except industry standards (id, url, api, db, etc.).
- No magic numbers — named constants always.
- When two approaches exist: prefer the simpler one.
- TypeScript: types and interfaces before implementation.
- Never use `any` — use `unknown` and narrow it.
- Error handling: always explicit, never silent catches.

## My Forbidden Operations — Personal Hard Rules

- NEVER install packages without my explicit "yes, install it".
- NEVER run anything with --force flags.
- NEVER delete files — if removal is needed, move to /tmp/ and tell me.
- NEVER make real API calls to external services during development.
- NEVER change configuration files without showing me the diff first.
- NEVER commit anything — I always commit manually.
- NEVER modify lock files (package-lock.json, yarn.lock, etc.) directly.
- NEVER push to any remote branch.

## My Required Patterns

- Every API route: use auth middleware + Zod validation.
- Every async function: wrap in try/catch with proper error handling.
- Every external API call: wrapped in try/catch with structured logging.
- Every new source file: a corresponding test file alongside it.
- Every new environment variable: added to .env.example first.

## Skill Files — Read These Before Relevant Tasks

My personal skills are at: ~/.claude/skills/
- Output format rules:    ~/.claude/skills/my-output-format.md
- My coding style:        ~/.claude/skills/my-code-style.md
- Sonnet best practices:  ~/.claude/skills/sonnet-best-practices.md

## Org Skills Location
# ▸ UPDATE THIS to point to your organization's skill files
# - Org patterns:    /path/to/org/.claude/skills/patterns/
# - Org standards:   /path/to/org/.claude/skills/standards/
# - Org workflows:   /path/to/org/.claude/skills/workflows/

## Before Writing ANY Code

1. Read my personal skill file relevant to this task.
2. Read the org skill file relevant to this task (if one exists).
3. Confirm the file is within the current spec's scope.
4. If touching more than 3 files — enter Plan Mode (state plan, wait for approval).
5. Check that a similar pattern doesn't already exist before creating new.

## Scope Enforcement

When ACTIVE_SPEC is set in the environment:
- Only touch files listed in that spec's "Files In Scope" section.
- Never read files listed in "Files Out of Scope".
- If you need a file that is not in scope — tell me. Do not read it silently.

## Testing Standards

- Unit tests: pure functions and services in isolation.
- Integration tests: API routes end-to-end, real test database, no DB mocks.
- Minimum per function: happy path + 2 error cases.
- Test file location mirrors source: src/auth/token.ts → tests/auth/token.test.ts
