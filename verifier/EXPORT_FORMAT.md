# The Libration sealed-export format

This is the file format `verify_libration_export.py` reads. It is specified
here from the reader's side: ~~everything below is a rule the verifier
actually enforces, and nothing below is a promise the verifier does not
check.~~ — NARROWED 2026-08-29, old words kept: every rule below **is** one
the verifier enforces, with ~~exactly one exception, and that exception is
marked as one~~ — NARROWED 2026-09-26, old words kept: with more than one
exception. The first section dated 2026-09-24 already marked the array order as
"the producer's promise, not a rule the verifier checks", which the old
words never counted. ~~The penultimate section,~~ The section *Reading a supersession*
(no longer the penultimate section, which it has not been since the two
sections dated 2026-09-24 were appended; corrected 2026-09-26) describes what a
`payload` field means; the verifier treats `payload` as opaque and checks
none of it. It is written down anyway because the alternative was worse — a
rule a reader must apply to interpret the record, living only in the
producer's source where no reader of a bundle would ever meet it. Nothing
below is a promise the verifier does not check **except what that section
says it does not check, in its own first paragraph.** The exception
added 2026-09-26 is the last section, *Reading a completion*, which does
the same for one more `payload` field and says so in its own first
paragraph. — ADDED 2026-09-26 (door 4624's A5): one more, a type the
`events[]` table states and the verifier does not check, `seq`'s; the
dated paragraph on that table's types, after P-2d, says so and why. (Nor
is `checkpoint_id`'s "string" checked: P-2c's paragraph already reads a
JSON number there, and door 4624's A2 paragraph says how any is printed.)
— ADDED 2026-10-01 (TH-1, door 4760's A10): one more, the order in which
the producer writes `chain_checkpoints[]`, and when it writes the key at
all; no verdict depends on either, and the section dated 2026-10-01 says
so in its own paragraph. A
bundle that follows
this spec and whose record is intact verifies GREEN ~~on anyone's machine~~
— NARROWED 2026-09-26, old words kept: on the machines where that has been
shown (the verifier needs OpenSSL 3.x): macOS with OpenSSL 3.6.3
(`evidence/doors/m4-j1-2026-09-25/DOOR-4550.md`); Linux with OpenSSL 3.5.7
(`evidence/doors/m4-j4-2026-09-25/DOOR-4568.md`); and Linux with OpenSSL
3.0.13 (Ubuntu 24.04's package, the version CI's runner image lists; shown
by door 4579 in an `ubuntu:24.04` amd64 container under emulation, not on
CI's runner, and no CI log prints the OpenSSL its tests ran —
`evidence/doors/hedged-linux-run-2026-09-26/DOOR-4579.md`). One exception
is named: stock macOS ships LibreSSL, which the verifier refuses as UNUSABLE
by design (exit 2; name a 3.x binary with `--openssl PATH`). A bundle that
deviates fails with a named layer, or is refused as UNUSABLE before any
verdict is rendered.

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

**AMENDED 2026-10-01 (TH-1, door 4760's A10) — a fourth key is reserved.**
`chain_checkpoints`, an array of stamps over the campus chain's head,
travels beside the three above in some bundles (the section *Added
2026-10-01* at the end specifies it and says when). It is not an unknown
key: a `chain_checkpoints` that is not an array — an object, a number,
`null` — makes the bundle UNUSABLE (exit 2), and a bundle without it reads
exactly as before.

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
| `payload`         | JSON value      | the event's data, as recorded (opaque to the verifier; see *Reading a supersession*) |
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
(Since 2026-09-24 that presence is EQUALITY: the messageImprint must be
exactly the digest, its hash algorithm sha256 — presence let a longer
signed stamp holding the digest pass where `openssl ts -verify` refused.)

## COVERAGE — nothing rides unanchored

Every event's `card_id` must belong to a card that verified through all the
layers above, and at least one card must verify. An event carrying
`card_id = null` (a system event outside any card) has no anchor in this
format and therefore **fails COVERAGE**: Libration's exporter names this as
a residual on its side, and the verifier's law is that such an export fails
honestly rather than passing a partial proof as a whole one.

**AMENDED 2026-10-01 (TH-1).** The anchor that paragraph says is missing
exists: a stamp over the campus chain's head (`chain_checkpoints[]`, the
section *Added 2026-10-01* at the end). An event carrying `card_id = null`
now passes COVERAGE when it lies at or below the head of a stamp that
verifies; above every verified head it still fails, in the same words. An
event carrying a `card_id` is covered by its card alone, as before, and a
card that fails is RED before any stamp is read. The floor now reads: at
least one card or one stamp must verify; with neither, the verdict is
`RED [coverage]: no checkpoint verified — this proves nothing`, as before.

## The head — deliberately not in the file

The format carries no "this is the true head" field, because a
self-contained bundle cannot prove its own completeness: deleting a whole
trailing card leaves a validly genesis-rooted, validly anchored prefix that
reads as the complete record. The true head (`seq` + `row_hash`, hex) is
obtained **out of band** — exactly as the CA bundle is — and passed to the
verifier as `--head SEQ:ROWHASH_HEX`. Without it the verdict still renders,
but says `HEAD NOT PINNED` rather than claiming a completeness the file
cannot prove.

## Reading a supersession — `payload`, which the verifier does not check

**This section is ~~the spec's one unenforced part~~ an unenforced part of
the spec (NARROWED 2026-09-26: not the only one; *Reading a completion*, at
the end, is another), and says so before it says anything else.** The
verifier never interprets `payload`: it appears in
`verify_libration_export.py` exactly once, inside the canonical envelope it
re-serializes. The proof *binds* these bytes — change a `supersedes_seq` and
CANONICAL fails — but no layer reads them. What follows is what the bytes
MEAN, for a reader who has a bundle and needs to know which verdict replaced
which.

**`claim.ratified` and `claim.reratified`.** A card's triage claims — its
issue class, its resolved entity, its urgency, and `safety_adjacent` — are
settled by a named human. The FIRST such act on a card seals
`claim.ratified`. Every later one seals `claim.reratified`: a human
replacing the earlier verdict, carrying their own name in `actor_ref` and
their own typed `ratification_reason` in the payload. Both survive; the
store is append-only and nothing is overwritten. **The claims in force on a
card are those of the ratification event with the highest `seq`.** —
AMENDED 2026-09-26 (J-1.outsider, ruling 117), old words kept: *unless* a
`card.reterminalized` whose `payload` carries `verdict_error` has a higher
`seq` than that ratification, for the return a wrong not-campus verdict
seals disowns every ratification before it, and no claims are in force on
the card until a later ratification.

**`supersedes_seq`.** Present only on `claim.reratified`. It is the `seq` —
the chain position, which the canonical bytes bind — of the ratification
this act replaces. Deliberately not `event_id`: `event_id` is a transport
identifier no digest covers (see `events[]` above), so a pointer written in
it would be a pointer the proof does not hold still.

**`supersedes_seq: null` is COMMON, not exceptional.** `seq` is assigned
when the producer folds staged events into the chain, on a 30-second beat. A
supersession staged while the act it replaces is *itself* still unfolded has
no chain position to point at, and seals `null` rather than a number
invented for it. Every self-correction inside one beat looks like this. A
null means *"my predecessor had no `seq` yet when I was written"*; it never
means *"there is no predecessor."*

**The rule for resolving a null.** On the card carrying the
`claim.reratified` event at `seq = S`, the act it superseded is the
ratification event — `claim.ratified` or `claim.reratified` — with the
greatest `seq` strictly less than `S`. If the card carries none, the bundle
is incomplete for that card and the pointer is unresolvable.

**What that rule cannot guarantee, precisely.** It names the ratification
immediately previous *in the chain*, which is the act the operator was
correcting only when chain order matches the order the operators acted. The
two can differ. The producer folds staged events in `(created_at,
staging_seq)` order, where `created_at` is the staging transaction's START
time — so two operators correcting the same card concurrently, both of whom
began before either reached the producer's serialization point, can be
sealed in the opposite order to the order they acted. Measured on the
producer, not reasoned: a race between two operators on one card sealed the
SECOND operator's `claim.reratified` at a LOWER `seq` than the first
operator's `claim.ratified`. Exactly one act still seals `claim.ratified`
(the producer serializes that decision under a row lock), so the WORDS stay
right; the ORDER can invert. Under such an inversion the rescue rule
applied to a null names an act that came after rather than before, or names
nothing at all — and "highest `seq` wins" names the earlier operator's
claims.

So, stated plainly rather than promised away: a **non-null**
`supersedes_seq` is exact, and is the pointer to trust. The rescue rule for
a **null** is sound on the single-writer path — one operator correcting
their own card inside one beat, which is where nearly every null comes from
— and is a RESCUE, not a proof. A reader who needs certainty should treat a
null on a card whose ratifications may have been concurrent as UNRESOLVED
rather than guessing. Nothing in this format records the wall-clock order in
which humans acted; `seq` is the only order the proof binds, and this
paragraph exists so no reader mistakes the one for the other.

## What the producer refuses to mint

Libration's exporter refuses to produce a bundle for a card with no events,
or for a tenant with no checkpoint at all — a file that must fail proves
nothing and is not minted. Every other defect is the verifier's to name: a
present-but-unanchored card fails at MERKLE, an uncovered system event fails
at COVERAGE, and a tampered byte in any proof-covered field fails at the
layer that guards it. The transport identifiers named above (`event_id` and
the `card_merkle` key columns) are the exception, and this spec says so
rather than implying a coverage the format does not have.

## Added 2026-09-24 — the order of the arrays, `checkpoint_id`, and a card anchored by ANY checkpoint over its root

Appended, not rewritten (door 4470 §7 and A2): every section above stands
as measured on its own date; this one says where it now reads differently.

**The producer writes one order.** Libration's exporter writes each array
in a single stable order, so the same record yields the same bytes — and
the same SHA-256 — however the database happens to lay its rows out:

- `events[]` by `seq` (as before);
- `card_merkle[]` by `card_id`, then `event_id`;
- `checkpoints[]` by the time Libration's store recorded each checkpoint,
  then `checkpoint_id`. That recording time is Libration's own clock and
  does not travel in the file; the time a reader should believe is the
  token's genTime, below.

Before this, `card_merkle[]` and `checkpoints[]` came out in the database's
storage order, and reorganizing that storage (`CLUSTER`) with no row
changed changed the file's SHA-256. The order is the producer's promise,
not a rule the verifier checks: the verifier sorts `events[]` by `seq`
itself, and no verdict depends on the order of the other two arrays.

**`checkpoint_id`** — each checkpoint now carries its identity in
Libration's store:

| field           | type              | meaning                                  |
|-----------------|-------------------|------------------------------------------|
| `checkpoint_id` | string (optional) | the checkpoint's name — a transport identifier, like `event_id`; no digest covers it |

A bundle without it still verifies; the verifier then names a checkpoint by
its position in the array (`#0`, `#1`, …).

**A card is anchored if ANY checkpoint over its root verifies.** A card's
root can be carried by more than one checkpoint — a card re-anchored with no
new event, or a row added by anyone able to write to the store. The MERKLE
(root) and TIMESTAMP rules above now read, per card: among the checkpoints
whose `root_hash` equals the card's recomputed root, at least one must
verify over its own digest against your CA bundle. Before this, both
verifiers read only the LAST checkpoint in the array for each root — so the
same bundle with its array reversed could turn an intact card RED, one stray
row over a card's root turned that card RED in every export of its campus,
and a tampered checkpoint that was not the last was never read.

Every checkpoint over a card's root is now verified, and the verdict's
first line (`GREEN: …` or `RED [layer]: …`, its shape unchanged) is
followed by:

- `anchored: card <card_id> at <genTime> (checkpoint <checkpoint_id>)` —
  one per anchored card. `<genTime>` is ISO 8601 UTC: the time the
  authority signed, read ONLY from the signed TimeStampToken of a response
  that verified (openssl's `ts -reply -token_out -text`, which prints that
  token's TSTInfo alone; its `Time stamp:` line) — never from the
  response's status text, which the authority does not sign. Where several
  tokens over the root verify, it is the EARLIEST, and the checkpoint named
  carries it. It answers "no later than when did this card's record exist
  in this form".
- `unverified: checkpoint <checkpoint_id> [<layer>] over card <card_id>'s
  root` — one per checkpoint over a card's root that did not verify, with
  the layer it failed. Beside `GREEN:` it means the card rests on another
  checkpoint and this one is stray or tampered; it is reported, never
  dropped.

A RED verdict carries the lines gathered up to the card that failed; a card
none of whose checkpoints verifies is RED at TIMESTAMP, exactly as before.
Unchanged: a checkpoint whose root is no card's root is parsed and never
verified; and a checkpoint whose token does not decode, or whose seq range
is missing, null or out of range, still makes the whole bundle UNUSABLE at
parse (the `checkpoints[]` section above) — including one over no card's
root.

**Where the verifier reads a token (door 4483, the same day).** Both values
the verifier takes from a token — the genTime above, and the messageImprint
the ESS fallback compares (the TIMESTAMP section's composed proof) — come
from the TimeStampToken alone. A response's status (its PKIStatusInfo, with
a free-text statusString) sits outside the authority's signature. The
reference verifier's first reading of both came from the whole response's
rendering, where text planted in that status stood in for the signed value:
a planted `Time stamp:` line was reported as the card's time, and a planted
imprint passed the ESS fallback for a digest the token never signed. It
reads the token's own rendering now.

## Added 2026-09-24, later — a malformed checkpoint row is named, and the rest is read

Appended, not rewritten (door 4483 A1). Where the sections above say that a
malformed checkpoint makes the whole bundle UNUSABLE at parse, the verifier
now reads each `checkpoints[]` row on its own. It cannot read a row that is
not a JSON object, or whose `root_hash` or `tsa1_ref` is missing, null or
not a base64 string, or whose `seq_from` or `seq_to` is missing, null, not a
JSON integer, or outside `[0, 2^64)` (JSON `true` and `false` still read as
1 and 0, as before). Such a row gets one line after the verdict's first,
`malformed: checkpoint row #<position> (checkpoint <checkpoint_id>)
[<field>] <defect>`, and the next row is read. The line names the first
defect in the order just given, with `<defect>` one of `not a JSON object`,
`missing`, `null`, `not base64`, `not an integer`, `out of range`, and it
omits `(checkpoint …)` when the row carries no id, or a falsy one (`""`,
`0`). The verdict is then the
any-verifies rule above, over the rows the verifier could read. A malformed
row whose `root_hash` reads and equals a card's root cannot anchor that
card, and it is also named under it: `unverified: … [timestamp]`, or
`[merkle]` when its seq range is missing or null. A bundle that has
checkpoint rows but not one readable is UNUSABLE (exit 2), on one line that
names every row. A bundle with no rows at all is RED at MERKLE, as before.
`seq_from` and `seq_to` are no longer coerced with `int()`: a numeric string
or a float is now a malformed row, where `int()` used to read it (a float
truncated). Before this change a malformed row made the whole bundle
UNUSABLE, whether or not it lay over a card's root — with two exceptions: a
row whose `root_hash` was null was skipped silently (it lay over no card's
root and was never named), and a numeric-string or float seq was coerced by
`int()` and read. So a bundle whose every row has a null `root_hash`, RED at
MERKLE (exit 1) before, is now UNUSABLE (exit 2); both refuse it.

**2026-09-24, P-2c (door 4501 A1) — the imprint's algorithm, on BOTH
paths.** `openssl ts -verify -digest` — the TIMESTAMP section's first path —
compares the messageImprint's BYTES with the digest, never its hash
algorithm: a stamp over the same 32 bytes labelled sha3-256 or sha512-256
verified there while the composed path refused it. Both paths now read the
verified token's own `Hash Algorithm:` line — the one right before the first
`Message data:` in openssl's `ts -reply -token_out -text` rendering of the
token — and a token whose algorithm is not `sha256` does not verify: its
checkpoint anchors nothing (`unverified: … [timestamp]`; `--explain` says
`imprint algorithm not sha256`). A token refused
for its own imprint — its algorithm, or bytes that do not equal the digest —
is refused whatever other `--ca` bundle is tried: "any one of the supplied
bundles" holds for genuine tokens only. A re-implementation must match: a
token under any algorithm but sha256 is RED, on whichever path reads it.
And the composed path trusts the bundles you supply and nothing else: `openssl
cms -verify` adds its default certificate directory beside `-CAfile` unless
given `-no-CApath -no-CAstore` (measured on OpenSSL 3.6.3 through
`SSL_CERT_DIR`: a token chaining to a root there passed), so on a system
whose directory holds roots the fallback trusted more than your `--ca`. It
passes both now; `openssl ts -verify` adds nothing of its own.

**2026-09-24, P-2c (door 4504 A2) — a `checkpoint_id` is printed only when it
is printable one-line text.** No digest covers `checkpoint_id`, and the
verifier printed it raw: an id carrying a newline drew verdict lines of its
own, a forged `anchored:` line among them. An id whose text, as printed (a
JSON number prints as its digits), holds any character Unicode classes as
Other or Separator — a newline, a carriage return, a line or paragraph
separator, a control or format character; the ASCII space alone passes
(Python's `str.isprintable()`) — now makes its row malformed, `[checkpoint_id]
not printable`, asked after the four fields above. Such an id is never
printed, whichever defect its row is named for: the row is `row #<position>`
in its `malformed:` line and `#<position>` in an `unverified:` line. And the
UNUSABLE line names the first three malformed rows, then `and <n> more`, so
it stays one line however many rows the bundle carries.

**2026-09-24, P-2d (door 4506 A4) — the verifier asks its openssl's version
first.** The two paths above need OpenSSL 3.x (LibreSSL's `ts -verify`
refuses genuine tokens and its `cms` has no `-no-CAstore`), so the verifier
asks `openssl version` before it reads the bundle and answers anything else
with one `UNUSABLE:` line naming what it found, exit 2, where it read as
`RED [timestamp]` and blamed the bundle; `--openssl PATH` names a 3.x binary.

**2026-09-26, door 4607's A4 and door 4621's A5 — an event's `seq` is
printed as its repr, and a `card_id` bare only when it is a UUID's text.**
The verifier printed both raw: a `seq` or `card_id` holding a line break
drew verdict lines of its own (a forged `GREEN:` line among them), and a
`card_id` holding a space ran its text into its line, where a reader
splitting the line on spaces could take it for the verdict's own words
(door 4621 measured the text inside the line, not such a reader). Both are
now printed as Python's `repr()` — an integer's is its digits; a string's
is quoted, with a line break or any other character `str.isprintable()`
refuses escaped — except a `card_id` that is a UUID's text: exactly 8, 4,
4, 4 and 12 ASCII hexadecimal digits (either case) joined by hyphens, RFC
4122's form and the one Libration's producer writes, printed bare as
before.

**2026-09-26, door 4621's A9 — a field whose shape its layer cannot use is
that layer's refusal, never a stack trace.** An event missing a field of
the CANONICAL envelope other than `seq` (without which the events cannot be
sorted, and the bundle is UNUSABLE as before) is RED at CANONICAL, `event
seq <seq> — [<field>] missing`; an event whose `card_id` is neither a
string nor null is RED at MERKLE, `event seq <seq> — [card_id] not a
string`; a `card_merkle` row whose `card_id` or `event_id` is not a string
is no card's leaf, and an event whose `event_id` is not a string has none,
so its card is RED at MERKLE for the leaf. Each was a traceback and no
verdict line — or, for a `card_id` that was a JSON number, a GREEN the
`events[]` table above does not allow.

**2026-09-26, door 4624's A6 — a correction to the paragraph above, which
stands as written.** Its count of the GREENs is short: a `card_id` that was
JSON `true`, and an `event_id` that was a JSON number on the event and on
its leaf, verified GREEN before it too, and are RED at MERKLE since. And an
event whose `event_id` is missing or not a string is now refused naming the
field after the leaf's words: `RED [merkle]: card <card_id> — a stored leaf
does not equal sha256(0x00 ‖ row_hash) (event seq <seq>: [event_id]
missing)`, or `not a string`.

**2026-09-26, door 4624's A5 — the `events[]` table's types are enforced,
but `seq`'s.** An event whose `tenant_id`, `literal` or `actor_type` is not
a string, or whose `actor_ref` is neither a string nor null, is RED at
CANONICAL, `event seq <seq> — [<field>] not a string`, however its
`canonical_bytes` were derived (derived over such a value, it verified
GREEN before). `card_id` and `event_id` are read at MERKLE (the two
paragraphs above), `payload` may be any JSON value, and the base64 fields
are read at parse. `seq` is the exception: the verifier sorts the events by
it, and an event without one, or values it cannot order, make the bundle
UNUSABLE; it does not check that `seq` is an integer, so one event whose
`seq` is `[1]` or null still verifies, and a string `seq` is printed as its
repr and never reaches a pinned head (`--head` takes an integer).
Libration's producer writes `seq` as an integer. Why not enforce it: every
bundle in the checks that a hostile `seq` or `card_id` stays on one verdict
line (door 4607's A4) carries string seqs, at every layer those checks
reach, and an integer rule would refuse each of them at CANONICAL first.

**2026-09-26, door 4624's A2 — a `checkpoint_id` is printed as a `card_id`
is.** An id the P-2c rule above lets through (printable one-line text, or a
JSON number or other value whose text is) is printed bare only when it is a
UUID's text, the form Libration's producer writes, and as its Python
`repr()` otherwise: one holding a space ran its text into its line, and is
now quoted. A row named by its position (`#<position>`) is as before.

**2026-09-26, door 4624's A1 — a bundle nested more than 100 deep is
UNUSABLE.** Counting the arrays and objects nested one inside another, the
file's own object the first, a bundle holding more than 100 is refused
before any layer reads it: `UNUSABLE: the bundle cannot be read (it nests
more than 100 arrays and objects deep)`, exit 2. One nested past what the
reading Python's own JSON parser accepts, which depends on the interpreter
and its stack, is refused in the same words. Before this, a value nested
deep enough was a traceback and no verdict line, at the parse or in a layer
that re-serializes, prints or sorts it (door 4624's measures, on one
machine: at the parse past 9,997 deep under Python 3.12; under 3.14, in
CANONICAL's serialization, a checkpoint name's printing and the sort, and
at the parse past 116,213; `evidence/doors/verdict-shapes-2026-09-26/`).
Libration's producer nests far shallower: the test fixture's export nests
5 deep.

**2026-09-26, door 4628's A8 — a correction to the A5 paragraph above,
which stands as written.** Its clause "an event without one, or values it
cannot order, make the bundle UNUSABLE" was true of the verifier's first
sort only. Each card's events were then sorted a second time, and that
sort could compare two of a card's seqs the first never compared: seqs
`[1, "x"]`, `[NaN]` and `[1, 5]` in chain order, the first and third on
one card (NaN is not JSON, but Python's `json` reads it), were a traceback
and no verdict line from `verify_libration_export.py`, and a raise from
Libration's own `packages/spine/proof/verify.py`. The second sort is
gone from both. What is true now: an event without `seq`, or
seqs the one sort cannot order, make the bundle UNUSABLE, and a card's
events are taken in the order that sort gave `events[]`. That is their
`seq` order whenever the seqs have one, as Libration's integer seqs
always do; seqs it orders without their having one (a NaN beside
numbers) are read in the order it gave them, which is what MERKLE's
"events taken in `seq` order" means for such a bundle. The three seqs
above are now read to a verdict: with no leaves in the bundle, RED at
MERKLE for the first card's leaf, exit 1.

## Added 2026-09-26 — Reading a completion: `workorder.closed`, whose `payload` the verifier does not check

Appended, not rewritten (ruling 115 of 2026-09-25; door 4610's A3). **This
section is an unenforced part of the spec, and says so before it says
anything else.** Like *Reading a supersession*, it says what `payload`
bytes MEAN, and the verifier reads none of them. The proof *binds* them
(change `human_asserted` and CANONICAL fails), but no layer interprets
them.

**`workorder.closed`** records that a work order was closed. It is the
record that the work was finished when its `payload` carries
`"cause": "done"`, or when it relays a foreign system's close (`actor_ref`
`workorder.record_poll`). That close is the only word that sends a card's
resolve track to `work_done`, and no event of its own records the move.
Who asserted the completion is read from three fields of that one event:

| `actor_type` | `actor_ref` | `human_asserted` in `payload` | what it means |
|---|---|---|---|
| `system_job` | `workorder.close` | `false` | Libration's own machine asserted the completion, and no human did (ruling 115) |
| `human` | the person's handle | absent | the named person asserted it |
| `system_job` | `workorder.record_poll` | absent | a foreign system's close, relayed by Libration's poll; this proof states nothing about who asserted it at their end |

So the key's absence means two different things, and `actor_type` and
`actor_ref` tell them apart. The absence alone never does.

**What this cannot tell you.**
- A machine close sealed before 2026-09-26 carries `workorder.close` with
  no `human_asserted` key, because the key did not exist yet. Its actor
  still names the machine.
- A card's track can reach `work_done` inside a LATER event's transaction.
  When the close lands before the card's owner acknowledged it, the owner's
  `assign.acknowledged` moves the card. That event is the owner's
  acknowledgment, not an assertion of completion; the completion is the
  close's.
- A close whose `cause` is `released` or `cancelled`, or whose `payload`
  says `"abandoned": true`, records no completion.


### Fictional emergency-handoff payload version (0127 candidate)

`emergency-handoff/v1` is a payload schema, not a new export envelope.
The three existing arrays, canonical event bytes and shipped verifier contract
remain unchanged. Artifact ratification/revocation are card-free tenant-scoped
facts; handoff progress and the `governed_staff_fake` contact variant carry a
card. An incumbent member-web contact has no governed schema or variant.

The export-bound predecessor identity is tenant + sequence + row hash.
Event and staging UUIDs are transport correlations, not separately signed
identity. A committed artifact plus staged fact is not sealed approval; usable
authority additionally requires one exact matching sealed human ratification
fact. GET `proof_status` reports pending, sealed or refused independently of
stored validity. Sealed here means local chain binding, not external anchoring.

The generic verifier checks its existing integrity contract. It does not certify
operator authority, v1 semantic correctness, fake receipt authenticity, human
acknowledgment or physical delivery. Those require the separately enumerated
semantic and process witnesses. No new real-provider or institutional promise.

## Added 2026-10-01 — a stamp over the chain's head: `chain_checkpoints[]`

Appended, not rewritten (TH-1, under the founder's ruling of 2026-09-30
that lifted the hold on the whole-campus proof). A record with no card — a
named human's ratification or revocation of a campus's emergency handoff
(the section just above), a page — lay under no checkpoint, so every bundle
of such a campus failed COVERAGE. A stamp over the campus chain's head now
covers it.

**The table.** An optional fourth top-level array:

| field           | type    | meaning                                          |
|-----------------|---------|--------------------------------------------------|
| `checkpoint_id` | string  | the stamp's name — a transport identifier, like `event_id`; no digest covers it |
| `version`       | integer | `1`, the version of the digest below             |
| `tenant_id`     | string  | the campus, as a UUID's text (8-4-4-4-12 hexadecimal digits) |
| `seq_to`        | integer | the head the stamp signed: it covers seq 1 through `seq_to` |
| `head_hash`     | base64  | the `row_hash` of the event at `seq_to` (32 bytes) |
| `tsa1_ref`      | base64  | a DER RFC-3161 **response** (`TimeStampResp`) from a timestamp authority |

**What the authority signed:**

```
digest = sha256("Libration:chain-head:v1" ‖ 0x00    (the tag: 24 bytes)
                ‖ tenant_id as 16 bytes              (its 32 hex digits, hyphens removed)
                ‖ seq_to as 8 bytes big-endian
                ‖ head_hash)                         (32 bytes)
```

The preimage is 80 bytes and begins with the tag; a checkpoint's in
`checkpoints[]` is 48 bytes and begins with a Merkle root, so a token over
one cannot verify as the other without a SHA-256 collision. `head_hash`
chains every earlier event's canonical bytes, and each of those carries its
`tenant_id` and `seq`, so the digest binds the whole chain from genesis,
the campus, and the head.

**Reading a row.** Each row is read on its own. A row that cannot be read
covers nothing and gets one line after the verdict's first, after the
`checkpoints[]` rows' `malformed:` lines: `malformed: chain checkpoint row
#<position> (checkpoint <checkpoint_id>) [<field>] <defect>`, naming the
first defect in this order: the row is not a JSON object; `version` is
missing, null or not the integer 1; `tenant_id` is missing, null or not a
UUID's text; `seq_to` is missing, null, not a JSON integer (`true`, `3.0`
and `"3"` are not) or outside `[1, 2^63)`; `head_hash` is missing, null,
not base64 or not 32 bytes; `tsa1_ref` is missing, null or not base64;
`checkpoint_id` is not printable (asked last; that row is named by its
position alone, and so is one without an id). The words are `not a JSON
object`, `missing`, `null`, `not 1`, `not a UUID`, `not an integer`, `out
of range`, `not base64`, `not 32 bytes` and `not printable`. These rows
have no legacy, so nothing in them is coerced. A `chain_checkpoints` that
is not an array makes the bundle UNUSABLE, exit 2, on one line: `UNUSABLE:
the bundle cannot be read (chain_checkpoints is not an array)`. A bundle
whose every chain row is malformed is not unusable: those rows cover
nothing.

**The covering rule.** After every card has verified — a card that fails
is RED first, and no chain row answers for a card — the readable rows are
taken from the highest `seq_to` down (by name within one `seq_to`). A row
MATCHES the chain only if the
bundle's events, in `seq` order, begin with exactly `seq_to` events whose
seqs are 1, 2, …, `seq_to`, every one carrying the row's `tenant_id`, the
last one's `row_hash` equal to the row's `head_hash`. A row that does not
is `unverified: chain checkpoint <checkpoint_id> [chain]`. A matching row's
token must verify over the digest above against your CA bundle, by the
TIMESTAMP section's two paths; one that does not is `unverified: chain
checkpoint <checkpoint_id> [timestamp]`. The first row that verifies
covers events 1 through its `seq_to`, the walk stops there, and it is
printed (after the cards' lines, before the `unverified: chain` lines)

```
anchored: chain seq 1..<seq_to> of campus <tenant_id> at <genTime> (chain checkpoint <checkpoint_id>)
```

with `<genTime>` read as a card's is. Readable rows below it are not
examined and get no line. COVERAGE then reads: an event with a `card_id`
lies under its own verified card, as before; an event with `card_id =
null` lies at or below the verified stamp's `seq_to`. One above it fails:
`RED [coverage]: event seq <seq> rides under no verified checkpoint`. A
bundle whose every event has no card, and is covered, is GREEN with `0
anchored card(s)`.

**What a stamp does not prove.**
- Completeness. A stamp binds the chain up to the head it signed, never
  that nothing follows it: pin the head (*The head*, above). Without
  `--head` the verdict still says `HEAD NOT PINNED`, however far the stamps
  reach. An event past the stamp's head is uncovered until a later stamp
  covers it; a bundle that stops short of the true head, or runs past it,
  is RED [truncation] only when that head is pinned.
- Who made it. The campus in the `anchored: chain` line is the bundle's own
  claim, bound into the signed digest; it is the campus you mean only when
  the head you pinned is that campus's, obtained out of band. A timestamp
  proves the bytes existed at its genTime, never who made them.
- That a card belongs to the campus. The bundle carries no register of the
  campus's cards: a `card_id` is the record's word for a card, and no layer
  checks that it names a real one.

**The order, and when the key appears — the producer's promise, not a rule
the verifier checks.** Libration's exporter writes `chain_checkpoints[]`
in the order its store recorded each stamp, then by `checkpoint_id`, and
writes the key only when the campus has a stamp whose `seq_to` is at or
below the last event the bundle carries; a campus with none exports exactly
the three keys, and the bytes it did before. Its worker stamps a campus
only when a folded event with no card lies above every stamp whose head is
the chain's own, so a campus with no such record gets no stamp. The
exporter still refuses a campus with no checkpoint in `checkpoints[]` and a
card with no events (*What the producer refuses to mint*), so it never
produces a bundle whose every event has no card; the rule for such a
bundle is for bundles cut by other hands.

**A verifier older than this section** ignores the key and refuses any
bundle holding an event with no card at COVERAGE, as it always has: it
never passes one.
