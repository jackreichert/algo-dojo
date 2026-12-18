# Design Google Drive

Design Google Drive.

The prompt is vague on purpose. Ask until you know what "saved in Drive" means for a file that changes. Plan on about 45 minutes.

Ask these out loud and answer them yourself. The interviewer answers are the first section of `answers.md`.

## Clarifying questions

1. Are we designing the Docs editor, or storage and sync of files?
2. Which operations: upload, download, folders, rename, move, delete, share?
3. How large are files, and how much does one user store?
4. What happens when two devices edit the same file offline?
5. Does the server need to be able to read the bytes?
6. How quickly should a change on one online device show up on another?

When you finish the drawing, name the principles in it. The set for this prompt is at the end of `answers.md`. The lessons are in [principles](../principles.md).

## Decision round

An offline laptop reconnects after the change log has expired. Can it safely sync?

Commit to an action before opening the [worked review](answers.md#decision-review). Name the cost, who can stop the change and what evidence would change your mind.
