# Design Airbnb — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. Guest search and the reservation. Host tools for creating a listing are a simple write. We need the listing to exist. We do not design the host dashboard.
2. A guest gives a map area or a city, a check-in date, a check-out date, and a guest count. Optional filters: price, a whole home versus a room.
3. A successful booking means those nights are theirs. Two guests cannot both hold the same nights. A hold lasts about 15 minutes while they pay. If they stop, the nights return.
4. About 10 million listings. Search peaks around a few thousand queries a second. Bookings are a much smaller write rate. A popular city on a holiday weekend is the spike.
5. Pins on a map should be the real locations inside the area the guest asked for, not a rough city-level guess.
6. Payment is an idempotent charge on the reservation id. Reviews and host-guest messaging are out of this round.

## Basic answer

```text
listings (id, host_id, lat, lng, geohash, title, capacity, price, ...)
nights (listing_id, date, status, reservation_id, hold_expires_at)
reservations (id, listing_id, guest_id, check_in, check_out, status)
```

`status` on a night is open, held, booked, or blocked by the host. One listing's nights live on one database primary so a stay of several nights is one transaction.

Search uses the geohash. Compute the cell for the map center at a precision that matches the area, query that cell and its neighbors, filter by true distance, capacity, and price, then drop listings that lack an open night for every date in the range. Return a page.

Booking:

```text
begin
lock the night rows for that listing and those dates, in date order
update them to held, with one reservation id and an expiry,
  only if every night is open or an expired hold
verify the affected count equals the requested nights or roll back
insert the reservation with a unique guest request key
commit
```

Roll back unless every night in [check-in, check-out) was claimed. Before payment, extend only a still-valid hold and update the deadline on all its nights in the same transaction. Confirm in one transaction that locks the reservation and all nights, verifies the paying state, matching ownership and unexpired deadline, then books every night and confirms the reservation. A duplicate success for a confirmed booking returns that booking. A late charge that cannot be honored creates a durable refund task keyed by charge id. Release only nights still held by this reservation.

### The tradeoff

Checking availability by scanning every listing's calendar at query time is correct and too slow for a city-wide search. A geo index plus a cheap availability filter (a precomputed "open for these dates" structure, or a check of the few dozen candidates you will actually show) keeps search fast. The booking transaction is still the authority. Search can be a few seconds stale. Booking cannot.

## Advanced answer

### Availability in the index

Store, per listing, a compact calendar: a bitset of open nights for the next year, or a list of open ranges. Update it when a booking commits. Search filters on that structure after the geo query and before you return pins. The bitset can be slightly stale. The transaction on the real night rows is what prevents a double book. If the bitset said open and the transaction says taken, the guest sees the nights as gone and the UI refreshes.

### Geo

Same cell-and-neighbors approach as any map search. A dense city needs a finer cell or a real geo index so one cell is not the whole downtown. Cache the first page of "this city, this weekend" for a short time. Round the map area so nearby guests share a cache key.

### Time zones

A "night" is a date in the listing's time zone, not the guest's. Say that. Store dates as civil dates plus the listing time zone. A hold expiry is a timestamp.

### Payment race

Set the reservation to `paying` and extend the hold before you call the payment provider. A late success after the nights were released triggers a refund. The reservation stores that outcome. The charge key is the reservation id, so retries do not double-charge.

### Host calendar edits

A host blocking a date uses the same predicate as a guest. The night is open, or it is held and `hold_expires_at` is in the past. An expired hold does not wait on the sweeper before the host can block it. A booked night still matches zero rows.

### Sharding

Partition listings and their nights by listing id. Search hits an index, not the primary. A single popular listing's calendar is one primary, and that is fine, because one home has one guest at a time. You scale by having many listings on many primaries.

### Leave these until asked

Pricing suggestions, reviews on the listing page, and a split stay across two homes. Reviews are a paged store keyed by listing id. They update a rating summary asynchronously.

## Decision review

**The provider reports payment success after the guest's hold expires. Another guest owns one night. Who absorbs the loss?**

Preserve the new guest's reservation. Never convert only the remaining nights. A successful payment and a confirmed stay are different facts. Mark the first reservation refund pending and avoid sending a confirmation.

### Prove it

Write refund intent with the failed confirmation. Retry by charge id and reconcile the provider result. Simulate duplicate success callbacks, a refund timeout and a worker restart. Expect one refund and no change to the second booking.

### Own the outcome

Payments owns unresolved refunds and support owns guest communication. Compare the cost of refunds with the booking conversion lost to longer holds.

## Principles

Lessons: [principles](../principles.md).

- **Pessimistic offline lock.** Booking locks the night rows and marks them held, with an expiry, before payment. A second guest's update matches zero rows. The nights cannot be merged after a double book, so a version check shown to the user is the wrong lock. Reserve first.
- **Derived data.** The search calendar and the geo index can be a few seconds behind. They choose candidates. The transaction on the real night rows is the authority. If the index said open and the lock said taken, the guest sees the nights as gone.
- **Hash for the calendar.** One listing's nights live on one primary so several dates are one transaction. Search can be round robin across index replicas. The hold cannot.
- **Idempotent receiver.** The charge key is the reservation id. A retried payment does not take the money twice. A success that arrives after the hold expired refunds.
- **Steady state.** An expired hold is takeable by the next guest, and blockable by the host, with the same predicate. A sweeper that marks old holds open is for the map. Correctness does not wait on it.
- **Timeout.** Payment has a deadline. The hold is the answer to "the charge timed out and may still complete."
