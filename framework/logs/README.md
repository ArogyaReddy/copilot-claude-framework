# This directory stores your Claude Code session logs.
# Every file Claude reads, writes, or executes is recorded here.
# Generated automatically by pre_tool_use.py hook.
#
# Commands:
#   Watch live:          tail -f ~/.claude/logs/session.log
#   View last session:   cat ~/.claude/logs/session.log
#   Count reads:         grep "Read" ~/.claude/logs/session.log | wc -l
#   See blocked calls:   grep "BLOCKED" ~/.claude/logs/session.log
#   Reset log:           > ~/.claude/logs/session.log
#
# Log format:
#   TIMESTAMP | DECISION | TOOL_NAME    | DETAIL
#   2026-03-08 14:22:01 | APPROVED | Read         | src/auth/tokenService.ts
#   2026-03-08 14:22:03 | APPROVED | Write        | src/auth/tokenService.ts
#   2026-03-08 14:22:05 | BLOCKED  | Read         | libs/core/cryptoUtils.ts
