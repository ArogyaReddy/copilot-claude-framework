# Personal Claude Framework — Installation Guide
# ════════════════════════════════════════════════════════════════
# One-time setup. Copy to any machine. Works on every project.
# Total time: ~10 minutes.
# ════════════════════════════════════════════════════════════════

## What This Does
Installs YOUR personal Claude Code control layer into ~/.claude/
This layer loads FIRST in EVERY Claude Code session — on any repo,
any project, any organization — before any org or project rules.

Result: Claude always follows your rules, your style, your process.

---

## Step 1 — Copy This Framework to Your Home Directory

```bash
# From wherever you downloaded this framework:
cp -r /path/to/sdd-framework/framework/ ~/.claude/

# Verify the structure
ls ~/.claude/
# Should show: CLAUDE.md  settings.json  hooks/  skills/  templates/  logs/
```

---

## Step 2 — Make Hooks Executable

```bash
chmod +x ~/.claude/hooks/pre_tool_use.py
chmod +x ~/.claude/hooks/post_tool_use.py
chmod +x ~/.claude/hooks/pre_compact.py
```

---

## Step 3 — Install Python Dependencies

```bash
pip install anthropic rich
```

---

## Step 4 — Verify Claude Code Sees Your Global Config

```bash
# Open Claude Code in any directory
claude

# At the prompt, type:
# /config
# You should see your ~/.claude/settings.json loaded
```

---

## Step 5 — Customize CLAUDE.md for Yourself

Open `~/.claude/CLAUDE.md` and update:
- Section "My Coding Style" — your actual preferences
- Section "My Forbidden Operations" — your personal hard rules
- Section "Org Skills Location" — path to your org's skill files

Everything else works immediately out of the box.

---

## Step 6 — Set Your Org Skills Path (Optional but Recommended)

If your organization has a Claude skills directory, tell your personal
CLAUDE.md where to find it. Edit `~/.claude/CLAUDE.md`:

```
## Org Skills Location
My org skills are at: /path/to/your/org/.claude/skills/
```

---

## Daily Usage — Start Every Session Like This

```bash
# For any feature work (activates full scope enforcement):
ACTIVE_SPEC=path/to/your-feature-spec.md claude

# For general work (personal rules still apply, no scope enforcement):
claude
```

---

## Copying to Another Machine

```bash
# Option 1: Copy the whole ~/.claude/ directory
scp -r ~/.claude/ user@other-machine:~/

# Option 2: Zip and move
zip -r my-claude-framework.zip ~/.claude/
# Copy zip to new machine, unzip into ~/
```

---

## File Map — What Each File Does

```
~/.claude/
├── CLAUDE.md              ← YOUR global rules (loads in EVERY session)
├── settings.json          ← Hooks registration + model + permissions
│
├── hooks/
│   ├── pre_tool_use.py    ← Gatekeeper: blocks scope violations + logs all tool calls
│   ├── post_tool_use.py   ← Validator: runs lint/typecheck inline after every write
│   └── pre_compact.py     ← Memory: preserves task state before compaction
│
├── skills/
│   ├── my-output-format.md      ← Tells Claude exactly how to format its output
│   ├── my-code-style.md         ← Your personal coding preferences
│   └── sonnet-best-practices.md ← How to get maximum quality from Sonnet
│
├── templates/
│   ├── prompt-template.md  ← Structured prompt format for best results
│   └── spec-template.md    ← Your personal feature spec template
│
└── logs/
    └── session.log         ← Auto-generated: every Claude tool call logged here
```

---

## Troubleshooting

**Hooks not firing?**
```bash
ls -la ~/.claude/hooks/     # Check files exist
chmod +x ~/.claude/hooks/*.py  # Make executable
claude --debug              # See hook execution
```

**Scope blocking a legitimate file?**
```bash
# Temporarily disable scope enforcement:
unset ACTIVE_SPEC
# Or add the file to your spec's "Files In Scope" section
```

**Check your session log:**
```bash
tail -50 ~/.claude/logs/session.log
```

**Reset the log:**
```bash
> ~/.claude/logs/session.log
```
