# Design AlgoExpert

Design AlgoExpert.

The prompt is vague on purpose. Ask until you know which part of the product you are building. Then design that part. Plan on about 45 minutes.

Ask these out loud and answer them yourself. The interviewer answers are the first section of `answers.md`.

## Clarifying questions

1. Are we designing the whole company, or the core loop a signed-in user goes through?
2. What does that loop include? Payments, accounts, the question list, saving code, running code?
3. How many users, and what do they do in a session?
4. How many languages can a solution be written in, and how fast must a run return?
5. Where does the question text and the test suite live?
6. What has to stay up if the code runner is down?

When you finish the drawing, name the principles in it. The set for this prompt is at the end of `answers.md`. The lessons are in [principles](../principles.md).

## Decision round

A contest doubles traffic for ten minutes. Buy more runners or let the queue grow?

Commit to an action before opening the [worked review](answers.md#decision-review). Name the cost, who can stop the change and what evidence would change your mind.
