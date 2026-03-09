#!/usr/bin/env python3
"""
~/.claude/hooks/pre_compact.py
═══════════════════════════════════════════════════════════════════
Personal PreCompact Hook — Context Preservation

Fires BEFORE Claude compacts (summarizes) the conversation.

THE PROBLEM THIS SOLVES:
  When a session gets long, Claude compacts old messages to free context.
  Without this hook, compaction loses:
    - Which task Claude was working on
    - Which files were already modified
    - Which acceptance criteria are complete vs pending
    - Key decisions made earlier in the session
  Claude then re-derives all of this: costs 5,000–10,000 tokens.

WHAT THIS HOOK DOES:
  Builds a structured snapshot BEFORE compaction happens.
  Claude Code injects this snapshot into the compacted context.
  Claude resumes with full task awareness — zero re-derivation cost.

ENVIRONMENT VARIABLES:
  ACTIVE_SPEC  — path to current feature spec
  TASKS_JSON   — path to tasks.json (default: .claude/tasks.json)
═══════════════════════════════════════════════════════════════════
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path


# ── Task State Loading ──────────────────────────────────────────────
def load_current_task(tasks_json_path: str) -> dict | None:
    """Find the first in-progress task in tasks.json."""
    path = tasks_json_path or ".claude/tasks.json"
    if not os.path.exists(path):
        return None
    try:
        with open(path) as f:
            data = json.load(f)
        # Find in_progress task first, then fall back to first pending
        for task in data.get("tasks", []):
            if task.get("status") == "in_progress":
                return task
        for task in data.get("tasks", []):
            if task.get("status") == "pending":
                return task
    except Exception:
        pass
    return None


def load_completed_tasks(tasks_json_path: str) -> list[str]:
    """Return IDs and descriptions of completed tasks."""
    path = tasks_json_path or ".claude/tasks.json"
    if not os.path.exists(path):
        return []
    try:
        with open(path) as f:
            data = json.load(f)
        completed = []
        for task in data.get("tasks", []):
            if task.get("status") == "done":
                completed.append(f"✓ [{task.get('id','?')}] {task.get('description','')}")
        return completed
    except Exception:
        return []


# ── Spec Summary Loading ────────────────────────────────────────────
def load_spec_summary(spec_path: str) -> str:
    """Extract Goal and Acceptance Criteria from spec file."""
    if not spec_path or not os.path.exists(spec_path):
        return ""
    try:
        with open(spec_path) as f:
            content = f.read()
        sections = []
        for section_name in ["## Goal", "## Objective", "## Acceptance Criteria",
                              "## Definition of Done"]:
            match = re.search(
                rf"{re.escape(section_name)}\n(.*?)(?=\n##|\Z)",
                content, re.DOTALL
            )
            if match:
                body = match.group(1).strip()
                # Truncate long sections
                if len(body) > 500:
                    body = body[:500] + "\n  ...(truncated)"
                sections.append(f"{section_name}\n{body}")
        return "\n\n".join(sections)
    except Exception:
        return ""


# ── Snapshot Builder ────────────────────────────────────────────────
def build_snapshot() -> str:
    """Build the full context snapshot to inject before compaction."""
    spec_path  = os.environ.get("ACTIVE_SPEC", "").strip()
    tasks_json = os.environ.get("TASKS_JSON", ".claude/tasks.json").strip()
    timestamp  = datetime.now().strftime("%Y-%m-%d %H:%M")

    lines = [
        "═" * 60,
        "  COMPACTION CONTEXT SNAPSHOT",
        f"  Captured: {timestamp}",
        "═" * 60,
        "",
    ]

    # Active spec summary
    if spec_path:
        lines.append(f"ACTIVE SPEC: {spec_path}")
        summary = load_spec_summary(spec_path)
        if summary:
            lines.append(summary)
        else:
            lines.append("  (spec found but no Goal/Criteria sections parsed)")
        lines.append("")

    # Completed tasks
    completed = load_completed_tasks(tasks_json)
    if completed:
        lines.append("COMPLETED TASKS:")
        lines.extend(f"  {t}" for t in completed)
        lines.append("")

    # Current in-progress task
    current = load_current_task(tasks_json)
    if current:
        lines.append("CURRENT TASK (IN PROGRESS):")
        lines.append(f"  ID:          {current.get('id', 'unknown')}")
        lines.append(f"  Description: {current.get('description', '')}")

        files = current.get("files", [])
        if files:
            lines.append(f"  Files:       {', '.join(files)}")

        criteria = current.get("acceptance_criteria", [])
        if criteria:
            lines.append("  Criteria:")
            for c in criteria:
                if isinstance(c, dict):
                    status = "✓" if c.get("done") else "○"
                    lines.append(f"    {status} {c.get('description', c)}")
                else:
                    lines.append(f"    ○ {c}")
        lines.append("")

    # Personal framework reminders — ALWAYS carry these forward
    lines.extend([
        "PERSONAL FRAMEWORK RULES (carry forward — do not re-derive):",
        "  • Output: concise — no walls of text, no re-summaries",
        "  • Scope: only touch files listed in ACTIVE_SPEC",
        "  • Files: prefer diffs over full rewrites (<30% change)",
        "  • Style: TASK/FILES/APPROACH header before starting work",
        "  • Errors: fix inline — do not defer to a new session",
        "  • Tokens: do not read files not explicitly needed",
        "═" * 60,
    ])

    return "\n".join(lines)


# ── Main ───────────────────────────────────────────────────────────
def main():
    # Read input (may be empty for PreCompact)
    try:
        input_data = json.load(sys.stdin)
    except Exception:
        input_data = {}

    snapshot = build_snapshot()

    # Claude Code prepends additional_context to the compaction prompt
    output = {"additional_context": snapshot}
    print(json.dumps(output))


if __name__ == "__main__":
    main()
