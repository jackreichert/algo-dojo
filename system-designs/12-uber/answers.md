# Design Uber — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. The match, and the trip that follows it. Payments are a charge after the trip, idempotent on the trip id. The payment system itself is out.
2. Rider requests pickup. A driver is offered the trip and accepts. The trip moves through arriving, on trip, and completed.
3. Best estimated time to arrive among nearby available drivers. Distance is the fallback when you cannot get an ETA in time.
4. About 100,000 drivers online in a big city at peak. Each reports location every few seconds, about every 4 seconds.
5. About 10 million trip requests a day across the system. The spike is a city at commute time, not a flat global rate.
6. Pools and scheduled rides are out. Surge can be a price decided at request time. It is not required for the first drawing.

## Basic answer

Location and the trip are different stores.

Drivers push latitude, longitude, and a timestamp over a long-lived connection. The latest point goes into an in-memory geo index, keyed by a cell such as a geohash. A driver key expires after a few missed updates. A 6-character geohash is on the order of a kilometer across. Query the rider's cell and the neighboring cells.

```text
rider request
-> candidates from the geo index
-> drop anyone who is not available
-> rank a short list by ETA
-> offer to the first driver
```

Create one trip per rider request key. In one city transaction, reserve an available driver and move a requested trip to offered with the same offer id and deadline. Roll back if either check fails. On acceptance, require both records to reference that active offer and database time to be before the deadline. Mark the driver busy and trip accepted together. Decline or expiry clears only that offer and returns the trip to requested. Expiry requires the deadline to have passed. On retry, return the recorded outcome. This protects both the driver and the rider from duplicate assignments.

```text
trips: requested -> offered -> accepted -> arriving -> on_trip -> completed
```

The trip row is the source of truth. The geo index is only the latest point. Sample the path of an active trip to a log if you need it for the receipt. Do not write every ping to the primary database. 100,000 drivers every 4 seconds is 25,000 writes a second in one city. That is the geo index's job. Each city's ingest is bounded. When it is full, drop the ping or tell the driver to stretch the report interval.

### The tradeoff

The database gives you a durable trip and a terrible location stream. The geo index gives you a fast match and forgets history. Use each for the job it is good at.

## Advanced answer

### Cells

Always search neighbor cells. A rider at the edge of a cell has their nearest driver next door. If the area is sparse, widen the radius. Geohash cells are uneven across the map. Equal-area cells (S2 or H3) are the upgrade when neighbor math starts to hurt. Dense downtown cells can hold more drivers than you should send to the maps service. Rank about 30, not 5,000.

### ETA

Call maps for the short list only. Cache a hot corridor for a few seconds. Distance is a poor stand-in across a river or a one-way grid. Say that, and still ship distance if the maps call misses its budget.

### Offers

The geo index is a hint. The driver-status update is the lock. Accept, decline, and the sweeper all use the same compare-and-set on the offer id. A late accept that loses that race does not create a second trip.

### Surge

Count requests and free drivers per cell. A pricing step attaches a multiplier before the rider confirms. Store that price on the trip. Do not recompute it at drop-off.

### Sharding

Partition the geo index by city, then by cell, so one city's pings are not one machine. Partition trips by trip id. Keep a lookup by rider and by driver for "the current trip," which is one active row.

### Failure

If the geo index restarts, the next pings refill it within one interval. If the trip database is down, refuse new matches. Matching from memory alone double-books. Commit completion and a pending charge together. Deliver it with the trip id as the provider key.

### Leave these until asked

Shared rides, driver earnings, and fraud. Fairness across a driver's shift fights "fastest pickup." Say that tension if they ask, and keep ETA as the default rank.

## Decision review

**A commute spike delays location updates. Should dispatch widen its radius?**

100,000 drivers reporting every four seconds generate 25,000 updates/s. Widening the radius returns more stale candidates and increases ETA work. Discard out-of-order updates by driver session and sequence, then bound candidate age.

### Prove it

Coalesce pings to the latest per driver and fall back to distance for fresh candidates. Race an old acceptance against a new offer and prove only the current trip and driver move together. Persist completion and charge intent together.

### Own the outcome

City operations can pause new rides in one zone. Resume after fresh coverage and acceptance latency recover. Compare pickup cancellations before expanding the fallback.

## Principles

Lessons: [principles](../principles.md).

- **Load spreading.** The request API can be round robin. The geo index cannot. Hash by city, then by cell, so one city's location stream has an owner and a neighbor query stays local.
- **Back pressure.** Each city's ingest is bounded. When it is full, the driver app drops a ping or stretches the report interval. The latest point stays in the geo index. It is not a row in the trip database, and the geo index is not a queue.
- **Pessimistic offline lock.** Offering a driver is a conditional update from `available` to `offered`, with an offer id and a deadline. Accept, decline, and expiry match only that offer id. A late accept matches zero rows. The expiry lets the next offer reclaim a driver whose accept never came.
- **Timeout.** The offer has a deadline. An ETA call to maps has a budget, and distance is the answer you already have if maps misses it.
- **Bulkhead.** The geo index can restart and refill from the next pings. The trip database cannot be skipped. A match from memory alone double-books. Fail that request.
- **Hot key.** A downtown cell can hold more drivers than you should rank. Cap the candidate list before you call maps.
