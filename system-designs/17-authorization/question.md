# Design shared authorization across products

Replace inconsistent sharing checks across documents, search and exports with a common permissions service.

Sketch your first choice before reading the prompts below. Use the [practice guide](../README.md) for timing.

## Clarifying questions

1. How quickly must removal take effect?
2. Can users inherit access through nested groups?
3. What happens to downloads and existing links?

Read just the [clarifying answers](answers.md#clarifying-answers) to fix the assumptions. Draw the write path and the failure path. Estimate the limiting resource.

## Decision round

A team proposes hour-long signed URLs to avoid permission checks on downloads. Can the five-second target survive?

Make the call, assign an owner and explain the customer impact. Then try a second challenge. Who pays for the latency of checks across product boundaries?

Compare with the [worked review](answers.md#decision-review).
