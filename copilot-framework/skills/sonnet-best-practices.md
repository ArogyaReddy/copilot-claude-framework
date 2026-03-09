# Sonnet Best Practices — Getting Opus-Level Quality in Copilot
# ════════════════════════════════════════════════════════════════
# HOW TO USE THIS FILE:
#   Attach at the start of any complex task:
#     Type #file: and select this file.
#   This file is a reference for YOU — it reminds you how to
#   write better prompts so Sonnet performs like Opus.
# ════════════════════════════════════════════════════════════════

## The Core Problem
Sonnet 4.6 is 5x cheaper than Opus — but vague prompts make it
produce vague answers. These 8 rules close the quality gap.
Bad prompt + Opus = Mediocre output at high cost.
Good prompt + Sonnet = Great output at low cost.

---

## Rule 1 — Front-Load Format Instructions
Put your output format requirements at the TOP of your message,
not at the end. Sonnet reads forward and starts generating early.

```
# BAD — format at end gets partially ignored
Add error handling to the login function. Return user object on
success and error message on failure. Oh also use TypeScript
and don't change the function signature.

# GOOD — format first
TypeScript only. Keep the existing function signature.
RETURN: { success: true, user: User } or { success: false, error: string }
TASK: Add error handling to the login function.
```

---

## Rule 2 — Number Your Constraints
Bullet lists get skimmed. Numbered lists get followed.

```
# BAD
- Don't change the API interface
- Use the existing logger
- Add types for the response
- Don't touch the database layer

# GOOD
Apply these constraints in order:
1. Keep the existing public API interface unchanged.
2. Use the logger already imported in the file.
3. Type all function return values.
4. Do NOT touch any database layer files.
```

---

## Rule 3 — Show the Shape You Want
If you want structured output — give one filled example. Don't
describe the structure in words. Show it.

```
# BAD
Give me a summary of this code.

# GOOD
Give me a summary of this code using exactly this format:
PURPOSE: [one line — what this module does]
INPUTS:  [what goes in]
OUTPUTS: [what comes out]
RISKS:   [anything fragile or unclear]
```

---

## Rule 4 — Separate THINK from WRITE
When you need reasoning AND code — ask for them separately.

```
# BAD
Refactor this function to be more efficient.

# GOOD
Step 1: Explain what this function does and where the inefficiency is.
[Wait for Step 1 answer]
Step 2: Now write the refactored version.
```
This prevents Sonnet from producing code before it has thought
through the problem. Costs a little more but saves debugging time.

---

## Rule 5 — One Goal Per Chat Window
Mixing goals destroys response quality.

```
# BAD (in one message)
Can you add validation to the user form AND also help me fix
the CI/CD pipeline error AND explain how JWT refresh tokens work?

# GOOD
Three separate chat windows (or /clear between):
Chat 1: Add validation to the user form.
Chat 2: Fix the CI/CD error.
Chat 3: Explain JWT refresh.
```

**Copilot Note**: Use "New Chat" (Cmd+Shift+N) between unrelated tasks.
Context from old task bleeds into new task and wastes tokens.

---

## Rule 6 — Load Only What's Needed
Every file you attach with #file: costs tokens — choose precisely.

```
# BAD — attaching everything
#file: entire-src-folder   (if @workspace is used loosely)

# GOOD — attach only what matters
#file: src/auth/login.ts       ← the file being changed
#file: src/types/user.ts       ← the type definitions needed
#file: src/utils/logger.ts     ← the logger it should use
```

Ask: "Would I need to look at this file to solve this problem?"
If no → don't attach it.

**Copilot Note**: Avoid using `@workspace` for small tasks — it scans
all files and sends a large context chunk. Use #file: instead.

---

## Rule 7 — Use Structured Prompt Format for Complex Tasks
For anything that touches more than one file or system:

```
CONTEXT: [what exists now — one paragraph max]
GOAL: [what I want to be true after — one sentence]
FILES: [list the files to work with]
CONSTRAINTS: [numbered list]
OUTPUT FORMAT: [exactly what the response should look like]
```

See `templates/prompt-template.md` for filled examples.

---

## Rule 8 — Start a New Chat When Context Fills Up
Signs your context is getting bloated:
- Copilot starts repeating advice you already acted on
- Responses feel generic or drift from your codebase
- Suggestions ignore constraints you set earlier

When this happens:
1. Open a new chat (Cmd+Shift+N)
2. Re-attach your skills files
3. Re-attach the relevant source files
4. Re-state your goal from scratch

This is cheaper than continuing a polluted context window.

---

## Copilot-Specific Notes

### @workspace vs #file:
| Use | When |
|-----|------|
| `#file: path/to/file` | You know exactly which files matter — use this |
| `@workspace` | You need Copilot to search for something — use sparingly |

### Prompt Starters That Work
- "In `[file]`, I need to [goal]. Constraints: [numbered list]."
- "Here are 3 files [attach]. Explain how [feature] flows between them."
- "This code [paste] has a bug. Use format: PROBLEM/CAUSE/FIX."

### Prompt Starters That Waste Tokens
- "Can you help me with my codebase?" (too vague — Copilot has to guess)
- "Look at my whole project and tell me what's wrong" (scans too much)
- "What do you think about this?" (invites essay mode)
