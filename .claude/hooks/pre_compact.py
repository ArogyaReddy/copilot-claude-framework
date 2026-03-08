#!/usr/bin/env python3
"""
.claude/hooks/pre_compact.py
═══════════════════════════════════════════════════════════════════
PreCompact Hook — Context Preservation

Fires BEFORE Claude compacts the conversation.
Injects a structured summary of critical state so that
post-compaction quality matches pre-compaction quality.

WITHOUT THIS HOOK:
  Compaction loses: current task, files modified, pending criteria
  Result: Claude re-derives what it already knew → wasted tokens

WITH THIS HOOK:
  Compaction preserves: task state, decisions made, what's left
  Result: seamless continuation after compaction

SETUP:
  chmod +x .claude/hooks/pre_compact.py
  Register in .claude/settings.json (see bottom)
  Optionally set ACTIVE_SPEC and TASKS_JSON env vars
═══════════════════════════════════════════════════════════════════
"""

import json
import os
import sys
from datetime import datetime


def load_current_task(tasks_json_path: str) -> dict | None:
    """Load the current in-progress task from tasks.json."""
    if not tasks_json_path or not os.path.exists(tasks_json_path):
        return None
    try:
        with open(tasks_json_path) as f:
            tasks = json.load(f)
        # Find the first task that is in_progress
        for task in tasks.get("tasks", []):
            if task.get("status") == "in_progress":
                return task
    except (json.JSONDecodeError, KeyError):
        pass
    return None


def load_spec_summary(spec_path: str) -> str:
    """Extract goal and acceptance criteria from spec."""
    if not spec_path or not os.path.exists(spec_path):
        return ""
    try:
        with open(spec_path) as f:
            content = f.read()
        # Extract just Goal and Acceptance Criteria sections
        import re
        sections = []
        for section in ["## Goal", "## Acceptance Criteria"]:
            match = re.search(
                rf"{re.escape(section)}\n(.*?)(?=\n##|\Z)", content, re.DOTALL
            )
            if match:
                sections.append(f"{section}\n{match.group(1).strip()}")
        return "\n\n".join(sections)
    except Exception:
        return ""


def build_context_summary() -> str:
    """Build a structured summary to inject before compaction."""
    spec_path = os.environ.get("ACTIVE_SPEC", "")
    tasks_json = os.environ.get("TASKS_JSON", ".claude/tasks.json")

    lines = [
        "═══════════════════════════════════════════════════════",
        "COMPACTION CONTEXT SNAPSHOT",
        f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "═══════════════════════════════════════════════════════",
        "",
    ]

    # Active spec
    if spec_path:
        lines.append(f"ACTIVE SPEC: {spec_path}")
        spec_summary = load_spec_summary(spec_path)
        if spec_summary:
            lines.append(spec_summary)
        lines.append("")

    # Current task
    current_task = load_current_task(tasks_json)
    if current_task:
        lines.append("CURRENT TASK:")
        lines.append(f"  ID: {current_task.get('id', 'unknown')}")
        lines.append(f"  Description: {current_task.get('description', '')}")
        files = current_task.get("files", [])
        if files:
            lines.append(f"  Files in scope: {', '.join(files)}")
        criteria = current_task.get("acceptance_criteria", [])
        if criteria:
            lines.append("  Acceptance criteria:")
            for c in criteria:
                status = "✓" if c.get("done") else "○"
                lines.append(f"    {status} {c.get('description', c)}")
        lines.append("")

    # Remind Claude of key rules
    lines.extend([
        "CRITICAL REMINDERS (carry forward after compaction):",
        "  • Stay within spec scope — do not read out-of-scope files",
        "  • Follow CLAUDE.md conventions — no re-deriving patterns",
        "  • Use structured output format (diff preferred over full rewrite)",
        "  • Run tests after each file change",
        "═══════════════════════════════════════════════════════",
    ])

    return "\n".join(lines)


def main():
    try:
        input_data = json.load(sys.stdin)
    except json.JSONDecodeError:
        input_data = {}

    summary = build_context_summary()

    # Output the summary — Claude Code will prepend this to the compaction prompt
    output = {
        "additional_context": summary
    }
    print(json.dumps(output))


if __name__ == "__main__":
    main()


# ═══════════════════════════════════════════════════════════════════
# REGISTRATION — Add this to .claude/settings.json:
# ═══════════════════════════════════════════════════════════════════
# {
#   "hooks": {
#     "PreCompact": [
#       {
#         "matcher": "*",
#         "hooks": [{
#           "type": "command",
#           "command": "python3 .claude/hooks/pre_compact.py"
#         }]
#       }
#     ]
#   }
# }
