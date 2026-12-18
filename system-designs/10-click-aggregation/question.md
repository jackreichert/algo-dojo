# Design ad click aggregation

Report campaign clicks quickly and produce a reproducible daily bill despite retries and late events.

Sketch your first choice before reading the prompts below. Use the [practice guide](../README.md) for timing.

## Clarifying questions

1. Which timestamp counts?
2. Can the dashboard be provisional?
3. Who issues event identities?
4. How are late corrections handled?

Read just the [clarifying answers](answers.md#clarifying-answers) to fix the assumptions. Draw the write path and the failure path. Estimate the limiting resource.

## Decision round

A replay raises yesterday's total by 2% after invoices went out. Which number should customers see?

Make the call, assign an owner and explain the customer impact. Then try a second challenge. What happens when the same event id carries two payloads?

Compare with the [worked review](answers.md#decision-review).
