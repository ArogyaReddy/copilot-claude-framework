#!/usr/bin/env python3
"""
.claude/hooks/post_tool_use.py
═══════════════════════════════════════════════════════════════════
PostToolUse Hook — Automated Validation

Fires AFTER every Write/Edit tool call.
Automatically runs linting and type checking on changed files.
Claude sees the results immediately and fixes inline —
eliminating the need for a separate expensive "review and fix" session.

WHAT THIS SAVES:
  Without hook: Claude writes → session ends → new session to fix errors
  With hook:    Claude writes → errors surfaced → Claude fixes in same session
  Savings: ~1 full session per file that would have had errors

SETUP:
  chmod +x .claude/hooks/post_tool_use.py
  Register in .claude/settings.json (see bottom)
═══════════════════════════════════════════════════════════════════
"""

import json
import os
import subprocess
import sys


def run_command(cmd: list[str], cwd: str = ".") -> tuple[int, str, str]:
    """Run a shell command, return (returncode, stdout, stderr)."""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=cwd,
            timeout=30,
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return 1, "", "Command timed out after 30 seconds"
    except FileNotFoundError:
        return 1, "", f"Command not found: {cmd[0]}"


def get_project_root(file_path: str) -> str:
    """Walk up from file to find package.json root."""
    directory = os.path.dirname(os.path.abspath(file_path))
    while directory != "/":
        if os.path.exists(os.path.join(directory, "package.json")):
            return directory
        directory = os.path.dirname(directory)
    return "."


def validate_typescript(file_path: str, project_root: str) -> list[str]:
    """Run TypeScript type check on the changed file."""
    issues = []
    code, stdout, stderr = run_command(
        ["npx", "tsc", "--noEmit", "--skipLibCheck", file_path],
        cwd=project_root,
    )
    if code != 0:
        output = stdout + stderr
        if output.strip():
            issues.append(f"TypeScript errors in {file_path}:\n{output[:2000]}")
    return issues


def validate_eslint(file_path: str, project_root: str) -> list[str]:
    """Run ESLint on the changed file."""
    issues = []
    code, stdout, stderr = run_command(
        ["npx", "eslint", "--max-warnings=0", file_path],
        cwd=project_root,
    )
    if code != 0:
        output = stdout + stderr
        if output.strip():
            issues.append(f"ESLint issues in {file_path}:\n{output[:2000]}")
    return issues


def validate_python(file_path: str) -> list[str]:
    """Run basic Python syntax check."""
    issues = []
    code, stdout, stderr = run_command(["python3", "-m", "py_compile", file_path])
    if code != 0:
        issues.append(f"Python syntax error in {file_path}:\n{stderr[:1000]}")
    return issues


def main():
    try:
        input_data = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)

    tool_name = input_data.get("tool_name", "")
    tool_input = input_data.get("tool_input", {})
    tool_response = input_data.get("tool_response", {})

    # Only run on successful write/edit operations
    if tool_name not in ("Write", "Edit", "MultiEdit"):
        sys.exit(0)

    # Check the operation succeeded
    if tool_response.get("error"):
        sys.exit(0)

    file_path = tool_input.get("file_path", tool_input.get("path", ""))
    if not file_path or not os.path.exists(file_path):
        sys.exit(0)

    all_issues = []

    # TypeScript / JavaScript validation
    if file_path.endswith((".ts", ".tsx")):
        project_root = get_project_root(file_path)
        all_issues.extend(validate_typescript(file_path, project_root))
        all_issues.extend(validate_eslint(file_path, project_root))

    elif file_path.endswith((".js", ".jsx")):
        project_root = get_project_root(file_path)
        all_issues.extend(validate_eslint(file_path, project_root))

    # Python validation
    elif file_path.endswith(".py"):
        all_issues.extend(validate_python(file_path))

    # Report issues back to Claude
    if all_issues:
        print("\n" + "═" * 60)
        print("⚠  POST-WRITE VALIDATION FAILED — Fix these issues now:")
        print("═" * 60)
        for issue in all_issues:
            print(issue)
        print("═" * 60 + "\n")
        # Exit 2 signals Claude to fix the issues before continuing
        sys.exit(2)
    else:
        print(f"✓  Validation passed: {file_path}")
        sys.exit(0)


if __name__ == "__main__":
    main()


# ═══════════════════════════════════════════════════════════════════
# REGISTRATION — Add this to .claude/settings.json:
# ═══════════════════════════════════════════════════════════════════
# {
#   "hooks": {
#     "PostToolUse": [
#       {
#         "matcher": "Write|Edit|MultiEdit",
#         "hooks": [{
#           "type": "command",
#           "command": "python3 .claude/hooks/post_tool_use.py"
#         }]
#       }
#     ]
#   }
# }
