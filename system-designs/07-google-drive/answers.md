# Design Google Drive — answers

Open this after you have asked the questions yourself.

## Clarifying answers

1. Storage and sync. The collaborative document editor is a different design.
2. Upload, download, folders, rename, move, delete, and share with another user.
3. Files range from kilobytes to many gigabytes. A typical user stores tens of gigabytes. The fleet is many petabytes. About 50 million users.
4. If two devices commit against the same base version, keep both copies. Show the second as a conflict the user can see.
5. Yes for this design. The server stores the bytes and can read them. Client-side encryption is a follow-up, and it changes dedupe and sharing.
6. An online device should hear about a change within a few seconds. An offline device catches up when it reconnects. Same mechanism.

## Basic answer

Split files into chunks. A file version is an ordered list of chunk hashes.

```text
client hashes 4 MB chunks
-> metadata service: path, base version, client commit id, hash list
-> server replies with hashes it does not have
-> client uploads those chunks
-> client commits the version
```

Unchanged chunks are not sent again. The same hash is stored once.

```text
objects: hash -> bytes          (object storage)
files: owner, path, version, ordered hashes, size
folders: owner, path, parent
acl: object id, user, role
devices: user, cursor
```

Metadata lives in a database partitioned by owner. Bytes live in object storage.

Sync is a cursor. On commit, tell the user's other online devices that the cursor moved. Each device pulls metadata since its cursor and downloads missing chunks. A device that was offline does the same pull when it wakes. A notification is an optimization. The pull is the source of truth.

A commit names the base version and a client commit id. If that commit id already won, return the version it created. Do not store another copy. If the id is new and the base is still the head, it fast-forwards. If the id is new and the base is no longer the head, store the incoming version as a conflict copy. Two devices that raced, with two commit ids, both keep a copy.

Sharing checks the access list before the service signs a short-lived download for a chunk. The chunk store is not public. Hashes are not secrets by themselves.

### The tradeoff

Fixed-size chunks are simple. An insert at the start of a file changes every later chunk, so the client re-uploads almost the whole file. Content-defined boundaries fix that. The basic design uses fixed 4 MB chunks and names the limitation.

## Advanced answer

### Content-defined chunks

Pick boundaries with a rolling hash so an insert only disturbs the chunks it touches. Clamp chunk size with a minimum and a maximum. A pathological file should not become a million tiny objects or one giant one.

### Metadata log

Do not ask a device to diff a 100,000-file tree on every wake. A new device gets a snapshot. After that it reads a per-user change log: op, path, version, cursor. The op is create, rename, move, or delete. A delete is a tombstone, and the cursor applies it, so the other device removes the old path. Folder sharing adds a second folder id to that device's watch list.

### Compression and encryption

Compress chunks in storage. Hash the uncompressed bytes so the same content still dedupes. If the client encrypts with a key the server does not have, the server cannot dedupe across users, and a share becomes a key-sharing problem. Say that if they ask about privacy.

### Large uploads

Upload chunks in parallel with checksums. A checksum tells the client a chunk was torn in transit. The commit names each chunk by the hash of its bytes, and the server accepts a chunk only when the stored bytes hash to that name. A matching checksum does not prove the chunk belongs to this version. Reject a commit whose chunks are not all durable. Garbage-collect unreferenced chunks after a grace period so an in-flight commit does not lose a chunk it still needs.

### The client

The desktop client watches the OS for changes, coalesces a burst of writes, and then hashes. It keeps a local database of path, version, and chunk list. Without that database every scan rehashes the disk.

### Failure

A missed notification is repaired by the next pull. Two devices that commit the same base, with different commit ids, become two visible copies. That is a success. A lost chunk upload retries the chunk, not the file. A commit that times out may already have fast-forwarded. The client retries the same commit id, and the server returns the version that id already created.

### Leave these until asked

Realtime co-editing of a document, LAN sync between two laptops, and a long version history UI. History is already in the model: old versions are immutable hash lists, kept until a retention rule deletes them.

## Decision review

**An offline laptop reconnects after the change log has expired. Can it safely sync?**

A missing deletion can resurrect a file. Return an explicit cursor-expired result and fetch a snapshot tied to a log position. Preserve unsent local edits separately. Compare the client's tree of chunk hashes with the snapshot's tree. A matching subtree is unchanged, so that part of the disk stays. Compare against the last synced base before uploading any local changes.

### Prove it

Replay changes after the snapshot position. Treat an edited file deleted remotely as a recoverable conflict. Pin chunks during commit and verify references again before reclamation. Test a delete during snapshot download and a crash before saving the cursor.

### Own the outcome

Sync owns restore tests. Stop destructive cleanup on any missing referenced chunk. Compare snapshot download bytes against the cost of longer log retention.

## Principles

Lessons: [principles](../principles.md).

- **Claim check.** The file version is an ordered list of hashes. The bytes live in object storage under those hashes. A sync message carries the list, not the file.
- **Optimistic offline lock.** A commit names the base version the device edited. It fast-forwards only if that version is still the head. Two devices that raced both keep a copy.
- **Hash, not round robin, for the metadata.** One user's tree lives on the partition for that owner, so a commit and a cursor read see the same head. Download URLs can be served from anywhere. The lock cannot.
- **Idempotent receiver.** Re-uploading a chunk whose hash is already stored is a no-op. A retried commit of the same client commit id returns the version that id already created. It does not open a conflict copy.
- **Polling consumer.** The cursor pull is the source of truth. The "cursor moved" signal is a hint. A missed hint is repaired by the next pull.
- **Timeout means ambiguity.** A chunk upload that times out may have landed. The client retries the chunk. The hash makes the duplicate harmless. A commit that times out may have fast-forwarded. The client retries the same commit id. The commit waits until every hash is durable.
