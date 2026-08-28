# The Libration sealed-export format

This is the file format `verify_libration_export.py` reads. It is specified
here from the reader's side: everything below is a rule the verifier actually
enforces, and nothing below is a promise the verifier does not check. A
bundle that follows this spec and whose record is intact verifies GREEN on
anyone's machine; a bundle that deviates fails with a named layer, or is
refused as UNUSABLE before any verdict is rendered.

## The file

One JSON document (UTF-8). Three top-level keys, each an array:

```
{
  "events":      [ ... ],   // the tenant's FULL genesis-rooted event chain
  "card_merkle": [ ... ],   // per-event Merkle leaves, grouped by card
  "checkpoints": [ ... ]    // Merkle roots + RFC-3161 timestamp tokens
}
```

Unknown extra keys are ignored by the verifier — a bundle may carry, say, a
claimed CA certificate for a human to read, but nothing the verifier trusts
travels in the file (the CA bundle and the chain head are pinned out of
band, by the person running the check).

Libration's producer writes the file with sorted keys, two-space indent,
ASCII escapes, and a trailing newline so humans and diffs can read it. None
of that styling is load-bearing: the verifier requires only valid JSON with
the fields below.

All hashes are SHA-256. All binary values (hashes, canonical bytes,
timestamp tokens) travel as **base64** strings and are decoded with strict
validation — a corrupt base64 value makes the bundle UNUSABLE (exit 2),
never a silently munged wrong value.

## `events[]` — the chain

Every event row of the tenant's chain, **from sequence 1 to the head**. A
chain that starts mid-stream cannot prove its prefix, so the whole chain
travels even when the reader cares about one card.

| field             | type            | meaning                                          |
|-------------------|-----------------|--------------------------------------------------|
| `event_id`        | string          | the event's identity (binds it to its Merkle leaf) |
| `tenant_id`       | string          | the campus the chain belongs to                  |
| `seq`             | integer         | position in the chain; verification sorts by it  |
| `card_id`         | string or null  | the card this event belongs to                   |
| `literal`         | string          | the event's name                                 |
| `actor_type`      | string          | who acted (e.g. `"system"`, `"human"`)           |
| `actor_ref`       | string or null  | which actor                                      |
| `payload`         | JSON value      | the event's data, as recorded                    |
| `canonical_bytes` | base64          | the exact bytes that were hashed                 |
| `prev_hash`       | base64 or null  | the previous row's hash; null at genesis         |
| `row_hash`        | base64          | this row's hash                                  |

Two rules bind these fields:

**CANONICAL** — `canonical_bytes` must equal the deterministic JSON of the
event's own fields, reassembled as this envelope:

```
{"actor": {"ref": actor_ref, "type": actor_type},
 "card_id": card_id, "literal": literal, "payload": payload,
 "seq": seq, "tenant_id": tenant_id}
```

serialized with sorted keys, tight separators (`,` and `:`), and ASCII
escapes, then UTF-8 encoded. Note what the envelope contains and what it
does not: `event_id` is **not** part of the canonical bytes, and it is
hashed nowhere else either — no leaf, node, or checkpoint digest covers it.
It is a transport identifier. The verifier checks only that `events[]` and
`card_merkle[]` **agree** on it: a relabel on one side fails at MERKLE, but
a relabel applied consistently to both tables is invisible to the proof.
What the proof binds is the event's *content* — every field inside the
envelope above; what the file calls that content in transit is not part of
the record.

**CHAIN** — with events ordered by `seq`: the first event's `prev_hash` is
empty (transit: `null`; an explicit base64 empty string also reads as
empty), every later event's `prev_hash` must equal the prior row's
`row_hash`, and every event's `row_hash` must equal

```
sha256(prev_row_hash ‖ canonical_bytes)
```

with the genesis `prev_row_hash` being the **empty byte string**
(zero-length, not 0x00-filled — the genesis row's hash is simply
`sha256(canonical_bytes)`). This links the chain and roots it at genesis.
It binds the chain's **start**, not its **end** — see "The head" below.
An export whose `events[]` array is empty fails **RED at the CHAIN layer**
(exit 1): a readable bundle that proves nothing, not an unreadable one.

## `card_merkle[]` — the leaves

One row per event-under-a-card:

| field       | type   | meaning                          |
|-------------|--------|----------------------------------|
| `card_id`   | string | the card                         |
| `event_id`  | string | the event this leaf commits to   |
| `leaf_hash` | base64 | the stored leaf                  |

**MERKLE (leaves)** — for every event of a card (events taken in `seq`
order), the stored leaf for that `event_id` must equal

```
leaf = sha256(0x00 ‖ row_hash)
```

**MERKLE (root)** — the card's leaves roll up to a root with the
domain-separated rule

```
node = sha256(0x01 ‖ left ‖ right)
```

where a list of one leaf is its own root, and a list of `n > 1` splits at
`k` = the largest power of two strictly less than `n` (left subtree = the
first `k` leaves, right subtree = the rest, both rolled up by the same
rule). The recomputed root must equal some checkpoint's `root_hash`; a card
whose root matches no checkpoint fails, and a stored leaf that does not
re-derive fails — there is no partial credit. (The checks run from the
events' side: a `card_merkle` row whose `event_id` no event carries is
ignored, and a checkpoint that no card's root maps to must still *parse* —
decodable token, valid seq range — but its token is never verified.)

## `checkpoints[]` — the anchors

| field       | type    | meaning                                            |
|-------------|---------|----------------------------------------------------|
| `root_hash` | base64  | a card's Merkle root, as anchored                  |
| `tsa1_ref`  | base64  | a DER RFC-3161 **response** (`TimeStampResp`) from a timestamp authority |
| `seq_from`  | integer | first chain sequence the checkpoint covers         |
| `seq_to`    | integer | last chain sequence the checkpoint covers (the signed head) |

`seq_from`/`seq_to` are coerced with Python's `int()` and the result must
land in `[0, 2^64)`. The coercion is permissive — a numeric string is
accepted, and a float is accepted and silently truncated — so only a value
`int()` rejects outright, or a coerced value outside the range, makes the
bundle UNUSABLE. (A truncated range still cannot forge anything: the signed
digest below refuses any range the authority did not sign.) An implementer
matching the reference behavior must match the coercion too. A checkpoint
with no decodable token is UNUSABLE, and so is one whose seq range is
missing or null — both are refused at parse, before any verdict.

**TIMESTAMP** — what the authority signed is not the bare root but the root
**bound to its sequence range**:

```
digest = sha256(root_hash ‖ seq_from as 8 bytes big-endian ‖ seq_to as 8 bytes big-endian)
```

The RFC-3161 response must verify over that digest against a CA bundle the
*verifier's operator* supplies — never one from the export. Because the
range is inside the signed digest, a bundle cannot relabel which sequences a
checkpoint covers, or claim a head it does not carry, without the token
refusing. (The verifier proves this with `openssl ts -verify`, falling back
— only on openssl's documented ESS-certificate-id interop failure — to a
composed proof: `openssl cms -verify -purpose timestampsign` plus the
digest's byte-for-byte presence in the token's messageImprint.)

## COVERAGE — nothing rides unanchored

Every event's `card_id` must belong to a card that verified through all the
layers above, and at least one card must verify. An event carrying
`card_id = null` (a system event outside any card) has no anchor in this
format and therefore **fails COVERAGE**: Libration's exporter names this as
a residual on its side, and the verifier's law is that such an export fails
honestly rather than passing a partial proof as a whole one.

## The head — deliberately not in the file

The format carries no "this is the true head" field, because a
self-contained bundle cannot prove its own completeness: deleting a whole
trailing card leaves a validly genesis-rooted, validly anchored prefix that
reads as the complete record. The true head (`seq` + `row_hash`, hex) is
obtained **out of band** — exactly as the CA bundle is — and passed to the
verifier as `--head SEQ:ROWHASH_HEX`. Without it the verdict still renders,
but says `HEAD NOT PINNED` rather than claiming a completeness the file
cannot prove.

## What the producer refuses to mint

Libration's exporter refuses to produce a bundle for a card with no events,
or for a tenant with no checkpoint at all — a file that must fail proves
nothing and is not minted. Every other defect is the verifier's to name: a
present-but-unanchored card fails at MERKLE, an uncovered system event fails
at COVERAGE, and a tampered byte in any proof-covered field fails at the
layer that guards it. The transport identifiers named above (`event_id` and
the `card_merkle` key columns) are the exception, and this spec says so
rather than implying a coverage the format does not have.
