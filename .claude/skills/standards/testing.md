# Skill: Testing Standards
# ════════════════════════════════════════════════════════════════

## Test Structure
```typescript
// tests/auth/tokenService.test.ts
import { describe, it, expect, beforeEach, vi } from 'vitest';
import { createTokens, refreshTokens } from '../../src/auth/tokenService';
import { redis } from '../../src/lib/redis';

vi.mock('../../src/lib/redis');  // Mock external dependencies at module level

describe('tokenService', () => {
  beforeEach(() => {
    vi.clearAllMocks();  // Clean state between tests
  });

  describe('createTokens', () => {
    it('returns access and refresh tokens for valid userId', async () => {
      // Arrange
      const userId = 'user-123';
      // Act
      const tokens = await createTokens(userId);
      // Assert
      expect(tokens.accessToken).toBeDefined();
      expect(tokens.refreshToken).toBeDefined();
      expect(tokens.expiresIn).toBe(900); // 15 minutes
    });

    it('throws AppError 400 when userId is empty', async () => {
      await expect(createTokens('')).rejects.toMatchObject({
        statusCode: 400,
      });
    });

    it('stores refresh token in Redis with TTL', async () => {
      await createTokens('user-123');
      expect(redis.setex).toHaveBeenCalledWith(
        expect.stringContaining('user-123'),
        604800, // 7 days
        expect.any(String)
      );
    });
  });
});
```

## Integration Test Pattern (API Routes)
```typescript
// tests/routes/auth.integration.test.ts
import { describe, it, expect, beforeAll, afterAll } from 'vitest';
import request from 'supertest';
import { app } from '../../src/app';
import { prisma } from '../../src/lib/prisma';

// Use real DB with transactions (no mocks)
describe('POST /auth/refresh', () => {
  beforeAll(async () => {
    await prisma.$connect();
  });

  afterAll(async () => {
    await prisma.$disconnect();
  });

  it('returns new tokens when refresh token is valid', async () => {
    const response = await request(app)
      .post('/auth/refresh')
      .send({ refreshToken: 'valid-token-from-test-setup' })
      .expect(200);

    expect(response.body.data.accessToken).toBeDefined();
  });

  it('returns 401 when refresh token is expired', async () => {
    await request(app)
      .post('/auth/refresh')
      .send({ refreshToken: 'expired-token' })
      .expect(401);
  });
});
```

## Rules
- Unit tests: mock external deps (DB, Redis, APIs), test logic in isolation
- Integration tests: use real DB via transactions — no mocking the database
- Every test: Arrange → Act → Assert (one assertion group per it() block)
- Never test implementation details — test observable behavior
- File mirrors source: src/auth/token.ts → tests/auth/token.test.ts
- Minimum per function: happy path + at least 2 error/edge cases

## What to Test vs What to Skip
| Test | Reason |
|---|---|
| Service functions | Core business logic |
| API route → response | Integration behavior |
| Error cases and 4xx codes | Prevents regressions |
| Third-party library internals | Not our code |
| Framework boilerplate | Already tested by framework |
| Private/internal helpers | Test via public interface |
