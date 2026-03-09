#!/usr/bin/env python3
"""
~/.claude/hooks/post_tool_use.py
═══════════════════════════════════════════════════════════════════
Personal PostToolUse Hook — Inline Validator + Write Logger

Fires AFTER every Write / Edit / MultiEdit tool call.

WHAT THIS DOES:
  1. Logs every write/edit to ~/.claude/logs/session.log
  2. Runs the right validator for the file type:
       .ts / .tsx  → TypeScript type check + ESLint
       .js / .jsx  → ESLint
       .py         → Python syntax check
       .json       → JSON syntax validation
  3. Reports errors back to Claude IMMEDIATELY in the same session
     → Claude fixes inline → NO new session needed for error fixes

WHY THIS SAVES MONEY:
  Without: Claude writes → session ends → new session to fix errors
           Cost: 1 full extra session (~$0.15–0.50)
  With:    Claude writes → errors shown → Claude fixes NOW
           Cost: ~200 tokens for the error output
═══════════════════════════════════════════════════════════════════
"""

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path


# ── Configuration ──────────────────────────────────────────────────
LOG_FILE = os.path.expanduser(
    os.environ.get("CLAUDE_LOG", "~/.claude/logs/session.log")
)
COMMAND_TIMEOUT = 30  # seconds


# ── Logging ────────────────────────────────────────────────────────
def log_write(file_path: str, had_errors: bool):
    """Log a write event with pass/fail indicator."""
    try:
        log_path = Path(LOG_FILE)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        status = "FAIL    " if had_errors else "PASS    "
        entry = f"{timestamp} | {status} | {'Write+Validate':12} | {file_path}\n"
        with open(log_path, "a") as f:
            f.write(entry)
    except Exception:
        pass


# ── Command Runner ─────────────────────────────────────────────────
def run(cmd: list[str], cwd: str = ".") -> tuple[int, str]:
    """Run a command. Return (returncode, combined_output)."""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=cwd,
            timeout=COMMAND_TIMEOUT,
        )
        return result.returncode, (result.stdout + result.stderr).strip()
    except subprocess.TimeoutExpired:
        return 1, f"Validation timed out after {COMMAND_TIMEOUT}s"
    except FileNotFoundError:
        return 0, ""  # Tool not installed — skip silently


def find_package_root(file_path: str) -> str:
    """Walk up the directory tree to find the nearest package.json."""
    directory = Path(file_path).resolve().parent
    while directory != directory.parent:
        if (directory / "package.json").exists():
            return str(directory)
        directory = directory.parent
    return "."


# ── Validators ─────────────────────────────────────────────────────
def validate_typescript(file_path: str) -> list[str]:
    """Run tsc --noEmit and ESLint on a TypeScript file."""
    issues = []
    root = find_package_root(file_path)

    # TypeScript type check
    code, output = run(
        ["npx", "tsc", "--noEmit", "--skipLibCheck", file_path],
        cwd=root
    )
    if code != 0 and output:
        issues.append(f"TypeScript errors in {file_path}:\n{output[:1500]}")

    # ESLint
    code, output = run(
        ["npx", "eslint", "--max-warnings=0", "--format=compact", file_path],
        cwd=root
    )
    if code != 0 and output:
        issues.append(f"ESLint issues in {file_path}:\n{output[:1500]}")

    return issues


def validate_javascript(file_path: str) -> list[str]:
    """Run ESLint on a JavaScript file."""
    issues = []
    root = find_package_root(file_path)
    code, output = run(
        ["npx", "eslint", "--max-warnings=0", "--format=compact", file_path],
        cwd=root
    )
    if code != 0 and output:
        issues.append(f"ESLint issues in {file_path}:\n{output[:1500]}")
    return issues


def validate_python(file_path: str) -> list[str]:
    """Run Python syntax check."""
    issues = []
    code, output = run(["python3", "-m", "py_compile", file_path])
    if code != 0 and output:
        issues.append(f"Python syntax error in {file_path}:\n{output[:1000]}")
    return issues


def validate_json(file_path: str) -> list[str]:
    """Validate JSON syntax."""
    issues = []
    try:
        with open(file_path) as f:
            content = f.read()
        # Strip single-line // comments for jsonc files
        content_clean = "\n".join(
            line for line in content.split("\n")
            if not line.strip().startswith("//")
        )
        json.loads(content_clean)
    except json.JSONDecodeError as e:
        issues.append(f"JSON syntax error in {file_path}:\n  Line {e.lineno}: {e.msg}")
    except Exception:
        pass  # File read error — skip
    return issues


# ── Main ───────────────────────────────────────────────────────────
def main():
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, Exception):
        sys.exit(0)

    tool_name     = input_data.get("tool_name", "")
    tool_input    = input_data.get("tool_input", {})
    tool_response = input_data.get("tool_response", {})

    # Only run on successful write/edit operations
    if tool_name not in ("Write", "Edit", "MultiEdit"):
        sys.exit(0)

    # Skip if the operation itself errored
    if tool_response.get("error"):
        sys.exit(0)

    file_path = tool_input.get("file_path", tool_input.get("path", ""))
    if not file_path or not os.path.exists(file_path):
        sys.exit(0)

    # ── Run the right validator ─────────────────────────────────────
    all_issues: list[str] = []
    ext = Path(file_path).suffix.lower()

    if ext in (".ts", ".tsx"):
        all_issues.extend(validate_typescript(file_path))
    elif ext in (".js", ".jsx", ".mjs", ".cjs"):
        all_issues.extend(validate_javascript(file_path))
    elif ext == ".py":
        all_issues.extend(validate_python(file_path))
    elif ext == ".json":
        all_issues.extend(validate_json(file_path))

    # ── Report results ──────────────────────────────────────────────
    had_errors = bool(all_issues)
    log_write(file_path, had_errors)

    if all_issues:
        print("\n" + "═" * 62)
        print("⚠   POST-WRITE VALIDATION FAILED — Fix these before continuing")
        print("═" * 62)
        for issue in all_issues:
            print(issue)
            print()
        print("═" * 62)
        print("Fix ALL issues above. Do not proceed to the next task until resolved.\n")
        # Exit code 2 tells Claude Code: errors found, fix before continuing
        sys.exit(2)
    else:
        print(f"✓  Validated: {file_path}")
        sys.exit(0)


if __name__ == "__main__":
    main()
