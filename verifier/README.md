# Verifying a Libration sealed export — without trusting Libration

You have been handed a file (an "export"): the sealed event chain for a
campus, the per-card Merkle leaves, and RFC-3161 timestamp tokens from
independent time authorities. This tool checks all of it on YOUR machine,
against a CA bundle YOU choose, importing none of Libration's code.

## What you need
- python3 (3.10+, standard library only)
- openssl (the ordinary CLI; 3.x)
- a CA bundle you trust for the timestamp authorities (e.g. your OS's
  bundle, or the authority's published roots). **Never** use a CA file
  that came with the export.

## Run it
```
python3 verify_libration_export.py EXPORT.json --ca /etc/ssl/cert.pem
```
`--ca` is repeatable; a token verifies if ANY supplied bundle vouches for
its authority (useful when the export anchors to two independent TSAs).
Add `--explain` for the per-layer transcript. Exit 0 and a line starting
`GREEN:` means every check passed; exit 1 and `RED [layer]:` names the
first guarantee that failed; exit 2 means the bundle or your environment
was unusable.

## What it proves (and how)
1. **canonical** — every event's stored bytes re-derive from its own
   fields (deterministic JSON).
2. **chain** — every event's hash is sha256(previous hash ‖ its bytes),
   linked back to genesis. Editing, deleting, or reordering any past
   event breaks this.
3. **merkle** — each card's events roll up (leaf = sha256(0x00‖hash),
   node = sha256(0x01‖left‖right)) to a root that must equal a
   checkpoint's.
4. **timestamp** — the checkpoint's RFC-3161 token verifies over that
   root against YOUR CA bundle. Primary: `openssl ts -verify`. If — and
   only if — openssl fails at its known ESS-certificate-id interop
   routine ("ess cert id not found", observed on Sectigo tokens), the
   same facts are proven composedly: `openssl cms -verify -purpose
   timestampsign` (signature + chain) plus the root digest's
   byte-for-byte presence in the token's rendered
   messageImprint (for sha256 tokens the imprint is exactly those 32
   bytes). The transcript names which path ran.
5. **coverage** — every event sits under a verified card; at least one
   card verified. Nothing rides unanchored.

## What it does NOT prove
That the events are TRUE. It proves they existed in this exact form no
later than the timestamps, and that nothing was altered, inserted,
deleted, or reordered since. Truth is the record's content; this proves
the record's integrity.
