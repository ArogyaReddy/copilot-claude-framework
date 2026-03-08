#!/usr/bin/env python3
"""
.claude/workflow.py
═══════════════════════════════════════════════════════════════════
SDD Workflow Orchestrator — The 6-Phase Pipeline

USAGE:
  python3 .claude/workflow.py --spec specs/my-feature.md

WHAT THIS DOES:
  Guides you through all 6 phases of spec-driven development.
  Each phase runs a fresh Claude Code session with the right model,
  scope, and prompt. Prevents the #1 cost mistake: one giant session.

PHASES:
  1. SPEC PARSE   → Claude (Opus) reads spec, outputs tasks.json
  2. HUMAN GATE   → You review tasks.json before any code is written
  3. SCAFFOLD     → Claude (Sonnet) creates file structure
  4. IMPLEMENT    → Claude (Sonnet) per-task execution
  5. TEST GEN     → Claude (Sonnet) writes spec-verified tests
  6. VERIFY       → Claude (Haiku) checks output vs spec

REQUIREMENTS:
  pip install anthropic rich
  export ANTHROPIC_API_KEY=your_key
═══════════════════════════════════════════════════════════════════
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.prompt import Confirm
    console = Console()
    USE_RICH = True
except ImportError:
    USE_RICH = False
    class Console:
        def print(self, *args, **kwargs): print(*args)
        def rule(self, *args, **kwargs): print("─" * 60)
    console = Console()


# ── Models ─────────────────────────────────────────────────────────
# Sonnet-only configuration. All phases use Sonnet.
# Prompts are tuned to extract maximum precision from Sonnet.
MODELS = {
    "opus":   "claude-sonnet-4-6",   # Remapped: no Opus access
    "sonnet": "claude-sonnet-4-6",
    "haiku":  "claude-sonnet-4-6",   # Remapped: no Haiku access
}

# ── Phase definitions ───────────────────────────────────────────────
PHASES = [
    {
        "num": 1,
        "name": "SPEC PARSE",
        "model": "opus",
        "description": "Claude reads your spec and produces a structured task list",
        "automated": True,
    },
    {
        "num": 2,
        "name": "HUMAN GATE",
        "model": None,
        "description": "YOU review and approve tasks.json before any code is written",
        "automated": False,
    },
    {
        "num": 3,
        "name": "SCAFFOLD",
        "model": "sonnet",
        "description": "Claude creates the file structure (no business logic yet)",
        "automated": True,
    },
    {
        "num": 4,
        "name": "IMPLEMENT",
        "model": "sonnet",
        "description": "Claude implements each task in tasks.json (one session per task)",
        "automated": True,
    },
    {
        "num": 5,
        "name": "TEST GENERATION",
        "model": "sonnet",
        "description": "Claude writes tests against the spec's acceptance criteria",
        "automated": True,
    },
    {
        "num": 6,
        "name": "VERIFICATION",
        "model": "haiku",
        "description": "Claude verifies implementation against original spec",
        "automated": True,
    },
]


def print_phase_header(phase: dict):
    model_label = f"[{phase['model'].upper()}]" if phase['model'] else "[HUMAN]"
    console.print(f"\n{'═'*60}")
    console.print(f"  PHASE {phase['num']}: {phase['name']}  {model_label}")
    console.print(f"  {phase['description']}")
    console.print(f"{'═'*60}\n")


def load_spec(spec_path: str) -> str:
    with open(spec_path) as f:
        return f.read()


def call_claude(model_key: str, system_prompt: str, user_prompt: str) -> str:
    """Call Claude API directly."""
    try:
        import anthropic
    except ImportError:
        print("ERROR: anthropic package not installed. Run: pip install anthropic")
        sys.exit(1)

    client = anthropic.Anthropic()
    model = MODELS[model_key]

    console.print(f"  Calling {model}...")

    message = client.messages.create(
        model=model,
        max_tokens=4096,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}]
    )
    return message.content[0].text


def phase1_spec_parse(spec_path: str) -> dict:
    """Phase 1: Parse spec into structured tasks.json"""
    print_phase_header(PHASES[0])

    spec_content = load_spec(spec_path)

    system = """You are a senior engineer breaking down a feature spec into executable tasks for Claude Code.
Output ONLY valid JSON. No markdown. No explanation. Just the JSON object.

The JSON must follow this exact structure:
{
  "spec_file": "<path to spec>",
  "feature_name": "<name>",
  "generated_at": "<ISO timestamp>",
  "tasks": [
    {
      "id": "T001",
      "description": "<clear one-sentence description>",
      "type": "create|modify|test|config",
      "files": ["<file1>", "<file2>"],
      "depends_on": ["T000"],
      "acceptance_criteria": ["<criterion 1>", "<criterion 2>"],
      "skill_files": [".claude/skills/patterns/api-endpoint.md"],
      "estimated_complexity": "low|medium|high",
      "status": "pending"
    }
  ],
  "execution_order": ["T001", "T002", "T003"],
  "total_tasks": 0
}

Rules for task creation:
- Each task should touch 1-3 files maximum
- Tasks must be independently executable
- List dependencies accurately — execution order matters
- High complexity tasks should be split into multiple medium tasks
- Test tasks always depend on their implementation tasks"""

    user = f"""Break this spec into executable tasks:

SPEC FILE: {spec_path}

SPEC CONTENT:
{spec_content}

Remember: Output ONLY valid JSON. No markdown fences."""

    response = call_claude("opus", system, user)

    # Clean up response (remove markdown fences if present)
    response = response.strip()
    if response.startswith("```"):
        response = response.split("\n", 1)[1]
        response = response.rsplit("```", 1)[0]

    try:
        tasks = json.loads(response)
        tasks["generated_at"] = datetime.now().isoformat()
        tasks["spec_file"] = spec_path
    except json.JSONDecodeError as e:
        console.print(f"  ERROR: Could not parse Claude's response as JSON: {e}")
        console.print(f"  Response was:\n{response[:500]}")
        sys.exit(1)

    # Save tasks.json
    tasks_path = ".claude/tasks.json"
    os.makedirs(".claude", exist_ok=True)
    with open(tasks_path, "w") as f:
        json.dump(tasks, f, indent=2)

    console.print(f"  ✓ tasks.json written to {tasks_path}")
    console.print(f"  ✓ {tasks['total_tasks']} tasks generated")
    console.print(f"  ✓ Execution order: {' → '.join(tasks.get('execution_order', []))}")

    return tasks


def phase2_human_gate(tasks: dict) -> bool:
    """Phase 2: Human reviews and approves tasks.json"""
    print_phase_header(PHASES[1])

    console.print("  tasks.json has been written. Review it now:\n")
    console.print(f"  cat .claude/tasks.json\n")

    # Display task summary
    for task in tasks.get("tasks", []):
        status_icon = "○"
        console.print(f"  {status_icon} [{task['id']}] {task['description']}")
        console.print(f"       Files: {', '.join(task.get('files', []))}")
        console.print(f"       Complexity: {task.get('estimated_complexity', 'unknown')}")
        console.print()

    console.print("  ─────────────────────────────────────────────────")
    console.print("  Edit .claude/tasks.json if needed, then continue.")
    console.print("  ─────────────────────────────────────────────────\n")

    response = input("  Do tasks look correct? Type 'yes' to proceed, 'no' to abort: ").strip().lower()
    if response != "yes":
        console.print("\n  ✗ Workflow aborted at human gate. Edit the spec and re-run.")
        return False

    console.print("\n  ✓ Plan approved. Proceeding to Phase 3.\n")
    return True


def phase3_scaffold(spec_path: str, tasks: dict):
    """Phase 3: Generate file scaffold"""
    print_phase_header(PHASES[2])

    spec_content = load_spec(spec_path)
    tasks_summary = json.dumps(tasks, indent=2)

    system = """You are scaffolding a feature implementation.
Create empty files with the correct structure: imports, type definitions, exported function/class signatures.
NO business logic — just the skeleton.
Output a series of file creation commands in this exact format:

FILE: <path>
```typescript
<content>
```

Rules:
- Create every file listed in tasks.json
- Include all required imports based on CLAUDE.md conventions
- Define all types and interfaces
- Export all function signatures with TODO comments for implementation
- Test files: create describe blocks with it() stubs for each acceptance criterion"""

    user = f"""Create the file scaffold for this feature.

SPEC:
{spec_content}

TASKS:
{tasks_summary}

Create all files listed in the tasks with proper structure but no implementation logic."""

    response = call_claude("sonnet", system, user)

    # Parse and create files
    import re
    file_blocks = re.findall(r"FILE: (.+?)\n```(?:\w+)?\n(.*?)```", response, re.DOTALL)

    if not file_blocks:
        console.print("  NOTE: No file blocks found in response. Review scaffold manually.")
        console.print("  Claude's response saved to .claude/scaffold_output.txt")
        with open(".claude/scaffold_output.txt", "w") as f:
            f.write(response)
        return

    for file_path, content in file_blocks:
        file_path = file_path.strip()
        os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) else ".", exist_ok=True)
        with open(file_path, "w") as f:
            f.write(content)
        console.print(f"  ✓ Created: {file_path}")

    console.print(f"\n  ✓ Scaffold complete. {len(file_blocks)} files created.")


def phase4_implement(spec_path: str, tasks: dict):
    """Phase 4: Implement each task"""
    print_phase_header(PHASES[3])

    spec_content = load_spec(spec_path)
    execution_order = tasks.get("execution_order", [t["id"] for t in tasks["tasks"]])
    task_map = {t["id"]: t for t in tasks["tasks"]}

    for task_id in execution_order:
        task = task_map.get(task_id)
        if not task:
            continue

        # Skip test tasks — those go in phase 5
        if task.get("type") == "test":
            continue

        console.print(f"\n  ── Task {task_id}: {task['description']}")
        console.print(f"     Files: {', '.join(task.get('files', []))}")

        # Read skill files
        skill_context = ""
        for skill_file in task.get("skill_files", []):
            if os.path.exists(skill_file):
                with open(skill_file) as f:
                    skill_context += f"\n\nSKILL: {skill_file}\n{f.read()}"

        # Read current file contents
        file_context = ""
        for f_path in task.get("files", []):
            if os.path.exists(f_path):
                with open(f_path) as f:
                    file_context += f"\n\nFILE: {f_path}\n```\n{f.read()}\n```"

        system = """You are implementing a specific task in a larger feature.
Implement ONLY what this task describes. Do not touch other files.
Follow the patterns in CLAUDE.md exactly.
Output file changes in this format:

FILE: <path>
```typescript
<complete file content>
```

If a file needs no changes, omit it.
Always implement all acceptance criteria for this task."""

        user = f"""Implement this task:

TASK ID: {task_id}
DESCRIPTION: {task['description']}
FILES IN SCOPE: {', '.join(task.get('files', []))}
ACCEPTANCE CRITERIA: {json.dumps(task.get('acceptance_criteria', []))}

SPEC CONTEXT:
{spec_content[:2000]}

CURRENT FILE CONTENTS:
{file_context}

{f'PATTERNS TO FOLLOW:{skill_context}' if skill_context else ''}

Implement this task completely. Output only the changed files."""

        response = call_claude("sonnet", system, user)

        # Write files
        import re
        file_blocks = re.findall(r"FILE: (.+?)\n```(?:\w+)?\n(.*?)```", response, re.DOTALL)
        for file_path, content in file_blocks:
            file_path = file_path.strip()
            with open(file_path, "w") as f:
                f.write(content)
            console.print(f"     ✓ Written: {file_path}")

        # Update task status
        task["status"] = "implemented"

    # Save updated tasks
    with open(".claude/tasks.json", "w") as f:
        json.dump(tasks, f, indent=2)

    console.print("\n  ✓ All implementation tasks complete.")


def phase5_test_generation(spec_path: str, tasks: dict):
    """Phase 5: Generate tests against spec acceptance criteria"""
    print_phase_header(PHASES[4])

    spec_content = load_spec(spec_path)

    # Gather all implemented files for context
    all_files = []
    for task in tasks["tasks"]:
        all_files.extend(task.get("files", []))
    all_files = list(set(all_files))

    file_context = ""
    for f_path in all_files:
        if os.path.exists(f_path) and not f_path.endswith(".test.ts"):
            try:
                with open(f_path) as f:
                    file_context += f"\n\nFILE: {f_path}\n```\n{f.read()}\n```"
            except Exception:
                pass

    system = """You are writing tests that verify a spec's acceptance criteria.
Tests MUST be written against the spec (what the feature should do), NOT against the implementation (how it does it).
Use Vitest + Testing Library patterns.
Each acceptance criterion from the spec must have at least one test.
Include: happy path, error cases, edge cases.
Output in FILE: path format."""

    user = f"""Write tests for this feature.

SPEC (source of truth for what to test):
{spec_content}

IMPLEMENTATION (context for HOW to call it — not what to test):
{file_context[:4000]}

Write tests that verify every acceptance criterion in the spec.
Output complete test files."""

    response = call_claude("sonnet", system, user)

    import re
    file_blocks = re.findall(r"FILE: (.+?)\n```(?:\w+)?\n(.*?)```", response, re.DOTALL)
    for file_path, content in file_blocks:
        file_path = file_path.strip()
        os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) else ".", exist_ok=True)
        with open(file_path, "w") as f:
            f.write(content)
        console.print(f"  ✓ Created: {file_path}")

    console.print(f"\n  ✓ Test generation complete.")


def phase6_verify(spec_path: str, tasks: dict):
    """Phase 6: Verify implementation against spec"""
    print_phase_header(PHASES[5])

    spec_content = load_spec(spec_path)

    # Gather all files
    all_files = []
    for task in tasks["tasks"]:
        all_files.extend(task.get("files", []))
    all_files = list(set(all_files))

    file_context = ""
    for f_path in all_files:
        if os.path.exists(f_path):
            try:
                with open(f_path) as f:
                    file_context += f"\n\nFILE: {f_path}\n```\n{f.read()[:1500]}\n```"
            except Exception:
                pass

    system = """You are a QA engineer verifying an implementation against a spec.
For each acceptance criterion, determine if it is met.
Output a structured verification report.
Be precise — mark criteria as PASS, FAIL, or PARTIAL with a reason."""

    user = f"""Verify this implementation against the spec.

SPEC (source of truth):
{spec_content}

IMPLEMENTATION:
{file_context[:5000]}

For each acceptance criterion in the spec:
1. State the criterion
2. Mark it PASS / FAIL / PARTIAL
3. Give a one-line reason

End with a summary: READY FOR PR or NEEDS FIXES"""

    response = call_claude("haiku", system, user)

    # Save verification report
    report_path = f".claude/verification-{Path(spec_path).stem}.md"
    with open(report_path, "w") as f:
        f.write(f"# Verification Report\n")
        f.write(f"Spec: {spec_path}\n")
        f.write(f"Generated: {datetime.now().isoformat()}\n\n")
        f.write(response)

    console.print(f"  ✓ Verification report: {report_path}\n")
    console.print("─" * 60)
    console.print(response)
    console.print("─" * 60)


def main():
    parser = argparse.ArgumentParser(description="SDD Workflow Orchestrator")
    parser.add_argument("--spec", required=True, help="Path to feature spec file")
    parser.add_argument("--start-phase", type=int, default=1, help="Start from phase (1-6)")
    parser.add_argument("--end-phase", type=int, default=6, help="End at phase (1-6)")
    args = parser.parse_args()

    if not os.path.exists(args.spec):
        console.print(f"ERROR: Spec file not found: {args.spec}")
        sys.exit(1)

    console.print("\n" + "═" * 60)
    console.print("  SDD WORKFLOW ORCHESTRATOR")
    console.print(f"  Spec: {args.spec}")
    console.print(f"  Phases: {args.start_phase} → {args.end_phase}")
    console.print("═" * 60)

    tasks = None

    # Load existing tasks if starting mid-workflow
    if args.start_phase > 1 and os.path.exists(".claude/tasks.json"):
        with open(".claude/tasks.json") as f:
            tasks = json.load(f)
        console.print(f"\n  Loaded existing tasks.json ({tasks.get('total_tasks', 0)} tasks)")

    # Run phases
    if args.start_phase <= 1 <= args.end_phase:
        tasks = phase1_spec_parse(args.spec)

    if args.start_phase <= 2 <= args.end_phase:
        if not phase2_human_gate(tasks):
            sys.exit(0)

    if args.start_phase <= 3 <= args.end_phase:
        phase3_scaffold(args.spec, tasks)

    if args.start_phase <= 4 <= args.end_phase:
        phase4_implement(args.spec, tasks)

    if args.start_phase <= 5 <= args.end_phase:
        phase5_test_generation(args.spec, tasks)

    if args.start_phase <= 6 <= args.end_phase:
        phase6_verify(args.spec, tasks)

    console.print("\n" + "═" * 60)
    console.print("  ✓ WORKFLOW COMPLETE")
    console.print(f"  Spec: {args.spec}")
    console.print(f"  Verification report: .claude/verification-{Path(args.spec).stem}.md")
    console.print("═" * 60 + "\n")


if __name__ == "__main__":
    main()
