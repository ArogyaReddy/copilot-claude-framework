#!/usr/bin/env python3
"""
~/.claude/hooks/pre_tool_use.py
═══════════════════════════════════════════════════════════════════
Personal PreToolUse Hook — Gatekeeper + Session Logger

Fires BEFORE every Claude tool call (Read, Write, Edit, Bash, etc.)

WHAT THIS DOES:
  1. Logs every tool call to ~/.claude/logs/session.log
  2. Blocks dangerous bash commands (always active)
  3. Enforces spec scope (active when ACTIVE_SPEC env var is set)
  4. Warns when token usage hits 75% of context limit
  5. Fails open (never blocks if uncertain — better to approve than break)

HOW TO ACTIVATE SCOPE ENFORCEMENT:
  ACTIVE_SPEC=specs/my-feature.md claude

HOW TO DISABLE SCOPE ENFORCEMENT TEMPORARILY:
  unset ACTIVE_SPEC

VIEW YOUR SESSION LOG:
  tail -f ~/.claude/logs/session.log
═══════════════════════════════════════════════════════════════════
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path


# ── Configuration ──────────────────────────────────────────────────
LOG_FILE = os.path.expanduser(
    os.environ.get("CLAUDE_LOG", "~/.claude/logs/session.log")
)
TOKEN_WARNING_THRESHOLD = 0.75   # Warn at 75% context usage
TOKEN_LIMIT = 160_000            # Practical usable limit


# ── Logging ────────────────────────────────────────────────────────
def log(tool_name: str, detail: str, decision: str = "APPROVED"):
    """Append one line to the session log."""
    try:
        log_path = Path(LOG_FILE)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # Pad columns for readable log
        entry = f"{timestamp} | {decision:8} | {tool_name:12} | {detail}\n"
        with open(log_path, "a") as f:
            f.write(entry)
    except Exception:
        pass  # Never let logging break the hook


# ── Spec Scope Loading ──────────────────────────────────────────────
def load_spec_scope(spec_path: str) -> tuple[list[str], list[str]]:
    """
    Parse allowed and forbidden paths from spec file.
    Looks for:
      ## Files In Scope
      ## Files Out of Scope
    """
    if not spec_path or not os.path.exists(spec_path):
        return [], []

    try:
        with open(spec_path) as f:
            content = f.read()
    except Exception:
        return [], []

    in_scope: list[str] = []
    out_of_scope: list[str] = []

    # Parse "## Files In Scope" section
    in_scope_match = re.search(
        r"## Files In Scope\n(.*?)(?=\n##|\Z)", content, re.DOTALL
    )
    if in_scope_match:
        for line in in_scope_match.group(1).strip().split("\n"):
            # Strip list markers and inline comments
            clean = line.strip().lstrip("- ").split("(")[0].split("#")[0].strip()
            if clean and not clean.startswith("<!--"):
                in_scope.append(clean)

    # Parse "## Files Out of Scope" section
    out_scope_match = re.search(
        r"## Files Out of Scope\n(.*?)(?=\n##|\Z)", content, re.DOTALL
    )
    if out_scope_match:
        for line in out_scope_match.group(1).strip().split("\n"):
            clean = line.strip().lstrip("- ").split("(")[0].split("#")[0].strip()
            if clean and not clean.startswith("<!--"):
                out_of_scope.append(clean)

    return in_scope, out_of_scope


def is_path_forbidden(path: str, out_of_scope: list[str]) -> bool:
    """Return True if path matches any out-of-scope pattern."""
    norm = path.lstrip("./")
    for forbidden in out_of_scope:
        f = forbidden.strip()
        if not f:
            continue
        # Match exact path or path under directory
        if norm == f or norm.startswith(f.rstrip("/") + "/"):
            return True
    return False


def is_path_allowed(path: str, in_scope: list[str]) -> bool:
    """Return True if path matches any in-scope pattern (or no scope defined)."""
    if not in_scope:
        return True   # No scope declared = allow all
    norm = path.lstrip("./")
    for allowed in in_scope:
        a = allowed.strip()
        if not a:
            continue
        if norm == a or norm.startswith(a.rstrip("/") + "/"):
            return True
    return False


# ── Bash Safety ────────────────────────────────────────────────────
DANGEROUS_PATTERNS: list[tuple[str, str]] = [
    (r"rm\s+-rf\s+[/~]",              "Destructive rm -rf on root/home path"),
    (r"rm\s+-rf\s+\*",                "Destructive rm -rf with wildcard"),
    (r">\s*/etc/",                    "Redirect to /etc/ system directory"),
    (r"curl[^|]*\|\s*(ba)?sh",        "curl piped to shell — remote code execution risk"),
    (r"wget[^|]*\|\s*(ba)?sh",        "wget piped to shell — remote code execution risk"),
    (r"npm\s+publish",                "npm publish requires explicit human confirmation"),
    (r"yarn\s+publish",               "yarn publish requires explicit human confirmation"),
    (r"git\s+push\s+.*--force",       "Force push requires explicit human confirmation"),
    (r"git\s+push\s+-f\b",            "Force push requires explicit human confirmation"),
    (r"\bDROP\s+TABLE\b",             "Destructive SQL — requires explicit human confirmation"),
    (r"\bDELETE\s+FROM\s+\w+\s*;",   "Unfiltered DELETE — requires explicit human confirmation"),
    (r"sudo\s+rm",                    "sudo rm requires explicit human confirmation"),
    (r"chmod\s+777",                  "chmod 777 is a security risk"),
    (r":\(\)\{.*\}.*;",               "Fork bomb pattern detected"),
]


def check_bash_command(command: str) -> dict | None:
    """
    Block dangerous bash patterns.
    Returns a block decision dict, or None if safe.
    """
    for pattern, reason in DANGEROUS_PATTERNS:
        if re.search(pattern, command, re.IGNORECASE):
            return {
                "decision": "block",
                "reason": (
                    f"🚫 PERSONAL HOOK BLOCKED: {reason}.\n"
                    f"Command: {command[:100]}\n"
                    f"If you genuinely need this, ask the user for explicit confirmation first."
                )
            }
    return None


# ── Token Budget Warning ────────────────────────────────────────────
def check_token_budget(token_usage: dict):
    """Emit a warning to stderr when context is getting full."""
    if not token_usage:
        return
    used = token_usage.get("input_tokens", 0) + token_usage.get("output_tokens", 0)
    pct = used / TOKEN_LIMIT
    if pct >= TOKEN_WARNING_THRESHOLD:
        level = "🔴 CRITICAL" if pct >= 0.90 else "⚠️  WARNING"
        sys.stderr.write(
            f"\n{level}: Context {pct:.0%} full ({used:,}/{TOKEN_LIMIT:,} tokens). "
            f"{'Run /compact NOW before quality degrades.' if pct >= 0.90 else 'Consider /compact soon.'}\n\n"
        )


# ── Main ───────────────────────────────────────────────────────────
def main():
    # Read tool call from stdin
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, Exception):
        # Fail open — if we can't parse, approve
        print(json.dumps({"decision": "approve"}))
        return

    tool_name   = input_data.get("tool_name", "")
    tool_input  = input_data.get("tool_input", {})
    token_usage = input_data.get("token_usage", {})

    # ── Determine detail for logging ───────────────────────────────
    if tool_name in ("Read", "Write", "Edit", "MultiEdit"):
        detail = tool_input.get("file_path", tool_input.get("path", ""))
    elif tool_name == "Bash":
        detail = tool_input.get("command", "")[:120]
    elif tool_name == "TodoWrite":
        detail = "(task list update)"
    elif tool_name == "Task":
        detail = str(tool_input.get("description", ""))[:80]
    else:
        detail = str(tool_input)[:80]

    # ── Token budget warning ───────────────────────────────────────
    check_token_budget(token_usage)

    # ── Bash safety check (always active) ─────────────────────────
    if tool_name == "Bash":
        command = tool_input.get("command", "")
        result = check_bash_command(command)
        if result:
            log(tool_name, detail[:80], "BLOCKED")
            print(json.dumps(result))
            return

    # ── Scope enforcement (active when ACTIVE_SPEC is set) ─────────
    spec_path = os.environ.get("ACTIVE_SPEC", "").strip()
    if spec_path and tool_name in ("Read", "Write", "Edit", "MultiEdit"):
        file_path = tool_input.get("file_path", tool_input.get("path", ""))
        if file_path:
            # Normalize path
            norm_path = file_path.lstrip("./")

            in_scope, out_of_scope = load_spec_scope(spec_path)

            # Out-of-scope check first (explicit forbids take priority)
            if is_path_forbidden(norm_path, out_of_scope):
                reason = (
                    f"🚫 SCOPE VIOLATION: '{file_path}' is explicitly out-of-scope "
                    f"in {spec_path}.\n"
                    f"Check the spec's '## Files Out of Scope' section.\n"
                    f"If this file is needed, update the spec first."
                )
                log(tool_name, detail[:80], "BLOCKED")
                print(json.dumps({"decision": "block", "reason": reason}))
                return

            # In-scope check (only enforce if scope is declared)
            if in_scope and not is_path_allowed(norm_path, in_scope):
                allowed_preview = ", ".join(in_scope[:4])
                if len(in_scope) > 4:
                    allowed_preview += f"... (+{len(in_scope)-4} more)"
                reason = (
                    f"🚫 SCOPE VIOLATION: '{file_path}' is not in the spec's allowed files.\n"
                    f"Allowed: {allowed_preview}\n"
                    f"Spec: {spec_path}\n"
                    f"If this file is needed, add it to '## Files In Scope' first."
                )
                log(tool_name, detail[:80], "BLOCKED")
                print(json.dumps({"decision": "block", "reason": reason}))
                return

    # ── All checks passed — log and approve ───────────────────────
    log(tool_name, detail[:80], "APPROVED")
    print(json.dumps({"decision": "approve"}))


if __name__ == "__main__":
    main()
