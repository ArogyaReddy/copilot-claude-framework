# Chat Session Checklist — VS Code Copilot
# ════════════════════════════════════════════════════════════════
# Use this before, during, and after every Copilot chat session.
# This is the manual equivalent of the CLI pre_tool_use hook.
# ════════════════════════════════════════════════════════════════

## ▶ BEFORE Opening Chat

### Clarity Check
- [ ] I can state my goal in ONE sentence
- [ ] I know which specific files are involved (not "the whole project")
- [ ] I know what the output should look like (code? explanation? diff?)
- [ ] I have a spec file ready (for tasks touching > 1 file)

### Files Check
- [ ] I've identified the 1–3 source files Copilot actually needs to see
- [ ] I know which files are OUT of scope (what Copilot must NOT change)
- [ ] My skills files are ready to attach (locate in `~/.copilot-skills/`)

### Scope Check (for complex tasks)
- [ ] I've written or found the spec file for this feature
- [ ] I've broken the work into numbered steps
- [ ] I know which step I'm on right now

---

## ▶ STARTING the Chat

### First Message Setup
Always begin with:
```
#file: ~/.copilot-skills/my-output-format.md
#file: ~/.copilot-skills/my-code-style.md
[attach relevant source files]
[your structured prompt — see prompt-template.md]
```

**Token-Saving Rule**: Don't attach a file "just in case." Ask:
"Would I need this file open to solve the problem?"
If no → don't attach it.

### For Complex Tasks (>1 file / >1 step)
```
#file: path/to/spec.md
#file: [source file 1]
#file: [source file 2]

Read the spec. Ask if anything is unclear.
Then complete Step 1 only. Wait for my review before Step 2.
```

---

## ▶ DURING the Chat

### One Goal Per Chat Window
- [ ] If the topic shifts to something unrelated → open a NEW chat
- [ ] Use Cmd+Shift+N for new chat (not just a new message in the same thread)
- [ ] Never mix "write feature X" and "explain how Y works" in one session

### Reviewing Copilot's Output
Before saying "looks good" and applying code:
- [ ] Does the output follow my output-format rules? (If not, re-attach `my-output-format.md` and say "Apply these rules")
- [ ] Did it touch only the files in scope?
- [ ] Does the code match my code-style rules?
- [ ] Does the change make sense in context — not just in isolation?

### When Copilot Goes Off-Track
If Copilot starts suggesting changes to files out of scope:
```
Stop. Only work within these files: [list].
Do not suggest changes to any other files.
Re-read the constraint: [paste the relevant constraint].
```

### Signs the Context Is Getting Stale
- Copilot is repeating advice you already acted on
- Suggestions drift away from your specific codebase
- It starts ignoring constraints you set at the start
→ **Action**: Open a new chat. Re-attach files. Re-state goal.

---

## ▶ AFTER the Chat

### Manual Validation (No post_tool_use Hook in Copilot)
Since Copilot has no automatic validator, run these manually:

**TypeScript projects:**
```bash
npx tsc --noEmit
npx eslint src/[changed-file]
```

**JavaScript projects:**
```bash
npx eslint src/[changed-file]
```

**Run tests:**
```bash
npm test -- --testPathPattern=[changed-area]
```

### Review Checklist
- [ ] All changed files compile without errors
- [ ] Linting passes on changed files
- [ ] Tests pass (existing + any new ones)
- [ ] No unintended files were modified (check `git diff --stat`)
- [ ] Output format matches my rules (if not, will fix next session)

### Git Check
```bash
git diff --stat          # What files actually changed?
git diff [file]          # What exactly changed per file?
```
Review before committing. Copilot sometimes modifies more than expected.

### Update the Spec
- [ ] Mark the completed step in your spec file
- [ ] Note any open questions that came up
- [ ] If a new problem appeared, add it to the spec's Notes section

---

## Quick Reference Card

| Situation | Action |
|-----------|--------|
| Starting any coding task | Attach `my-output-format.md` + `my-code-style.md` |
| Complex multi-file task | Write spec first, attach spec, work step by step |
| Task topic changes | New chat (Cmd+Shift+N), re-attach skills |
| Copilot ignoring constraints | Re-attach skill file, restate constraint explicitly |
| Context feels polluted | New chat, re-attach everything |
| Need to scan whole codebase | Use `@workspace` once, then narrow to `#file:` |
| After any code change | Run tsc + eslint manually, check `git diff` |
| Copilot suggests out-of-scope changes | "Stop. Only touch: [files]. Redo." |

---

## Session Log (Manual Version)
Since there's no automatic hook-based logging in Copilot, keep a
quick mental or written note:

```
Session: [date + goal]
Files attached: [list]
Steps completed: [which steps]
Validation: [tsc ✅ / eslint ✅ / tests ✅]
Next session goal: [what comes next]
```
