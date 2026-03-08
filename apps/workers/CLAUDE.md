# CLAUDE.md — apps/workers (Background Jobs)
# ════════════════════════════════════════════════════════════════

## Stack
- BullMQ for job queues (backed by Redis)
- All workers are TypeScript classes extending BaseWorker

## Worker Rules
- Every worker MUST be idempotent — running twice must not cause duplicate side effects
- Every worker MUST handle its own errors and log failures
- Retry config: 3 attempts, exponential backoff (defined in BaseWorker)
- Every job payload MUST be validated with Zod on entry

## File Structure
src/workers/
  <job-name>/
    <job-name>.worker.ts    ← The worker class
    <job-name>.schema.ts    ← Zod payload schema
    <job-name>.test.ts      ← Unit tests

## Skill Files to Read
Before creating a worker: .claude/skills/patterns/background-job.md
