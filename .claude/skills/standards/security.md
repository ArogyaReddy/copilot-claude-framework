# Skill: Security Standards
# ════════════════════════════════════════════════════════════════

## Authentication Middleware (already in src/middleware/auth.ts)
```typescript
// Every authenticated route MUST include this:
router.get('/protected', authMiddleware, handler);

// authMiddleware does:
// 1. Extracts Bearer token from Authorization header
// 2. Verifies JWT signature
// 3. Attaches req.user = { id, email, role }
// 4. Throws 401 if token missing or invalid
```

## Authorization — Role Checking
```typescript
// In controller or service — after authMiddleware runs
if (req.user.role !== 'admin') {
  throw new AppError(403, 'Admin role required');
}

// Or use the requireRole middleware:
router.delete('/users/:id', authMiddleware, requireRole('admin'), deleteUser);
```

## Input Validation (Mandatory on All Endpoints)
```typescript
// NEVER trust req.body directly
// ALWAYS validate with Zod BEFORE passing to service
router.post('/users', authMiddleware, validateRequest(createUserSchema), createUser);
```

## Sensitive Data Rules
- NEVER log passwords, tokens, credit card numbers, SSNs
- NEVER return password hash in API responses — use Prisma `select` to exclude
- NEVER store secrets in code — use environment variables
- NEVER expose stack traces to the client in production

## SQL Injection Prevention
- Use Prisma parameterized queries ONLY — never string concatenation
- If raw SQL is required, use Prisma.$queryRaw with Prisma.sql template literals

## Rate Limiting
- Already configured globally in src/app.ts (100 req/15min per IP)
- For sensitive endpoints (login, password reset), add per-route limiter:
```typescript
import { strictLimiter } from '../middleware/rateLimit';
router.post('/auth/login', strictLimiter, loginHandler); // 5 req/15min
```

## CORS
- Already configured in src/app.ts
- Do NOT override CORS per-route without security review

## Security Checklist for New Endpoints
- [ ] authMiddleware applied (unless intentionally public)
- [ ] Request body validated with Zod schema
- [ ] Role checked if admin-only
- [ ] No sensitive data in logs or response
- [ ] Rate limiter applied for auth/sensitive operations
