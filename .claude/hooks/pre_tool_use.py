#!/usr/bin/env python3
"""
.claude/hooks/pre_tool_use.py
═══════════════════════════════════════════════════════════════════
PreToolUse Hook — Scope Enforcement & Cost Firewall

Fires BEFORE every Claude tool call.
Blocks reads/writes outside the current spec's declared scope.
Prevents the most expensive category of wasted tokens.

HOW IT WORKS:
  1. Claude attempts a file operation (Read, Write, Edit, Bash)
  2. This hook fires before the operation executes
  3. Hook checks if the path is within the active spec's scope
  4. If out of scope → BLOCK (Claude sees the reason, adjusts)
  5. If in scope → APPROVE (operation proceeds normally)

SETUP:
  1. This file must be executable: chmod +x .claude/hooks/pre_tool_use.py
  2. Register in .claude/settings.json (see bottom of this file)
  3. When starting a session, set ACTIVE_SPEC env var:
       ACTIVE_SPEC=specs/feature-auth.md claude

SPEC SCOPE FORMAT (in your spec file):
  ## Files In Scope
  - src/auth/tokenService.ts   (modify)
  - src/auth/middleware.ts      (modify)
  - tests/auth/token.test.ts   (create)

  ## Files Out of Scope
  - libs/core/                 (read-only)
═══════════════════════════════════════════════════════════════════
"""

import json
import os
import re
import sys


def load_spec_scope(spec_path: str) -> tuple[list[str], list[str]]:
    """Parse allowed and forbidden paths from spec file."""
    if not spec_path or not os.path.exists(spec_path):
        return [], []

    with open(spec_path) as f:
        content = f.read()

    in_scope = []
    out_of_scope = []

    # Parse "## Files In Scope" section
    in_scope_match = re.search(
        r"## Files In Scope\n(.*?)(?=\n##|\Z)", content, re.DOTALL
    )
    if in_scope_match:
        for line in in_scope_match.group(1).strip().split("\n"):
            line = line.strip().lstrip("- ").split("(")[0].strip()
            if line:
                in_scope.append(line)

    # Parse "## Files Out of Scope" section
    out_scope_match = re.search(
        r"## Files Out of Scope\n(.*?)(?=\n##|\Z)", content, re.DOTALL
    )
    if out_scope_match:
        for line in out_scope_match.group(1).strip().split("\n"):
            line = line.strip().lstrip("- ").split("(")[0].strip()
            if line:
                out_of_scope.append(line)

    return in_scope, out_of_scope


def is_path_forbidden(path: str, out_of_scope: list[str]) -> bool:
    """Check if path matches any out-of-scope pattern."""
    for forbidden in out_of_scope:
        # Strip trailing (comment) annotations
        forbidden = forbidden.split("#")[0].strip()
        if path.startswith(forbidden) or path == forbidden:
            return True
    return False


def is_path_allowed(path: str, in_scope: list[str]) -> bool:
    """Check if path matches any in-scope pattern."""
    if not in_scope:
        return True  # No scope defined = allow all
    for allowed in in_scope:
        allowed = allowed.split("#")[0].strip()
        if path.startswith(allowed) or path == allowed:
            return True
    return False


def check_bash_command(command: str) -> dict | None:
    """Block dangerous bash patterns regardless of spec."""
    dangerous_patterns = [
        (r"rm\s+-rf\s+/", "Refusing destructive rm -rf on root path"),
        (r">\s*/etc/", "Refusing redirect to /etc/"),
        (r"curl.*\|\s*bash", "Refusing curl pipe to bash"),
        (r"wget.*\|\s*sh", "Refusing wget pipe to sh"),
        (r"npm publish", "npm publish requires explicit human confirmation"),
        (r"git push.*--force", "Force push requires explicit human confirmation"),
        (r"DROP\s+TABLE", "Destructive SQL requires explicit human confirmation"),
        (r"DELETE\s+FROM\s+\w+\s*;", "Unfiltered DELETE requires explicit human confirmation"),
    ]
    for pattern, reason in dangerous_patterns:
        if re.search(pattern, command, re.IGNORECASE):
            return {"decision": "block", "reason": f"HOOK BLOCKED: {reason}"}
    return None


def main():
    # Claude passes tool info via stdin as JSON
    try:
        input_data = json.load(sys.stdin)
    except json.JSONDecodeError:
        # If we can't parse, don't block — fail open
        print(json.dumps({"decision": "approve"}))
        return

    tool_name = input_data.get("tool_name", "")
    tool_input = input_data.get("tool_input", {})

    # ── Bash command safety check (always active) ──────────────────
    if tool_name == "Bash":
        command = tool_input.get("command", "")
        result = check_bash_command(command)
        if result:
            print(json.dumps(result))
            return

    # ── Scope enforcement (active when ACTIVE_SPEC is set) ─────────
    spec_path = os.environ.get("ACTIVE_SPEC", "")
    if spec_path and tool_name in ("Read", "Write", "Edit", "MultiEdit"):
        file_path = tool_input.get("file_path", tool_input.get("path", ""))

        # Normalize path (remove leading ./)
        file_path = file_path.lstrip("./")

        in_scope, out_of_scope = load_spec_scope(spec_path)

        # Check out-of-scope first (explicit forbids take priority)
        if is_path_forbidden(file_path, out_of_scope):
            print(json.dumps({
                "decision": "block",
                "reason": (
                    f"SCOPE VIOLATION: '{file_path}' is explicitly out-of-scope "
                    f"in {spec_path}. Read the spec's 'Files Out of Scope' section."
                )
            }))
            return

        # Check in-scope
        if in_scope and not is_path_allowed(file_path, in_scope):
            print(json.dumps({
                "decision": "block",
                "reason": (
                    f"SCOPE VIOLATION: '{file_path}' is not in the spec's allowed files. "
                    f"Allowed paths: {', '.join(in_scope[:5])}{'...' if len(in_scope) > 5 else ''}. "
                    f"If this file is needed, update the spec first."
                )
            }))
            return

    # ── Token budget warning ────────────────────────────────────────
    # (Claude Code surfaces this in the session UI)
    token_usage = input_data.get("token_usage", {})
    if token_usage:
        used = token_usage.get("input_tokens", 0) + token_usage.get("output_tokens", 0)
        limit = 160000  # Practical usable limit
        if used > limit * 0.75:
            # Don't block — just warn. Claude will see this.
            sys.stderr.write(
                f"\n⚠  TOKEN WARNING: {used:,}/{limit:,} tokens used ({used/limit:.0%}). "
                f"Consider /compact now before quality degrades.\n"
            )

    # Default: approve
    print(json.dumps({"decision": "approve"}))


if __name__ == "__main__":
    main()


# ═══════════════════════════════════════════════════════════════════
# REGISTRATION — Add this to .claude/settings.json:
# ═══════════════════════════════════════════════════════════════════
# {
#   "hooks": {
#     "PreToolUse": [
#       {
#         "matcher": "*",
#         "hooks": [{
#           "type": "command",
#           "command": "python3 .claude/hooks/pre_tool_use.py"
#         }]
#       }
#     ]
#   }
# }
