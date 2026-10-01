# Verifying a Libration sealed export — without trusting Libration

You have been handed a file (an "export"): the sealed event chain for a
campus, the per-card Merkle leaves, and RFC-3161 timestamp tokens from
the time authority that signed them; each token carries that authority's
signing certificate, so the export names it. Today the platform's only
signer is a LOCAL test authority, and that is the authority its exports
name; a signer for an independent production authority is not built; it
waits on the TSA pair (F-7), and on the founder naming the authority and
the ceiling under his standing egress grant (ruling 111,
`exchange/RULINGS_2026-09-25.md`; the capability ledger's row G-I-6g).
This tool checks all of it on YOUR machine, against a CA bundle YOU
choose, importing none of Libration's code.
The file itself is specified field-by-field, from the reader's side, in
[EXPORT_FORMAT.md](EXPORT_FORMAT.md).

## What you need
- python3 (3.10+, standard library only)
- openssl (the ordinary CLI; 3.x)
  — checked first: any other (LibreSSL, as stock macOS ships; OpenSSL
  1.1.1) is one `UNUSABLE:` line naming the version found, exit 2, and
  `--openssl PATH` names a 3.x binary.
- a CA bundle you trust for the timestamp authority the export names.
  For today's exports that is the local test authority's own CA
  certificate, the one the platform's worker pins (the file
  `SPINE_TSA_CA` names, else `ca.crt` in the directory
  `SPINE_LOCAL_TSA_DIR` names), obtained out of band from whoever runs
  the platform. Your OS's bundle does not vouch for it:
  `--ca /etc/ssl/cert.pem` (macOS) on the test fixture's export is
  `RED [timestamp]`, exit 1.
  **Never** use a CA file that came with the export.

## Run it
```
python3 verify_libration_export.py EXPORT.json --ca ca.crt
```
Here `ca.crt` is the local test authority's CA (above). `--ca` is
repeatable; a token verifies if ANY supplied bundle vouches for its
authority. Today each anchored export's tokens come from the local test
authority its worker pinned, so one bundle suffices while the worker keeps
that one authority; no signer here yet anchors an export to two
independent TSAs (the production TSA pair is not built; G-I-6g, above).
Add `--head SEQ:ROWHASH_HEX` to pin the tenant's true chain head (obtained
out of band, exactly as you obtain the CA) — see layer 6.
Add `--explain` for the per-layer transcript. Exit 0 and a line starting
`GREEN:` means every check passed; exit 1 and `RED [layer]:` names the
first guarantee that failed; exit 2 means the bundle or your environment
was unusable.

After that first line come two kinds of line (added 2026-09-24):
- `anchored: card <id> at <time> (checkpoint <id>)` — one per anchored
  card: the earliest time an authority YOU trust signed that card's root
  (ISO 8601 UTC: the genTime inside the signed token of a reply that
  verified — never read from the reply's status text, which the authority
  does not sign), and the checkpoint carrying it.
- `unverified: checkpoint <id> [<layer>] over card <id>'s root` — one per
  checkpoint over a card's root that did NOT verify, and the layer it
  failed. A card is anchored if ANY checkpoint over its root verifies, so
  this line under `GREEN:` is a stray or tampered checkpoint the card does
  not rest on — shown to you, never hidden.

A third kind (also 2026-09-24), `malformed: checkpoint row #<n> …`, names a
checkpoint row the tool cannot read; the tool reads on past it. Of the
checkpoint rows, only a bundle that has some and not one readable is
unusable on their account; a bundle with no checkpoint rows at all is
`RED [merkle]`, and a defect in the file itself, or an event's `seq` or a
base64 value that cannot be read, still makes it unusable, as before. A
field whose shape the layer reading it cannot use is that layer's refusal,
on one line, never a stack trace: an event missing any field of its
canonical envelope but `seq` is `RED [canonical]`, and one whose `card_id`
is neither a string nor null is `RED [merkle]`; a Merkle leaf whose
`card_id` or `event_id` is not a string is no card's leaf, and an event
whose `event_id` is not a string has none (door 4621's A9, 2026-09-26).
A row's `checkpoint_id` is printed only
when it is printable one-line text (an id carrying a newline drew lines of
its own); such a row is `malformed` and named by its position.
An event's `seq` in any line is printed as Python's `repr` of it (an
integer as its digits, a string in quotes with a line break or any other
unprintable character escaped), and a `card_id` is printed bare only when
it is a UUID's text (RFC 4122's 8-4-4-4-12 hexadecimal digits, as the
platform writes every card_id) and as its `repr` otherwise, so no value in
the bundle draws a line of its own or runs its text into the words around
it (door 4607's A4 and door 4621's A5, 2026-09-26).
A row's `checkpoint_id` that is printed at all is printed by that same
rule, bare only as a UUID's text; it was printed bare whenever it was
printable, so one holding a space ran its text into its line, and the
clause above was not yet true of it (door 4624's A2, 2026-09-26). A bundle
nested more than 100 arrays and objects deep, its own object the first, is
unusable too, on one line, before any layer reads it, and so is one nested
past what Python's own JSON parser reads; a bundle nested deep enough was a
traceback, never a verdict (door 4624's A1). The `events[]` fields the
format calls strings are read as strings: a `tenant_id`, `literal` or
`actor_type` that is not a string, or an `actor_ref` neither a string nor
null, is `RED [canonical]`; `seq`'s type is not checked, and
[EXPORT_FORMAT.md](EXPORT_FORMAT.md) says why (door 4624's A5). An event
whose `event_id` is missing or not a string is refused for its card's
leaf, and the line names the field (door 4624's A6).

Three more kinds (added 2026-10-01, TH-1), about a stamp over the campus
chain's head — the `chain_checkpoints` array some exports carry, which
covers the campus's records that belong to no card (see layer 5 and
[EXPORT_FORMAT.md](EXPORT_FORMAT.md)'s section dated 2026-10-01):
- `anchored: chain seq 1..<n> of campus <id> at <time> (chain checkpoint
  <id>)` — the highest stamp that verified: every event from seq 1 to `n`
  is under it. The campus is the export's own claim unless you pinned the
  head with `--head`, and the time proves the record existed then, not who
  made it.
- `unverified: chain checkpoint <id> [chain]` or `[timestamp]` — a stamp
  above that one that did not match the chain the export carries, or
  whose token did not verify against YOUR CA bundle.
- `malformed: chain checkpoint row #<n> …` — a stamp the tool cannot read;
  it covers nothing. A `chain_checkpoints` that is not an array makes the
  export unusable.

## What it proves (and how)
1. **canonical** — every event's stored bytes re-derive from its own
   fields (deterministic JSON).
2. **chain** — every event's hash is sha256(previous hash ‖ its bytes),
   linked back to genesis. Editing, reordering, or deleting any past event
   **inside the record** breaks this — but this binds the chain's START,
   not its END (see layer 6).
3. **merkle** — each card's events roll up (leaf = sha256(0x00‖hash),
   node = sha256(0x01‖left‖right)) to a root that must equal a
   checkpoint's.
4. **timestamp** — the checkpoint's RFC-3161 token verifies over the
   checkpoint DIGEST — that root bound to its signed seq range, so a bundle
   cannot relabel the range or claim a head it does not carry — against
   YOUR CA bundle. Primary: `openssl ts -verify`. If — and
   only if — openssl fails at its known ESS-certificate-id interop
   routine ("ess cert id not found", observed on Sectigo tokens), the
   same facts are proven composedly: `openssl cms -verify -purpose
   timestampsign` (signature + chain) plus the root digest's
   byte-for-byte presence in the token's rendered
   messageImprint (for sha256 tokens the imprint is exactly those 32
   bytes). The transcript names which path ran. Where several
   checkpoints carry a card's root, ANY one verifying anchors the card;
   each one that does not is named (see "Run it").
   (Since 2026-09-24 the composed proof's "presence" is EQUALITY: the
   imprint must be exactly the digest, its hash algorithm sha256 —
   presence let a longer signed stamp holding the digest pass where
   `openssl ts -verify` refused. And both paths read the verified token's
   algorithm: `ts -verify` compares the imprint's bytes, never its
   algorithm, so a sha3-256 stamp over the digest passed it. And the
   composed proof trusts only YOUR bundle: openssl's default certificate
   directory, which `cms -verify` adds beside `-CAfile`, is switched off.)
5. **coverage** — every event sits under a verified card; at least one
   card verified. Nothing rides unanchored.
   (Amended 2026-10-01, TH-1: an event that belongs to no card — a named
   human's act on the campus's emergency handoff, a page — sits under the
   chain stamp that verified when it is at or below that stamp's head;
   one above it is refused. At least one card or one stamp must verify.
   A card's events still rest on that card alone, and a card that fails
   is refused before any stamp is read.)
6. **head** (only with `--head`) — genesis-rooting proves the chain's
   START, not its END: deleting a whole TRAILING card leaves a validly
   rooted prefix that reads as the complete record. This is the one
   deletion the file cannot catch by itself. Pass `--head SEQ:ROWHASH_HEX`
   with the tenant's true head — obtained out of band, exactly as you
   obtain the CA — and the tool refuses any bundle that does not reach it.
   Without `--head` the verdict still passes but says `HEAD NOT PINNED`, so
   it never claims a completeness it cannot prove.

## What it does NOT prove
That the events are TRUE. It proves they existed in this exact form no
later than the timestamps, and that nothing was altered, inserted, or
reordered since — and, **when you pin the head with `--head`**, that
nothing was deleted since. Without a pinned head, deletion of the most
recent whole card cannot be detected from the file alone: a self-contained
bundle cannot prove its own head. Truth is the record's content; this
proves the record's integrity.

## Why this tool exists

> So we build to be left. Our data stays portable, our standards stay in
> the open, our pieces are made to work alongside others and, if it ever
> came to it, to be rebuilt without us. The exit is a safety feature, not
> a flaw.

— from Libration's founding vision. This verifier is that sentence made
runnable: the proof of a record belongs to whoever holds the record, on
their machine, against their trust anchors — never to us.

## License

Apache-2.0 — see [LICENSE](https://github.com/librationhq/libration-export-verifier/blob/main/LICENSE). The exit is a safety feature.
