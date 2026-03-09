# Copilot Prompt Template
# ════════════════════════════════════════════════════════════════
# HOW TO USE:
#   Copy the template below into Copilot chat.
#   Fill in each section. Delete sections you don't need.
#   Attach relevant #file: references.
# ════════════════════════════════════════════════════════════════

## The Template

```
CONTEXT: [What already exists — what files, what state, what problem]
GOAL:    [What should be TRUE after you're done — one sentence]
FILES:   [#file: list — the files Copilot should read and/or touch]
CONSTRAINTS:
  1. [hard rule — must obey]
  2. [hard rule — must obey]
  3. [hard rule — must obey]
OUTPUT:  [What the response should look like — code only? diff? explanation?]
```

---

## 5 Filled Examples

### Example 1 — Add a Function to an Existing File

```
CONTEXT: #file:src/utils/date.ts — utility module with 3 existing date helpers.
GOAL:    Add a `formatRelativeDate(date: Date): string` function that returns
         "today", "yesterday", or "N days ago".
FILES:   #file:src/utils/date.ts
CONSTRAINTS:
  1. Keep existing functions unchanged.
  2. Return type must be string — no null or undefined.
  3. Use the existing `isToday()` helper already in the file.
OUTPUT:  Show only the new function + its JSDoc. Show file path as comment on line 1.
```

---

### Example 2 — Create a New API Endpoint

```
CONTEXT: Express API. Auth middleware in #file:src/middleware/auth.ts.
         User service in #file:src/services/userService.ts.
GOAL:    Create POST /api/users/:id/deactivate endpoint.
FILES:   #file:src/middleware/auth.ts
         #file:src/services/userService.ts
         #file:src/routes/users.ts
CONSTRAINTS:
  1. Require JWT auth via existing requireAuth middleware.
  2. Only admins can deactivate (user.role === "admin").
  3. Return { success: true } or { success: false, error: string }.
  4. Do NOT modify auth.ts or userService.ts.
OUTPUT:  Show only the new route handler code to add to users.ts.
```

---

### Example 3 — Explain a Code Flow

```
CONTEXT: I need to understand how a user login flows through the system.
GOAL:    Explain the full request flow from HTTP request to response.
FILES:   #file:src/routes/auth.ts
         #file:src/services/authService.ts
         #file:src/middleware/auth.ts
CONSTRAINTS:
  1. Focus on the happy path first.
  2. Note any places where tokens are created or validated.
OUTPUT:
  FLOW: [numbered list of steps]
  TOKENS: [where they're created/validated]
  RISKS: [any fragile or unclear parts]
```

---

### Example 4 — Fix a Bug

```
CONTEXT: Users report login fails with "Invalid token" even with valid credentials.
GOAL:    Find and fix the root cause.
FILES:   #file:src/services/authService.ts
         #file:src/utils/tokenUtils.ts
CONSTRAINTS:
  1. Do NOT change the public API of either function.
  2. Fix only the bug — don't refactor unrelated code.
OUTPUT:
  PROBLEM: [one sentence]
  CAUSE:   [one sentence]
  FIX:     [code change — show file path on line 1]
```

---

### Example 5 — Write Tests

```
CONTEXT: New function `calculateDiscount()` added to #file:src/utils/pricing.ts.
GOAL:    Write unit tests covering all edge cases.
FILES:   #file:src/utils/pricing.ts
CONSTRAINTS:
  1. Use Vitest (already configured in project).
  2. One assertion per test.
  3. Test name format: "should [behavior] when [condition]".
  4. Cover: normal discount, 0% discount, 100% discount, negative input.
OUTPUT:  Full test file content. File path comment on line 1.
```

---

## When to Skip the Template

Use the full template when:
- Task touches more than one file
- Task has multiple constraints
- You want consistent, predictable output

Use plain English when:
- It's a simple "explain this code" question
- You're having a back-and-forth conversation about approach
- You're asking a yes/no architectural question
