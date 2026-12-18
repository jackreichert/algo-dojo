# Design Facebook News Feed — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. The home feed only. Profiles, messenger, and groups are other designs.
2. A post is text plus an optional media pointer. The feed shows posts from accounts the viewer follows, plus their own posts.
3. Newest first for the first design. Ranking is a follow-up.
4. About 100 million people a day open the feed, around 20 times each. About 10 million new posts a day. Most accounts have hundreds of followers. A few have tens of millions.
5. A few seconds of delay is acceptable. The publish call returns before every follower has the post.
6. Ads, stories, and search are out of this round. Leave a seam where a ranked list could later insert an ad.

## Basic answer

Store the post once. A feed is a list of post ids.

```text
POST /posts          { client_post_id, text, media_url? } -> { post_id }
GET  /feed?cursor=   -> 20 posts and a cursor
POST /follow         { user_id }
```

```text
posts (post_id, author_id, client_post_id, text, media_url, created_at)
follows (follower_id, followee_id)
timeline cache: user_id -> set of recent post ids, newest first
```

`client_post_id` is unique per author. Publish writes the post and the fan-out job in one commit, appends the id to the author's own timeline in that same write, then returns. A retry with the same client post id returns the original post and does not fan out again. Workers take a lease. The timeline stores a set of ids, so a redelivered job that inserts an id already there is a no-op. A read takes 20 ids and loads those posts from a cache, then the database on a miss.

```text
publish -> post store
        -> fan-out workers -> timeline list per follower

read -> timeline list -> hydrate posts
```

At these numbers, fan-out is on the order of tens of thousands of list inserts a second if a typical post reaches a few hundred followers. A celebrity post is not that. Call it out, then keep it out of the basic path by the rule in the advanced answer. Until you add that rule, say fan-out on write is the design for ordinary accounts.

The cursor is `(created_at, post_id)` of the last item on the page. An offset skips and repeats when new posts arrive while someone scrolls.

### The tradeoff

Fan-out on write makes the read one list fetch, and it makes a celebrity publish enormous. Fan-out on read makes publish one insert, and it makes every feed load gather recent posts from every account the viewer follows. Ordinary accounts use write fan-out.

## Advanced answer

### Celebrity accounts

Pick a follower threshold and tune it. Above it, do not copy the post into every follower's list, and do not walk that follower list in a worker. On read, load the viewer's precomputed list, and also pull that viewer's celebrity posts that sort after the same cursor, `(created_at, post_id)`. Merge by post id and take 20. A post already on the list is not shown twice. People follow a handful of huge accounts, so the extra reads stay bounded. The huge account's publish stays one write.

### Media

The post stores a URL. Bytes go to object storage, then a CDN. The feed request does not move image bytes. A deleted post is a tombstone. Hydration skips it even if a timeline list still holds the id.

### Ranking

Candidates come from the same lists. A ranker scores a small set with recency and the viewer's affinity for the author. The request path only scores. Training happens offline. The cursor has to stay stable for the session, or pages reshuffle. Newest-first remains the design you can ship before the ranker exists.

### Building a timeline

On follow of an ordinary account, copy that account's recent ids into the list. Skip celebrities. Their posts are merged on read, so a follow-copy would put the same post on the page twice. On unfollow, filter them out at read time and let the capped list age. Cap each list at a few hundred ids. Older history is a merge-on-read, not an infinite cache.

### Failure

If fan-out lags, publish still succeeded and feeds are a bit stale. Alarm on queue delay. If the timeline cache is down, fall back to merging recent posts from the accounts the user follows, with a cap on how many accounts you will touch, and shed load if that is too slow.

### Leave these until asked

Ads in the page, stories that expire, and search over posts. Search consumes the post log asynchronously.

## Decision review

**A creator gains 20 million followers overnight. Can you switch strategies without losing posts?**

At 50,000 timeline inserts/s, one post occupies the entire pool for 400 seconds. Pull recent posts for this creator on read. For mostly inactive audiences the saved writes justify some extra read latency.

### Prove it

Record a per-author transition sequence. Read both sources across that boundary, deduplicate by post id, and recheck visibility at hydration. Keep overlap until old jobs drain and old cursors expire. Compare sampled feeds with the author log.

### Own the outcome

Feed infrastructure owns lag and read cost. If read latency jumps, resume copying for active followers first. A full rollback needs backfill of the pull-only interval.

## Principles

Lessons: [principles](../principles.md).

- **Queue and competing consumers.** Publish writes the post and the fan-out job in one commit, then returns. Workers take a lease and compete for that queue. The publish call returns before every follower has the id.
- **Publish-subscribe, bounded.** Ordinary accounts copy a post id onto each follower's list. That is one message becoming many writes. Celebrity accounts skip it. Their followers pull at read time. Unbounded fan-out is the failure.
- **Claim check.** The timeline stores ids. The body stays on the post row and is loaded for the page you will actually show.
- **Derived data.** The timeline is a read model. The post table is the source. A few seconds of lag is the consistency you picked. This is the case for a separate read model: the write is one post, the read is a merge of lists.
- **Hot key.** A celebrity is a hot key on the follower list and on the post. Isolating them is the design, not a later optimization.
- **Idempotent receiver.** A client post id returns the original post. A retried fan-out inserts an id that is already in the set as a no-op, so a crashed worker does not double a timeline.
