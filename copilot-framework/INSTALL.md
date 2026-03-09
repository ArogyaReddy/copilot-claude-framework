# Copilot Framework — Installation Guide
# ════════════════════════════════════════════════════════════════
# One-time setup. 15 minutes. Works on every VS Code project.
# ════════════════════════════════════════════════════════════════

## Step 1 — Add Your Personal Global Rules to VS Code

These rules load in EVERY Copilot chat, on any repo, automatically.

1. Open VS Code settings:
   - Mac: `Cmd+Shift+P` → "Open User Settings (JSON)"
   - Windows: `Ctrl+Shift+P` → "Open User Settings (JSON)"

2. Add the contents of `vscode-settings/settings-snippet.json`
   into your `settings.json` file.

3. Update the `text` field inside the instructions to point to
   YOUR skills files path. Example:
   ```
   "text": "Read /Users/yourname/.copilot-skills/my-output-format.md"
   ```

---

## Step 2 — Copy Skills Files to a Permanent Location

Your skills files need to live somewhere stable that Copilot can reference.

```bash
# Create your personal Copilot skills directory
mkdir -p ~/.copilot-skills

# Copy the skills files there
cp /path/to/copilot-framework/skills/*.md ~/.copilot-skills/
```

Then update your VS Code settings (from Step 1) to reference this path.

---

## Step 3 — Set Up Each Repo (Per-Project Instructions)

For every repo you work in:

```bash
# Navigate to your repo
cd /path/to/your/repo

# Create the GitHub directory if it doesn't exist
mkdir -p .github

# Copy the template
cp /path/to/copilot-framework/repo-setup/copilot-instructions-template.md \
   .github/copilot-instructions.md

# Edit it for this specific repo/project
# Fill in: tech stack, naming conventions, forbidden ops, skill file paths
```

Copilot reads `.github/copilot-instructions.md` automatically for
every chat session in that repo.

---

## Step 4 — Copy Templates to Your Working Directory

```bash
mkdir -p ~/copilot-templates
cp /path/to/copilot-framework/templates/*.md ~/copilot-templates/
```

Keep the prompt template open in a VS Code tab for easy copy-paste.

---

## Step 5 — Learn the 3 Copilot Attach Methods

### Method A — #file: reference (most common)
Type `#file:` in the chat box and VS Code shows a file picker.
```
#file:src/auth/tokenService.ts
#file:.copilot-skills/my-output-format.md
GOAL: Add revokeAllTokens function
```

### Method B — @workspace (searches whole repo)
Use `@workspace` to let Copilot search the repo for relevant context.
```
@workspace where is the Redis client initialized?
```
⚠ Use sparingly — @workspace reads broadly and uses more tokens.

### Method C — Drag and drop
Drag any file from VS Code Explorer into the Copilot chat input.

---

## Step 6 — Verify It Works

Open Copilot chat and type:
```
What are your output format rules for this session?
```

If setup is correct, Copilot will describe the rules from your
`my-output-format.md` file or your VS Code custom instructions.

---

## Copying to Your Office Laptop

```bash
# Zip the entire copilot-framework folder
zip -r copilot-framework.zip /path/to/copilot-framework/

# On the new machine:
# 1. Unzip
# 2. Follow Steps 1-4 above
# 3. Done — same framework, same behavior
```

---

## Troubleshooting

**Copilot not following my output rules?**
- Check that `settings.json` has the instructions block (Step 1)
- Manually attach `#file:~/.copilot-skills/my-output-format.md`
- Start the message with: "Follow the output format in the attached file."

**copilot-instructions.md not being read?**
- File must be exactly at `.github/copilot-instructions.md` in repo root
- Restart VS Code after adding the file

**Responses too long / too verbose?**
- Attach `#file:~/.copilot-skills/my-output-format.md` and say:
  "Apply these output rules to all responses in this chat."

**Want to test right now (without full setup)?**
- Open a new Copilot chat
- Drag `skills/my-output-format.md` into the chat
- Say: "Apply these output rules now. Then [your actual question]."
