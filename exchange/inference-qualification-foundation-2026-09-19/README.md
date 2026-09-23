# Inference qualification candidates — 19 September 2026

T0, fictional, exchange-only preparation for prospective T2 product work.
**No source has been imported or executed; no qualification is issued.** This
packet is a first component of the founder-ratified Q5 twelve-clause direction
and ARCHITECTURE H-1/H-3/H-4. Their reserved enactment, evaluation evidence,
authorized issuer, provider qualification and activation remain separate acts.

`qualification_candidates.py` has no repository or third-party imports. It
provides four concepts, with concrete immutable nested records:

* `StageScope`: U1–U8, exact prompt/schema artifact versions and digests,
  execution-policy artifact, the existing `single` plan, and `RequestSettings`.
* `BackendManifestCandidate`: a versioned UUID, scope, requested router
  provider/model/version, separately declared evaluated model and runtime,
  identity-evidence reference, execution boundary, region, retention/capability
  and policy artifacts, and the declared input-egress flag. Partial/unknown
  evaluated identity stays explicit `None`; a request alias never fills it.
* `QualificationCandidate`: UUID/generation, exact manifest commitment,
  corpus/cohort/grading/required-floor/achieved-result artifact references,
  issuance/validity timestamps and an exact rollback reference or explicit
  unknown `None`. Artifact existence, achievement and authority are not proved
  by their labels or hashes. No numerical evaluation floor is encoded here.
* `UnverifiedSignature`: declared format/key reference and exact opaque bytes.
  It selects no algorithm, key, issuer or verifier. Parsing even a syntactically
  sound tampered envelope only yields untrusted candidates.

Every record is frozen, nested values are immutable and `repr=False`. Every
serialized document explicitly says `application-recorded`. There is no
`qualified`, `eligible`, `verified`, `attested` or currentness result. Exact
manifest linkage is checked by `require_manifest_binding`, which returns
`None` on structural equality and raises on mismatch; it grants nothing.
The separately owned `ORDERING-PROPOSAL.md`, when present, describes the future
authorization composition and is not implemented by these values.

## Serialization and signing boundary

`manifest_bytes` / `parse_manifest`, `qualification_signing_bytes` /
`parse_qualification`, and `envelope_bytes` / `parse_envelope` use strict,
ASCII-escaped, sorted, compact JSON. Extra, missing and duplicate fields,
noncanonical UUID/base64/JSON encodings, nonfinite numbers and wrong exact
types refuse. No whitespace or identifier normalization occurs. All failures
are flat `CandidateRefused` messages without rejected input values.

The exact bytes to sign are `qualification_signing_bytes(candidate)`, including
its format and provenance. **Those bytes exclude the signature envelope.**
Manifest, unsigned qualification and signed-envelope commitments have separate
SHA-256 domains. A changed signature or declared key changes the envelope
commitment without changing the unsigned payload. SHA-256 is the existing
repository commitment primitive, not a new signing choice or proof of honesty.

The future authorized verifier must verify those exact unsigned bytes, the
actual signature format/key/issuer scope and evidence. It must then validate
actual artifact/evaluation identity and policy under current-generation and
withdrawal ordering. This module cannot verify any of those facts. Existing
review HMAC keys bind reviews; existing RFC-3161 machinery verifies timestamps
and checkpoint digests. Neither establishes a backend qualification issuer, so
this packet invokes neither and imports no OpenSSL/network/process code.

## Finite settings and bounds

`RequestSettings` names the actual current adapter parameters: wire, host,
port, path, TLS, the distinct token-limit field spelling and value, streaming,
usage option, optional reasoning-effort identifier and first-progress/hard
timeouts. The Anthropic and OpenAI-compatible shapes match their existing
adapters; no defaults, environment reads, headers, keys, messages, tools or
arbitrary JSON are admitted. Runtime assembly still must prove that *these*
settings were actually used and bind the code egress allowlist and ratified
budgets. These values neither authorize another endpoint nor normalize one.

Limits are technical: 65,536 bytes per canonical document; 16,384 raw signature
bytes; 256-character ASCII technical identifiers; fixed object field counts;
positive integer versions/token cap, port 1–65,535 and signed-64-bit nonnegative
millisecond UTC epoch timestamps. Durations retain their actual finite positive
integer/float representation. `not_before < expires` is structural interval
consistency, not a current-clock check. Issuance is retained independently; no
maximum lifetime, clock leeway, retention period or numerical quality threshold
is selected. Changing any of these representational limits requires a reviewed
format successor, not a silent relaxation.

Technical identifiers and artifact hashes are metadata, not confidential
containers: they must never contain a report, prompt body, person data or key.
Lexical validation cannot establish that an otherwise valid identifier is not
a secret. The actual producer must supply only its governed non-content values;
this packet makes no minimization guarantee for arbitrary caller semantics.
The prompt artifact identifies the evaluated versioned instruction/renderer
definition, not a hash of a member's rendered report. No captured raw content,
source-content digest, or observation/refusal prose is introduced.

## Reuse, tests and remaining work

`PREPARATION.json` binds the two complete modules, exact fourteen test IDs and
the finite public source basis. Tests cover both real adapter configuration
shapes, cross-stage/configuration/evidence changes, unknown identity, canonical
round trips, payload/envelope separation, explicit unverified tampering,
immutability, malformed/oversized/deep inputs, strict types and refusal without
input echoes. They use fictional metadata and arbitrary bytes explicitly
labelled *not valid signatures*, never a fake qualifying signer.

The actual router/worker still need a coherent per-stage effective-config
producer. The selected captured-pass pipeline and runs already carry real pass
and run identity, but do not enforce Q5. No AttemptSnapshot, registry schema,
withdrawal protocol, health-probe sequencing, acceptance writer, current-reuse
reader, late-refusal consumer, proof/metering integration or provider guarantee
is implemented here. Independent source review and bounded execution are next;
the source preparation is not an oracle, landing or platform approval.
