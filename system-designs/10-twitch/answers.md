# Design Twitch — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. Live video and the chat beside it. A recording of the stream can be saved when the broadcast ends. Designing that archive is the Netflix playback path, and we only name it.
2. A large channel has on the order of 100,000 concurrent viewers. A very large one can reach a million. "Live" means a few seconds behind the streamer, not sub-second.
3. The streamer sends one stream, on the order of several megabits a second. Viewers get a ladder of qualities and the player picks per segment.
4. Chat on a large channel can be thousands of messages a second. Every viewer does not need to see every message once it is that busy.
5. Yes, a short history. Someone who joins mid-stream gets the recent tail, not the entire day.
6. Subscriptions, clips, and recommendations are out.

## Basic answer

Two pipelines share a channel id.

**Video.** The streamer pushes a live stream to an ingest service. Ingest cuts it into segments of a couple of seconds, writes a ladder of renditions, and updates a playlist that always points at the live edge. Viewers' players read the playlist and pull segments from a CDN. The origin is object storage or a small set of origin caches in front of the ingest output.

```text
streamer -> ingest -> segments + playlist
viewers  -> CDN -> those segments
```

100,000 viewers at a few megabits each is hundreds of gigabits a second out, from one stream of a few megabits in. The CDN is the only thing that can do that multiplication. The ingest fleet stays small.

**Chat.** A channel has a message log and a set of gateway machines holding viewer sockets.

```text
send -> channel owner -> append to the log -> push to gateways that have viewers of this channel
```

Each gateway fans out to its local sockets. You push once per gateway, not once per viewer from the owner. A joiner pulls the last N messages.

### The tradeoff

Treating live video as "upload a file, then transcode" adds minutes of delay. Cutting segments as the bytes arrive keeps the delay near the segment length plus CDN delay. Chat that tries to store a copy per viewer will not survive a large channel. One log and a two-step fan-out will.

## Advanced answer

### The live ladder

Transcode on the ingest path into a few bitrates, in parallel, as segments close. A viewer on a weak connection drops to a lower rendition at the next segment. The playlist's cache lifetime is about one segment. Segments themselves can be cached longer. A sudden raid of viewers onto one channel is a thundering herd on the newest segment. An origin shield collapses that to one fetch per region. Pre-connect the CDN path when a channel is already large.

### Chat at flood

Thousands of messages a second times 100,000 viewers is not a useful product even if you could deliver it. Slow mode, a per-user rate limit, and sampling (each gateway forwards a subset once the rate crosses a line) keep the socket writable. Say which levers you pull. The log can keep more than the UI shows. Moderators read a fuller stream.

Ordering inside the channel is the `seq` from the channel owner. Gateways that lag should not invent order.

### History and VOD

The live playlist falls off the edge. If you keep the segments, a "past broadcast" is the Netflix path: a static playlist over those segments. Chat history for the VOD is the same log, keyed by time, so a replay can show messages from that moment. That join is a follow-up. Live catch-up only needs the tail.

### Presence

Viewer count is a sum of gateway-local counts, reported every few seconds, not a row per viewer in a database. A precise count is less important than a fresh approximate one.

### Failure

If ingest dies, the broadcast stalls and the streamer reconnects to another ingest with the same channel id. If a chat gateway dies, viewers reconnect and pull the tail. If the CDN region fails, playlist requests move to another region. Do not send 100,000 viewers at the origin.

### Leave these until asked

Clips (a cut of the stored segments), raids (a redirect of viewers, which is a client message plus the CDN herd you already designed for), and subscriptions (an entitlement check at play time, like Netflix rights).

## Decision review

**One million viewers arrive. Chat must stay useful and moderation must still work. What gets dropped?**

At 2,000 messages/s, broadcasting every message costs two billion deliveries/s. Sampling to five messages/s per viewer still costs five million. Select once per channel or cohort before gateway fan-out.

### Prove it

Keep deletion and ban signals on a separate reliable path. Bound per-socket buffers, discard old sampled chat and refresh moderation state on reconnect. Test a slow viewer during a deletion. A fresh history response must omit deleted content.

### Own the outcome

Live operations can disable chat independently of playback. Restore it when moderation lag and buffer pressure recover. Compare viewer retention with the cost of higher sample rates.

## Principles

Lessons: [principles](../principles.md).

- **Bulkhead.** Video ingest and chat fail separately. A chat flood does not stall the segments. A dead ingest does not drop the socket that carries chat.
- **Publish-subscribe, two steps.** The channel owner appends a chat message once, then pushes to each gateway that has viewers of that channel. The gateway fans out to its own sockets. One owner does not open a socket per viewer.
- **Back pressure and shed load.** Thousands of messages a second are more than a viewer can read. Slow mode, a per-user cap, and sampling keep the socket writable. The log can keep more than the UI shows.
- **Governor.** The per-user chat cap is a governor on an operation that gets dangerous when it is fast.
- **Dogpile.** A raid lands a herd on the newest video segment. Cache it, and collapse origin misses. The library does not have a CDN chapter. It does name the stampede.
- **Logical order.** Chat `seq` comes from the channel owner. A lagging gateway does not invent a second order.
- **Hash for the live stream.** One channel's ingest and chat log have an owner. Viewers' sockets spread across gateways. Round robin is for those sockets, not for the log.
