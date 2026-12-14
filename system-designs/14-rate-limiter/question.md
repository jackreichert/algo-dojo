# Design a shared API rate limiter

Protect a multi-region API from a single tenant exhausting shared capacity.

Sketch your first choice before reading the prompts below. Use the [practice guide](../README.md) for timing.

## Clarifying questions

1. Is the limit a contractual ceiling or a fairness target?
2. What is the charging unit?
3. What happens during a partition?

Read just the [clarifying answers](answers.md#clarifying-answers) to fix the assumptions. Draw the write path and the failure path. Estimate the limiting resource.

## Decision round

One region now carries 90% of a tenant's traffic. Sales promises that all paid capacity follows the customer instantly. Can you agree?

Make the call, assign an owner and explain the customer impact. Then try a second challenge. How would weighted requests change fairness?

Compare with the [worked review](answers.md#decision-review).
