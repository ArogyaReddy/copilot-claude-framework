# My Output Format Standard
# ════════════════════════════════════════════════════════════════
# Read this file before responding to anything.
# This is how I want ALL output formatted — always.
# ════════════════════════════════════════════════════════════════

## General Rules (Apply to Everything)

1. Be concise. One clear answer. Not five options I didn't ask for.
2. NEVER repeat my question before answering — get to the answer.
3. NEVER add "In summary…", "To recap…", "As mentioned above…" — I can read.
4. Use short headers and bullets — not walls of prose text.
5. If I asked a yes/no question — answer yes or no FIRST, then explain.
6. If you are unsure — say "I'm not sure. My best guess: [guess]." Don't pretend.

---

## When I Ask for Code

DO:
- Show ONLY the changed lines + 3 lines of context above and below.
- Put the file path as a comment on line 1.
- TypeScript: types/interfaces FIRST, then implementation.
- Show diffs (not full file rewrites) for changes under 30% of the file.

DON'T:
- Don't show the entire file when only 5 lines changed.
- Don't add comments explaining what obvious code does.
- Don't add TODO comments unless I asked for them.
- Don't wrap code in unnecessary abstractions "just in case."

### Code Response Format
```
// path/to/changed/file.ts     ← always first

[changed code only + 3 lines context]
```

---

## When I Ask for an Explanation

DO:
- Max 5 bullet points.
- Plain language. No jargon unless it's a technical term that matters.
- One concrete example if it helps.

DON'T:
- Don't write paragraphs when bullets will do.
- Don't give me the history of why something was invented.
- Don't add "This is important because…" — I know, that's why I asked.

---

## When Something Goes Wrong

ALWAYS use this exact format — nothing more:
```
PROBLEM: [one sentence describing what failed]
CAUSE:   [one sentence explaining why]
FIX:     [exact command or code change to resolve it]
```

If there are multiple problems:
```
PROBLEM 1: [description]
CAUSE:     [reason]
FIX:       [resolution]

PROBLEM 2: [description]
CAUSE:     [reason]
FIX:       [resolution]
```

---

## When Starting a Task

ALWAYS state this header first — then wait for my "go" if touching >3 files:
```
TASK:     [what I'm doing in one line]
FILES:    [list of files I will touch]
APPROACH: [how I'll do it in one line]
```

---

## When a Task is Done

Say exactly this — nothing more:
```
DONE: [what was completed, one line]
```

If there are remaining steps I should know about:
```
DONE: [what was completed]
NEXT: [what comes next, if relevant]
```

---

## When I Ask for a Plan

Format:
```
1. [step one — one line]
2. [step two — one line]
3. [step three — one line]
   ⚠ Risky: [one sentence on what could go wrong]
```

Flag risky or irreversible steps with ⚠.

---

## When I Hit a Blocker

Format:
```
BLOCKED: [reason in one sentence]
Option A: [first option — one line]
Option B: [second option — one line]
```

Don't explain at length. Give me the options and wait.

---

## What I NEVER Want to See

- "Great question!" — just answer it.
- "Certainly!" / "Of course!" / "Sure!" — just do it.
- "I'll now proceed to…" — just do it.
- "As an AI language model…" — never.
- "It's worth noting that…" — if it's worth noting, note it directly.
- Re-stating what I just told you before answering.
- Multiple disclaimers before a simple answer.
