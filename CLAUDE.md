# CLAUDE.md — Global Project Context
# ════════════════════════════════════════════════════════════════
# This file is read by Claude Code at the start of every session.
# Keep it under 3,000 tokens. Be precise. No fluff.
# ════════════════════════════════════════════════════════════════

## Tech Stack
# ▸ EDIT THESE to match your actual stack
- Runtime: Node.js 20 / TypeScript 5.x
- Frontend: React 18, Tailwind CSS 3, Vite
- Backend: Express 4 / Fastify (choose one)
- Database: PostgreSQL 15 via Prisma ORM
- Cache: Redis 7
- Testing: Vitest + Testing Library
- Lint/Format: ESLint + Prettier (configs in root)
- CI: GitHub Actions (.github/workflows/)

## Architecture
- Monorepo: apps/web, apps/api, apps/workers — each has its own CLAUDE.md
- Shared code lives in libs/shared — do NOT copy-paste across apps
- All environment variables go in .env.example first, never hardcoded
- Database migrations live in prisma/migrations/ — never edit generated files

## Naming Conventions
- Files: kebab-case (user-service.ts, not userService.ts)
- Components: PascalCase (UserCard.tsx)
- Functions/variables: camelCase
- Constants: UPPER_SNAKE_CASE
- Database tables: snake_case (user_sessions)
- API routes: /kebab-case/:id

## Before Writing ANY Code
1. Read the relevant skill file from .claude/skills/
2. Check if a similar pattern already exists in the codebase
3. Confirm the file is within the current spec's scope
4. If touching >3 files, use Plan Mode first (Shift+Tab)

## Required Patterns — Always Apply
- Every API route MUST use the auth middleware (see .claude/skills/standards/security.md)
- Every async function MUST use the error wrapper (see .claude/skills/standards/error-handling.md)
- Every external API call MUST be wrapped in a try/catch with structured logging
- Every new file MUST have a corresponding test file

## Forbidden Operations — Never Do These
- NEVER modify files in libs/core/ without explicit instruction
- NEVER use `any` type in TypeScript — use `unknown` and narrow
- NEVER commit secrets, tokens, or credentials
- NEVER use console.log — use the logger (src/lib/logger.ts)
- NEVER install new packages without checking package.json first
- NEVER edit prisma/migrations/ files directly
- NEVER use raw SQL unless Prisma cannot express the query

## Output Format Preferences
- Diffs preferred over full file rewrites when changing <30% of a file
- Always include the file path as a comment at the top of code blocks
- TypeScript types first, implementation second
- Tests alongside implementation (not separate PR)

## Testing Standards
- Unit tests: test pure functions and services in isolation
- Integration tests: test API routes end-to-end with a test database
- Do NOT mock the database in integration tests — use test transactions
- Minimum: test the happy path + 2 error cases per function
- Test files mirror source structure: src/auth/token.ts → tests/auth/token.test.ts

## Module-Level CLAUDE.md Files
Each app has its own CLAUDE.md with app-specific rules:
- apps/web/CLAUDE.md — React/UI conventions
- apps/api/CLAUDE.md — API/route conventions
- apps/workers/CLAUDE.md — Background job conventions
- libs/shared/CLAUDE.md — Shared library contracts
