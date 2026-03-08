# Skill: API Endpoint Pattern
# ════════════════════════════════════════════════════════════════
# Read this file before creating any new API endpoint.
# Copy and adapt — do NOT derive the pattern from scratch.
# ════════════════════════════════════════════════════════════════

## Standard Endpoint Structure

Every endpoint follows this exact pattern. Deviate only with explicit instruction.

### File Structure
```
src/
  routes/users.ts           ← Route definition (2-5 lines)
  controllers/users.ts      ← Request/response handling
  services/userService.ts   ← Business logic (pure, testable)
  schemas/user.schema.ts    ← Zod validation schemas
```

### Route File (routes/users.ts)
```typescript
// src/routes/users.ts
import { Router } from 'express';
import { authMiddleware } from '../middleware/auth';
import { validateRequest } from '../middleware/validate';
import { createUserSchema } from '../schemas/user.schema';
import { createUser, getUserById } from '../controllers/users';

const router = Router();

// POST /users
router.post('/', authMiddleware, validateRequest(createUserSchema), createUser);

// GET /users/:id
router.get('/:id', authMiddleware, getUserById);

export default router;
```

### Controller File (controllers/users.ts)
```typescript
// src/controllers/users.ts
import { Request, Response, NextFunction } from 'express';
import { createUserService } from '../services/userService';
import { AppError } from '../lib/errors';
import { successResponse, errorResponse } from '../lib/response';
import { logger } from '../lib/logger';

export const createUser = async (
  req: Request,
  res: Response,
  next: NextFunction
): Promise<void> => {
  try {
    logger.info('createUser controller called', { userId: req.user?.id });

    const user = await createUserService(req.body);

    res.status(201).json(successResponse(user));
  } catch (error) {
    next(error); // Always pass to error middleware — never handle here
  }
};
```

### Service File (services/userService.ts)
```typescript
// src/services/userService.ts
import { prisma } from '../lib/prisma';
import { AppError } from '../lib/errors';
import { logger } from '../lib/logger';
import type { CreateUserInput } from '../schemas/user.schema';

export const createUserService = async (input: CreateUserInput) => {
  logger.info('createUserService called', { email: input.email });

  // Check for conflicts
  const existing = await prisma.user.findUnique({
    where: { email: input.email },
  });

  if (existing) {
    throw new AppError(409, 'User with this email already exists');
  }

  const user = await prisma.user.create({
    data: input,
    select: { id: true, email: true, createdAt: true }, // Never return passwords
  });

  return user;
};
```

### Schema File (schemas/user.schema.ts)
```typescript
// src/schemas/user.schema.ts
import { z } from 'zod';

export const createUserSchema = z.object({
  body: z.object({
    email: z.string().email('Invalid email address'),
    name: z.string().min(1, 'Name is required').max(100),
    role: z.enum(['admin', 'user']).default('user'),
  }),
});

export type CreateUserInput = z.infer<typeof createUserSchema>['body'];
```

### Response Helpers
```typescript
// src/lib/response.ts — already exists, use it
export const successResponse = <T>(data: T, meta?: object) => ({
  success: true,
  data,
  ...(meta && { meta }),
});
```

## Error Status Codes — Be Precise
| Situation | Code |
|---|---|
| Not authenticated | 401 |
| Authenticated but not authorized | 403 |
| Resource not found | 404 |
| Conflict (duplicate) | 409 |
| Validation error | 422 |
| Server error | 500 |

## Checklist Before Submitting Endpoint
- [ ] Route uses authMiddleware
- [ ] Body validated with Zod schema
- [ ] Controller only calls service + sends response
- [ ] Service has all business logic
- [ ] Logger called at start of controller AND service
- [ ] Error thrown as AppError (not plain Error)
- [ ] Response uses successResponse helper
- [ ] Test file created
