# Principles

Mechanisms used across the 19 cases. Several names come from [Mithril](https://github.com/jackreichert/mithril). A page there is how that framework uses a book. The book is the authority for what the book said.

Point at a box in your drawing and say the name. If you cannot say which box, you do not have the principle yet. Each `answers.md` ends with the names that design uses.

## Queues and messages

[Enterprise Integration Patterns](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Domain-Systems-Design/38-Enterprise-Integration-Patterns.md) is the vocabulary. [Release It!](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Domain-Systems-Design/13-Release-It.md) chapter 5 calls the same idea **decoupling middleware**: a queue absorbs load so a slow worker does not stall the caller.

### Queue

A queue is a channel. A producer appends a message. A consumer takes it later. The caller returns when the message is durable, not when the work is finished.

Use one when the work is slower than the request, or when a burst would knock over the next stage. AlgoExpert runs, news-feed fan-out, and deploys are queues. A checkout charge is not a queue if the buyer is waiting on the receipt. It is a queue if you have already taken the order and the receipt can follow.

### Point-to-point channel

One consumer gets each message. A second consumer in the same group does not also get it. That is how you split work.

### Competing consumers

Several workers pull from one point-to-point channel. Add workers to go faster. A message a dead worker had taken must come back. A lease does that: the channel hides the message until the lease expires, then offers it again.

### Publish-subscribe

Every subscriber gets a copy. A news-feed fan-out and a Slack push to online gateways are this shape. The channel owner still writes the message once. The subscribers get a signal, not a second source of truth.

### Polling consumer

The client asks on a timer. A push is only a hint that something changed. [Enterprise Integration Patterns](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Domain-Systems-Design/38-Enterprise-Integration-Patterns.md) chapter 8 names **Polling Consumer** next to the event-driven one. Drive's cursor pull is the source. A missed "cursor moved" signal is repaired by the next pull.

### Idempotent receiver

The network delivers at least once. [Theme 15](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/15-Distributed-Systems.md) states the rule: exactly-once is at-least-once plus dedupe you build. The receiver stores an idempotency key and treats a repeat as the same operation.

A run retry, a vote upsert, a swipe on a unique pair, a payment on an order id, and an exchange callback on a trade id are all this pattern.

### Dead letter channel

A message that fails every attempt goes to a side channel, and the main channel moves on. Leaving it at the head of the queue blocks every message behind it. Count what you park there.

### Claim check

The message carries a token. The heavy bytes live somewhere else. A Drive file version is a list of chunk hashes. A feed stores post ids and loads the body later. A Slack file message stores an object id. A deploy record stores an artifact id. The queue stays small, and the bytes are fetched by whoever needs them.

### Correlation identifier

An asynchronous reply has to name the request it belongs to. The stockbroker sends a trade id to the exchange. The callback comes back with that id. Without it, a late fill cannot be applied to the right account.

## Failure and load

[Release It!](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Domain-Systems-Design/13-Release-It.md) chapters 4 and 5, and [Theme 05](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/05-Architecture-Dependencies-and-Boundaries.md).

### Timeout means ambiguity

Every remote call has a deadline. When it fires, the call may have succeeded, failed, or still be running. [Theme 15](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/15-Distributed-Systems.md) says a timeout is not knowledge. The caller needs a path for all three. The stockbroker's reconciliation job is that third path. A retry of a payment uses the same idempotency key so the successful-but-slow case does not charge twice.

### Circuit breaker

After a dependency fails past a threshold, stop calling it for a while. Probe again later. A breaker keeps a dead database from holding a thread per request until the pool is empty. Use one on a dependency you can skip or fail. Do not put one in front of the only database that is allowed to sell the last seat, and then serve the sale from a cache.

### Bulkhead

One pool of threads, connections, or workers per kind of work. A noisy neighbor empties its own pool and leaves the rest of the ship up. AlgoExpert's sandbox caps are a bulkhead around untrusted code. Twitch's video path and chat path fail separately. Uber will not confirm a trip from the geo index when the trip database is down.

### Back pressure

When the next stage is full, the previous stage slows down or refuses. A bounded queue is back pressure. An unbounded queue is a slow leak into a crash. [Theme 17](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/17-Concurrency.md) treats a bounded queue as the liveness rule.

### Shed load

Refuse work you cannot do, and keep doing the work you can. A waiting room in front of a hot checkout sheds the crowd and admits a number the database can survive. A large Slack channel sheds the fan-out of the full message body and keeps the log.

### Governor

A rate limit on an operation that gets dangerous when it is fast. Swipes, deploys of the same service, and chat on a huge channel. Release It! names this a governor. It is a product rule with a storage cell, not a second architecture.

### Fail fast

If you already know the call will fail, return the error. A slow failure holds threads. [Release It!](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Domain-Systems-Design/13-Release-It.md) chapter 4 calls slow responses more dangerous than a fast error.

### Dogpile

Many clients retry at the same moment, or many requests miss a cache at the same moment, and the stampede is worse than the original fault. Jitter on retries. One worker rebuilds a hot cache key. An origin shield in front of video storage is the same idea: collapse a herd into one fetch.

### Load spreading

[Release It!](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Domain-Systems-Design/13-Release-It.md) chapter 7 says a load balancer is part of the path a request walks. The library does not name the algorithm.

Round robin is the interview name for "the next request goes to the next healthy machine." It is safe when the process is stateless. [Twelve-Factor, processes](https://github.com/jackreichert/mithril/blob/main/Resources/Standards/03-The-Twelve-Factor-App.md): no session stuck to one machine, state in a database or a cache. The AlgoExpert API, the Reddit read API, and the Netflix play API can sit behind round robin.

Hashing is the other spread. Every request for one key goes to the owner of that key. A Slack channel, a user's Drive metadata, and a city's driver index are hashed. Round robin on those would split one lock across machines.

The library's words for the hash are in [DDIA chapter 6](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Domain-Systems-Design/12-Designing-Data-Intensive-Applications.md), via [Theme 15](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/15-Distributed-Systems.md): hash partitioning, hot keys, and a rebalance that moves only the keys that have to move. Interviewers call the even version of that consistent hashing. The summary does not use those two words.

## Data

[Theme 15](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/15-Distributed-Systems.md) and [Theme 16](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/16-Persistence.md).

### Partitioning and hot keys

Split rows by a key so one machine does not hold the table. Hash the key when you want even spread and point lookups. Range the key when you want a sorted scan.

A hot key defeats both. One Reddit post, one Amazon SKU, one celebrity account. The fix is to isolate that key: a cache, a queue of deltas, a waiting room, or extra stripes whose counts you add at read time. Name the hot key out loud. It is the part of the design that breaks first.

### Write path and read path

An append-only log of votes or clicks is written in order and almost never updated in place. That store wants a structure that accepts sequential writes and merges them in the background. Interviewers call that an LSM tree. A score row, a folder listing, and a prefix lookup want a structure that stays sorted, so a range or a point read is cheap. That is a B-tree. Putting the click log in the same B-tree as the daily total makes the write path do the read path's work.

### Replication lag

A replica is behind its primary. [Theme 15](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/15-Distributed-Systems.md) says you pick the consistency a read needs. A product page, a feed, and a search pin can be a few seconds old. A vote that must match the arrow, a seat that must not sell twice, and a balance that must not go negative read and write the primary.

Read-your-writes means a person sees the thing they just saved. Send that read to the primary, or pass the version they must see.

### Logical order

Wall clocks jump and disagree. [Theme 15](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/15-Distributed-Systems.md) says order comes from a sequence number or a version, assigned by one owner. Slack's per-channel `seq` is that. A timestamp is a display field.

### Optimistic offline lock

A person reads a version, edits, and saves. The save wins only if the version is still current. [Theme 16](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/16-Persistence.md) calls this the default when two edits are rare and a conflict can be shown. Drive's base version is this lock. Two devices that both commit the same base become two copies.

### Pessimistic offline lock

[Theme 16](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/16-Persistence.md) names this lock for when conflicts are common and a merge would hurt. Reserve the row before the slow step, and release it if the person walks away. The same nights, the last unit, the same cash, and the same driver are that case. A deadline can release a local reservation if late attempts are fenced out. For an external execution it triggers reconciliation. The expiry sweeper is housekeeping. The conditional update is what makes the hold true.

### Lost update

Two transactions read a stock of 1 and both write 0. [DDIA chapter 7](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Domain-Systems-Design/12-Designing-Data-Intensive-Applications.md) names this. The conditional write (`update ... where stock >= quantity`) makes one of them match zero rows. A lock around the same check does the same job. Say which one you are using.

### Keyset pagination

A page cursor is the last item's sort key, and the next query asks for rows after it. An offset skips and repeats when the head of the list is moving. [Theme 18](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/18-Performance-and-Operability.md) records keyset over offset as the query rule. Reddit listings and the news feed use it.

### Percentiles

A latency promise is a tail. p95 and p99 say what a slow person feels. An average hides that tail. The same theme treats an average used alone as a red flag. "The video starts in a couple of seconds" is this number.

### Derived data

A value computed from the source of truth and stored for reading. A hot score, a timeline, a recommendation list, a Tinder deck, an Airbnb search calendar. [DDIA chapters 10 through 12](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Domain-Systems-Design/12-Designing-Data-Intensive-Applications.md) treat derived data as rebuildable. The source wins when they disagree.

[CQRS](https://github.com/jackreichert/mithril/blob/main/Resources/Articles/Martin-Fowler/06-CQRS.md), in [Theme 15](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/15-Distributed-Systems.md), is the sharp version: a separate read model when the read shape and the write shape really differ. The news feed earns it. A single post table with a score column does not.

### Saga

When participants commit independently, a local transaction cannot guarantee the remote outcome. You do the local step, then the remote step, and you keep a compensating step for when the remote step fails. [Theme 15](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/15-Distributed-Systems.md) prefers that to a distributed transaction. The stockbroker holds cash, sends the order, and releases the hold if the exchange rejects it.

### Event sourcing, used narrowly

The ledger of holds and fills is the record. The balance is the fold of that ledger, cached on the account row. [Theme 15](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/15-Distributed-Systems.md) says event sourcing is a scalpel. Money earns it because you have to be able to rebuild the number. A feed of posts does not need it.

## Shipping

[Theme 14](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/14-Delivery.md).

### Build once

The binary you tested is the binary you ship. Rebuilding per region creates a second artifact you did not test. [Twelve-Factor, build, release, run](https://github.com/jackreichert/mithril/blob/main/Resources/Standards/03-The-Twelve-Factor-App.md) separates those stages. The code-deployment system stores the artifact by hash and points every machine at that id.

### Canary and rolling deploy

[Release It! chapter 13](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Domain-Systems-Design/13-Release-It.md): move a slice of the fleet, watch health, then move the next slice. Old and new versions run at the same time, so the protocol between them has to tolerate that. Rollback points the fleet at the previous artifact id. It does not rebuild.

### Feature flag

A canary moves a binary onto a slice of machines. A flag turns a behavior on for a slice of traffic inside a binary that is already running. When a schema has moved and the old binary cannot read the new rows, pointing the slice back at the old artifact does not undo the data. The flag stops the new behavior. Repair goes forward.

### Control plane

A record of what should be running, separate from what is running. Agents converge toward it. A machine that was off during the rollout catches up from that record. [Release It! chapter 10](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Domain-Systems-Design/13-Release-It.md) calls this the control plane. Only the controller that holds the lease may change a slice's desired id. A second controller that is also awake reads that record. The generation on a command rejects a write from the controller that lost the lease.

### Handshaking

A machine says it is ready, and the rollout waits on that, instead of assuming a restart worked. Release It! chapter 5 names handshaking as a protocol-level health check.

### Steady state

Data and holds that are no longer true get deleted or ignored. An expired Airbnb hold, an expired driver offer, a capped timeline. Without that, the system grows until a cleanup job becomes an incident.

## Taking responsibility for a change

### Transactional outbox

Write the business change and a pending message in one local transaction. A relay can crash after sending but before marking the message sent. The receiver still needs a stable identity and atomic duplicate handling. Trace that crash in [notifications](16-notifications/question.md).

### Fencing

A lease can expire while a worker is paused. Give each new owner a higher generation and require the destination to reject stale generations. A check made only by the old worker leaves a race. Try [tenant migration](19-tenant-migration/question.md).

### Recovery objectives

A recovery time objective sets the target duration of interruption. A recovery point objective bounds tolerable data loss measured in time. Measure both during a drill, including the time to notice failure and verify restored data. Compare regional loss with accidental deletion in [regional recovery](20-regional-recovery/question.md).

### Backlog recovery

With a backlog of B items, service rate S and continuing arrivals A, drain time is B / (S − A) when S exceeds A. Otherwise the backlog cannot drain at those rates. Test both steady state and catch-up in [the runner](01-algoexpert/question.md).

### Reversibility

Restoring an old binary cannot withdraw an email or reverse an incompatible write. Identify the first irreversible effect and decide whether you need a compatibility window, compensation or manual repair. Practice with [deployment](18-code-deployment/question.md).

## A check

What is allowed to be stale? Which decision must be serialized? What happens when a timeout hides a success? Which customer signal would make you stop? Use the [review sheet](review.md) to test the answers.
