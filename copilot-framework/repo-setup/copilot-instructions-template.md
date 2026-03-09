# .github/copilot-instructions.md — Repo-Level Copilot Rules
# ════════════════════════════════════════════════════════════════
# HOW TO USE THIS TEMPLATE:
#   1. Copy this file to .github/copilot-instructions.md in your repo
#   2. Fill in every section marked with ▸ EDIT THIS
#   3. Delete all comment blocks (<!-- ... -->)
#   4. Keep under 2,000 tokens — concise beats complete
#
# GitHub Copilot reads this file automatically for every chat
# session in this repository. No manual attachment needed.
# ════════════════════════════════════════════════════════════════

# [PROJECT NAME] — Copilot Instructions

## Tech Stack
<!-- ▸ EDIT THIS: Replace with your actual stack -->
- Runtime: Node.js 20 / TypeScript 5.x
- Frontend: React 18, Tailwind CSS 3, Vite
- Backend: Express 4
- Database: PostgreSQL 15 via Prisma ORM
- Cache: Redis 7
- Testing: Vitest + Testing Library
- Lint/Format: ESLint + Prettier

## Architecture
<!-- ▸ EDIT THIS: Replace with your actual structure -->
- Monorepo: apps/web (frontend), apps/api (backend), apps/workers (jobs)
- Shared code lives in libs/shared — do NOT copy-paste across apps
- All env vars go in .env.example first — never hardcoded
- Database migrations live in prisma/migrations/ — never edit generated files

## Naming Conventions
<!-- ▸ EDIT THIS: Replace with your actual conventions -->
- Files: kebab-case (user-service.ts)
- Components: PascalCase (UserCard.tsx)
- Functions/variables: camelCase
- Constants: UPPER_SNAKE_CASE
- Database tables: snake_case
- API routes: /kebab-case/:id

## Before Writing Any Code
1. Read the relevant skill file (path below) for the task type
2. Check if a similar pattern already exists — do not duplicate
3. Confirm the file is within scope for the current task
4. If touching more than 3 files: list all files, wait for approval

## Required Patterns — Always Apply
<!-- ▸ EDIT THIS: Replace with your actual required patterns -->
- Every API route MUST use auth middleware
- Every async function MUST have try/catch with proper error handling
- Every external API call MUST be wrapped with structured logging
- Every new source file MUST have a corresponding test file

## Forbidden Operations — Never Do These
<!-- ▸ EDIT THIS: Add your org-specific forbidden operations -->
- NEVER use `any` type in TypeScript — use `unknown` and narrow
- NEVER use console.log — use the project logger (src/lib/logger.ts)
- NEVER commit secrets, tokens, or credentials
- NEVER install new packages without user confirmation
- NEVER edit prisma/migrations/ files directly
- NEVER modify files in libs/core/ without explicit instruction

## Skill Files — Read Before Relevant Tasks
<!-- ▸ EDIT THIS: Replace paths with your actual skill file locations -->
- API endpoints:    [your-org-skills-path]/patterns/api-endpoint.md
- React components: [your-org-skills-path]/patterns/react-component.md
- Error handling:   [your-org-skills-path]/standards/error-handling.md
- Security:         [your-org-skills-path]/standards/security.md
- Testing:          [your-org-skills-path]/standards/testing.md
- Output format:    ~/.copilot-skills/my-output-format.md
- Code style:       ~/.copilot-skills/my-code-style.md

## Output Format
- Concise. No walls of text. Short bullets and headers.
- Code: show changed lines + 3 lines context only (not full file).
- Done: say "DONE: [one line]" when a task is complete.
- Errors: format as PROBLEM / CAUSE / FIX.
- Plans: numbered steps, flag risky steps with ⚠.

## Testing Standards
- Unit tests: pure functions and services in isolation
- Integration tests: API routes with real test database — no DB mocks
- Minimum per function: happy path + 2 error cases
- Test files mirror source: src/auth/token.ts → tests/auth/token.test.ts
