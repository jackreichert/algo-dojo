# Design Netflix — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. Browse the catalog and press play. On-demand titles. Live TV is out.
2. The first design plays a title the user picked. Recommendations are the advanced section, as a ranked list of title ids. They are not a research lab.
3. Tens of thousands of titles. About 100 million viewing sessions a day, spread across regions. A premiere is a sharp spike on one title.
4. Playback should start in a couple of seconds on an ordinary connection and drop quality instead of stopping when the connection gets worse.
5. Yes. Store a position per profile per title.
6. Downloads, billing, and multiple profiles can be named. Billing is out. A profile id is just the key on the resume position and the recommendation list.

## Basic answer

Two paths that meet at a title id.

**Catalog.** A title row holds name, description, artwork URLs, and the id of the video. Browse reads this through a cache. It is small next to the video bytes.

**Playback.** The video is a ladder of renditions (for example 240p, 480p, 1080p), each split into segments of a few seconds, plus a playlist that lists them. The play API checks that this profile may watch, then returns the playlist URL and the resume position.

```text
player -> play API -> playlist URL
       -> CDN -> segment bytes
              -> object storage on a miss
```

The player measures bandwidth and switches rendition at a segment boundary. That is adaptive bitrate. The API does not ship the video. The CDN does.

Uploading a title is an offline pipeline: store the source, transcode in workers, write segments and the playlist, then mark the title playable. A title is not playable while that work is unfinished.

Resume is a row `(profile_id, title_id, position_ms)` updated every few seconds while watching, not on every frame.

### Scale

100 million sessions a day is about a thousand play-API calls a second on average. The bytes are the CDN's cost. Say that. Origin storage is object storage sized for the ladder, which is several times the source.

### The tradeoff

One global file per title is simple and buffers or stalls on a slow network. A ladder of short segments costs a transcode and makes playback adapt. The product is the ladder.

## Advanced answer

### The origin

Cache segments at the edge for a long time. The URL is immutable for that encode. Put an origin shield in front of object storage so a cold title's misses collapse to one fetch per region. Pre-warm the opening segments of a premiere. Failing the entire CDN over to origin during that premiere will melt the origin. Cap origin concurrency.

### Recommendations

Log play, pause, and finish as events. An offline job turns them into a list of title ids per profile. The home page reads that list and hydrates titles from the catalog cache. The play path does not call a model. When the list is missing (a new profile), serve a global top list.

A "row" on the home page is one of those lists with a label. Several rows are several lists. Freshness is hours, unless they ask for a "because you watched this five minutes ago" row, which can be a small online overlay on the same lists.

### Rights and regions

A title may be playable in one country and not another. The play API enforces that and returns the matching playlist. The CDN can still cache the bytes. Do not put the viewer's identity in the cache key. Put a short-lived signature on the URL, and keep the signature out of the cache key, or the cache never hits.

### Downloads

A download is the same segments, fetched ahead and stored on the device under a license that expires. It is a client feature on the same URLs. It is not a second video pipeline.

### Failure

Transcode failure leaves the title unpublished and retries the job. CDN failure in one region shifts playlist traffic to another region. Resume writes can be lost for a few seconds. The next successful update repairs the position. Do not put resume on the critical path of fetching a segment.

### Leave these until asked

Live linear channels, billing, and the artwork personalization that swaps a thumbnail per user. Thumbnails are catalog fields. Per-user artwork is another offline list.

## Decision review

**A premiere doubles startup delay in one region. Buy a second CDN or warm the existing one?**

At 250,000 viewers averaging 4 Mb/s, delivery is 1 Tb/s. A 2% byte miss rate still sends 20 Gb/s to origin before request coalescing. A cold secondary can worsen the incident.

### Prove it

Warm manifests and opening segments in one market. Compare time to first frame and rebuffering against a similar market. Shift traffic gradually only if the alternate has measured spare capacity and the same regional rights checks.

### Own the outcome

Playback owns routing. Stop the shift if origin saturation or playback failures rise. Fund a second provider when avoided outage minutes justify duplicate commitments.

## Principles

Lessons: [principles](../principles.md).

- **Load spreading, round robin.** The play API is stateless. Any machine can check rights and return a playlist URL. The bytes do not go through that machine.
- **Derived data.** Watch events are the source. A recommendation list per profile is computed offline and stored for the home page. The play path does not call a model. When the list is missing, a global list stands in. The library treats this as derived data, not as a reason to split every service.
- **Dogpile.** A premiere sends a herd at the newest segments. Cache the segments. Put one shield in front of origin so a miss becomes one fetch per region, not one per viewer.
- **Shed load.** If the edge fails, do not send every viewer at origin. Cap origin concurrency and fail the rest fast.
- **Build once, for video.** A rendition is an immutable artifact addressed by its id. Rollback of a bad encode points at the previous id. The library's word is an immutable release. The library does not have a page on CDNs. The failure it does name is the dogpile.
- **Percentiles.** "Starts in a couple of seconds" is a tail, not an average. A mean that hides a slow first segment is the metric [Theme 18](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/18-Performance-and-Operability.md) tells you not to trust.
