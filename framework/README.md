# Personal Claude Code Framework
# ════════════════════════════════════════════════════════════════
# YOUR personal control layer for Claude Code.
# Copy ~/.claude/ to any machine. Works on every project instantly.
# ════════════════════════════════════════════════════════════════

## The Two Laws (Never Compromise These)

```
TWO OUTCOMES:   1. Best quality output from Claude
                2. Claude follows YOUR rules, YOUR style, YOUR process

TWO CONSTRAINTS: 1. Minimum tokens consumed
                 2. Minimum cost spent
```

---

## How This Framework Works

Claude Code reads configuration in this order (layers):

```
Layer 1: ~/.claude/CLAUDE.md        ← YOUR personal rules (this framework)
Layer 2: [repo]/.claude/            ← Org/project rules
Layer 3: [repo]/apps/*/CLAUDE.md    ← Module rules
```

**Your personal layer loads FIRST — always.**
It works on every repo, every project, every org — without changing anything.

---

## What Each Component Does

| Component | Job | Token Impact |
|---|---|---|
| `CLAUDE.md` | Your global rules — output format, style, forbidden ops | 🟢 Saves: replaces re-exploration |
| `settings.json` | Registers hooks, sets Sonnet model, denies dangerous commands | Foundation |
| `pre_tool_use.py` | Blocks out-of-scope reads + logs every tool call | 🟢 Saves: 10K–30K per session |
| `post_tool_use.py` | Validates every write inline — no "fix later" sessions | 🟢 Saves: 1 full session per error |
| `pre_compact.py` | Preserves task state before compaction | 🟢 Saves: 5K–10K per compaction |
| `my-output-format.md` | Teaches Claude your exact output preferences | 🟢 Saves: no re-explanation |
| `my-code-style.md` | Teaches Claude your coding preferences | 🟢 Saves: no re-explanation |
| `sonnet-best-practices.md` | How to get Opus-level quality from Sonnet | 🟢 Better quality, lower cost |
| Session log | Full audit trail of every file Claude touches | Visibility |

---

## Daily Workflow

```
1. Write a spec for your feature (use templates/spec-template.md)
2. Start Claude with scope enforcement:
   ACTIVE_SPEC=specs/my-feature.md claude
3. Use Shift+Tab (Plan Mode) before any multi-file work
4. Run /compact at 70-75% context (not 90%+)
5. Run /clear between completely different tasks
6. Check ~/.claude/logs/session.log to see what Claude touched
```

---

## Session Checklist (Before Opening Claude)

- [ ] Spec exists for this feature
- [ ] ACTIVE_SPEC is set (if doing feature work)
- [ ] .claudeignore exists in this repo (add it if not)
- [ ] I have one clear goal for this session (not two)

---

## Session Checklist (During Session)

- [ ] Used Plan Mode (Shift+Tab) before multi-file changes
- [ ] Running /compact at 70–75% — not waiting for 90%+
- [ ] Staying on one goal — not mixing tasks

---

## Token Saving Ranked (Do These First)

```
Rank 1: .claudeignore in every repo          → 40–80% token reduction
Rank 2: pre_tool_use hook + ACTIVE_SPEC      → blocks out-of-scope reads
Rank 3: Skills files (stop re-explanation)  → replaces source exploration
Rank 4: CLAUDE.md (global rules loaded)     → no pattern re-derivation
Rank 5: 6-phase pipeline (focused sessions) → no giant expensive sessions
Rank 6: pre_compact hook                    → no re-derivation after compact
Rank 7: post_tool_use hook                  → no "fix errors" new sessions
```

---

## See Your Costs in Real Time

```bash
# Watch the session log live while Claude works:
tail -f ~/.claude/logs/session.log

# Count how many file reads in last session:
grep "Read" ~/.claude/logs/session.log | wc -l

# See what was blocked:
grep "BLOCKED" ~/.claude/logs/session.log
```

---

## Quick Reference Card

```
╔══════════════════════════════════════════════════════════════╗
║  START: ACTIVE_SPEC=spec.md claude                          ║
║  PLAN:  Shift+Tab before >3 file changes                    ║
║  MID:   /compact at 70–75% context                          ║
║  SWAP:  /clear between different tasks                      ║
║  LOG:   tail -f ~/.claude/logs/session.log                  ║
╠══════════════════════════════════════════════════════════════╣
║  AVOID: Agents for sequential tasks                         ║
║  AVOID: One giant session for full features                 ║
║  AVOID: /compact at 90%+ (too late)                         ║
║  AVOID: Multiple goals in one session                       ║
║  AVOID: CLAUDE.md over 3,000 tokens                         ║
╚══════════════════════════════════════════════════════════════╝
```
