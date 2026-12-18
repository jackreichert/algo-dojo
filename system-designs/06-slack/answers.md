# Design Slack — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. Both. A workspace has channels and direct messages. A normal channel has up to a few hundred people. A large channel can have tens of thousands. Design for the large one, and let the small one be the easy case.
2. Messages, unread badges, and files as links. Threads are a follow-up on the same message log. Search is a follow-up. Voice huddles are out.
3. History is kept. Each user has a read cursor per channel. The badge is how far the cursor sits behind the latest message.
4. About 10 million people online at peak across the product. A busy workspace sends on the order of a few thousand messages a second. Most channels are quiet.
5. An online member should see a message in well under a second.
6. The message is in the channel log. They see it when they next open the channel or reconnect. A mention can also fire a push notification.

## Basic answer

A channel is an ordered log.

```text
workspaces, members
channels (id, workspace_id)
channel_members (channel_id, user_id, last_read_seq)
messages (channel_id, seq, sender_id, client_msg_id, body, created_at)
```

`seq` is a counter per channel, assigned by the partition that owns that channel. Order in a channel is `seq`. There is no global order across channels.

```text
send    { client_msg_id, channel_id, body } -> { seq } after the append is durable
catchup { channel_id, after_seq }
```

Clients hold a socket to a gateway. A directory maps user id to the gateway that holds their socket. On send, the owner appends the message, then pushes it to online members of that channel. On reconnect, the client sends the last `seq` it has and receives the gap.

The unique `(channel_id, client_msg_id)` collapses a retry.

Unread is `latest_seq - last_read_seq`. You do not write a receipt row per user per message.

```text
sender -> gateway -> channel owner -> message log
                                   -> online members' gateways
                                   -> push if the message is a mention and the user is offline
```

### The tradeoff

Copying each message into a mailbox per member makes the inbox query simple and multiplies writes by channel size. One log plus a push to online members stores the message once. A channel of tens of thousands makes the push the problem. That is the next section.

## Advanced answer

### Large channels

Do not copy the body to every member. Online members who have the channel open get a light "new seq" signal. Everyone else pulls when they open it. Fan-out of the full body stops being the design past a size you pick, a few hundred or a few thousand, and you say the number.

Mentions are the exception: a mention is a small event to specific users, not a copy of the channel.

### Threads

A thread is a second log whose parent is a message id. It has its own `seq`. Maintain a derived reply count keyed by the parent id. Rebuild it from the thread log if it drifts. Catch-up works the same way.

### Files

Upload bytes to object storage with a signed URL. The message body holds the object id. The chat path stays small. Access to the object checks channel membership.

### Presence and typing

Presence is the gateway directory plus a short TTL. Typing is an ephemeral event that is not written to the log.

### Search

A search index consumes the message log asynchronously. The send path does not wait for it. A deleted message is a tombstone in the log and a delete in the index. An export needs an authorized snapshot, retention rules and a record of who requested it. The message log is one input.

### Multi-device

The directory stores every gateway for a user. Delivery goes to all of them. Each device tracks the `seq` it has synced. `last_read_seq` is the user's, so a new laptop does not mark a channel read just by syncing.

### Failure

If the channel owner is down, sends to that channel fail and the client retries with the same client message id. If a gateway dies, the client reconnects, lands on a new gateway, and pulls the gap. At-least-once delivery plus dedupe is the guarantee. Exactly-once across a crash is not.

### Leave these until asked

Huddles (a realtime media room, closer to a call than to a log), and editing a sent message (a new event in the log that replaces the body at that `seq`, which clients apply).

## Decision review

**A workspace removes a member while a gateway is disconnected. Can it replay the gap?**

A socket subscription is stale evidence of membership. Check current permissions on catch-up, search and file fetch. Expire or invalidate stale subscriptions before resuming pushes. Refuse access when the gateway cannot establish current membership.

### Prove it

Use a unique (channel, sender, client message id) mapping committed with the sequence. After failover, fence the old writer with an ownership generation. Drop the append acknowledgment and confirm the retry returns the original sequence.

### Own the outcome

Messaging owns reconnect lag. Access engineering owns the revocation test. Hold rollout on any unauthorized replay, even if aggregate delivery latency improves.

## Principles

Lessons: [principles](../principles.md).

- **Logical order.** One owner per channel assigns `seq`. Order is that number. A timestamp is for display. Two regions' wall clocks are not the order of the channel.
- **Hash, not round robin, for the channel.** Sends for one channel go to its owner, or the sequence splits. New socket connections can land on any gateway. That front door is the round robin. The log is the hash.
- **Publish-subscribe.** Online members hear about a new `seq` through the gateways that hold their sockets. The body is stored once in the log. A huge channel sheds the push of the full body and lets members pull.
- **Idempotent receiver.** `(channel_id, client_msg_id)` collapses a retry. At-least-once delivery is the guarantee. A second copy of the same send is the same `seq`.
- **Claim check.** A file upload lands in object storage. The message holds the object id. The log stays small.
- **Shed load.** Past a size you name, fan-out of the body stops. Mentions stay, because they are a small event to specific people.
