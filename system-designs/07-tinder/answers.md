# Design Tinder — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. Profiles, the swipe deck, and the match. Chat after a match can be a thin handoff to a messaging design. It is not the hard part here.
2. A match is a pair of users who have each swiped yes on the other. Until both have, the other person learns nothing.
3. People within a chosen distance, whom this user has not already swiped, ranked by a simple score (distance and recent activity). A learned ranker is a follow-up.
4. Location is the last point the app reported, fresh within minutes, not a live GPS stream. The default radius is on the order of 50 km and is a user setting.
5. About 10 million people active a day. A session is tens of swipes. Writes are the swipes. Reads are the next card.
6. No. Seeing inbound likes is a paid feature you can add later. The basic match stays mutual and quiet.

## Basic answer

```text
profiles (user_id, name, photos, bio, age, last_lat, last_lng, updated_at)
swipes (from_user, to_user, direction, created_at)   unique on (from_user, to_user)
matches (user_a, user_b, created_at)                 primary key (user_a, user_b), user_a < user_b
```

```text
GET  /deck?limit=10
POST /swipes        { to_user, direction }
```

The deck is about 10 profiles. A swipe locks the two user ids in sorted order, inserts the swipe row, and looks for the opposite yes. One of two simultaneous yeses waits and sees the other, so exactly one match is inserted. A retry that hits the swipe unique key re-reads and returns the existing match. It does not stop before that check.

Deck query: take the user's cell and neighboring cells, drop ids they already swiped, drop themselves, filter by radius and age preferences, take 10. Serve photos from a CDN. The deck response carries URLs, not bytes.

Location updates are a simple write of the latest point when the app opens or moves, far slower than a ride-sharing driver ping.

### The tradeoff

Computing the deck with a join against every swipe this user has ever made gets slower as their history grows. A cache of "ids already seen" per active user, or a partition of swipes by `from_user`, keeps the exclusion local. The basic design partitions swipes by `from_user` and queries recent candidates from the geo index first, then excludes.

## Advanced answer

### The deck as a pipeline

Do not run a heavy query on every swipe. Precompute a short deck per active user and refill it when they have a few cards left.

```text
geo index -> candidates in the radius
           -> drop already swiped (set or partitioned table)
           -> score
           -> store 10 to 20 ids on the user's deck
```

Refill asynchronously. The swipe call only records the swipe, checks for a match, and pops the next precomputed card.

### Ranking

The first score is distance plus recency of the other profile. A later ranker can use past matches. It still runs over a small candidate set, offline or in the refill job. The swipe call does not call a model.

### Hot profiles

A popular profile will be in many candidate sets. That is fine. The swipe row lands on the swiper's partition. The "have they already liked me" lookup is the other direction: swipes where `to_user` is me and `from_user` is this candidate. Keep that lookup indexed, or store yes-swipes in a set keyed by the recipient. The match check is one point read, not a scan.

### Already swiped

The exclusion set grows for the life of the account. Active users carry a cache of recent swipe targets. The full history stays in the table partitioned by `from_user`. A deck refill checks the cache and the table. Showing someone twice is a product bug. Missing a brand-new profile for a minute is acceptable.

### Abuse and safety

Rate-limit swipes. Store blocks as another exclusion. Photo moderation is an async scan on upload, before the profile enters the geo index. Report and ban remove the profile from future decks. They do not rewrite old matches in the request.

### Failure

If the deck cache is empty, compute a smaller deck synchronously so the session still moves. If the swipe write fails, the client retries with the same pair. The unique key makes the retry the same swipe, and the retry rechecks the match. A match notification to the other person goes through a notification system and can lag.

### Leave these until asked

Chat after the match (a conversation id on the match row is enough to hand off), boosts and paid "see who liked you," and a global popularity sort that ignores distance. Distance stays a hard filter so the product remains local.

## Decision review

**A block arrives after a deck was computed and before a mutual swipe. Can you still send the match alert?**

A cached deck cannot enforce a new block. Recheck eligibility on deck delivery, swipe and notification dispatch. Serialize blocks and matches on the same canonical pair. A block hides the relationship and cancels unsent notifications.

### Prove it

Store directional swipes separately from the unordered match key. If swipe history is sharded by sender, route both decisions to one pair owner. Test both orders of block and swipe. A notification already delivered cannot be recalled, so minimize its contents.

### Own the outcome

Trust and safety owns exposure reports. Disable precomputed delivery if eligibility cannot be verified. Measure missed cards separately from blocked-profile exposure.

## Principles

Lessons: [principles](../principles.md).

- **Derived data.** The deck is a short list computed ahead of the swipe. The swipe call records a row and checks for a match. It does not run the candidate query.
- **Partitioning.** Swipes are partitioned by the person who swiped, because the exclusion set is "who have I already seen." The match check the other way is one indexed read, not a scan of every swipe in the product.
- **Idempotent receiver.** The unique pair `(from_user, to_user)` makes a retried swipe the same swipe, and the retry rechecks the match. Two simultaneous yeses lock the two user ids in order, so one waits, sees the other, and inserts the one match row.
- **Governor.** A rate limit on swipes. Release It! calls this a governor: the operation gets dangerous when it is too fast, and the cap is the design.
- **Replication lag.** The deck can be a minute behind a brand-new profile. The match transaction cannot be behind. It reads and writes the swipe rows on the primary.
- **Load spreading.** The API in front is stateless and can be round robin. The swipe write still goes to the partition that owns that swiper.
