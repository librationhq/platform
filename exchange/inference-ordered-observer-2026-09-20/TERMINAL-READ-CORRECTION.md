# Preserve integral terminal metadata without driver rounding

2026-09-23. Prospective T2 source correction; no target execution or qualification.
The first frozen packet and independent post-freeze refusal remain preserved.
Only the selected terminal helper changes, to `candidate02/helper.py`.

The inherited SQL permits mathematically integral JSON numerics such as `1.0` in
identity/meter metadata. Its equality checks compare numeric values. Psycopg's
default JSON decoding instead produces a float: `IdentityProjection` rejects that
type, and a meter at `9223372036854775807.0` can lose precision before historical
reconciliation or nonpositive projection. A green structural SQL check therefore
did not establish a usable Python read.

The successor selects identity, meter and observer JSON as text. It parses identity
and meter with Decimal and converts only the schema's known integral fields after
finite/integral/int64 checks. The existing IdentityProjection and integer validators
remain. The owned JSON bytes carry exact integer values. Observer format 2 already
requires integer JSON facts and cursors, so its text decode preserves those exact
integers. No stored JSON is rewritten, no authorization inferred, no original SQL
validator changed, and no settlement-facts guard relaxed. Existing-row-only v1
retry still reaches the original locked ID/facts/meter equality check.

This deliberately preserves admitted integral decimal identity/meter values for
both formats, rather than tightening a historical permission. Format-2 observation
facts/cursors keep their existing representation rule; nonintegral metadata keeps
its existing refusal. No general serialization framework is introduced.

Required actual-driver evidence: v1 and v2 identity `1.0`, meter int64-max `.0`,
lossless reads, discovery and exact helper retries; historical nonpositive
projection retains the same counts; fractional metadata and format-2 decimal
facts/cursors are refused in their appropriate SQL guards. The passed terminal
and effective-spend suites do not establish this unexecuted successor. Whole-worker,
Q5 delivery and production obligations remain unchanged.
