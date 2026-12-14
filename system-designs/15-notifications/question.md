# Design a notification platform

Consolidate email, push and SMS for twelve product teams without letting a campaign delay password resets.

Sketch your first choice before reading the prompts below. Use the [practice guide](../README.md) for timing.

## Clarifying questions

1. Which messages expire?
2. Who owns consent?
3. Does delivery mean provider acceptance or receipt?
4. Which kinds of duplicates are tolerable?

Read just the [clarifying answers](answers.md#clarifying-answers) to fix the assumptions. Draw the write path and the failure path. Estimate the limiting resource.

## Decision round

A provider times out after accepting some sends. A second vendor offers immediate capacity. Should you fail over the whole batch?

Make the call, assign an owner and explain the customer impact. Then try a second challenge. Would you build routing or buy a managed service?

Compare with the [worked review](answers.md#decision-review).
