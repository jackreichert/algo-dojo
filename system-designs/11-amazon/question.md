# Design Amazon

Design Amazon.

The prompt is vague on purpose. Ask until you know which shopping path you are building. Plan on about 45 minutes.

Ask these out loud and answer them yourself. The interviewer answers are the first section of `answers.md`.

## Clarifying questions

1. Are we designing search, the product page, the cart, checkout, or the warehouse?
2. What has to be true at checkout about the items in stock?
3. How many products, and how many people are browsing versus buying?
4. Can the price or the stock change while an item sits in a cart?
5. What happens if payment fails after we set stock aside?
6. Are recommendations, reviews, and multi-warehouse shipping in this round?

When you finish the drawing, name the principles in it. The set for this prompt is at the end of `answers.md`. The lessons are in [principles](../principles.md).

## Decision round

A cart spans two inventory shards. One reservation succeeds and the second times out. Can the buyer retry?

Commit to an action before opening the [worked review](answers.md#decision-review). Name the cost, who can stop the change and what evidence would change your mind.
