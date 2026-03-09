# The Complete Claude Code Guide
### *"A Father Explaining to His Sixth Grader"*
#### Everything You Need — Concepts, Rules, Use Cases, and the Two Laws

---

## BEFORE ANYTHING ELSE — The Two Laws

Everything in this guide serves these two outcomes and respects these two constraints. Tattoo them in your mind:

```
╔══════════════════════════════════════════════════════════╗
║  TWO OUTCOMES (what you want)                           ║
║  1. Best quality output from Claude                     ║
║  2. Get the maximum useful work done                    ║
╠══════════════════════════════════════════════════════════╣
║  TWO CONSTRAINTS (what you must protect)                ║
║  1. Use as few tokens as possible                       ║
║  2. Spend as little money as possible                   ║
╚══════════════════════════════════════════════════════════╝
```

Every decision in this guide — what to use, what to avoid, when to do what — is made by asking:
*"Does this give me better output without costing more tokens or money?"*

---

## PART 1 — The Simple Analogy (Read This First)

Imagine Claude is a **very smart contractor** you hire to build a house (your software feature).

| Real World | Claude World |
|---|---|
| The blueprint (house plan) | Your **Spec** (feature-spec.md) |
| The contractor's brain | Claude's **context window** (tokens) |
| The contractor's handbook | **CLAUDE.md** (global rules) |
| Specialized trade guides | **Skills files** (.claude/skills/) |
| Safety inspector | **Hooks** (.claude/hooks/) |
| Project manager | **Workflow** (workflow.py) |
| Sub-contractors | **Agents** |
| Walkie-talkie commands | **Slash commands** (/compact, /clear) |
| No-go zones on the blueprint | **.claudeignore** |
| Room-by-room scope | **ACTIVE_SPEC** (Files In Scope) |

Now here is the most important thing to understand about your contractor:

> **Your contractor has a brain that can only hold a certain amount of information at one time.**
> Every piece of paper you hand him costs money and fills his brain.
> When his brain is full, he starts forgetting earlier things.
> Your job is to give him ONLY what he needs — nothing more.

That is the entire philosophy of this framework in one paragraph.

---

## PART 2 — Every Concept Explained Simply

---

### 📄 CONCEPT 1: The Spec (`specs/feature-spec.md`)

**What is it?**
The blueprint. A written document that describes exactly what you want built, which files to touch,
and what "done" looks like.

**Why does it exist?**
Without a spec, Claude explores freely — reading files it doesn't need, making assumptions,
going in wrong directions. Every wrong direction = wasted tokens = wasted money.

**The simple rule:** Write the spec before you open Claude. Never open Claude without one.

**What a spec contains:**
```
## Goal                  → What are we building and why? (1 paragraph)
## Files In Scope        → EXACT list of files Claude may touch
## Files Out of Scope    → Exact list Claude must never touch
## Acceptance Criteria   → Numbered list of what "done" means
## Technical Constraints → Hard rules (e.g. "use existing Redis client")
## Skill Files to Load   → Which skill files Claude should read first
```

**Token impact:** 🟢 SAVES tokens — prevents Claude from exploring things it shouldn't.

**Real use case:**
You want to add a "forgot password" feature. You write a spec listing exactly:
- `src/auth/passwordReset.ts`
- `src/routes/auth.ts`
- `tests/auth/passwordReset.test.ts`

Claude never reads your payment service, your user profile module, or anything else.
That saves 15,000–30,000 tokens per session.

---

### 📘 CONCEPT 2: CLAUDE.md (Global Rules File)

**What is it?**
A text file at your project root that Claude reads automatically at the start of every session.
It is the contractor's handbook — it tells Claude your tech stack, your naming conventions,
your forbidden operations, and where to find skill files.

**Why does it exist?**
Without it, Claude starts every session not knowing your rules. It might use `console.log`
instead of your logger, use `any` type in TypeScript, or derive patterns by reading your
entire codebase. That exploration = thousands of wasted tokens.

**The simple rule:** Keep it under 3,000 tokens. Be precise. No fluff.

**What it contains:**
```
- Tech stack (Node 20, TypeScript 5, PostgreSQL, etc.)
- Naming conventions (kebab-case files, PascalCase components)
- Forbidden operations (never use console.log, never use `any`)
- Where skills are located
- Before-you-code checklist
- Required patterns (always use auth middleware, always wrap async)
```

**Token impact:** 🟢 SAVES tokens — replaces codebase exploration with a compact reference.

**Real use case:**
Without CLAUDE.md, Claude reads 8 existing route files to understand your pattern before
writing a new one. That's 12,000 tokens. With CLAUDE.md pointing to
`skills/patterns/api-endpoint.md`, Claude reads one 2,000-token file.
Saves 10,000 tokens every single time.

---

### 📗 CONCEPT 3: Skills Files (`.claude/skills/`)

**What are they?**
Small reference documents that teach Claude your specific patterns and standards —
without Claude having to read your actual source code to figure them out.

Think of it like this: instead of showing your new employee 50 past projects to learn
the style, you hand them a 2-page style guide. Same result. Much faster.

**Two types of skill files:**

| Type | Folder | What It Contains |
|---|---|---|
| **Patterns** | `skills/patterns/` | Code templates — API endpoint, React component, background job |
| **Standards** | `skills/standards/` | Rules — error handling, security, testing conventions, Sonnet prompting |

**The skill files in this framework:**

| File | What It Teaches Claude |
|---|---|
| `patterns/api-endpoint.md` | Exact structure: routes → controller → service → schema |
| `patterns/react-component.md` | Component structure, prop types, state patterns |
| `patterns/background-job.md` | Worker/queue pattern |
| `standards/error-handling.md` | How to throw errors, AppError class, what to log vs return |
| `standards/security.md` | Auth middleware, input validation, sensitive data rules |
| `standards/testing.md` | Test structure, unit vs integration, mock patterns |
| `standards/sonnet-prompting.md` | How to prompt Sonnet to get Opus-level quality |

**Token impact:** 🟢 SAVES tokens — each skill file is ~1,500 tokens. Without it, Claude
reads 10–20 source files (~15,000 tokens) to derive the same pattern.

**When to use:**
Reference skill files in your spec under `## Skill Files to Load`.
Claude reads them before writing code.

**Real use case:**
You ask Claude to create a new API endpoint. Without `api-endpoint.md`, Claude reads your
existing routes, controllers, services — maybe 8 files — to understand your pattern.
With the skill file, it reads one document and starts coding correctly from line 1.

---

### 🪝 CONCEPT 4: Hooks (`.claude/hooks/`)

**What are they?**
Python scripts that run automatically at specific moments during a Claude Code session —
like security guards at specific checkpoints.

**The key insight:** Hooks run on **your machine**, not inside Claude.
They cost near-zero tokens. They save thousands.

**The 3 hooks and what they guard:**

---

#### Hook A: `pre_tool_use.py` — The Gatekeeper

**Fires:** Before every file read, file write, or bash command Claude attempts
**Job:** Block out-of-scope reads and dangerous commands

```
Claude: "I'll read libs/core/cryptoUtils.ts to understand the pattern"
Hook:   "BLOCKED — that file is Out of Scope in your spec"
Claude: "OK, I'll work from the skill file instead"
Tokens saved: ~3,000 (one file read blocked)
```

Also blocks dangerous bash commands:
- `rm -rf /`         → blocked
- `curl ... | bash`  → blocked
- `git push --force` → blocked
- `DROP TABLE`       → blocked

**Token impact:** 🟢 SAVES 10,000–30,000 tokens per session — the single biggest saver.

---

#### Hook B: `post_tool_use.py` — The Inline Inspector

**Fires:** After every file Claude writes or edits
**Job:** Run lint + type check immediately, show errors to Claude in the same session

```
WITHOUT hook:
  Session 1: Claude writes tokenService.ts with 3 TypeScript errors
  Session 1 ends
  Session 2: You start new session, Claude reloads everything, fixes errors
  Cost: 1 extra full session = ~$0.15–0.50

WITH hook:
  Claude writes tokenService.ts
  Hook runs tsc + eslint instantly
  Claude sees 3 errors, fixes them NOW, in this session
  Cost: ~200 extra tokens
```

**Token impact:** 🟢 SAVES 1 full session per file with errors — no "fix it later" sessions.

---

#### Hook C: `pre_compact.py` — The Memory Saver

**Fires:** Just before Claude compacts (summarizes) the conversation
**Job:** Inject a snapshot of current task state so Claude remembers what it was doing

```
WITHOUT hook:
  Context gets full → compaction happens → Claude forgets:
    - Which task it was on
    - Which files it already modified
    - Which acceptance criteria are done
  Claude spends 8,000 tokens re-deriving this state

WITH hook:
  Compaction happens → hook injects:
    "You were on Task T003, implementing tokenService.ts,
     criteria 1 and 2 are done, criteria 3 is pending"
  Claude continues from exactly where it left off
  Cost: ~300 tokens for the snapshot
```

**Token impact:** 🟢 SAVES 5,000–10,000 tokens per compaction event.

---

### ⚙️ CONCEPT 5: Workflow — The 6-Phase Pipeline (`.claude/workflow.py`)

**What is it?**
A Python script that orchestrates your entire feature development as 6 small, focused
sessions — instead of one giant expensive session.

**Why does it exist?**
The #1 most expensive mistake in Claude Code is: one giant session that tries to plan,
scaffold, implement, test, and verify all at once. That session:
- Gets very long (high tokens)
- Quality degrades as context fills
- One mistake early means everything after is wrong

**The 6 phases:**

| Phase | Who Does It | What Happens | Token Cost |
|---|---|---|---|
| **1 — Spec Parse** | Claude (Sonnet) | Reads your spec → outputs `tasks.json` | Low — only reads spec |
| **2 — Human Gate** | **YOU** | Review and approve `tasks.json` before any code is written | Zero — no Claude |
| **3 — Scaffold** | Claude (Sonnet) | Creates empty file structures, imports, type signatures — no logic | Low — creates stubs |
| **4 — Implement** | Claude (Sonnet) | Implements each task in `tasks.json` one by one | Medium — focused scope |
| **5 — Test Gen** | Claude (Sonnet) | Writes tests against your acceptance criteria | Medium — reads impl |
| **6 — Verify** | Claude (Sonnet) | Checks implementation against original spec | Low — reads spec + output |

**Why this saves money:**

```
One giant session:
  Load context:    15,000 tokens
  Plan:             8,000 tokens
  Scaffold:        12,000 tokens
  Implement:       35,000 tokens  (context degrading)
  Test:            20,000 tokens  (context very full)
  Verify:          15,000 tokens
  ─────────────────────────────
  TOTAL:          ~105,000 tokens  ← expensive, quality drops near end

6 focused sessions:
  Phase 1:          5,000 tokens
  Phase 3:          4,000 tokens
  Phase 4:         12,000 tokens  (fresh, full quality)
  Phase 5:          8,000 tokens  (fresh)
  Phase 6:          4,000 tokens  (fresh)
  ─────────────────────────────
  TOTAL:           ~33,000 tokens  ← 3x cheaper, consistent quality
```

**How to run it:**
```bash
python3 .claude/workflow.py --spec specs/feature-forgot-password.md
```

---

### 🤖 CONCEPT 6: Agents (Sub-Agents)

**What are they?**
When Claude spawns a second, independent Claude session to handle a sub-task.
The parent session waits, the child session does its work, returns a result.

**Why are they expensive?**
Every agent spawned starts a brand-new context. It reloads CLAUDE.md, re-reads skill files,
re-reads source files — from zero. That setup overhead is ~15,000–25,000 tokens per agent,
before it does any actual work.

```
Parent session
    ↓ spawns agent
        Agent starts:
          reload CLAUDE.md       = +2,000 tokens
          reload skill files     = +4,000 tokens
          read source files      = +10,000 tokens
          do actual work         = +5,000 tokens
          return result          = +2,000 tokens
        Sub-total per agent:    ~23,000 tokens overhead
    ↓ parent reads result        = +2,000 tokens
```

**When agents ARE worth using:**
- ✅ Tasks that are truly parallel and truly independent
- ✅ The actual work per agent is large (>50,000 tokens of work)
- ✅ You need different specializations simultaneously (e.g. security audit + implementation)

**When agents are NOT worth using (avoid these):**
- ❌ Sequential tasks — agent 2 needs agent 1's output → use phases instead
- ❌ Small tasks — overhead is bigger than the work itself
- ❌ When the same session can do the work — don't spawn for no reason
- ❌ Breaking a single feature into sub-tasks — use the 6-phase pipeline instead

**Real use case where agents MAKE SENSE:**
You are building a new payment feature and need simultaneously:
- A security audit of existing auth code (specialized security agent)
- New payment service implementation (implementation agent)
These are truly parallel, each is large, each is independent. Agents justified.

**Real use case where agents WASTE MONEY:**
You want Claude to plan, then code, then test. These are sequential.
One depends on the previous. Use phases, not agents.
Using agents here wastes 46,000 tokens on overhead for zero benefit.

---

### ⌨️ CONCEPT 7: Slash Commands

**What are they?**
Commands you type directly inside a Claude Code session to control its behavior.

**The most important ones for saving tokens and cost:**

| Command | What It Does | When To Use | Token Impact |
|---|---|---|---|
| `/compact` | Summarizes conversation history to free up context space | When context hits 70–75% full | 🟢 Saves — prevents quality degradation |
| `/clear` | Wipes the entire session context, starts fresh | When switching to a completely different task | 🟢 Saves — don't carry old context into new work |
| `Shift+Tab` | Activates Plan Mode — Claude plans before acting | Before any task touching >3 files | 🟢 Saves — prevents wrong-direction work |

**The rule for `/compact`:**
Run it at 70–75% context usage. Do NOT wait until 90%+.

```
At 75%: compact works well — good summary, clean continuation
At 90%: compact is poor — too much to summarize, quality degrades
At 95%: too late — you've already paid for all those tokens
```

**The rule for `/clear`:**
Use between completely unrelated tasks. Do NOT carry context from
"fix the login bug" into "build the export feature."
That old context is dead weight.

---

### 🚫 CONCEPT 8: `.claudeignore`

**What is it?**
A file (like `.gitignore`) that tells Claude to never read certain files or folders — ever.

**Why it is the single biggest quick win:**
In a typical Node.js project:
- `node_modules/` = 50,000–200,000 tokens if Claude reads it
- `dist/`         = 20,000–50,000 tokens
- `coverage/`     = 10,000+ tokens
- Log files, build outputs, cache = thousands more

Without `.claudeignore`, Claude might read these. With it, they are permanently invisible.

**What to always ignore:**
```
node_modules/        ← NEVER let Claude read this
dist/ build/         ← Generated output, not source
.next/ .nuxt/        ← Framework build outputs
coverage/            ← Test coverage reports
*.log / logs/        ← Log files
.env / .env.*        ← NEVER — secrets live here
prisma/migrations/   ← Generated, not hand-written
__generated__/       ← Any auto-generated code
.cache/              ← Cache directories
```

**Token impact:** 🔴 HIGHEST IMPACT OF ALL — can reduce context size by 60–80% on large
projects. Do this first, before anything else.

---

## PART 3 — The Master Decision Table

*"Which concept do I use and when?"*

| Situation | Use This | Why |
|---|---|---|
| Starting a new project/repo | `.claudeignore` first | Biggest token savings, zero risk |
| Starting any feature | Write a **spec** first | Scope control prevents exploration waste |
| Starting a Claude session | Set `ACTIVE_SPEC=your-spec.md` | Activates hook enforcement |
| Claude needs to know your patterns | **Skills files** | Replaces source code exploration |
| Building a complete feature end-to-end | **Workflow** (6 phases) | Prevents giant session cost |
| Context hits 70–75% | `/compact` | Preserve quality, don't wait |
| Switching to unrelated task | `/clear` | Don't carry dead context |
| Any task touching >3 files | `Shift+Tab` (Plan Mode) | Prevents wrong-direction work |
| Truly parallel independent large tasks | **Agents** | Only case where agents pay off |
| Sequential tasks (plan → build → test) | **Phases**, not agents | Agents waste 23K tokens overhead |
| Errors after Claude writes code | `post_tool_use` hook | Fixes inline, no new session |
| Claude reading wrong files | `pre_tool_use` hook | Blocks scope violations |
| Long session with compaction | `pre_compact` hook | Context preserved across compaction |

---

## PART 4 — What To AVOID (The Anti-Patterns)

These are the things that make Claude expensive and slow. Avoid them every time.

| Anti-Pattern | What Happens | Better Way |
|---|---|---|
| One giant session for everything | 100K+ tokens, quality drops at end | 6-phase pipeline |
| No `.claudeignore` | Claude reads node_modules, logs, dist | Add `.claudeignore` immediately |
| No spec before coding | Claude explores freely, wrong direction | Write spec first, always |
| Agents for sequential tasks | 23K tokens wasted overhead per agent | Use phased sessions |
| `/compact` at 90%+ | Too late, quality already degraded | Compact at 70–75% |
| Not setting `ACTIVE_SPEC` | Hooks don't enforce scope | Always set it at session start |
| CLAUDE.md over 3,000 tokens | Expensive to load every session | Keep it tight and precise |
| Asking Claude about patterns it should know | Claude re-reads source to derive patterns | Put patterns in skills files |
| Multiple goals in one session | Quality on both goals degrades | One goal per session |
| Fixing errors in a new session | Full session reload cost just to fix | Let `post_tool_use` hook handle it |

---

## PART 5 — Full Real-World Use Case

### Feature: "Forgot Password" in a Spec-Driven Project

Let's walk through this entire feature using every concept correctly, step by step.

---

### Step 0 — Before You Open Claude (5 minutes, zero cost)

Write your spec:

```markdown
# Feature Spec: Forgot Password

## Goal
Users who forget their password can request a reset email. They click
the link, enter a new password, and regain access. Tokens expire in 1 hour.

## Files In Scope
- src/auth/passwordResetService.ts         (create)
- src/routes/auth.ts                       (modify — add 2 routes)
- src/email/templates/passwordReset.html   (create)
- tests/auth/passwordReset.test.ts         (create)

## Files Out of Scope
- libs/core/          (protected — never touch)
- src/payments/       (unrelated feature)
- prisma/migrations/  (DBA handles separately)

## Acceptance Criteria
1. POST /auth/forgot-password sends email if user exists, returns 200 either way
2. Reset tokens expire after 60 minutes
3. Each token is single-use — invalidated after first use
4. POST /auth/reset-password validates token, updates password, returns 200
5. Invalid or expired tokens return 401

## Technical Constraints
- Use existing Redis client at src/db/redis.ts for token storage
- Use existing email service at src/lib/email.ts — do NOT add new packages
- Tokens: crypto.randomBytes(32).toString('hex')

## Skill Files to Load
- .claude/skills/patterns/api-endpoint.md
- .claude/skills/standards/error-handling.md
- .claude/skills/standards/security.md
- .claude/skills/standards/testing.md
```

**Cost so far: $0. You wrote this. No Claude involved.**

---

### Step 1 — Run the Workflow

```bash
ACTIVE_SPEC=specs/feature-forgot-password.md \
python3 .claude/workflow.py --spec specs/feature-forgot-password.md
```

---

### Phase 1 — Spec Parse (Claude reads spec → outputs tasks.json)

Claude reads only the spec (2,000 tokens). Produces:

```json
{
  "tasks": [
    {
      "id": "T001",
      "description": "Create passwordResetService.ts with generateToken and validateToken",
      "files": ["src/auth/passwordResetService.ts"],
      "type": "create"
    },
    {
      "id": "T002",
      "description": "Add forgot-password and reset-password routes to auth.ts",
      "files": ["src/routes/auth.ts"],
      "type": "modify",
      "depends_on": ["T001"]
    },
    {
      "id": "T003",
      "description": "Create password reset email HTML template",
      "files": ["src/email/templates/passwordReset.html"],
      "type": "create"
    },
    {
      "id": "T004",
      "description": "Write unit + integration tests",
      "files": ["tests/auth/passwordReset.test.ts"],
      "type": "test",
      "depends_on": ["T001", "T002"]
    }
  ]
}
```

**Cost: ~3,000 tokens. One spec read. Nothing else.**

---

### Phase 2 — Human Gate (YOU review, zero Claude cost)

You open `tasks.json`, confirm it makes sense. Tasks look right. Type `yes`.

**Cost: $0. No Claude.**

---

### Phase 3 — Scaffold (Claude creates empty file structures)

Fresh session. Loads: CLAUDE.md (2K tokens) + spec (2K tokens) + tasks.json (1K token).
Creates empty files with correct imports and function signatures. No business logic.

**Cost: ~8,000 tokens. Clean session. Low cost.**

---

### Phase 4 — Implement (Claude implements T001, then T002, then T003)

**This is where hooks earn their value.** Let's trace Task T001:

```
Fresh session starts
├── Loads CLAUDE.md                           → 2,000 tokens
├── Loads api-endpoint.md skill file          → 1,500 tokens
├── Loads error-handling.md skill file        → 1,000 tokens
├── Reads passwordResetService.ts (scaffold)  → 500 tokens
│
├── Claude: "I'll also read src/lib/redis.ts to understand the client"
├── pre_tool_use HOOK fires:
│   ├── Is redis.ts in spec's Files In Scope? YES (referenced in constraints)
│   └── APPROVED → Claude reads it           → 800 tokens
│
├── Claude: "I'll read libs/core/cryptoUtils.ts for crypto patterns"
├── pre_tool_use HOOK fires:
│   ├── Is libs/core/ in Files Out of Scope? YES
│   └── BLOCKED → "libs/core/ is out of scope. Use crypto.randomBytes
│       as specified in constraints."
│       Tokens saved: ~3,000 (never read that file)
│
├── Claude writes passwordResetService.ts
├── post_tool_use HOOK fires:
│   ├── Runs tsc + eslint on the file
│   ├── Finds: "Property 'setex' does not exist" (wrong Redis method)
│   ├── Claude sees error, fixes it NOW in this session
│   └── Tokens spent on fix: ~400 (vs ~15,000 in a new session)
│
└── Session ends cleanly ✓
```

**Cost per task: ~8,000–12,000 tokens. Focused. Clean. Correct.**

---

### Phase 5 — Test Generation

Fresh session. Loads CLAUDE.md + testing.md skill + spec criteria + implementation file.
Writes tests against each of the 5 acceptance criteria.

**Cost: ~10,000 tokens. Tests are spec-verified, not guessed.**

---

### Phase 6 — Verify

Fresh session. Claude reads spec + implementation + tests. Checks each acceptance criterion:

```
✓ Criterion 1: POST /auth/forgot-password returns 200 either way — PASS
✓ Criterion 2: Tokens expire after 60 minutes                    — PASS
✓ Criterion 3: Single-use tokens                                 — PASS
✓ Criterion 4: Reset route validates and updates                 — PASS
✓ Criterion 5: Invalid tokens return 401                         — PASS
```

**Cost: ~5,000 tokens.**

---

### Total Cost Comparison

```
WITHOUT framework (one big session, no hooks, no scope):
  Exploration of codebase:              25,000 tokens
  Re-deriving patterns from source:     15,000 tokens
  Reading out-of-scope files:           12,000 tokens
  Implementation with wandering:        40,000 tokens
  Errors caught in follow-up session:   20,000 tokens
  Context degradation overhead:         10,000 tokens
  ──────────────────────────────────────────────────
  TOTAL:                               ~122,000 tokens  ($1.80–$2.40)

WITH framework (6 phases + hooks + skills + .claudeignore):
  Phase 1 spec parse:                    3,000 tokens
  Phase 3 scaffold:                      8,000 tokens
  Phase 4 implement (3 tasks):          30,000 tokens
  Phase 5 tests:                        10,000 tokens
  Phase 6 verify:                        5,000 tokens
  ──────────────────────────────────────────────────
  TOTAL:                                ~56,000 tokens  ($0.60–$0.80)

SAVING:                                 ~54% less tokens
                                        ~60% less cost
                                        Same or better quality
```

---

## PART 6 — The Quick Reference Card

*Print this. Keep it next to your keyboard.*

```
╔══════════════════════════════════════════════════════════════╗
║  BEFORE EVERY FEATURE                                       ║
║  1. Write the spec (Files In Scope, Criteria, Constraints)  ║
║  2. Set ACTIVE_SPEC=your-spec.md                            ║
║  3. Run workflow.py (or open Claude with ACTIVE_SPEC set)   ║
╠══════════════════════════════════════════════════════════════╣
║  DURING EVERY SESSION                                       ║
║  • /compact at 70–75% context (NOT 90%+)                    ║
║  • /clear between unrelated tasks                           ║
║  • Shift+Tab (Plan Mode) before >3 file changes             ║
║  • One goal per session — never mix two features            ║
╠══════════════════════════════════════════════════════════════╣
║  WHAT SAVES MOST TOKENS (ranked)                            ║
║  1. .claudeignore        (hides junk files)                 ║
║  2. pre_tool_use hook    (blocks scope violations)          ║
║  3. Skills files         (replaces source exploration)      ║
║  4. CLAUDE.md            (replaces rule re-derivation)      ║
║  5. 6-phase pipeline     (replaces giant sessions)          ║
║  6. pre_compact hook     (preserves context)                ║
║  7. post_tool_use hook   (fixes inline, no new sessions)    ║
╠══════════════════════════════════════════════════════════════╣
║  WHAT TO AVOID                                              ║
║  ✗ Agents for sequential tasks                              ║
║  ✗ One giant session for everything                         ║
║  ✗ No spec before coding                                    ║
║  ✗ /compact at 90%+ (too late)                              ║
║  ✗ Multiple goals in one session                            ║
║  ✗ CLAUDE.md over 3,000 tokens                              ║
╚══════════════════════════════════════════════════════════════╝
```

---

## PART 7 — For Your Org (Existing Claude Code Setup)

Since your org already has skills and workflows, you only need to add the
**4 cost-control components**. Your existing skills, workflows, and processes
stay exactly as they are. These are a cost-control layer on top — they do not
change how Claude works, they only make it work more efficiently within the
boundaries you define.

### Priority Order — Do in This Order

| Priority | Action | Time | Cost Saving |
|---|---|---|---|
| 🔴 **#1** | Add `.claudeignore` to every repo | 5 min/repo | 40–80% token reduction |
| 🔴 **#2** | Add `pre_tool_use.py` hook + register in settings.json + use `ACTIVE_SPEC` habit | 15 min/repo | Eliminates out-of-scope reads |
| 🟡 **#3** | Add `pre_compact.py` hook + register | 10 min/repo | Saves re-derivation after compaction |
| 🟡 **#4** | Add slim `CLAUDE.md` pointing to your org skills | 10 min/repo | Replaces codebase exploration |
| 🟢 **#5** | Add `post_tool_use.py` hook + register | 10 min/repo | Eliminates error-fix sessions |

### How to Add Hooks to Your Existing settings.json

Open your existing `.claude/settings.json` and add only the hooks block.
Everything else in your existing settings stays exactly as-is:

```jsonc
{
  // ... your existing settings stay exactly as-is ...

  "hooks": {
    "PreToolUse": [{
      "matcher": "*",
      "hooks": [{ "type": "command", "command": "python3 .claude/hooks/pre_tool_use.py" }]
    }],
    "PostToolUse": [{
      "matcher": "Write|Edit|MultiEdit",
      "hooks": [{ "type": "command", "command": "python3 .claude/hooks/post_tool_use.py" }]
    }],
    "PreCompact": [{
      "matcher": "*",
      "hooks": [{ "type": "command", "command": "python3 .claude/hooks/pre_compact.py" }]
    }]
  }
}
```

### How to Write a Slim CLAUDE.md That Points to Your Org Skills

Do NOT copy the example CLAUDE.md. Write a minimal one that bridges Claude
to your existing org skill files:

```markdown
## Org Skills Location
All coding patterns, standards, and workflows are in:
- [YOUR ORG SKILLS PATH]/patterns/
- [YOUR ORG SKILLS PATH]/standards/
- [YOUR ORG SKILLS PATH]/workflows/

## Before Writing ANY Code
1. Read the relevant skill file from [YOUR ORG SKILLS PATH]
2. Check if a similar pattern already exists in the codebase
3. If touching >3 files, use Plan Mode first (Shift+Tab)

## Forbidden Operations
- NEVER use `any` type in TypeScript
- NEVER commit secrets or credentials
- NEVER use console.log — use the org logger
- NEVER modify [YOUR PROTECTED DIRS] without explicit instruction

## Current Spec
ACTIVE_SPEC is set in the environment — always work within its scope.
```

### Starting Every Session (New Habit — 5 Seconds)

```bash
# Old way (no scope control):
claude

# New way (scope enforced, hooks active):
ACTIVE_SPEC=path/to/your/existing/feature-spec.md claude
```

That one change activates the entire scope enforcement system.

---

## PART 8 — Glossary

| Term | Simple Definition |
|---|---|
| **Token** | One word (roughly). Everything Claude reads and writes costs tokens. Tokens = money. |
| **Context window** | Claude's working memory. Limited size. When full, quality drops. |
| **Compaction** | When Claude summarizes old conversation to free up context space. |
| **Spec** | The blueprint document you write before any coding starts. |
| **CLAUDE.md** | The global rules file Claude reads at every session start. |
| **Skill file** | A short reference document teaching Claude your patterns and standards. |
| **Hook** | A Python script that runs automatically at a specific moment in a session. |
| **Workflow** | The 6-phase pipeline that breaks one feature into small focused sessions. |
| **Agent** | A sub-Claude session spawned to do a specific sub-task. Expensive — use sparingly. |
| **Scope** | The exact set of files Claude is allowed to touch for this feature. |
| **ACTIVE_SPEC** | Environment variable telling hooks which spec to enforce scope from. |
| `/compact` | Slash command to summarize conversation history and free up context. |
| `/clear` | Slash command to wipe the session and start completely fresh. |
| `Shift+Tab` | Keyboard shortcut to activate Plan Mode before Claude starts working. |
| `.claudeignore` | File that permanently hides non-source files from Claude. |

---

*Guide version: 1.0 — March 2026*
*Framework: SDD (Spec-Driven Development) with Claude Code*
*Two Laws: Best quality output. Minimum tokens and cost.*
