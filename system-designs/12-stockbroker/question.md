# Design A Stockbroker

Design a stockbroker.

The prompt is vague on purpose. Ask until you know whether you are the exchange or the app in front of the exchange. Plan on about 45 minutes.

Ask these out loud and answer them yourself. The interviewer answers are the first section of `answers.md`.

## Clarifying questions

1. Is this Robinhood-style brokerage, or the exchange that matches orders?
2. Which orders: market orders only, or limits, options, and margin?
3. Who holds the customer's cash balance?
4. How does the broker learn that a trade filled?
5. How many orders a day, and how fast must "order placed" return?
6. What happens if the exchange never calls back?

When you finish the drawing, name the principles in it. The set for this prompt is at the end of `answers.md`. The lessons are in [principles](../principles.md).

## Decision round

The venue times out, then sends a cancellation before the last execution. Can the customer reuse the funds?

Commit to an action before opening the [worked review](answers.md#decision-review). Name the cost, who can stop the change and what evidence would change your mind.
