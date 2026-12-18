# Design typeahead — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. Titles in one catalog. People, posts, and messages are out of this round.
2. A keystroke returns up to eight title ids and the display string. The title page is a separate read of the catalog.
3. The list returns in under 50 ms at p99. A newly published title appears in suggestions within 30 seconds. The title page sees it as soon as the catalog commit lands.
4. Design against 20 million titles and 5,000 keystrokes a second at peak. Say you will change the number if they do. One- and two-character prefixes are a large share of those keystrokes. The letter "a" alone is about a third.
5. Rank is a stored popularity count, not a personal score. Alphabetical order breaks ties.
6. Typos, personal history, and ads are out. Exact prefix only.

## Basic answer

### Records

```text
titles (id, name, popularity, version)
suggestions (prefix, title_id, popularity)
```

`titles` is the source. `suggestions` is a derived list: for each title, one row per prefix you are willing to complete. A prefix is the start of the title, or the start of a later word. Cap each prefix at eight title ids, ordered by popularity.

### Calls

```text
GET /suggest?q=        -> up to 8 { title_id, name }
GET /titles/{id}       -> the catalog row
```

The suggest call is one lookup of a short list. It does not scan the catalog. The title page reads `titles`, so a suggestion that is a few seconds late does not hide a title the person opened on purpose.

Publish writes the title row and a version. A worker reads titles newer than the version it last indexed and rewrites the prefixes that title owns. The worker's update is idempotent on title id plus version. A retry replaces that title's prefix rows. It does not append a second copy.

### A small catalog

While the catalog is small, a B-tree on `titles.name` can serve a keystroke: seek to the prefix and read eight rows. Say that this is the first design, and name the point where it stops working. The letter "a" matches millions of rows. The seek still has to walk them to find the popular eight, and every keystroke of "a" lands on the same range.

## Advanced answer

Store the top eight for every prefix shorter than three characters. Those lists are rebuilt on a timer from popularity, not on each keystroke. A longer prefix is a normal key. Its list is short, so the lookup stays one read.

The letter "a" is a hot key. Sharding suggestions by the prefix does not spread it. Every keystroke of "a" still wants the same eight ids. Cache that list. One worker rebuilds it. The rest of the fleet reads the cache.

The catalog change log is the write path. It is append-only, so it wants a write-optimized store. The served prefix list is the read path. It wants a point read of a short sorted list. Those are different structures. Rebuilding the served list by running a `LIKE` against the catalog on each keystroke puts the read on the write path.

A title that is new and unpopular will not appear under "a" at all. It appears once the prefix is long enough to be a normal key, and within the 30-second index lag. The title page does not depend on that lag.

At 5,000 keystrokes a second, a 90% cache hit on the short prefixes leaves a few hundred origin reads. Budget the cache. A cold start after a deploy is a stampede onto the prefix lists. Warm the one-character lists before you send traffic, or one worker fills them while the rest wait.

## Decision review

**A new title must appear under the letter "a" within one second, and that letter is a third of keystrokes. Do you serve it from one sorted scan?**

No. A scan of every title under "a" on each keystroke will miss the latency promise, and one second is tighter than the index lag you can keep for a hot list. Serve a stored top eight for prefixes shorter than three characters. A brand-new unpopular title shows up when the person types a longer prefix. Tell product that "a" is a popularity list, not a complete index.

### Prove it

Publish a title, type its first character, and type its first word. Measure both against the 50 ms line and the 30-second line. Rebuild the "a" list while traffic is on it, and confirm keystrokes read the previous list until the new one is swapped in. Crash the indexer after it writes half the prefixes for one title, retry the same version, and confirm the list has that title once.

### Own the outcome

Search owns the lag and the latency. Catalog owns the title row. Stop adding a prefix whose top eight cannot be rebuilt inside the lag budget. A missing suggestion is a late index. A suggestion that opens the wrong title is a bad index, and that one stops the publish worker.

## Principles

Lessons: [principles](../principles.md).

- **Derived data.** The suggestion list is rebuilt from the catalog. The catalog wins when they disagree. The title page reads the catalog.
- **Partitioning and hot keys.** The letter "a" is one key. A shard per prefix does not spread it. A stored top eight and a cache do.
- **Write path and read path.** The change log is append-only. The served prefix is a short point read. A B-tree range is the small-catalog version of the read. It stops being the design when the range is a third of traffic.
- **Idempotent receiver.** Reindexing one title is keyed by title id and version. A retry replaces those prefix rows.
- **Dogpile.** A cold cache on the one-character lists is a herd. Warm them, or let one worker fill a prefix while the others wait.
- **Replication lag.** Suggestions may be 30 seconds behind a publish. Say that number. Do not promise the same freshness as the title page.
