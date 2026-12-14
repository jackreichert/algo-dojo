# Design regional disaster recovery

Keep checkout accountable when an entire region becomes unreachable. Decide what the business can afford to lose.

Sketch your first choice before reading the prompts below. Use the [practice guide](../README.md) for timing.

## Clarifying questions

1. Which operations may stop?
2. How much acknowledged data loss is acceptable?
3. Who decides when to promote?
4. What proves the old writer has stopped?

Read just the [clarifying answers](answers.md#clarifying-answers) to fix the assumptions. Draw the write path and the failure path. Estimate the limiting resource.

## Decision round

The original region still serves some clients. Leadership wants immediate DNS failover. Is that enough?

Make the call, assign an owner and explain the customer impact. Then try a second challenge. How would recovery from a bad deletion differ from regional loss?

Compare with the [worked review](answers.md#decision-review).
