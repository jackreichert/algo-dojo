# Design The Reddit API — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. The API. Web and mobile clients are someone else's problem, as long as the API can feed them.
2. Communities, posts, comments, and votes. Users exist. Awards and chat are out of this round.
3. The reads that matter are a listing of posts in a community, a post with its comment tree, and a user's votes on those objects so the client can light up the arrow.
4. Reads dwarf writes. A normal community is quiet. A post that hits the front page is a large share of traffic for a while. Use 10,000 listing reads a second as a peak to design against, and say you will change the number if they do.
5. A user has one vote per post or comment, and may change it or clear it. Authors may edit post text and comment text.
6. Listings support `new` and `hot`. `new` is time order. `hot` is a score from votes and age. Both are paginated.

## Basic answer

### Records

```text
communities (id, name)
posts (id, community_id, author_id, title, body, score, created_at)
comments (id, post_id, parent_id, author_id, body, score, created_at)
votes (user_id, target_id, target_type, direction)
```

`direction` is -1, 0, or 1. The vote row is unique on user and target. `score` on the post or comment is the cached sum.

### Calls

```text
POST /communities/{id}/posts
GET  /communities/{id}/posts?sort=new|hot&cursor=
GET  /posts/{id}
GET  /posts/{id}/comments
POST /posts/{id}/comments
PUT  /votes                { target_id, target_type, direction }
```

Create writes one row. A listing reads posts for one community in order and returns a page. The comment call returns the tree for a post, or the first page of top-level comments plus a way to expand a branch.

In one transaction, create a neutral vote if missing using a unique key on (user, target type, target id) and conflict-do-nothing. Lock and read that row after the insert. A lock on a missing row alone may protect nothing. Replace its direction and atomically add new minus old to the target score. Two first votes by one user must contribute at most one point.

### Pages

`new` is an index on `(community_id, created_at, id)`. The cursor is the last item's time and id, so new posts arriving at the top do not skip or repeat rows the way an offset does.

A live hot score can change between pages. Even a cursor with a tie breaker can repeat or skip a post. For stable browsing, pin a ranking generation and page by (generation, score, post id). Expire old cursors explicitly and offer a refresh.

### Boxes

```text
client -> API -> database
              -> cache for hot post pages and hot listings
```

The post page of a popular thread is the cache you add first. The write path stays the database.

### The tradeoff

A cached score is fast to read and can drift if a vote transaction is sloppy. Recomputing the score from every vote row on each read is always correct and falls over on a popular post. Keep the cached score, and make the vote transaction the only writer of that number.

## Advanced answer

### Hot ranking

For each generation, score recent candidates at a common timestamp using votes and age. Publish the completed index atomically. Updating only on votes leaves quiet posts frozen if the formula depends on current age. A smaller community can compute the same ranking on demand.

### Comment trees

`parent_id` is the basic tree. Loading a deep popular thread by recursive queries is too slow. Two practical upgrades:

- Store a materialized path or a depth plus parent, and fetch the first few levels in one query ordered for display.
- Cache the rendered first screen of a hot post. Invalidate that cache when a new comment lands, or accept a few seconds of staleness and say so.

Loading "more replies" is a paged query on one parent id. You never send a million-comment tree in one response.

### The popular post

One post's page and its vote traffic can dominate. Cache the post and the first screen of comments. Send votes to the primary. If the score row becomes the bottleneck, record the vote and fold the score in a short queue. Each delta has an id. The worker applies that id once, or sets the score from the vote rows, so a retry does not add the same delta twice. Sharding the vote rows by target id does not spread a hot post: every vote on that post still lands on one shard. If the insert path is hot, spread the vote rows by voter. The arrow state for this user still reads their vote row, which is one point lookup.

### Edit and delete

An edit updates the body and a `edited_at`. A delete keeps the row as a tombstone when it has children, so the thread stays connected, and removes the row when it has none. Listings skip tombstones.

### Feed of communities

A home listing across many joined communities is a merge of those communities' `new` or `hot` indexes. Cap how many communities you merge, or precompute a home list for active users the way a news feed does. That precompute is optional. The community listing is the one that has to be good first.

### Leave these until asked

Awards, moderation queues, and full-text search. Search is an index fed by the post log. It is not on the vote path.

## Decision review

**A viral post stalls voting. Product wants instant counts and stable hot pages. Which promise changes?**

At 4,000 votes/s, a serialized 2 ms update on one score row can finish at most 500/s. Adding API replicas cannot close that gap. Keep the user's vote immediate and allow the aggregate to lag.

### Prove it

Commit the vote and a uniquely identified delta together. Fold batches with the processed ids in the same transaction. Compare a completed batch boundary against a consistent vote snapshot. Replay a duplicate and a direction change from +1 to −1. The latter contributes −2.

### Own the outcome

Community engineering owns drift. Stop publishing new ranking generations on divergence and serve the last good generation with its timestamp. Rebuild before resuming.

## Principles

Lessons: [principles](../principles.md).

- **Load spreading, round robin.** Listing and post reads are stateless. Any API machine can serve them from the cache or the database. The vote write is not round robin onto a random copy of the score. It goes to the primary that owns that row.
- **Keyset pagination.** The cursor is the last post's time and id. An offset skips rows when a new post lands at the top while someone scrolls.
- **Derived data.** The score column and the hot rank are computed from votes. They are rebuildable. The vote row is the source.
- **Hot key.** One front-page post is a large share of reads and votes. Cache the page. Fold score updates if the row itself becomes the bottleneck. Name that post before you draw the happy path.
- **Idempotent receiver.** A vote is an upsert on `(user, target)`. Sending it twice leaves one direction, and the score moves by the difference.
- **Replication lag.** A cached post page can be a few seconds old. The user's own arrow reads their vote row, so they see the vote they just cast.
