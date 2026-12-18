# Design A Stockbroker — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. The brokerage the customer talks to, in the style of a retail app. The exchange matches orders. We call the exchange. We do not build it.
2. Product wants quantity-based market orders with no borrowing. These requirements conflict for a buy with no maximum execution price. Ask which promise can change.
3. For this exercise, the venue can enforce an all-in spend cap or cancel the unfilled remainder. The customer agrees to that constraint. Without it, decline the buy or renegotiate the product. Reserve shares on a sell.
4. The venue deduplicates a stable order id and exposes executions with unique ids and a terminal report containing the final executed quantity. Reports may arrive out of order.
5. Plan for a million attempts a day, concentrated near the open and close. Acknowledge local receipt within a second. Show venue acceptance separately.
6. Operations can query by order id. An inconclusive lookup requires follow-up.

## Basic answer

`PlaceTrade(customer, client_key, symbol, side, quantity, spend_cap)` returns a trade id and current state. Store the request fingerprint so reusing a key with different terms fails.

```text
received -> submitted -> partially filled -> filled
                     -> rejected before execution, or canceled with any fills retained
```

Under the account lock, return an existing trade for the same request. Otherwise check available funds or shares, reserve them, append the ledger entry, create the trade and insert a pending send in one transaction. A worker delivers that durable send using the trade id. A crash after delivery can repeat the call, so verify the venue deduplication window covers retries. Stop automatic sends when that guarantee expires.

A report can beat the acknowledgment. Accept executions against the durable trade even while submission is uncertain. Never let a delayed acknowledgment move the state backward.

### The tradeoff

Local acknowledgment keeps the app responsive but leaves a period when the customer cannot tell whether the venue has their order. Show that uncertainty and the amount reserved. Track the oldest unresolved order and give operations a way to inspect its history.

## Advanced answer

### The hold versus the fill

A quote is an estimate. A cushion reduces the chance of a shortfall but gives no bound. The venue-enforced cap is what makes this exercise feasible. If a report violates it, preserve the execution, stop affected submissions and escalate the discrepancy. Rejecting a callback cannot undo a trade.

### Partial fills

For a buy capped at 100 units of cash, a fill costing 36 leaves 64 reserved. Record each execution once under a unique (trade id, execution id) key in the same transaction as the ledger, position and remaining reserve. A second fill costing 40 leaves 24. Release that 24 only when the terminal report and executions agree. A sell consumes reserved shares as it fills.

### Reconciliation

Before the first call to the venue, store the client's idempotency key on the trade. If a response arrives, store the venue's id on that same row. One trace id joins the key, the trade, and the callback. A retry reads the row. It does not mint a new key. Run callbacks and query responses through the same transaction. If cancellation says five shares traded and only three are recorded, fetch the missing executions before releasing the remainder. A timeout or temporary absence in a lookup cannot prove rejection. Require definitive closure that rules out a delayed send, or keep the reserve and escalate to an owner.

### Spikes

The open is a burst of `PlaceTrade`. The account row of one active trader serializes their own orders, which is what you want. Across customers, partition accounts by customer id. The exchange client needs a timeout and a bounded number of in-flight requests so a slow exchange does not pile up threads. Orders that did not get a response land in the reconciliation path.

### Audit

Append an immutable ledger entry for every hold, fill, release, and deposit: customer, amount, trade id, time. The balance is the fold of that ledger, cached on the account row. If the cache and the ledger ever disagree, the ledger wins and you rebuild the cache. This is the piece you mention when they ask "how do you know the balance is right."

### Leave these until asked

Long-lived orders, streaming quotes and tax lots each add separate lifecycle decisions.

## Decision review

**The venue times out, then sends a cancellation before the last execution. Can the customer reuse the funds?**

Suppose the terminal report says seven shares executed but the ledger shows five. Keep the remaining reserve unavailable until the missing two reconcile. Releasing on the first cancellation can let two orders spend the same funds.

### Prove it

Query by trade id, apply missing executions through the normal deduplicating transaction and compare final quantities and costs. Replay all reports in reverse order. The final ledger must be identical.

### Own the outcome

Operations owns the oldest unmatched execution. Stop new submissions on the affected route when authoritative reconciliation is unavailable. Give support the order timeline and a customer update deadline.

## Principles

Lessons: [principles](../principles.md).

- **Saga.** The account transaction and the exchange are not one commit. Hold the cash, send the order, and compensate: release only the unused reserve after definitive closure and reconciliation. Theme 15 prefers this to a distributed transaction.
- **Correlation identifier.** The trade id goes out with the order and comes back on the callback. A fill with no id cannot be applied to the right account.
- **Timeout means ambiguity.** A call to the exchange that times out may have placed the order. You do not reverse the hold on the timeout alone. Reconciliation asks the exchange, then runs the same fill function or the same release.
- **Idempotent receiver.** The client's key makes a double-click one trade. The callback key `(trade_id, fill_id)` makes a repeated fill one fill.
- **Pessimistic offline lock.** The cash or the shares are reserved before the order leaves. A second order from the same customer sees the reduced balance. The quote on screen is a cache. It is not the lock.
- **Event sourcing, narrowly.** The ledger of holds, fills, and releases is the record. The balance column is a cache of that fold. If they disagree, rebuild the column from the ledger. A feed of posts does not earn this. Money does.
- **Hash for the account.** One customer's orders serialize on their account row. That is the lock you want. The API in front can still be round robin, and then route to that row.
