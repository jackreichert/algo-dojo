# Design a live tenant migration

Move a shared database to tenant shards while customers continue writing and two teams maintain old clients.

Sketch your first choice before reading the prompts below. Use the [practice guide](../README.md) for timing.

## Clarifying questions

1. Where are tenant boundaries crossed?
2. Is a brief write pause acceptable?
3. How will you identify a complete copy and a safe rollback point?

Read just the [clarifying answers](answers.md#clarifying-answers) to fix the assumptions. Draw the write path and the failure path. Estimate the limiting resource.

## Decision round

An old client writes directly to the source after the first tenant moves. Can you flip routing back?

Make the call, assign an owner and explain the customer impact. Then try a second challenge. What would force a tenant to stay on the original database?

Compare with the [worked review](answers.md#decision-review).
