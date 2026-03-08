# Skill: Background Job Pattern (BullMQ)
# ════════════════════════════════════════════════════════════════

## Standard Worker Structure
```typescript
// src/workers/send-email/send-email.worker.ts
import { Worker, Job } from 'bullmq';
import { BaseWorker } from '../_base/BaseWorker';
import { SendEmailPayload, sendEmailSchema } from './send-email.schema';
import { emailService } from '../../services/emailService';
import { logger } from '../../lib/logger';

export class SendEmailWorker extends BaseWorker<SendEmailPayload> {
  constructor() {
    super('send-email'); // Queue name
  }

  async process(job: Job<SendEmailPayload>): Promise<void> {
    // Validate payload on entry — never trust queue data
    const payload = sendEmailSchema.parse(job.data);

    logger.info('Processing send-email job', { jobId: job.id, to: payload.to });

    // IDEMPOTENCY: Check if already processed
    const alreadySent = await this.checkIdempotencyKey(`email:${payload.idempotencyKey}`);
    if (alreadySent) {
      logger.info('Email already sent, skipping', { key: payload.idempotencyKey });
      return;
    }

    await emailService.send({
      to: payload.to,
      templateId: payload.templateId,
      variables: payload.variables,
    });

    // Mark as processed (idempotency)
    await this.setIdempotencyKey(`email:${payload.idempotencyKey}`, 86400); // 24hr TTL
    logger.info('Email sent successfully', { jobId: job.id });
  }
}
```

## Payload Schema
```typescript
// src/workers/send-email/send-email.schema.ts
import { z } from 'zod';

export const sendEmailSchema = z.object({
  to: z.string().email(),
  templateId: z.string().min(1),
  variables: z.record(z.string()).default({}),
  idempotencyKey: z.string().min(1), // REQUIRED — prevents duplicate sends
});

export type SendEmailPayload = z.infer<typeof sendEmailSchema>;
```

## Enqueuing a Job
```typescript
import { emailQueue } from '../lib/queues';

// Always include an idempotency key
await emailQueue.add('send-email', {
  to: user.email,
  templateId: 'welcome',
  variables: { name: user.name },
  idempotencyKey: `welcome-${user.id}`, // Deterministic key = safe to retry
}, {
  attempts: 3,          // Inherited from BaseWorker defaults
  backoff: { type: 'exponential', delay: 2000 },
  removeOnComplete: 100, // Keep last 100 successful jobs
  removeOnFail: 500,     // Keep last 500 failed jobs for debugging
});
```

## Idempotency Rule
Every worker MUST be idempotent. If a job runs twice, the outcome must be identical.
- Use `idempotencyKey` in every payload
- Check-then-act in the process() method
- The key pattern: `<action>:<unique-identifier>`

## Worker Registration
```typescript
// src/workers/index.ts — add new workers here
import { SendEmailWorker } from './send-email/send-email.worker';

export const startWorkers = () => {
  new SendEmailWorker().start();
  // add others here
};
```
