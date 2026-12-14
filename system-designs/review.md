# Review a decision

Use this after a [practice case](README.md). Hand your recommendation to someone who would be on call for it. Ask which part they would be unwilling to own.

## Write a one-page decision

- **Promise.** Which customer outcome matters? State the unit, measurement window and acceptable loss. What remains out of scope?
- **Choice.** Compare two plausible options at the same peak load. Show one calculation and the assumption most likely to change it.
- **Correctness.** Where does the decision become durable? What happens if the reply disappears? Who can still write after failover?
- **Transition.** What ships first, who migrates last and what is the last safe rollback point? How will you detect silent errors?
- **Accountability.** Name the accountable team, the person authorized to halt, the customer communication owner and the work displaced by this investment.
- **Revisit.** State a dated review or measurable trigger. What would convince you to change course?

## Score the evidence

Give each row zero for missing evidence, one for a plausible argument, or two for a demonstration that someone else can check. Use the weakest row to choose your next drill. A high total cannot excuse a broken safety promise.

| Dimension | One point | Two points |
|---|---|---|
| Scope | Names the happy path | Defines a measurable promise and negotiates a conflicting request |
| Economics | Estimates average traffic | Sizes peak and recovery, compares costs and names the displaced work |
| Correctness | Names a lock or retry | Walks through a race with exact stored states and a recovery test |
| Operations | Lists dashboards | Identifies a customer signal, a stop rule and a tested response |
| Evolution | Proposes a target architecture | Shows coexistence, migration, rollback limits and retirement |
| Leadership | Names stakeholders | Assigns decision rights and resolves a concrete disagreement |

## Worked review of regional recovery

**First attempt.** “Replicate to a second region, automate failover and watch latency.”

This names an approach. It leaves three questions open. What can be lost, who can still accept writes, and can the survivor carry the load? Give no correctness credit until the speaker can answer those questions.

**Staff follow-up.** “The order and payment intent become durable on two of three regional replicas before acknowledgment. Isolate the leader after commit and before the response. Retry the same order key on the new leader. Verify one order, one payment intent and one downstream charge.”

**Principal follow-up.** “The database team owns quorum and writer fencing. Checkout owns request identity. Payments owns reconciliation. Before we migrate a tenant, test with the old client still pointing at the isolated region. Roll back routing only while the old store is current and the new writer is fenced.”

**VP follow-up.** “At peak the survivor is short 3,000 requests/s. If finance caps standby spend, product must agree to admission limits or a narrower recovery promise. I would defer a feature rollout to fund a peak recovery drill before promising full capacity. The incident commander can stop checkout if we cannot establish a single writer.”

### Put a price on the recommendation

For practice, assume extra capacity costs $18,000 a month and each permanently lost checkout costs $12 in contribution. The break-even point is 1,500 lost checkouts a month. If a ten-minute incident affects 1.8 million excess requests, do not count them all as sales. Suppose 1% represent distinct checkouts that would have completed and 20% of those never return. That is 3,600 lost checkouts, or $43,200 per incident.

At one incident per year the modeled loss is below $216,000 annual standby cost. At six it exceeds that cost. Ask for incident history, customer commitments and evidence about abandonment before buying capacity. If full service is already promised, escalate the funding gap immediately. A favorable average does not discharge an existing promise.

## Rehearse the consequences

Return a week later. Assume the option you rejected would have avoided yesterday's outage. Write a short incident review identifying what was knowable at the time, what changed, the earliest missed signal, the person accountable for the next action and a deadline. Decide whether to reverse the architecture or change how you operate it.
