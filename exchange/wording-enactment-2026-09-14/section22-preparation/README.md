# D10 §22 coupling — frozen proposal, not enacted

Prepared 2026-09-14 by the delegated Codex maker. **T0/off-cliff preparation
only.** Applying/resealing this proposal is a founder-reserved semantic act on
cliff 8 under public E4.2, E17.1 and E19.7. No founder seal, amendment, commit,
authorship, formal review completion or prior authority is asserted here.

`candidate.patch` SHA-256:
`379bd191e24fa2860589dc614ff1720afcdcaace9f0f9bf450967a3628ea588a`.

It changes two proposed files, **32 added / 3 removed lines**:

- `3_Engineering.md`: the §22 workflow block matches the exact D10 candidate;
  the §18 registry receives one explicitly unseated proposal row and five
  matching machine pairs. The complete old row is preserved verbatim under a
  Markdown blockquote, with dated context retaining its historical references
  to the old seal. This is disclosed relocation, not deleted history or a claim
  that old “value above” phrases now refer to the proposed seal.
- `evals/check_pins.py`: only `CANON_SECTION22_MANIFEST` and
  `CANON_SECTION22_SHA256` change executable values. An appended history
  disclosure identifies the unseated candidate, preserves the prior seal in
  full and qualifies the preceding historical “IN FORCE” pointer.

The proposal deliberately labels itself **not enacted**. Those labels are not
a substitute for the eventual real amendment record. Root must prepare the
final truthful enactment attribution and evidence under the authority then in
force; any changed bytes receive their applicable review and new bindings.

## Exact coupling

Use this two-file supplement with the reviewed D10
`../evidence-candidate/candidate.patch`, SHA-256
`3aa43154130e874fc1f0d066bd09f09fe79dc847337c0974de593d19bd4de8cb`.
That separate patch supplies the materialized workflow. This supplement does
not rewrite it or any product/guard implementation.

| Subject | Existing | Proposed |
|---|---|---|
| Workflow block SHA-256 | `8212386c316d8bd0be02624f3ffcf73579427ef9e9a42a3e90a760a7863cb906` | `694d3454a53a1b88cf241ab4ff6d1b6ccfe7f05fa55b0fe5e535c9e04257054f` |
| Five-block manifest seal | `631793abf38f88f809a96cf55d41ed17223f27aab97f1dbc1f8f2445a7e3c983` | `ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a` |

The workflow adds the existing Node 22/npm toolchain to the oracle jobs for
the single copy extractor. Oracle selection, thresholds, waivers, roles and
guard logic remain unchanged. The other four executable blocks are identical.
The Card remains byte-identical at
`e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`.
`derivation.json` supplies the complete sorted manifest, baseline/output hashes,
the preserved registry-row hash and unchanged checker AST result outside the
two seal constants. All hashes are derived evidence, not ratification.

## Verification performed

`prepare.py` checks exact baseline and approved-input hashes, creates the two
candidate sources under `files/`, checks the Card and unchanged blocks, and
recomputes the manifest through the actual checker extractor. The existing
seal test separately compares it with the oracle's extractor.

`probe.py` uses an enumerated disposable overlay, **Python 3.14.3/macOS**, and
the unchanged `test_section22_seal.py`. It runs no full oracle:

- All **12 existing seal tests pass**; `section22-tests.txt` records 0.301 s.
- The actual pin checker passes against the candidate overlay. Both named
  read-only oracle guards pass: all five materialized blocks match and the
  Card is intact (`candidate-pins.txt`, `drift-card.txt`).
- New block with old seal refuses; new seal with old block refuses; paired
  block/seal with stale §18 registry refuses (`new-blocks-old-seal.txt`,
  `new-seal-old-blocks.txt`, `stale-registry.txt`).
- `git apply --check` passes on the actual unchanged baseline. Actual canon
  and checker hashes were checked unchanged after the probes.

`verification.json` binds the raw captures and enumerated inputs. The existing
test harness uses explicit empty stand-ins only for the canonical **existence**
list, with real bytes for pinned subjects. It does not establish those other
documents' content or any platform capability. This is not Python 3.12/Linux/CI
qualification, formal constitutional review, vault synchronization or a seal
seating. No vault/protected/parked source was opened and no real source, Git
reference, remote, gate, account or product was changed.

## Combine with R1/R2 without overwriting its pin

This supplement is based on current checker SHA-256
`9d6764ac88e497425f2a2770a6fc0aa3e0e1b105c08d263b5e47e783e837f8bc`.
Its `CONTRACT_SHA256` remains the current `da40bbda…` value. The separate
`exchange/decision-enactment-2026-09-14/02-approved-sequence-authority-v2.patch`
(`17d8a8804a37654a3fb8be74b86dd996e8474c460ad5f4c5e12bb1a321524bde`)
changes that constant to the approved contract candidate `b0b4d5df…`.

`check-combination.py` applies **only the two checker hunks** in both orders
in disposable directories. Each application is checked to change the expected
bytes; the final bytes agree and preserve both amendments. The combined
checker candidate SHA-256 is
`82ffed773dc875c86165f8fd569dc9cb9cc8cacbd9914d891eac5ecf7c02f9be`
(`combination-check.json`). An initial trial discovered the enclosing Git repo
and skipped its hunks; the post-apply value assertion rejected that no-op.
The repeat explicitly prevents parent-repo discovery and verifies each change.

**Do not copy this standalone `files/evals/check_pins.py` over an R1/R2-amended
checker.** Apply/rebase the narrow changes and preserve both constants. The
R1/R2 draft's D-078 checker binding `3c9ec115…` is no longer the final combined
checker hash; regenerate the final accountability binding after all authorized
changes. The composition check does not apply the full R1/R2 amendment, prove
its ancestry or qualify the combined landing.

## Preconditions and founder-reserved acts

1. The settled public decision record must become genuine prior authority
   before a later act attributes enactment to it. A prepared patch, shared
   first commit or copied citation creates no prior ancestry.
2. Prepare the exact complete amendment and its dated, attributed record under
   pre-change law. The §22 change, materialized workflow, traveler registry,
   manifest and seal must be reviewed and enacted together. Preserve the
   existing D10 scope and separate R1/R2 authority/authorship requirements.
3. Satisfy E17.1's formal semantic review for the real arc: exact whole-change
   diff and hashes, applicable pre-change control text, live guard scripts and
   latest witness evidence. Ordinary D10 mechanism reviews and these 12 tests
   do not assert that this constitutional review has occurred.
4. The founder supplies the actual written reseal/enactment and reserved act;
   no prior one-off mechanics exemption or typed candidate hash supplies it.
   Any required master-registry action belongs to the authorized founder lane.
   This agent has neither inspected nor updated that master.
5. Rebase on the actual prior record, resolve both checker amendments, regenerate
   final source/accountability hashes, and run the required integrated oracle
   and landing checks on those exact bytes. Perform the reserved merge only
   through its existing authority. No gate or landing is armed here.

Recorded stop: this exact preparation is frozen for review. The product patch,
prior v1/v2/v3 reports, actual semantic dispositions and parked campaigns remain
separate and unchanged.
