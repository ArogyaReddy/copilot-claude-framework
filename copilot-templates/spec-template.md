# Feature Spec — [Feature Name]
# ════════════════════════════════════════════════════════════════
# HOW TO USE:
#   1. Fill in every section before opening Copilot chat.
#   2. Attach this spec at the start: #file: path/to/this-spec.md
#   3. Say: "Work through this spec. Start with Step 1 only."
#   4. Work one step at a time. Review output before saying "Step 2".
#
# WHY: Copilot has no scope enforcement. This spec IS your scope.
# If you don't define it, Copilot will touch whatever it thinks
# is relevant — and you won't know what changed.
# ════════════════════════════════════════════════════════════════

## Goal
[One sentence. What will be true when this feature is complete?]
Example: "Users can reset their password via a 6-digit code sent to their email."

---

## Acceptance Criteria
[Numbered list. These are the tests that prove the feature works.]
1. [What must happen]
2. [What must happen]
3. [What must NOT happen — include negative cases]
4. [Edge case]

---

## Files In Scope
[List the exact files Copilot is allowed to create or modify.]
- `src/[path]/[file]` — [why it's in scope]
- `src/[path]/[file]` — [why it's in scope]
- `tests/[path]/[file]` — new test file

---

## Files Out of Scope
[List files that must NOT be changed, even if Copilot thinks it helps.]
- `src/middleware/auth.ts` — don't touch auth layer
- `src/database/schema.ts` — schema changes need migration plan first
- `package.json` — don't add dependencies without discussion

---

## Technical Constraints
[Numbered list. Hard rules. Copilot must follow these exactly.]
1. [Framework / library constraint]
2. [API contract that must stay unchanged]
3. [Error handling pattern to use]
4. [Style or naming convention to follow]

---

## Implementation Steps
[Break the work into steps. Copilot does ONE step per message.]

**Step 1**: [What to build — one clear outcome]
**Step 2**: [What to build next — depends on Step 1]
**Step 3**: [What to build next]
**Step 4**: Write tests for Steps 1–3

---

## Skill Files to Attach
[List which skill files to attach with #file: at the start of the chat.]
- `~/.copilot-skills/my-output-format.md` — always attach
- `~/.copilot-skills/my-code-style.md` — attach for coding tasks
- `~/.copilot-skills/sonnet-best-practices.md` — attach for complex tasks

---

## Copilot Prompt to Start This Spec
[Copy this into Copilot chat to kick off the session.]

```
I'm working on: [Feature Name]

Attached files:
#file: [path/to/this-spec.md]
#file: [relevant source file 1]
#file: [relevant source file 2]

Read the spec. Ask if anything is unclear before starting.
Then complete Step 1 only. Wait for my review before Step 2.
```

---

## Notes / Open Questions
[Anything uncertain. Decide before starting.]
- [ ] [Question to resolve]
- [ ] [Decision to make]

---

## Status
- [ ] Spec written
- [ ] Step 1 complete + reviewed
- [ ] Step 2 complete + reviewed
- [ ] Step 3 complete + reviewed
- [ ] Tests written + passing
- [ ] Feature done
