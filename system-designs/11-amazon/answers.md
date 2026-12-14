# Design Amazon — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. The product page, the cart, and checkout. Warehouse robots, delivery trucks, and the full search engine are out. Search can be a simple catalog query so a buyer can find an item.
2. Checkout must not sell a unit you do not have. Two buyers cannot both take the last unit.
3. Hundreds of millions of products in the catalog. Browsing is the common path. Orders are a small fraction of traffic. A popular product on sale is the hot case: a huge number of people, a small stock.
4. The cart is a wish list. Stock and price are checked at checkout, not when the item was added. The cart can sit for days.
5. If payment fails, the units go back. A buyer who walks away also returns the units after a short hold.
6. Recommendations and reviews are out. Shipping from one logical stock count is enough. Multi-warehouse is a follow-up.

## Basic answer

```text
products (id, title, price, stock)
carts (user_id, product_id, quantity)
orders (id, user_id, status)
order_items (order_id, product_id, quantity, price, hold_status)
```

Browse reads the product through a cache. The cart is a small set of rows per user.

Checkout walks the items in product-id order. On the primary that owns that product, decrement stock where `stock >= quantity`, and record the hold on an order marked `paying` with an expiry. When every product sits on one primary, that is one transaction. When two products sit on two primaries, there is no single commit across them. Each decrement is its own conditional update. If a later item fails, release every hold already taken, in the same product-id order, and only while that line is still `held`.

Charge once per order id after every line is reserved. A timeout moves the order to reconciliation. On definitive failure, atomically mark the order failed and record release work for every shard. Each shard restores stock and marks its hold released in one local transaction. On success, record paid and finalize the holds. Retries read the existing order using a unique customer checkout key.

```text
browse -> cache -> catalog database (replicas)
cart   -> database by user id
checkout -> primary that owns those product rows
```

### Scale

Catalog reads are cache-heavy and easy next to checkout. The dangerous write is one hot product row. Most products are cold and the simple transaction is fine.

### The tradeoff

Decrementing stock in the cache is fast and will oversell when two checkouts race or the cache restarts. The conditional update on the database row is the sale. The cache is for the product page.

## Advanced answer

### The hot last units

A sale on one product serializes on one row. That is correct and slow. If the row becomes the bottleneck, you still must not oversell. Practical moves:

- A waiting room in front of checkout for that product, so only a limited number of buyers hit the row. The same idea as a ticket sale.
- Split stock into N buckets (`product_id`, bucket) and decrement a bucket that still has units. The buyer does not see buckets. A refill job moves units between buckets. This raises throughput and makes "the last unit" a search across buckets inside one transaction or a careful protocol. Use it only for products you measured as hot.

Say the single-row transaction first. Add buckets only when they push on that row.

### Price

Copy the price onto the order line at checkout. A later catalog edit does not change an open order. The product page can show a cached price a few seconds old. Checkout reads the primary.

### Cart

The cart does not hold stock. Merging a guest cart into a user cart at sign-in is a small write. Cap cart size. None of this is on the stock path.

### Payment

Create the order in `paying`, with an expiry, before the charge. A buyer who walks away, or a charge that never returns, must not keep the units. A sweeper releases an uncertain payment only after a definitive failure or cancellation that also prevents a delayed charge. An inconclusive lookup keeps the order in reconciliation. If the provider shows it succeeded, mark the order paid and keep the hold. A retry of the charge uses the order id. A provider callback that arrives twice marks the order paid once. A callback that arrives after you already returned the stock triggers a refund. The order row records that.

### Catalog search

A search index holds title, category, and price, fed by catalog updates. It is not the stock authority. The product page reads stock from the primary or a short-TTL cache and can say "only 3 left" a little late. Checkout is the correction.

### Failure

If the primary that owns a product is down, you cannot sell it. Selling from a replica will oversell. Other products on other primaries still sell. Browse survives on cache and replicas.

### Leave these until asked

Reviews on the product page, a recommendation strip, and shipping from the warehouse closest to the buyer. The last one replaces one stock number with stock per warehouse and a choice of warehouse at checkout. The conditional decrement is the same, on the chosen warehouse's row.

## Decision review

**A cart spans two inventory shards. One reservation succeeds and the second times out. Can the buyer retry?**

A timeout leaves the second outcome unknown. Persist the order and line intents before sending requests. Use a unique order and product key on each shard. Store the decrement and local hold in one transaction. Charge only after every line is secured.

### Prove it

Reconcile by line key. If abandoning, write a cancellation marker even for a missing line so a delayed reserve cannot recreate it. Release stock only on a held-to-released transition. Crash after each shard commit and retry the same checkout.

### Own the outcome

Checkout owns stranded stock age. Pause multi-shard checkout if reconciliation falls behind. Keep single-shard purchases available. Compare lost baskets against extra coordination cost.

## Principles

Lessons: [principles](../principles.md).

- **Lost update.** Two checkouts read stock of 1 and both try to write 0. The conditional update (`stock >= quantity`) lets one commit. Items are taken in product-id order. A later failure releases the holds already taken, and only while those lines are still `held`.
- **Pessimistic offline lock.** The order is marked `paying`, with an expiry, and the units are held before the charge. Payment is the slow step a database transaction should not wrap around a human and a card network. A sweeper returns the units only after the provider shows the charge did not succeed. A definitive failure schedules an idempotent release on each owning shard.
- **Idempotent receiver.** The charge key is the order id. A double callback marks the order paid once. A success after the units were returned becomes a refund.
- **Replication lag.** The product page and the search index can be a few seconds old. Checkout reads the price and the stock on the primary and copies the price onto the order line.
- **Load spreading.** Browse is round robin in front of a cache. The stock row for one product has one owner. Round robin across copies of that row is how you oversell.
- **Hot key and shed load.** A sale on one SKU serializes on one row. A waiting room admits only as many buyers as that row can serve. Extra stock buckets are the later split, and only for a key you measured.
- **Fail fast.** If the primary for that product is down, refuse the sale. A slow retry against a dead primary fills the pool. Other products on other primaries still sell.
