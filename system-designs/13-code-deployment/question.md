# Design A Code-Deployment System

Design a code-deployment system.

The prompt is vague on purpose. Ask until you know what is being built, where it is shipped, and how big the fleet is. Plan on about 45 minutes.

Ask these out loud and answer them yourself. The interviewer answers are the first section of `answers.md`.

## Clarifying questions

1. Does this system review code, test it, build it, deploy it, or all of those?
2. When does a deploy start?
3. What are we shipping, and how large is it?
4. How many machines, and where are they?
5. How many deploys a day, and how long may a build take?
6. What does a bad deploy do to machines that already moved forward?

When you finish the drawing, name the principles in it. The set for this prompt is at the end of `answers.md`. The lessons are in [principles](../principles.md).

## Decision round

The canary is healthy but checkout conversion drops. The release also changed a schema. Would you roll back?

Commit to an action before opening the [worked review](answers.md#decision-review). Name the cost, who can stop the change and what evidence would change your mind.
