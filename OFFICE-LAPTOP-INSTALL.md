# Office Laptop Setup — Claude Code + GitHub Copilot
# ════════════════════════════════════════════════════════════════
# Follow this top-to-bottom. No skipping. ~20 minutes total.
# Run every command exactly as written.
# ════════════════════════════════════════════════════════════════

## Prerequisites — Do These First

- [ ] VS Code is installed
- [ ] GitHub Copilot subscription is active (check github.com/settings/copilot)
- [ ] Node.js is installed: run `node -v` — need v18+
- [ ] Python 3 is installed: run `python3 --version` — need 3.8+
- [ ] You have this `sdd-framework` folder on the machine
      (copy it via USB, zip, or `git clone` from wherever you store it)

Assume this folder is at: `~/Downloads/sdd-framework`
If it's somewhere else, replace that path in every command below.

---

# ══════════════════════════════════════════
# PART 1 — CLAUDE CODE SETUP (~10 min)
# ══════════════════════════════════════════

## C1 — Install Claude Code CLI

```bash
npm install -g @anthropic-ai/claude-code
```

Verify it installed:
```bash
claude --version
# Should print a version number like: 1.x.x
```

---

## C2 — Copy the Personal Framework to Your Home Directory

```bash
cp -r ~/Downloads/sdd-framework/framework/ ~/.claude/
```

Verify the structure looks right:
```bash
ls ~/.claude/
# Must show: CLAUDE.md  settings.json  hooks/  skills/  templates/  logs/
```

---

## C3 — Make Hooks Executable

```bash
chmod +x ~/.claude/hooks/pre_tool_use.py
chmod +x ~/.claude/hooks/post_tool_use.py
chmod +x ~/.claude/hooks/pre_compact.py
```

Verify:
```bash
ls -la ~/.claude/hooks/
# Each .py file must show -rwxr-xr-x (the x means executable)
```

---

## C4 — Install Python Dependencies

```bash
pip3 install anthropic rich
```

If pip3 is not found, try:
```bash
python3 -m pip install anthropic rich
```

---

## C5 — Verify Claude Code Loads Your Config

```bash
cd ~
claude
```

Inside the Claude prompt, type:
```
/config
```

You should see a reference to `~/.claude/settings.json`.
Type `/exit` to quit.

✅ **Claude Code is done.**

---

# ══════════════════════════════════════════
# PART 2 — GITHUB COPILOT SETUP (~10 min)
# ══════════════════════════════════════════

## P1 — Install the GitHub Copilot Extension in VS Code

1. Open VS Code
2. Press `Cmd+Shift+X` (Extensions panel)
3. Search: `GitHub Copilot`
4. Install **GitHub Copilot** (publisher: GitHub)
5. Install **GitHub Copilot Chat** (publisher: GitHub)
6. Sign in when prompted — use your GitHub account that has Copilot active

Verify: You should see the Copilot icon in the bottom status bar (not greyed out).

---

## P2 — Create Your Personal Skills Directory

```bash
mkdir -p ~/.copilot-skills
```

Copy the skills files there:
```bash
cp ~/Downloads/sdd-framework/copilot-framework/skills/*.md ~/.copilot-skills/
```

Verify:
```bash
ls ~/.copilot-skills/
# Must show: my-code-style.md  my-output-format.md  sonnet-best-practices.md
```

---

## P3 — Add Global Copilot Instructions to VS Code

1. In VS Code press `Cmd+Shift+P`
2. Type: `Open User Settings JSON` → select it
3. Your `settings.json` will open

4. Add the following block **inside the outermost `{}`** — paste it before the last `}`:

```json
"github.copilot.chat.codeGeneration.instructions": [
  {
    "text": "Read /Users/YOUR_USERNAME/.copilot-skills/my-output-format.md and apply those output rules to every response."
  },
  {
    "text": "Read /Users/YOUR_USERNAME/.copilot-skills/my-code-style.md and apply those code style rules to every response."
  }
],
"github.copilot.chat.followUps": "always"
```

5. **Replace `YOUR_USERNAME` with your actual macOS username.**
   To find it, run: `whoami` in terminal.

   Example — if `whoami` returns `arog`, the path becomes:
   `/Users/arog/.copilot-skills/my-output-format.md`

6. Save the file (`Cmd+S`)

---

## P4 — Set Up the Repo Instructions File

Do this for every repo you work in (including this one):

```bash
cd /path/to/your/repo
mkdir -p .github
cp ~/Downloads/sdd-framework/copilot-framework/repo-setup/copilot-instructions-template.md \
   .github/copilot-instructions.md
```

Then open `.github/copilot-instructions.md` and fill in:
- Tech stack (your actual languages/frameworks)
- Naming conventions
- Forbidden operations specific to that project

Copilot reads this file **automatically** for every chat in that repo.

---

## P5 — Copy Prompt Templates (Optional but Useful)

```bash
mkdir -p ~/copilot-templates
cp ~/Downloads/sdd-framework/copilot-framework/templates/*.md ~/copilot-templates/
```

---

## P6 — Verify Copilot Is Reading Your Rules

1. Open VS Code Copilot Chat (`Cmd+Shift+I` or click the chat icon)
2. Type exactly:
   ```
   What are your output format rules for this session?
   ```
3. Copilot should describe rules like "concise, short bullets, DONE: summary" etc.

If it doesn't describe your rules → see Troubleshooting below.

✅ **GitHub Copilot is done.**

---

# ══════════════════════════════════════════
# FINAL CHECK — Both Tools Working
# ══════════════════════════════════════════

**Claude Code test:**
```bash
cd ~/Downloads/sdd-framework
claude
```
Type: `What global rules are you following?`
→ Should describe rules from `~/.claude/CLAUDE.md`

**Copilot test:**
Open any repo in VS Code → open Copilot Chat → ask:
`What are your output format rules for this session?`
→ Should describe rules from your skills files

---

# ══════════════════════════════════════════
# TROUBLESHOOTING
# ══════════════════════════════════════════

**Copilot not following output rules?**
- Confirm `~/.copilot-skills/` has the `.md` files: `ls ~/.copilot-skills/`
- Confirm `settings.json` has the instructions block with the correct path
- Restart VS Code after editing `settings.json`
- Manual override: in chat type `#file:~/.copilot-skills/my-output-format.md` then ask your question

**`copilot-instructions.md` not being read?**
- File must be at exactly `.github/copilot-instructions.md` from the repo root
- Restart VS Code after creating the file

**Claude hooks not firing?**
```bash
ls -la ~/.claude/hooks/    # verify files exist and are executable
claude --debug             # shows hook execution in output
```

**`claude` command not found after npm install?**
```bash
export PATH="$PATH:$(npm root -g)/../bin"
# Then add that export to your ~/.zshrc so it persists
echo 'export PATH="$PATH:'"$(npm root -g)/../bin"'"' >> ~/.zshrc
source ~/.zshrc
```

**Python pip not found?**
```bash
python3 -m ensurepip --upgrade
python3 -m pip install anthropic rich
```
