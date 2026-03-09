# Copilot Personal Framework
# ════════════════════════════════════════════════════════════════
# Your personal control layer for GitHub Copilot (Claude Sonnet 4.6)
# inside VS Code.
# ════════════════════════════════════════════════════════════════

## How This Is Different from the CLI Framework

```
CLI Framework (~/.claude/)          Copilot Framework (this folder)
────────────────────────────────    ─────────────────────────────────────
Hooks fire automatically            No hooks — discipline replaces them
CLAUDE.md auto-loads                copilot-instructions.md auto-loads (per repo)
.claudeignore enforced by code      Scope stated explicitly in prompts
Session log auto-generated          No auto-log — you see the chat
Scope blocked by pre_tool_use       Scope followed by instruction
```

**The core difference:** In Copilot, YOU are the hook.
Your structured prompts replace what the Python hooks did automatically.
The framework gives you the templates and habits to do this consistently.

---

## The Two Auto-Loading Mechanisms in VS Code Copilot

### 1. Repository-Level Instructions (per repo)
File: `.github/copilot-instructions.md` inside any repo

Copilot reads this automatically for every chat in that repo.
→ Put your org rules, stack, conventions here per project.
→ Template: `repo-setup/copilot-instructions-template.md`

### 2. User-Level Instructions (global, all repos)
VS Code setting: `github.copilot.chat.codeGeneration.instructions`

This is YOUR personal global rules — equivalent to `~/.claude/CLAUDE.md`.
→ Setup: `vscode-settings/settings-snippet.json`
→ Content: points Copilot to your personal skills files

---

## Framework File Map

```
copilot-framework/
│
├── README.md                          ← This file
├── INSTALL.md                         ← Step-by-step setup guide
│
├── vscode-settings/
│   ├── settings-snippet.json          ← Paste into VS Code settings.json
│   └── keybindings-snippet.json       ← Optional productivity keybindings
│
├── repo-setup/
│   └── copilot-instructions-template.md  ← Copy to .github/ in each repo
│
├── skills/
│   ├── my-output-format.md            ← Attach with #file: for output rules
│   ├── my-code-style.md               ← Attach with #file: for coding style
│   └── sonnet-best-practices.md       ← Attach for complex tasks
│
└── templates/
    ├── prompt-template.md             ← Structured prompt — copy/paste every time
    ├── spec-template.md               ← Feature spec template
    └── chat-session-checklist.md      ← Before/during/after checklist
```

---

## Daily Workflow

```
For any non-trivial task:
  1. Open Copilot chat (Ctrl+Shift+I or Cmd+Shift+I)
  2. Attach relevant files: type #file: and select
  3. Use structured prompt (FILE/GOAL/CONTEXT/CONSTRAINTS/OUTPUT)
  4. One goal per chat window — /clear between different tasks
  5. For complex tasks: attach skills files at the start

Quick questions:
  Just ask — Copilot handles short, simple questions well without setup
```

---

## The Two Laws — Same As CLI Framework

```
TWO OUTCOMES:    1. Best quality output from Copilot
                 2. Copilot follows YOUR rules, YOUR style

TWO CONSTRAINTS: 1. Minimum tokens consumed
                 2. Minimum cost spent
```
