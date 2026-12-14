# Design The Reddit API

Design the Reddit API.

The prompt is vague on purpose. Ask until you know which calls exist and which pages they serve. Plan on about 45 minutes.

Ask these out loud and answer them yourself. The interviewer answers are the first section of `answers.md`.

## Clarifying questions

1. Are we designing the website, the mobile apps, or the API those clients call?
2. Which objects are in scope: posts, comments, votes, communities, users, awards?
3. Which reads matter: a post page, a comment thread, a listing of new posts, a home feed?
4. How many reads and writes, and how skewed is a popular post?
5. Can a user change a vote? Can they edit a post?
6. Do we rank by new, by top, or by a hot score?

When you finish the drawing, name the principles in it. The set for this prompt is at the end of `answers.md`. The lessons are in [principles](../principles.md).

## Decision round

A viral post stalls voting. Product wants instant counts and stable hot pages. Which promise changes?

Commit to an action before opening the [worked review](answers.md#decision-review). Name the cost, who can stop the change and what evidence would change your mind.
