# My Personal Coding Style
# ════════════════════════════════════════════════════════════════
# Read this before writing or reviewing any code.
# These are MY preferences — follow them in every file you touch.
# ════════════════════════════════════════════════════════════════

## The Core Philosophy

> Readable code beats clever code. Every time.
> The next person reading this code might be me at 2am.
> Make it obvious.

---

## Function Design

- One function = one job. If you need "and" to describe it, split it.
- Maximum function length: ~30 lines. Longer = split it.
- Pure functions wherever possible — same input always gives same output.
- No side effects hidden inside functions that look pure.

```typescript
// ✓ Good — one job, pure, obvious
const formatUserName = (first: string, last: string): string =>
  `${first.trim()} ${last.trim()}`;

// ✗ Bad — does two jobs, has hidden side effect
const formatAndSaveUserName = (user: User): string => {
  const name = `${user.first} ${user.last}`;
  db.save(user.id, { name });  // side effect buried in "format" function
  return name;
};
```

---

## Naming

- Be explicit. `getUserById` not `getUser`, `fetchUser`, or `user`.
- No abbreviations except: id, url, api, db, err, req, res, ctx, cfg.
- Booleans: prefix with `is`, `has`, `can`, `should` — e.g. `isActive`, `hasPermission`.
- Functions: verb + noun — `createToken`, `validateEmail`, `sendResetEmail`.
- Constants: UPPER_SNAKE_CASE — `MAX_RETRY_COUNT`, `TOKEN_EXPIRY_SECONDS`.
- No single-letter variables except loop indexes `i`, `j`, `k`.

```typescript
// ✓ Good
const isEmailVerified = user.emailVerifiedAt !== null;
const MAX_LOGIN_ATTEMPTS = 5;
const sendPasswordResetEmail = async (email: string): Promise<void> => {};

// ✗ Bad
const flag = user.emailVerifiedAt !== null;  // what flag?
const MAX = 5;                               // max what?
const send = async (e: string) => {};       // send what?
```

---

## TypeScript Rules

- NEVER use `any`. Use `unknown` and narrow it.
- Define types/interfaces before the functions that use them.
- Prefer `interface` for objects, `type` for unions and primitives.
- Use `readonly` for properties that should not change after creation.
- Use `as const` for literal objects that won't change.
- Return types: always explicit on exported functions.

```typescript
// ✓ Good
interface CreateUserInput {
  readonly email: string;
  readonly name: string;
  readonly role: 'admin' | 'user';
}

const createUser = async (input: CreateUserInput): Promise<User> => { ... };

// ✗ Bad
const createUser = async (input: any) => { ... };
```

---

## Error Handling

- Every async function that can fail: wrapped in try/catch.
- NEVER swallow errors silently.
- NEVER log and rethrow — do one or the other.
- Throw `AppError` (with HTTP status code), not plain `Error`.
- Log the full error internally. Return a safe generic message externally.

```typescript
// ✓ Good
export const getUserById = async (id: string): Promise<User> => {
  try {
    const user = await prisma.user.findUniqueOrThrow({ where: { id } });
    return user;
  } catch (error) {
    if (error.code === 'P2025') throw new AppError(404, 'User not found');
    logger.error('getUserById failed', { error, id });
    throw new AppError(500, 'Failed to retrieve user');
  }
};

// ✗ Bad — swallows error, returns undefined silently
export const getUserById = async (id: string) => {
  try {
    return await prisma.user.findUniqueOrThrow({ where: { id } });
  } catch (e) {
    return undefined;
  }
};
```

---

## Comments

Write comments to explain WHY, not WHAT. The code shows what. Comments explain intent.

```typescript
// ✓ Good — explains why
// Redis TTL must match JWT expiry to avoid orphaned refresh tokens
await redis.setex(key, REFRESH_TOKEN_TTL_SECONDS, token);

// ✗ Bad — explains what (obvious from the code)
// Set the key in Redis with an expiry
await redis.setex(key, REFRESH_TOKEN_TTL_SECONDS, token);
```

No comments needed for:
- Self-documenting function/variable names
- Standard library calls
- Type definitions that speak for themselves

---

## No Magic Numbers

Every literal that has meaning = named constant.

```typescript
// ✓ Good
const ACCESS_TOKEN_TTL_SECONDS  = 15 * 60;     // 15 minutes
const REFRESH_TOKEN_TTL_SECONDS = 7 * 24 * 3600; // 7 days
const MAX_PASSWORD_LENGTH = 128;

// ✗ Bad
await redis.setex(key, 900, token);   // what is 900?
```

---

## File Organization

Each file exports one primary thing. Related helpers can live alongside it.

```
src/auth/
  tokenService.ts      ← exports: createToken, validateToken, revokeToken
  passwordService.ts   ← exports: hashPassword, verifyPassword
  middleware.ts        ← exports: authMiddleware, requireRole
```

No "utils.ts" dumping grounds. If it needs a utils file, it needs a better home.

---

## Testing Requirements

- Every exported function: at minimum 1 test.
- Every branch (if/else): at least one test per branch.
- Every error case: tested explicitly.
- Test file mirrors source: `src/auth/token.ts` → `tests/auth/token.test.ts`
- Tests must be readable — a test is documentation.
