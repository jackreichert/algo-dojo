# Design AlgoExpert — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. The core loop for a signed-in user. Not the company, the marketing site, or the blog.
2. The loop is: open the question list, open a question, mark it complete or in progress, write code, save code, run code. Accounts already exist. Payments already exist. Both are outside this design.
3. About 100,000 people use the site on a busy day. A session is mostly reading questions and editing code. Runs are much rarer than keystrokes.
4. Several languages. A run should start within a second or two of the click and finish within the time limit of the tests, often well under ten seconds.
5. Question text, starter code, and tests are content we publish. User code and progress are data the user creates.
6. The question list, saved code, and progress keep working when the runner is down. Only the run button fails.

## Basic answer

Three parts.

**The app shell.** HTML, CSS, and JavaScript for the site come from a CDN. The app is static. It talks to an API for anything that belongs to a user.

**The product API.** One service in front of a relational database.

```text
GET  /questions
GET  /questions/{id}
GET  /me/progress
PUT  /me/questions/{id}     { status, language, source }
POST /me/questions/{id}/runs   { idempotency_key }
GET  /runs/{id}
```

`questions` holds the prompt, the starter files, and the tests. That table is small and almost only read. Cache it.

`progress` is one row per user per question: status, language, source, updated time. Saving code is an ordinary write. Autosave sends the same call. The source for one question is small, kilobytes, not gigabytes.

**The runner.** `POST .../runs` stores a run row as queued and returns the id. The client sends an idempotency key, unique for that user. A second post with the same key returns the existing run id and does not insert another row. A worker pulls the job, runs the tests, and writes the verdict. The client polls the run, or listens on a socket. The API process never executes user code.

```text
browser -> CDN (the app)
        -> API -> database (questions, progress, runs)
        -> queue -> runner workers -> verdict on the run row
```

A run has a time cap and a memory cap. The worker uses a fixed language image. The user's source and the hidden tests meet only inside that run.

### The tradeoff

Running code inside the API is a smaller drawing and a bad one. A queue and a worker add a little delay and keep a hostile or runaway program off the process that serves everyone else.

## Advanced answer

### Isolation

Each run gets its own sandbox: an unprivileged user, a private scratch directory, no network, a cap on CPU time, wall clock, memory, and process count. Kill the whole process group when time runs out. The expected outputs are not mounted where the program can open them. The worker pipes input in and reads stdout out. Language toolchains come from versioned images, and the run row records which image it used.

### Fairness

A contest-style spike, or one person clicking run in a loop, should not take every worker. Cap running jobs per user. Hand workers out round-robin across users who have something queued. The run row stays `queued` until a worker takes a lease. A dead worker's lease expires and the job returns to the queue. A late result from the dead worker is ignored unless it still holds the lease. After a few failed leases, park the run, mark it failed, and leave the main queue. A run that keeps killing workers does not take that user's cap forever.

### Saving code

Autosave can fire every few seconds. Last-write-wins on `(user, question, language)` is enough if one person uses one device. Send a revision the client last saw, and reject a save that lost that race, when you care about two tabs. Store source in the database while it is small. Spill to object storage only if you allow large files.

### The question list

Publishing a question is rare. Reading the list is the common call. Serve the catalog from a cache with a long lifetime, and bust it when you publish. Per-user progress is a small query by user id and merges with the catalog in the API or in the client. Do not put progress in the CDN cache key or the catalog stops being shared.

### Failure

Runner down: saves and the list still work, and new runs stay queued or return a clear error if the queue is also down. Database down: the static app still loads and user actions fail. That split is worth saying, because most of the screen is static.

### Leave these until asked

Video lessons, discussion comments, and a social graph of shared solutions. Comments are a separate store keyed by question id. They do not belong on the run path.

## Decision review

**A contest doubles traffic for ten minutes. Buy more runners or let the queue grow?**

Suppose 100 slots each run one job for two seconds. At 80 arrivals/s, capacity is 50/s and backlog grows by 18,000 jobs in ten minutes. At 30/s afterward it takes another 15 minutes to drain. A two-second start promise rules out simply buffering.

### Prove it

Prewarm 200 slots for announced events, then measure queue age by language. Persist the code revision, test version and pending job together. Require the current lease generation to publish a verdict. Kill a worker after execution to test that rule.

### Own the outcome

The runner lead can cap new runs while saves stay live. Compare paid idle slot-hours with lost contest starts before funding permanent capacity.

## Principles

Lessons: [principles](../principles.md).

- **Load spreading, round robin.** The API and the static app hold no session. Any machine can serve the next request. Twelve-Factor calls that a stateless process. The question catalog is a cache. Progress and source live in the database.
- **Queue and competing consumers.** A run is a message. Workers pull. A lease returns a job whose worker died. Adding runners is how you survive a contest spike.
- **Idempotent receiver.** The run id and the client's idempotency key make a double-click one run. A late result from a replaced worker is ignored unless it still holds the lease.
- **Bulkhead.** The sandbox caps CPU, memory, processes, and the network. A hostile submission empties its own box. The API keeps serving the question list.
- **Dead letter channel.** A run that crashes workers goes aside after a few attempts, and the queue moves. One bad program does not pin a worker forever.
- **Timeout.** The sandbox kills on a deadline. The API does not wait inside the post for the tests to finish. A client that times out retries the same idempotency key. A late verdict is dropped unless that worker still holds the lease.
