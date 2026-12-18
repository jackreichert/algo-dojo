# Design A Code-Deployment System — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. Build and deploy. Review and test already happened before this system sees the change.
2. An engineer starts a deploy of a service that has already been merged. We are not designing the button's UI. We are designing what happens after they ask.
3. A binary, an opaque build artifact. It can be as large as about 10 GB.
4. Hundreds of thousands of machines, in something like 5 to 10 regions.
5. Hundreds of services. Thousands of deploys a day across all of them. A build can take up to about 15 minutes.
6. A bad deploy stops moving forward, and machines that already have the bad build can be sent back to the previous one.

## Basic answer

Two stages. Build produces an immutable artifact. Deploy copies that artifact to machines and restarts the process.

```text
deploy request (service, git revision)
-> build queue
-> build workers
-> artifact in object storage, keyed by service and content hash
-> deploy record: artifact id, target fleet, status

deploy workers, region by region:
-> tell a batch of machines to pull the artifact and restart
-> wait for health
-> next batch, or stop
```

The artifact is immutable. A deploy points at an id. You do not rebuild in order to roll back. Rollback sets the desired artifact id of the rollout already in progress to the previous id. It does not enter the build queue, and it is not a second deploy. The controller stops every slice it has not released.

Machines pull. The deploy system does not push 10 GB to each machine from one origin. Each machine, or a local agent on it, downloads the artifact and reports healthy or not.

Health is an endpoint the agent checks after restart: process up, ready check passing. A batch that fails its health bar stops the rollout.

```text
engineer -> deploy API -> build workers -> artifact store
                       -> rollout controller -> regional agents -> machines
```

Record every step on the deploy row so an engineer can see build, then percent of the fleet, then paused or finished.

### Scale

Thousands of deploys a day is a small request rate. The hard numbers are artifact size and machine count. One 10 GB artifact copied naively to 100,000 machines is a petabyte of transfer. The basic design already says machines pull and rollouts are batched. The advanced answer is how the bytes fan out.

### The tradeoff

A single central store that every machine downloads from is easy to reason about and melts on a large rollout. A staged rollout plus regional copies costs more moving parts and keeps a bad build inside a small blast radius. Do the staged rollout even before you optimize the bytes.

## Advanced answer

### Getting 10 GB to the fleet

Store the artifact once in a global object store. Copy it into a regional cache when a region's rollout starts. Machines in that region pull from the regional cache, not from the origin.

Within a region, a tree or a peer exchange keeps the cache from being one hot node: the first machines to finish become sources for the next batch. The agent checks the hash before it restarts. A corrupt download retries. Verify the expected hash against an authenticated release manifest. A checksum alone cannot establish who authorized a build.

A build of 10 GB also wants incremental uploads from the build worker: write parts, then commit the hash. Build workers are a fleet with a queue. A service that builds often can cache build inputs so a small change does not take the full 15 minutes. The deploy system stores that cache. It does not have to invent the compiler.

### Batches and blast radius

Roll out one region, or a fraction of one region, and pause. Pick the order on purpose: a canary set first, then the rest of a region, then the next region. The controller stops if error rate or health checks cross a line you set with the service. Stopping is the default failure. Continuing is an explicit override.

A new deploy of the same service is rejected, or queued, while one is in progress. Rollback is not that second deploy. It changes the desired id of the rollout already moving. Two versions racing on one fleet is how you get a mixed, undebuggable state. Different services deploy in parallel. Their controllers do not share a lock. The build queue is bounded. A new deploy is refused when that queue is full.

### What a machine runs

The agent keeps the current artifact and the previous one on disk. Rollback is a pointer flip and a restart, without a download, when the previous artifact is still local. Disk pressure evicts older ones. Desired version is stored per slice: service, slice, artifact id. Advance only the slice you have decided to move. Agents in that slice converge to it. A machine that was offline pulls the desired id of its slice when it returns, from the same regional cache, not a fleet-wide id that would pull the canary onto every machine. A missed push does not leave a machine in that slice behind forever.

### Build correctness

The build worker runs from a pinned source revision in a clean environment. The artifact record stores the revision, the build image, and the hash. A rebuild of the same revision should produce the same hash or you have a non-reproducible build, which you surface rather than silently shipping. Two engineers deploying different revisions of one service serialize on that service, so a second desired-version write waits.

### Failure

A dead build worker returns the job by lease. A dead agent is a machine that does not report. The controller counts non-reporting machines as not yet updated, and stops if too many go silent. A bad artifact already on a canary is rolled back by setting that slice's desired id to the previous artifact. The controller stops every slice it has not released. Machines outside the slice stay on the old id.

### Leave these until asked

Database migrations (often want to run before the binary, as a step the controller waits on) and multi-tenant build isolation. The build worker is untrusted with respect to the source it compiles only in the sense that it must not be able to publish an artifact under another service's name. Signing the artifact and checking the signature on the agent is the line to add when they ask about supply chain.

## Decision review

**The canary is healthy but checkout conversion drops. The release also changed a schema. Would you roll back?**

Readiness shows that processes started. Compare checkout success for matched traffic and inspect errors by version. At 1% of 100,000 hosts, a 10 GB artifact still moves 10 TB before cache savings at origin. A canary is the slice that moved to the new artifact. Rollback is a pointer flip to the previous artifact on that slice. A feature flag is a third lever: it stops the new behavior inside a binary that stays. Use the flag when the schema has already moved and the previous binary cannot read the new rows. Two controllers awake at once are a fourth failure. Only the controller that holds the lease may change a slice's desired id. The generation on the command rejects a write from the controller that lost the lease.

### Prove it

Freeze expansion. Check that the previous binary can read new records before reverting. Expand the schema first, migrate with both versions compatible, and remove old fields only after the rollback window. Tag commands with a monotonic generation to reject late rollout instructions.

### Own the outcome

The release lead can halt globally. Service owners verify data compatibility. If incompatible writes have landed, disable the feature and repair forward. Rehearse that path before permitting destructive migrations.

## Principles

Lessons: [principles](../principles.md).

- **Queue and competing consumers.** A build is a job. Workers pull. A lease returns a build whose worker died. Thousands of deploys a day is a small number of messages. The bytes are the hard part, not the request rate.
- **Build once.** The artifact is stored by hash. Every region and every rollback points at that id. Rebuilding per region would ship a binary you did not just test. Twelve-Factor separates build, release, and run.
- **Claim check.** The deploy record holds the artifact id. The machines pull the bytes from a regional cache. The controller does not push 10 GB itself.
- **Canary and rolling deploy.** A slice moves, health is checked, then the next slice. Old and new versions run together, so a bad slice stops inside a blast radius you chose. Rollback sets that slice's desired id to the previous artifact. It is not a second deploy.
- **Control plane.** Desired version is one record per slice: service, slice, artifact id. Agents in that slice converge to it. A machine that was off during its slice's window pulls that slice's id when it returns. One leased controller writes that record. A second awake controller reads it.
- **Feature flag.** The flag stops new behavior without putting the previous binary back. That is the lever when a schema change means rollback cannot read the rows the canary already wrote.
- **Handshaking.** The rollout waits on a ready check after restart. A silent machine counts as not updated. Too many silences stop the rollout.
- **Bulkhead.** One service deploys at a time. Other services are not in that lock. Two versions of one service racing is the mixed fleet you are avoiding.
- **Back pressure.** The build queue is bounded. A new deploy is refused when the queue is full. Batches are the canary, not this principle. A regional cache and peer copies keep the origin from being the single pipe for every machine.
