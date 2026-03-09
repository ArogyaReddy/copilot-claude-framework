# My Code Style Rules — Copilot Version
# ════════════════════════════════════════════════════════════════
# HOW TO USE THIS FILE:
#   Attach at the start of any coding task in Copilot chat:
#     Type #file: and select this file.
#   Or include in .github/copilot-instructions.md for the repo.
# ════════════════════════════════════════════════════════════════

## Apply These Code Style Rules for This Entire Chat

### Core Principle
One function, one job. If I need to scroll to see an entire function,
it's too long. Split it.

---

### Naming — Always Explicit
- Variables: describe what it contains → `userAuthToken`, not `token`
- Functions: describe what it DOES → `fetchUserById`, not `getUser`
- Booleans: phrase as questions → `isLoading`, `hasError`, `canSubmit`
- Constants: SCREAMING_SNAKE_CASE → `MAX_RETRY_COUNT`
- No single-letter variables except loop counters (`i`, `j`)

---

### TypeScript (Primary Language)
- All function parameters and return types must be typed — no implicit `any`
- Types and interfaces go in a separate `types.ts` in the same folder
- Prefer `interface` for object shapes; `type` for unions and mapped types
- `const` always; `let` when value must change; never `var`
- Avoid type assertions (`as`) — fix the root type instead
- Exported functions must have JSDoc — one line minimum
- Never `// eslint-disable` without explaining why above the line

---

### Functions
- Max 20 lines per function body (excluding comments)
- Early returns over nested `if`s:
  ```ts
  // BAD
  function process(user) {
    if (user) {
      if (user.active) {
        return doWork(user);
      }
    }
  }
  // GOOD
  function process(user) {
    if (!user) return;
    if (!user.active) return;
    return doWork(user);
  }
  ```
- No more than 3 parameters; if more needed, pass an options object
- Pure functions preferred — no hidden side effects

---

### Error Handling
- Never swallow errors silently:
  ```ts
  // BAD
  try { await doThing(); } catch (_) {}
  // GOOD
  try { await doThing(); } catch (err) { logger.error('doThing failed', err); throw err; }
  ```
- Custom error types for domain errors (e.g., `AuthError`, `NotFoundError`)
- User-facing error messages must go through translation layer — no hardcoded strings

---

### Async/Await
- `async/await` over raw `.then()` chains — always
- Every `await` inside a try/catch or with explicit `.catch()`
- Never `await` inside a loop — batch with `Promise.all()`

---

### Imports
- Absolute imports over relative where path is deep (>2 levels)
- Group: 1. external packages, 2. internal modules, 3. relative files
- No barrel-file imports that pull in large modules for one function

---

### No Magic Numbers or Strings
```ts
// BAD
if (response.status === 429) { ... }
// GOOD
const HTTP_TOO_MANY_REQUESTS = 429;
if (response.status === HTTP_TOO_MANY_REQUESTS) { ... }
```

---

### Testing (When Writing Tests)
- One assertion per test where possible
- Test behavior, not implementation
- Test name format: `"should [expected behavior] when [condition]"`
- Never test private methods — only public API
- No `setTimeout` or `Date.now()` calls in tests — mock them

---

### What I NEVER Want
- Comments explaining what code obviously does — code should be self-documenting
- Commented-out dead code — delete it
- Console.log left in production code
- Deeply nested callbacks — refactor first
- "Smart" one-liners that require 30 seconds to parse
