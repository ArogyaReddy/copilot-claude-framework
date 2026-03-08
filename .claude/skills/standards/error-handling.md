# Skill: Error Handling Standards
# ════════════════════════════════════════════════════════════════

## The AppError Class (already in src/lib/errors.ts)
```typescript
// Use this — do NOT throw plain Error objects
throw new AppError(404, 'User not found');
throw new AppError(409, 'Email already in use');
throw new AppError(422, 'Invalid input: email is required');
throw new AppError(500, 'Failed to send email notification');
```

## Error Propagation Rules
1. Services throw AppError — always with HTTP status code
2. Controllers NEVER catch errors — they use try/catch and call next(error)
3. The central error handler (src/middleware/error.ts) formats all responses
4. NEVER send error details to the client in production (use logger instead)

## What to Log vs What to Return
```typescript
// In a service:
try {
  const result = await externalApi.call();
  return result;
} catch (error) {
  // Log the full error internally (includes stack, context)
  logger.error('External API call failed', { error, context: { userId } });
  // Return a safe, generic message to the client
  throw new AppError(502, 'External service unavailable. Please try again.');
}
```

## Async Functions
Every async function that can fail MUST be wrapped:
```typescript
// ✓ Correct
export const doThing = async (id: string) => {
  try {
    const result = await prisma.user.findUniqueOrThrow({ where: { id } });
    return result;
  } catch (error) {
    if (error.code === 'P2025') throw new AppError(404, 'User not found');
    throw new AppError(500, 'Database error');
  }
};

// ✗ Wrong — unhandled rejection
export const doThing = async (id: string) => {
  return await prisma.user.findUniqueOrThrow({ where: { id } });
};
```

## Prisma Error Codes (Most Common)
| Code | Meaning | Throw |
|---|---|---|
| P2025 | Record not found | AppError(404) |
| P2002 | Unique constraint violation | AppError(409) |
| P2003 | Foreign key constraint | AppError(422) |
| P2016 | Query interpretation error | AppError(400) |
