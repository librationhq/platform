# Independent §22 coupling review — 2026-09-14

**Bounded disposition: APPROVE technical and record fidelity of this frozen
proposal.** I found no material defect in the two-file coupling supplement
within the requested scope. This is not a landing verdict, formal E16.2/E17.1
arc-close review, founder reseal, or finding that enactment has occurred.

Reviewer: `codex-section22-review-one`, the delegated `/root/d10_v2_review_one`
agent. I did not make or alter the candidate. I previously authored the v2
source review and v3 mechanism recheck; that history is disclosed, not a claim
of a new independent identity. My work here is T0/off-cliff report preparation.
Actually changing the sealed traveler, registry or guard constants remains a
founder-reserved semantic T3/cliff-8 act under the pre-change law.

I read this packet's README in full, its generator and probes, the proposed
source changes, the current seal checker and unchanged seal test, and the
applicable public constitutional control text. I independently reconstructed
the patch, derived its manifest, checked exact preservation of the surrounding
source, ran finite positive and negative controls, and composed the checker
hunks. I did not run the maker's preparation scripts or use their reported
test results as my own.

## Exact subject and evidence

The reviewed two-file `candidate.patch` has SHA-256
`379bd191e24fa2860589dc614ff1720afcdcaace9f0f9bf450967a3628ea588a`.
Its dependent, previously reviewed D10 evidence candidate remains
`3aa43154130e874fc1f0d066bd09f09fe79dc847337c0974de593d19bd4de8cb`.

| File | Actual baseline SHA-256 | Frozen proposal SHA-256 |
|---|---|---|
| `3_Engineering.md` | `b7fdd1ac58d6ebc8caf792dcdcd9dddd091df8b202f398f457864c931f5fc2ea` | `eb1a63a5810ce850e45edca4b2e89fd7f6092e7333eb769d854f73475c0e0e57` |
| `evals/check_pins.py` | `9d6764ac88e497425f2a2770a6fc0aa3e0e1b105c08d263b5e47e783e837f8bc` | `83d41091723f22bf6b434d40aa94039dcce9c91d325027b89654fd29cf124e40` |

My `review-one-probe.py` is SHA-256
`d5350566e720a74fe2e64d0214a33340818ae1ddcd86bc8356db674ea0458394`.
Its `review-one-results.json` is SHA-256
`2a20028274f2d52a406b917df360b33b1e7e7355f700a5fc6bd831e9ec14ab34`.
That JSON binds every enumerated input, subprocess, exit code and raw capture.
The run used **Python 3.14.3 on macOS**, completed successfully, and verified
the actual baseline and frozen target files unchanged afterward.

## Mechanical coupling and history

1. **Exact supplement.** In an isolated `/private/tmp` directory, with Git
   parent discovery ruled out, `git apply --check` and actual application to
   copies of the two baseline files both succeeded. The resulting bytes equal
   both frozen `files/` targets. No patch was applied to a repository.

2. **Exactly the intended executable motion.** My independent parser required
   matching BEGIN/END paths, no nested or duplicate executable blocks, and
   exact enclosing fences. It found five blocks before and after. Only
   `.github/workflows/ai-code-gates.yml` changes, from
   `8212386c316d8bd0be02624f3ffcf73579427ef9e9a42a3e90a760a7863cb906`
   to `694d3454a53a1b88cf241ab4ff6d1b6ccfe7f05fa55b0fe5e535c9e04257054f`.
   The latter equals the separately reviewed D10 materialized workflow exactly.
   Its added Node 22/setup and `npm ci` steps supply the syntax extractor's
   toolchain. This supplement makes no additional selection, threshold, waiver,
   role or guard-logic change. All four other blocks equal both their prior
   embedded bytes and current materialized files.

3. **Manifest and checker agree.** Independently hashing all five blocks,
   sorting by path, and encoding the two-space delimiter and trailing newlines
   gives exactly `CANON_SECTION22_MANIFEST`. Hashing that complete manifest
   gives `ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a`,
   exactly the proposed seal. The checker AST is unchanged outside its two seal
   constants. Reversing those values and removing only the new dated disclosure
   recovers the entire original checker byte for byte, including all earlier
   comments and its closing same-act reseal law.

4. **The old record survives in full.** The complete prior registry line,
   SHA-256 `e80ff60417b7ad483a2f29fa3842994e5ef555811c13a51e1b54b59fd4d2dcb1`
   over the line without its newline, occurs exactly once with only `> ` added
   as the Markdown quote prefix. Its historical seal references, attribution,
   corrections and disclosed debts are preserved. The added dated introduction
   explicitly binds old “value above” wording to the old seal and says historical
   authority/vault observations are not newly verified events. It therefore
   does not silently reattribute those claims to the proposed value.

5. **One honest machine target.** There is exactly one unquoted registry row
   beginning with the existing machine anchor. It is explicitly “D10 COUPLING
   PROPOSAL, NOT ENACTED (2026-09-14),” contains one proposed full manifest seal
   and five unique, exact path/hash-prefix pairs, and separately retains the
   currently enacted old seal. It disclaims ancestry, delegation and founder
   seating. The checker's added history comment similarly qualifies the earlier
   “IN FORCE/below” references. Passing the machine registry test establishes
   agreement of proposed bytes, not the status or legitimacy of an enactment.

6. **No hidden constitutional edits.** Reversing only the new workflow body
   and the entire disclosed registry insertion recovers every original
   constitutional byte. This checks preservation of all surrounding history
   and marks, rather than inferring it from selected lines. The exact Card
   region is unchanged and hashes to
   `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`.
   This proves byte preservation; it is not a fresh covenant/staleness audit of
   every unchanged constitutional anchor.

The narrow two-constant checker change is maintainable: it leaves extraction
and enforcement behavior intact and uses the existing seal/registry witnesses.
The long historical row is awkward to read but remains a single preserved
record, with the new proposal separately understandable. I found no reason to
expand this supplement into a registry redesign or add another mechanism.

## Independently executed checks

My finite overlay ran the unchanged
`packages/spine/tests/test_section22_seal.py`, SHA-256
`90ea085c719af19427f6a921362d5610a775219871e854b808345e8e44d64af0`:
**12 tests passed in 0.305 seconds**. The capture is
`review-one-existing-seal-tests.txt`, SHA-256
`83b8e44942352a4766c0af5cba378dda48d4b74c92627b31b00e3ebc2d889329`.
Those tests include the existing extractor comparison and named drift/Card
guard checks, without invoking the full oracle. Their intentionally missing
commands, regression specimen and placeholder refusal output are negative
controls, not failed product tests or evidence of a real gate run.

The actual candidate pin checker separately returned exit 0. I then drove
three incomplete-coupling cases and required both a refusal exit and the
expected subject-specific diagnostic:

| Finite mutation | Observed outcome | Raw capture |
|---|---|---|
| New embedded workflow, old checker manifest/seal | Exit 1; names changed `.github/workflows/ai-code-gates.yml` | `review-one-new-block-old-seal.txt` |
| Old embedded workflow, new checker manifest/seal | Exit 1; names changed `.github/workflows/ai-code-gates.yml` | `review-one-old-block-new-seal.txt` |
| New embedded workflow and seal, old unquoted registry row | Exit 1; T9 reports constitution/enforcement-root disagreement | `review-one-stale-registry.txt` |

The overlay carries real bytes only for the enumerated public subjects. Eight
explicit empty fixtures satisfy the existing canonical **existence** list;
they establish nothing about those documents' contents. The other product test
files copied for T8 are path-existence inputs, not separately executed product
suites. The seal suite's T2 tests mathematical consistency, not founder
authorship; T8c's text checks are not a new audit of historical committed
authority. These limits matter when using the passing count.

## Separate R1/R2 contract amendment

The standalone proposal correctly retains the current `CONTRACT_SHA256`:
`da40bbda9a43cdafac4cb6e9d34cf81df8fd77bcf2a83a45d1a1c3dacee08bf9`.
I independently applied only the checker hunks from the supplement and
`02-approved-sequence-authority-v2.patch`, SHA-256
`17d8a8804a37654a3fb8be74b86dd996e8474c460ad5f4c5e12bb1a321524bde`,
in both orders. Each application changed disposable bytes; neither relied on
a successful no-op inside an enclosing repository.

Both orders produced the same checker SHA-256:
`82ffed773dc875c86165f8fd569dc9cb9cc8cacbd9914d891eac5ecf7c02f9be`.
That checker preserves the new §22 manifest/seal and the separate new contract
pin `b0b4d5df36df9ef44511615c3ab826d25038f509f0b038e69098fe1185625d97`.
This establishes hunk compatibility, not full amendment application, actual
ancestry, combined qualification or a final accountability record.

The README's integration warning is necessary and accurate: copying the
standalone proposed checker over an already amended R1/R2 checker would restore
the old contract pin. Preserve both narrow changes and regenerate the final
D-078 checker binding over the actual final source. The earlier R1/R2-only
checker binding cannot be reused for these combined bytes.

## Remaining boundary

The proposal is honest about what has not happened. E17.1 makes pin-row and
guard-constant motion semantic; its full arc brief and pre-change review duties
are not discharged by this narrow supplement review. The genuine prior
authority record, actual founder reseal/enactment, required final attributed
record, any authorized master-registry act, and exact combined qualification
remain outside this verdict. The proposal's “not enacted” wording must not be
silently treated as a completed enactment record. Changed final bytes need
their appropriate bindings and review.

I did not run Python 3.12/Linux CI, fetch toolchains, run the full oracle, inspect
or modify protected/parked sources, or change actual canon, product, Git refs or
remote state. I did not resolve or work around root's separately reported
full-oracle protected-reader authority question. These finite checks are
technical evidence and do not substitute for the required integrated gate.
No prior D10 refusal history or source-bound semantic disposition is rewritten
or silently broadened by this review.

Recorded stop: the frozen supplement is technically coherent and preserves its
history faithfully as an **unenacted proposal**. No landing or enactment is
armed by this report.

**BOUNDED TECHNICAL/RECORD-FIDELITY DISPOSITION: APPROVE. ENACTMENT NOT REVIEWED.**
