*Saved verbatim by the Codex hand from worker 5160’s round-2 final report at 2026-10-16 03:11:56 IST; one save header added, report text unchanged.*

# DOOR-APPEALS-b-r2-5160 — binding and bypass review

**Verdict: SAFE for the round-18 source re-binding. Ruling 123: NO. Ruling 64(b): NO.**

Worker 5160; independent checker, built none of this. Report-only, T2 instrument-change review. Source-review clocks from `date`: opened 2026-10-16 02:57:10 IST; replacement ordinary-signature dependency checked at 03:10:29 IST. THE LAWS bind this review.

This standalone report cures formatting: the Vision digest is labelled prose, avoiding the raw checksum-manifest shape rejected by the existing carry guard. The source subject, evidence, findings and signature remain unchanged. No guard or source change accompanies this report. Its evidence and current ordinary-signature dependency are stated here; carrying the first reports is unnecessary.

No files written, test modules imported or run, containers started, package scripts executed, network actions taken or other agents spawned.

## Objects and scope

Examined Git-object bytes from MAIN, rather than assuming its working tree was the appeals tip:

- Main: `fafca3cf05ba1b347f7acb46300c9fe9c4bc96e5`.
- Previous cut and subject’s immediate parent: `c51a506d1f5706796eff6d10c181aad4f39e77d8`.
- Subject: `dcfb9c51b059cd984e7fe0838802819901866b54`.
- Authorized brief SHA-256: `c118ab8a308e33b381ae1361afb8f99feaadfde71bb8dfb6931ed2aaa1df92aa`.

Pin measurements read from main:

- Card constant: `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`.
- Vision SHA-256: `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`.

Read the named authority sources, maker’s complete round-18 report, both round-9 doors, material earlier signatures, and records door 5137’s A3 with its surrounding limitation. Read the complete subject journey, compared complete parent bytes and every changed hunk, and examined the changed implementation/test context.

## Independent measurements

The complete delta is seven files, +33/−12.

| Surface | Before → after |
|---|---|
| Journey 1 | 71,060 → 71,173 bytes; two attribution comments change |
| Journey AST | Exactly equal |
| Journey non-comment token stream | Exactly equal |
| Journey assertion sites | 123 → 123; no removed, added or altered assertion |
| Appeals-test assertion sites | 203 → 203; no removed, added or altered assertion |
| Four changed Python files | ASTs equal after removing docstrings |
| Architecture map | One row changes to match `report_contest`’s new first docstring line |
| Checker register | Parent is an exact byte prefix; 16 lines appended |
| Source contract | Exactly one digest changes; all other fields unchanged |

The three Python docstring edits change documentation string constants. They do not change the remaining executable AST. Journey 1’s changes are comments only.

Independently computed journey digests:

- Parent SHA-256: `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d`.
- Subject SHA-256: `8af2dbf8a955eff0e6183926aad4319d85435b482d261e38715ca9397924364f`.

The five attribution sites now cite ruling 261’s actual line 11, quote the label fragment “Yes to both”, and leave the interpretation outside quotation marks.

## Ruling 64(b): checks before and after

**“Enumerate every check before and after; does any weaken or gain a bypass?” — NO.**

The following predicates hold on both cuts unless the row explicitly names the changed pin.

| Check | Before → after; failure behavior |
|---|---|
| Source selection | `tools/stranger.py:132–150` reads `root/tools/stranger_sources.json`; default ROOT remains anchored to the checker’s resolved file location. No new CLI or environment source-selection override. |
| Required IDs | Contract must equal `list(capture.REQUIRED)` exactly, including order. Both cuts contain the same six IDs. Mismatch raises `Refused`. |
| Contract coverage | File keys must equal the computed six fixture-module paths plus the eight explicitly named helper/checker/verifier paths: 14 total. Both cuts match exactly. Missing or extra coverage raises `Refused`. |
| File pins | SHA-256 of each file’s complete bytes must equal its contract value. Only journey 1’s expected digest moves, from the full parent digest above to the full subject digest above. Mismatch raises `Refused`. |
| Complete hash audit | Independently hashed all 14 bound Git blobs at main, parent and subject: zero mismatches at each object. This was a static hash audit, not execution of `check_source`. |
| Reviewed base | Remains `ac26388c7d8173a6d0942dbbfb351a58ace913b3`; unchanged metadata, not a newly enforced ancestry predicate. |
| Loaded suite | `check_selection` rejects empty required selection, duplicate required or actual IDs, and missing, extra or reordered actual IDs. Loader errors are refused before replay. |
| Ordinary results | Lifecycle requires exact ordered starts, outcomes and stops, every required success, matching ordinary test count and successful summary. Errors, failures, skips, expected failures, unexpected successes and failed subtests prevent completion. |
| Capture lifecycle | Capture requires an active matching named story; closed, wrong-story, duplicate or misplaced original captures refuse. Disabled capture remains inert. |
| Original responses | Require primary/secondary labels once, matching before-story observation, HTTP 200, unchanged independently read DB head around the response, and raw export tail reaching that head. |
| CLI identity | Require the current interpreter and resolved verifier path, unchanged verifier digest, retained original response, matching CA, required head presence/value and verification mode, and matching retained start/completion bytes and arguments. |
| Verdict grammar | Require exact expected integer return status and one well-formed anchored GREEN or permitted-layer RED conclusion. Missing, multiple, malformed or contradictory conclusions refuse. |
| Export completeness | Require all ten original responses and fourteen control invocations. Primary verification must consume the exact original response bytes. Reuse requires bytes, CA, head, source, verifier and mode identity; otherwise no more than five additional pinned verifications may complete the originals. |
| Stored evidence | Exclusive new directory and writes; byte/hash/length checks; no missing or extra artifacts; no artifact symlinks; exact event sequence, stage and run identity. |
| Retained-evidence revalidation | Requires complete matching child report, exact required IDs, matching files and events, valid blob references, lifecycle, bound verifier provenance, and reconstructed response/start/CLI/verification coverage. Exit zero alone is insufficient. |
| Source stability | Child checks source before replay and again afterward; a changed contract/source refuses. Retained export provenance must equal the currently checked complete contract. |
| Failure containment | Missing/malformed inputs raise rather than pass. Child catches `BaseException`, retains an incomplete/error report and returns failure; supervisor validates successful child evidence and otherwise remains incomplete. Timeout cannot become complete evidence. |
| Scope labels | `ceremony_complete=False` and `resource_cleanup='unmeasured'` remain required. No fresh-clone ceremony or resource-closure claim is introduced. |

`tools/stranger.py` and `packages/spine/tests/stranger_capture.py` are byte-identical at main, parent and subject. The capture’s source identity is SHA-256 of the encoded entire contract: this re-binding changes provenance identity while preserving the equality check against current source.

Journey 1’s complete AST equality preserves every assertion, including:

- Receipt input refusals, report counts, witnessed channel/tier and SMS provenance.
- Spanish distress redirect, emergency overlay and queue priority.
- Interrupted reporting, cross-client receipt access, wrong-capability refusals, exact page bytes/headers and preservation of both reports.
- Route census, opaque-mount/SPA controls, exact sessionless set, disclosure exclusions, response-field sets and gated ledger/export refusals.
- Ambiguity restraint, witnessed ratification, emergency render/handoff ordering, duplicate-render behavior and terminal restraint.
- Reopening, disowned ratification, fresh routing and status-page answers.
- Appeal capability refusals without writes, witnessed answers, exact pages/headers, excluded typed reasons, unanchored appeal identity and refused table removal.
- Verified event coverage/order/actors and the canonical-layer refusal of re-attribution.

The independently written contest-form expectation remains unchanged.

The unchanged OnlyReader source predicates also remain true on both Git trees: 100 production Python files, the extraction floor `>30`, and `templates.py` alone naming the store or matching either body-reader spelling. This is static predicate evaluation, not a module run or the required historical red/green demonstration.

## Ruling 123 and the ordinary signature

**“Does this bind unreviewed bytes or weaken the instrument?” — NO.**

I read the complete saved replacement ordinary report after the parent supplied it:

- Report: `HAND/exchange/session-2026-10-11-claude/appeals/DOOR-APPEALS-a-r2-5159.md`.
- Independently measured report SHA-256: `e85563e820f72de6ad276a8972c8704b388f1587f95cce49456163b7e4bdfd43`.

Its explicit signature names the complete journey file, subject `dcfb9c51b059cd984e7fe0838802819901866b54`, and full new digest `8af2dbf8a955eff0e6183926aad4319d85435b482d261e38715ca9397924364f`. The signature therefore covers the bytes this pin admits.

Door 5159’s replacement report also records executing the exact extracted source-check function against Git-object adapters: parent and tip pass; the new journey with the old contract refuses; an additional comment byte against the new contract refuses. Those are that checker’s observations. My own independent evidence is the full-byte hashes, exact coverage/selection comparisons and executable/assertion equivalence.

The register note records the refusal first, both full digests, the two review obligations and a revert path. The concrete revert is:

```text
git revert dcfb9c51b059cd984e7fe0838802819901866b54
```

The historical 23:53:59 refusal and 23:54:05 success are recorded by the maker and register; I did not independently witness their original clock ordering. Earlier signatures cover the old digest and were not treated as signatures of the new bytes.

## Limitations and remaining work

No blocking finding in this source re-binding.

Inherited ceilings remain: the 14-file contract does not bind the entire product/import closure; `reviewed_base` is not an ancestry check; source reads follow `root/name` without independently forbidding source symlinks. None changes here.

I established no merged-main or final-package result. Main’s journey 3/4 pins differ from the branch’s inherited pins; the final resolver must preserve main’s reviewed changes while carrying the appeals’ journey 1/5 changes. All 14 hashes matching independently on each source tree does not prove that final resolution.

The maker text round, exact report carry, rule-38 retrievability—including the disclosed uncarried citation to records door 5137—and fresh banner review remain owed. Required OnlyReader red/green and six-module runs on that door’s own merge remain owed. No earlier or maker runtime result is represented as my execution.

Commands used included `git rev-parse`, `git diff`, `git show`, `git ls-tree`, `shasum`, and lightweight standard-library scripts consuming Git-object bytes with `hashlib`, `ast`, `tokenize` and JSON comparison. No application or test module was imported. Round 2 added only the replacement ordinary-report read/hash and clock measurement.

**I sign this source re-binding of the complete journey file at subject `dcfb9c51b059cd984e7fe0838802819901866b54`, SHA-256 `8af2dbf8a955eff0e6183926aad4319d85435b482d261e38715ca9397924364f`, as the second door’s written NO under ruling 123 and the source-change bypass review under ruling 64(b). This is not a package, banner, merged-state or landing approval.**

SAFE
