# System design practice

Nineteen cases for engineers who will have to operate, explain and revisit their decisions. The first thirteen use the product topics in [SystemsExpert](https://www.algoexpert.io/systems/questions). The last six cover shared systems and changes to running services. All scenarios and planning numbers are exercises. They describe hypothetical designs.

## Choose a practice path

| Focus | Start here | Bring to the review |
|---|---|---|
| Staff | 02 → 06 → 09 → 14 | Trace a contested write. Explain the invariant, load limit and recovery test. |
| Principal | 08 → 11 → 17 → 19 | Draw ownership boundaries and the transition from today's system. Explain how two versions coexist. |
| VP engineering | 05 → 13 → 15 → 18 | Decide what to fund, defer or stop. Quantify exposure and give someone authority to halt the change. |

These are practice lenses. Repeat one case from all three perspectives. At every level, be ready to trace one request down to its durable state.

## Run a 45-minute session

1. **Minutes 0–5.** Read only the opening prompt. Ask your own questions, then compare with the supplied questions. Read only the clarifying answers.
2. **Minutes 5–15.** Define one customer promise and one condition that must never occur. Estimate peak demand with units. Draw the simplest credible design.
3. **Minutes 15–25.** Compare two viable options under the same assumptions. Trace one successful request and one retry after a lost acknowledgment.
4. **Minutes 25–35.** Reveal the decision round. Make a call before looking at the worked review. Name a cost, a losing constituency and a condition that would reverse the call.
5. **Minutes 35–45.** Deliver a two-minute recommendation. Compare the answer, [score your reasoning](review.md) and repeat the weakest part with a changed assumption.

A different architecture can earn full credit. The test is whether the evidence supports the promises. The [principles guide](principles.md) explains the mechanisms.

## Questions

| Id | Question | Principles this one is for |
|---|---|---|
| 01 | [Design AlgoExpert](01-algoexpert/question.md) | Round robin, queue, competing consumers, bulkhead |
| 02 | [Design The Reddit API](02-reddit-api/question.md) | Keyset pages, hot key, derived score |
| 03 | [Design Facebook News Feed](03-news-feed/question.md) | Fan-out queue, claim check, hot key |
| 04 | [Design Google Drive](04-google-drive/question.md) | Claim check, optimistic lock |
| 05 | [Design Netflix](05-netflix/question.md) | Derived data, dogpile, shed load |
| 06 | [Design Uber](06-uber/question.md) | Hash by city, reservation, back pressure |
| 07 | [Design Tinder](07-tinder/question.md) | Derived deck, governor, idempotent swipe |
| 08 | [Design Slack](08-slack/question.md) | Sequence numbers, publish-subscribe, shed load |
| 09 | [Design Airbnb](09-airbnb/question.md) | Pessimistic hold, stale search index |
| 10 | [Design Twitch](10-twitch/question.md) | Two-step fan-out, back pressure, bulkhead |
| 11 | [Design Amazon](11-amazon/question.md) | Lost update, hold through payment, hot key |
| 12 | [Design A Stockbroker](12-stockbroker/question.md) | Saga, correlation id, timeout ambiguity |
| 13 | [Design A Code-Deployment System](13-code-deployment/question.md) | Build once, canary, control plane |
| 14 | [A shared API rate limiter](14-rate-limiter/question.md) | Partitioning and hot keys |
| 15 | [A notification platform](15-notifications/question.md) | Timeout means ambiguity |
| 16 | [Ad click aggregation](16-click-aggregation/question.md) | Derived data |
| 17 | [A live tenant migration](17-tenant-migration/question.md) | Logical order |
| 18 | [Regional disaster recovery](18-regional-recovery/question.md) | Replication lag |
| 19 | [Shared authorization across products](19-authorization/question.md) | Replication lag |

## Coverage and interview context

[Atlassian's engineering interview guide](https://www.atlassian.com/company/careers/resources/interviewing/engineering) explicitly discusses cost, reliability, collaboration and changing constraints. [Hello Interview's practice catalog](https://www.hellointerview.com/practice/system-design) includes rate limiting and ad click aggregation. These sources informed the practice mix. They do not predict a specific employer's questions.

For a role-specific extra round, adapt 09 to ticket sales with concentrated demand, 01 to a distributed job scheduler with recurring jobs, or 02 to a search autocomplete service with a strict latency budget. For an executive interview, bring a real decision you later reversed and explain what you missed.
