# CLAUDE.md — apps/api (Backend)
# ════════════════════════════════════════════════════════════════

## Stack (this app only)
- Node.js 20 + TypeScript 5
- Express 4 (or Fastify — update if using Fastify)
- Prisma ORM for all database access
- Zod for request validation
- JWT for authentication

## Route Structure
src/
  routes/          ← Route definitions only (no business logic)
  controllers/     ← Request/response handling
  services/        ← Business logic (pure functions where possible)
  middleware/      ← Auth, validation, error handling
  lib/             ← Shared utilities (logger, redis, prisma client)

## Every New API Route MUST
1. Use authMiddleware (src/middleware/auth.ts) — no exceptions for authenticated routes
2. Validate request body/params with Zod schema
3. Call a service function — no business logic in controllers
4. Return responses using the response helper (src/lib/response.ts)
5. Have a corresponding integration test

## Request Validation Pattern
- Define Zod schema in src/schemas/<resource>.schema.ts
- Use validateRequest middleware (src/middleware/validate.ts)
- NEVER trust req.body directly — always use validated schema output

## Error Handling
- All errors go through the central error handler (src/middleware/error.ts)
- Use AppError class for expected errors (src/lib/errors.ts)
- NEVER throw plain Error objects in services — use AppError with status code
- 4xx = client errors, 5xx = server errors — be precise

## Database Rules
- ALL database queries go through Prisma — no raw SQL unless documented
- Wrap multi-step operations in Prisma transactions ($transaction)
- Never expose Prisma model types directly in API responses — use DTOs
- Paginate all list endpoints (default: limit=20, max=100)

## Logging
- Use src/lib/logger.ts (Winston) — NEVER console.log
- Log at: request received, service called, external API called, error occurred
- NEVER log passwords, tokens, PII, or full request bodies in production

## Skill Files to Read
Before creating an endpoint: .claude/skills/patterns/api-endpoint.md
Before writing a service: .claude/skills/standards/error-handling.md
Before auth changes: .claude/skills/standards/security.md
Before DB queries: .claude/skills/patterns/db-query.md
