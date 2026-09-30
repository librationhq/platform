*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4715 (L3)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 6 of 6 in that transcript.*

# MAKER 4715 — L3 landing report (r16 units 23–25, #56–#64). PR #308 is open, unmerged.

## Summary
- **Pull request:** L3 is pushed and open as https://github.com/librationhq/platform/pull/308.
  - Branch: `claude/land-l3-r16-units-23-25-2026-09-30`, pushed sha `779af58f48c1a4e877e835f5e13aab569a1a99f9`.
  - Base: `main` = `a53fc6a8c467dd510fa77d1684bdf1631350be12`.
- **What it carries:** nine cherry-picked commits (#56–#64) and one records commit. The records commit holds:
  - 24 evidence copies;
  - register entries 15 and 16, plus a note on unit 25;
  - one line in `session/HANDOFF_LOG.md`.
- **Ruling 123 does not apply.** No bound file is changed. The message says so, and gives the evidence.
- **PR body:** it is the commit message minus the subject line and minus the trailer paragraph, byte for byte. Its equality was checked by script before and after `gh pr create`.
- **Checks:** I read them once, at 11:06:54 IST, and all were still running. I did not wait for CI and I did not merge.

## Basis
- **The pins** (`git -C "<W2>" fetch origin`):
  - `origin/main` = `a53fc6a8c467dd510fa77d1684bdf1631350be12`, read again before the push, unchanged.
  - Open pull requests before creating: `0`.
  - `main`'s push CI on `a53fc6a8` (read at 10:58:36 IST):
    - `success-condition (the oracle) | completed/success | 2026-09-30T05:15:54Z`
    - shards 1–6 `completed/success`
    - `console witnesses (vitest) | completed/success`
    - `AI code review (advisory) | completed/skipped`
- **C pin:** `4aa97d7cc300493c0707e68c3a91ef2ff55b05d7`.
  - It is an ancestor of `origin/claude/checkpoint-continuation-20260923` (exit 0).
  - The remote has since moved to `2cabf7ab`, which adds only `makers/ride-back-BUILD-MAKER-4718/` files. None of my 24 sources, the inventory or `scripts/copy-report.py` changed.
  - The inventory at the pin is byte-equal to my saved copy (cmp=0).
  - `scripts/copy-report.py` at the pin is blob `88cc30ac`, the same blob as my saved copy.
  - The root-level `exchange/session-prepared-2026-09-25/copy-report.py` is an older blob, `41b91feb`. It was not used.
- **The brief checked against the bytes:**
  - Nine commits; `git diff --stat 66325fbb 25b48aef` gives `10 files changed, 2359 insertions(+), 3 deletions(-)`.
  - The `web/` tree is `b9aab38bbb70aa6e1f5fe8bee01634a9e8ce5183` at `25b48aef`, at `a53fc6a8` and at HEAD.
  - The closure's `finished` is `2026-09-28T11:34:54.201237+00:00`, matching the brief's `11:34:54Z`.
  - Ruling 28 is at lines 69–71 of `exchange/STANDING_AUTHORITY.md` at main.
  - Every fact in the brief checked true. The one gap is in its backup list — see the first departure below.
- **Ruling 123 answer:**
  - `git diff --name-only 66325fbb 25b48aef` names 10 paths.
  - Intersection with the fourteen files `tools/stranger_sources.json` binds, plus that file: `[]`.
  - `check_source()` passes, with 14 files bound.

## The carry
- **Backup refs, pushed before the cut** (remote-tracking reflogs, "update by push", IST):

| Branch | Tip | Pushed | Covers |
|---|---|---|---|
| `codex/stranger-stage2-cure-4650` | `b9a4a9ef` | 10:53:58 | signed tip |
| `codex/stranger-namespace-cure-4651` | `452bc9c7` | 10:54:01 | signed tip; contains `3c87ab30` |
| `codex/delivery-receipt-recovery-4650` | `2e140b58` | 10:54:03 | signed tip; contains `91b29587`, `fab50cd5` |
| `codex/stranger-stage2-synthetic-4650` | `b0208d8b` | 10:54:05 | refused form; contains `73717c11` |
| `codex/stranger-namespace-4651` | `24438a0f` | 10:54:08 | refused form |
| `codex/delivery-receipt-matrix-4650` | `e676fb82` | 10:54:10 | refused predecessor; my departure, see below |

  - `ls-remote` confirms all six.
  - Scan of each branch's added lines against `origin/main`: `pii_flagged=0 account_name_hits=0`, no walled path.
- **Branch timeline** (the branch's reflog): created from `a53fc6a8` at 10:53:24 IST; cherry-picks at 10:54:24 IST, after all six pushes.
- **The cherry-pick:** `git cherry-pick -x 66325fbb..25b48aef` exited 0 with no conflict.
- **Carried commits and their stack shas:** `bac4b6aa`←`1660fed4`, `9fb8e210`←`79a99d61`, `5669ea04`←`d2dfc6a9`, `b260580d`←`9b4f87e2`, `d1c24487`←`322398a8`, `132b9353`←`af52ef60`, `cab69f59`←`14e09f56`, `843eaaca`←`9cbbda78`, `d5093afc`←`25b48aef`.
  - Each carried commit has two `-x` lines: the stack's own line names the original, and the new last line names the stack sha.
  - `rev-list --count origin/main..HEAD` = `9` before the records commit.
  - Patch-ids: 9 of 9 `EQ`.
- **Checks on the carried product:**
  - Invariant against `25b48aef` (excluding exchange/, evidence/ and the handoff log): `invariant exit=0`.
  - `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
  - `check_source()` returned its dict, with 14 files bound.
- **The map is stale at the carried #56–#58, and current from #59.** At those three commits the map header reads 150/142 while the tree has 151/143. This is the R10 composition door's own finding, and it is quoted and disclosed in the message.

## The records commit
- **24 evidence copies**, made by `S/4715/copy_l3.py`. Each source was first checked byte-equal to C's blob at the pin, then passed through `copy-report.py` (88cc30ac).
  - Every copy reports 0 redactions and 0 transforms, and is byte-equal to its source.
  - 16 of the 24 already carry a first-line "Landed copy" disclosure; 8 carry none.
  - Where they go:
    - `evidence/doors/stranger-stage2-2026-09-30/`: `DOOR-4645-refused.md`, `BYPASS-HAND-refused.md`, `DOOR-4645.md`, `BYPASS-HAND.md`.
    - `evidence/makers/stranger-stage2-2026-09-30/`: `MAKER-4650.md`, `MAKER-4650-cure.md`.
    - `evidence/doors/stranger-namespace-2026-09-30/`: those same four names, plus `DOOR-4645-controller-refused.md`, `BYPASS-HAND-controller-refused.md`, `DOOR-4645-controller.md`, `BYPASS-HAND-controller.md`, `BYPASS-4651-launch-custody.md`, `DOOR-4645-runtime-evidence.md`.
    - `evidence/makers/stranger-namespace-2026-09-30/`: `MAKER-4651.md`, `MAKER-4651-cure.md`, `MAKER-4651-controller-cure.md`.
    - `evidence/doors/delivery-receipt-recovery-2026-09-30/DOOR-4645.md`.
    - `evidence/makers/delivery-receipt-recovery-2026-09-30/`: `MAKER-4650.md`, `MAKER-4650-matrix-held.md`.
    - `evidence/doors/r16-part3-2026-09-30/`: `R10-COMPOSITION-DOOR-4645.md`, `R10-RUNTIME-EVIDENCE-DOOR-4645.md`.
- **Hold-close marker scan over all sources:** the only hits are negations ("no … vault", "sealed-lane … holds remain") and the oracle's waiver citation. No hold-close content.
- **Log line appended** (clock read 11:00 IST): `## 2026-09-30 11:00 IST — landing: r16 units 23–25 (#56–#64 of codex/governed-handoff-root-r3); fifteen unit door reports (refused forms, cures and bypasses) and the R10 composition and runtime-evidence doors under evidence/, with seven maker accounts; register entries 15–16; no ledger row moves — cut from main a53fc6a8c467dd510fa77d1684bdf1631350be12`
- **Byte-prefixes:** `register prefix cmp=0`, `log prefix cmp=0`.
- **Every changed file** (numstat, lines, sha256 first 16 hex):
  - `ARCHITECTURE_MAP.md` +5 −1, 1521L, `f710ae2f7bb9b496`
  - `packages/spine/notify/send.py` +19 −2, 1775L, `02b3b637afced720`
  - `packages/spine/tests/delivery_receipt_model.py` +53, 53L, `5dc37bce25f19c40`
  - `packages/spine/tests/test_delivery_receipt_matrix.py` +498, 498L, `c464b9f85688558b`
  - `packages/spine/tests/test_stranger_ceremony.py` +338, 338L, `a97a8145fb792bb3`
  - `packages/spine/tests/test_stranger_namespace.py` +293, 293L, `dc4a94997fb8b6e8`
  - `tools/STRANGER_NAMESPACE.md` +223, 223L, `7934959c435e18d5`
  - `tools/STRANGER_STAGE2.md` +140, 140L, `4297b6b2beda058c`
  - `tools/stranger_ceremony.py` +333, 333L, `62839f76cd3470a6`
  - `tools/stranger_namespace.py` +457, 457L, `8f7bc96c1b092dfa` (the digest the doors pin)
  - `exchange/CHECKER_CHANGES.md` +25, 306L, `5930d18b0cf687f3`
  - `session/HANDOFF_LOG.md` +2, 1528L, `69c9a4090b92838d`
  - The evidence copies, all +N −0:
    - `doors/delivery…/DOOR-4645.md` 114L `0b5d510e0da4d758`
    - `R10-COMPOSITION-DOOR-4645.md` 106L `aa8d98c38d5a820d`
    - `R10-RUNTIME-EVIDENCE-DOOR-4645.md` 95L `dc9473adf404ffd4`
    - `ns/BYPASS-4651-launch-custody.md` 56L `801ef3ae9f625c34`
    - `ns/BYPASS-HAND-controller-refused.md` 13L `a498a4f663d6d0c9`
    - `ns/BYPASS-HAND-controller.md` 17L `c10922574b0f2024`
    - `ns/BYPASS-HAND-refused.md` 13L `56889626ca53ca5c`
    - `ns/BYPASS-HAND.md` 19L `ebaecdc4b69d1255`
    - `ns/DOOR-4645-controller-refused.md` 91L `22bbea84393bc95e`
    - `ns/DOOR-4645-controller.md` 93L `42bf4f0c462be1f6`
    - `ns/DOOR-4645-refused.md` 74L `198a447d1d08e947`
    - `ns/DOOR-4645-runtime-evidence.md` 111L `026d9c6cac58246f`
    - `ns/DOOR-4645.md` 79L `9b178dea1909e188`
    - `s2/BYPASS-HAND-refused.md` 13L `41b01d5b5c0a818c`
    - `s2/BYPASS-HAND.md` 13L `9dded18cea07138f`
    - `s2/DOOR-4645-refused.md` 56L `c0d69fc1d21e863a`
    - `s2/DOOR-4645.md` 68L `7bdcc1ba9a6d3f93`
    - `makers/delivery…/MAKER-4650-matrix-held.md` 81L `b0afed0e78a707ab`
    - `makers/delivery…/MAKER-4650.md` 93L `7be38548b084d3a4`
    - `makers/ns/MAKER-4651-controller-cure.md` 48L `f2659ecd7328001c`
    - `makers/ns/MAKER-4651-cure.md` 63L `8dc5d7d2ac5e9b71`
    - `makers/ns/MAKER-4651.md` 47L `12644a3b3b523d68`
    - `makers/s2/MAKER-4650-cure.md` 42L `7fbaf3a8a78713d8`
    - `makers/s2/MAKER-4650.md` 56L `217c6f913f78ef94`

## The register entry (verbatim, appended to exchange/CHECKER_CHANGES.md)

## 15 · 2026-09-30 — a new instrument: the finite synthetic stranger ceremony, simulated Stage2 bookkeeping that refuses every real run (L3 #56–#58; rulings 64 and 89)

- **What changed:** new files, and the regenerated map. The instrument `tools/stranger_ceremony.py` (333 lines at this landing's product head), its account `tools/STRANGER_STAGE2.md` (140 lines) and the witness module `packages/spine/tests/test_stranger_ceremony.py` (338 lines; 14 `def test_` at the head), which the oracle's `spine-statespec` shards sweep by their `test*.py` glob. The only existing file #56–#58 change is `ARCHITECTURE_MAP.md` (+1, at #56), regenerated. Over #56–#58 as carried: 4 paths, +812 −0 by numstat; #57 removes one trailing blank line of #56's test module. None of the fourteen files `tools/stranger_sources.json` binds, and not that file, is changed, so ruling 123 does not apply.
- **What it does (the maker's words):** "Production `run --output <new-file>` creates an exclusive incomplete report and returns2 with **unsupported resource backend** and zero attempted stages." and "`model_valid` means only consistent simulated bookkeeping."
- **Why (#56's commit message):** "Add a non-executable finite Stage2 plan and digest-bound simulated bookkeeping validation for ordered stages, canonical ledger dispositions, fictional resource observations and frozen payload/separate copy receipts."
- **Commits:** maker 4650 (Codex); three picks: `73717c11` → #56, `b0208d8b` → #57 (the refused first form's tip), `b9a4a9ef` → #58 (the cure). Backup refs `codex/stranger-stage2-synthetic-4650` (`b0208d8b`) and `codex/stranger-stage2-cure-4650` (`b9a4a9ef`), both pushed at this landing. Each landed commit is found on `main` by its `cherry picked from commit` lines, which name the original and the stack commit.
- **The doors:** ordinary door 4645 on the first form: "REFUSED for the bounded simulated-bookkeeping contract at b0208d8bd7ca400d7a0b82512598effb931a0d4f." — "The exact-index and Stage1-false checks accept wrong JSON types." and "the advertised symlink restriction does not include the caller-supplied payload-root anchor, and the operational redaction label is not a verified transform." — `evidence/doors/stranger-stage2-2026-09-30/DOOR-4645-refused.md`; on the cure: "SAFE for the bounded finite synthetic bookkeeping cure at b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d only." and "Original b020 remains historically REFUSED, never retroactively SAFE." — `…/DOOR-4645.md`, which says of itself "I am the same independent nonbuilder ordinary checker". The root's bypass on the first form: "REFUSED for the advertised exact simulated model predicate. This root reviewer built no candidate source" — `…/BYPASS-HAND-refused.md`; on the cure: "SAFE for the corrected finite synthetic predicate at b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d, subject to the explicit limits below and separate ordinary review/admission." and "Root built none of this candidate and made no source correction." — `…/BYPASS-HAND.md`. The maker's accounts: `evidence/makers/stranger-stage2-2026-09-30/MAKER-4650.md` and `MAKER-4650-cure.md`.
- **Disclosed ceilings (the doors' words, not re-derived here):** door 4645: "This signature does not qualify a resource backend, actual redaction/privacy, retained original evidence, Stage2 ceremony, all capabilities, readiness, an integration gate or a landing." and "All five real measurement/absence/closure/ceremony/readiness outputs remain false; production run still refuses unsupported backend before acquisition." The root's bypass: "No real backend, runtime measurement, resource closure, redaction authenticity, M5 completion or readiness is signed."
- **Revert:** `git revert` of the landed #58, #57, #56, newest first; then `python3 tools/archmap.py > ARCHITECTURE_MAP.md` if the map differs from regeneration. Door 4645 on the first form's draft: "Its bounded source undo—additively removing the three new files and regenerating the map with the unchanged generator while preserving evidence/history—is coherent." Reverting #58 alone restores the refused form; the cure's maker: "Reversing this cure restores the documented refused predicate and must not be labelled safe." No reversal has been run.
- **Digest:** the next digest after the landing.

## 16 · 2026-09-30 — a new instrument: the bounded PID-namespace toy supervisor and record validator, source only (L3 #59–#61; rulings 64 and 89)

- **What changed:** new files, and the regenerated map. The instrument `tools/stranger_namespace.py` (457 lines at this landing's product head; its sha256 there begins `8f7bc96c1b09`, the digest the doors below pin for it), its account `tools/STRANGER_NAMESPACE.md` (223 lines) and the witness module `packages/spine/tests/test_stranger_namespace.py` (293 lines; 14 `def test_` at the head), which the `spine-statespec` shards sweep. The only existing file #59–#61 change is `ARCHITECTURE_MAP.md` (+2 −1, at #59), regenerated. Over #59–#61 as carried: 4 paths, +975 −1 by numstat. No bound file changes, so ruling 123 does not apply.
- **What it does (the maker's words):** "The tool is a finite stdlib toy supervisor plus strict public record validator, not a generic executor or Docker adapter." and "`validate-records` returns only bounded_record_consistent:true, runtime_qualified:false, ceremony_complete:false."
- **Why (#59's commit message):** "Add a stdlib Linux PID1 toy supervisor, strict record-consistency validator, new pure semantic controls and a bounded future qualification plan."
- **Commits:** maker 4651 (Codex); three picks: `24438a0f` → #59 (the refused first form), `3c87ab30` → #60 (the cure's first commit; its maker: "The intermediate commit was explicitly reported as not final after the helper gap was found."), `452bc9c7` → #61 (the cure's final commit). Backup refs `codex/stranger-namespace-4651` (`24438a0f`) and `codex/stranger-namespace-cure-4651` (`452bc9c7`, which contains `3c87ab30`), both pushed at this landing.
- **The doors on the landed bytes:** ordinary door 4645 on the first form: "REFUSED as an exact finite record validator at frozen 24438a0fbbb0a73fbee6b84e607e085f858b1b65." — "A start event accepts boolean or floating-point supervisor identity fields through value equality, despite the outer binding's strict integer validation." — `evidence/doors/stranger-namespace-2026-09-30/DOOR-4645-refused.md`; on the cure: "Bounded SAFE at frozen 452bc9c79443b44a71e70373ec014683884e6b08 for the strict start-identity cure, finite held-record protocol and reviewed source design." and "This is the same ordinary nonbuilder's additive recheck, not a replacement signature on the original candidate." — `…/DOOR-4645.md`. The root's bypass on the first form: "REFUSED for exact process-identity typing at source24438a0fbbb0a73fbee6b84e607e085f858b1b65" and "No candidate source was made or corrected by this reviewer." — `…/BYPASS-HAND-refused.md`; on the cure: "SAFE only for this bounded source/pure predicate review" and "I built none of the candidate tool, its tests or documentation." — `…/BYPASS-HAND.md`. The maker's accounts: `evidence/makers/stranger-namespace-2026-09-30/MAKER-4651.md` and `MAKER-4651-cure.md`.
- **Carried, not landed — the qualification controller, its launcher and their one run.** Each report below names the landed supervisor `452bc9c7` as its target; the controller and the launcher themselves are scratch files that are not in this landing (the controller's cure maker: "No git commit was made: this is scratch-only source, with no tracked source permission implied."). Door 4645: "REFUSED for runtime release as written." — `…/DOOR-4645-controller-refused.md`; then "PR60 r2: SAFE for the four source predicate corrections and their integration in the finite proposed controller." and "PR61 fixed launcher: SAFE for the separately requested ordinary source-only outer-custody check." — `…/DOOR-4645-controller.md`. The root: "REFUSED for a bounded source/evidence correction before any runtime release." — `…/BYPASS-HAND-controller-refused.md`; then "Bounded SAFE for the four source predicate corrections only" — `…/BYPASS-HAND-controller.md`. Bypass 4651, on the root-authored launcher: "Bounded source SAFE for this fixed outer recorder; no runtime release or qualification." — `…/BYPASS-4651-launch-custody.md`; it says of the controller "I authored controller46ae and therefore do not provide an ordinary/bypass signature on that controller here." Door 4645 on the run's retained evidence: "SAFE as evidence of the six concrete PR61 normal/loss experiments and their recorded owned-container closure, within the exact reviewed toy profile." — `…/DOOR-4645-runtime-evidence.md`. The controller's cure maker account: `evidence/makers/stranger-namespace-2026-09-30/MAKER-4651-controller-cure.md`.
- **Disclosed ceilings (the doors' words, not re-derived here):** door 4645 on the cure: "No actual namespace/runtime qualification, Stage2 backend, full M5 completion or admission follows." and "The standalone ready helper validates shape and correlation, not the prefix's event semantics or leader chronology." The root on the cure: "Runtime qualification and ceremony completion remain false." The runtime-evidence door: "`runtime_qualified` and `ceremony_complete` remain false. These results do not complete a backend, Stage2, M5, a real workload or hostile-history authentication."
- **Revert:** `git revert` of the landed #61, #60, #59, newest first; then `python3 tools/archmap.py > ARCHITECTURE_MAP.md` if the map differs from regeneration. The cure's maker: "Reverting returns to a known refused base, never a qualified backend. No runtime cleanup can be inferred from source reversal." No reversal has been run.
- **Digest:** the next digest after the landing.

*Note, same landing: the delivery-receipt recovery unit (L3 #62–#64; ordinary door 4645: "SAFE for the bounded PR59 local candidate at `2e140b58cd1e5432bf1260c780740799262f2356`; no blocking source finding in the reviewed scope.") changes `packages/spine/notify/send.py` (+19 −2) and adds a witness module (`packages/spine/tests/test_delivery_receipt_matrix.py`, 13 `def test_`) and its model (`packages/spine/tests/delivery_receipt_model.py`), and is NOT entered as a checker change. No bypass report exists for it; door 4645: "All 164 existing spine test paths, all 126 migrations, and all 14 Stage1 source bindings remain byte-identical." Its maker: "Existing enforcing instruments were not altered."; the maker's register text for the new witness is a "Draft for parent's instrument register, not enacted", and it is not enacted here. If the landing door reads it otherwise, it says so.*

## Checks (each command, with its result line verbatim)
- **Quote check** (`S/4715/quotecheck_l3.py`: every double-quoted span must be a byte substring of the 24 sources, the R10 oracle log and closure, the carried commits' messages, or main's `STANDING_AUTHORITY.md` with its lines joined):
  - Register entries: `quotes=47 found=47 missing=0`.
  - Message: `quotes=43 found=43 missing=0`. Three self-referential strings were supplied as extra corpus: "Merged by --rebase", "update by push" and "console witnesses (vitest)".
- **Carry:**
  - `invariant exit=0` (twice: after the carry, and before the push).
  - `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (twice).
  - Patch-ids: 9 of 9 `EQ`.
- **Numstat:** `10 paths +2359 -3` (`8 A`, `2 M`). Walled paths: `0`. Sealed paths: `sealed entries 12 touched []`.
- **Manifest** (`S/4715/manifest_l3.py`, slice `[22:25]`, MAKER_BASE `66325fbb`):
  - `files=10 identical=9 main=0 multi=0 generated=1 unexplained=0 sum=10`
  - `picks=9 carried=9 unmapped_picks=[]`
  - `per-commit hunk mismatches outside the map: 0 []`
- **Person-data:**
  - Over the 24 copies and the 27 appended lines: `copies flagged: 0 | appended lines: 27 flagged: 0`.
  - Account-name hits: `0`.
- **Tests:**
  - Command: `SPINE_TEST_WORKER=4715 python3 -B -c '…runpy…' packages.spine.tests.test_fictional_register packages.spine.tests.test_pii` gave `Ran 27 tests in 26.029s` and `OK`.
  - No container was started. `docker ps -a --filter name=4715` counted `0` before and after.
- **`check_landing`**, first form (commit `31d0a760`, tree `cbcd051d`): `check_landing exit=0`, `check_landing: ✓ all five checks clean`, `check_landing: base origin/main  head HEAD  10 commit(s)  36 path(s)`, `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`, `• person-data: ✓ clean over 3847 added line(s) in 36 file(s) …`.
- **Amend:** tree before `cbcd051dd72252128be5b6ede153faf5e86a3a0b`, after the same. `object message == final: True 17147 17147`.
- **`check_landing` final:** `check_landing final exit=0`. Pre-push, gated: `check_landing prepush exit=0`.
- **Push:** `* [new branch] claude/land-l3-r16-units-23-25-2026-09-30 -> claude/land-l3-r16-units-23-25-2026-09-30`, `push exit=0` (11:05:36–11:05:40 IST). `ls-remote`: `779af58f48c1a4e877e835f5e13aab569a1a99f9 refs/heads/claude/land-l3-r16-units-23-25-2026-09-30`.
- **Body check before `gh pr create`** (`S/4715/pr_body_l3.py`):
  - `subject == title: 'land: r16 units 23–25 — the finite synthetic ceremony, the namespace qualification source and the delivery-receipt recovery (rulings 89, 122)'`
  - `body bytes 16519; stored message bytes 17147 = subject 145 + 2 + body 16519 + 1 + trailers 480`
  - `trailer paragraph == git interpret-trailers --parse: True; subject + blank + body + blank + trailers == commit object message: True`
- **After creation:** `open before: 0`; created `https://github.com/librationhq/platform/pull/308` at 11:06:40 IST. From the API: `stored body == built body: True 16463 16463`, `stored title == subject: True`, head `779af58f…`, base `main a53fc6a8`, state `open`.
- **The checks, read once** (11:06:54 IST):
  - `the door (libration-door) | in_progress/null`
  - `the deterministic checker | in_progress/null`
  - `console witnesses (vitest) | in_progress/null`
  - shards 2, 3, 6 `in_progress/null`; shards 1, 4, 5 `queued/null`
  - `{"mergeStateStatus":"BLOCKED","mergeable":"MERGEABLE","reviews":[]}`

## The message and the body (verbatim)
- **Title** = the subject.
- **Body** = the message below with its first line and the blank line after it removed, and with the blank line and the trailer paragraph at the end removed. It ends with "…gated on that exit status.\n".
- **No attribution line:** the body carries no merge-conditions block, no test line and no "Generated with Claude Code" line. The harness's attribution reminder yields to the founder's §4.7 (4) ceremony, per the brief.
- **Body shape:** it matches merged #307's stored shape (length 12391 = its message body + 1 newline).

```
land: r16 units 23–25 — the finite synthetic ceremony, the namespace qualification source and the delivery-receipt recovery (rulings 89, 122)

L3 of the product candidate (ruling 122: the candidate lands on green under ruling 89, in dependency order; investigator 4705's landing plan as door 4708's cures amended it, PR-149 and PR-154). Commits #56 to #64 of codex/governed-handoff-root-r3 (#n counted over git rev-list --reverse ac26388c..25b48aef, 64 commits) are cherry-picked with -x onto main at a53fc6a8: 9 commits, no conflict; each carried commit's last `cherry picked from commit` line names its stack sha, and the line before it the maker's original, which the stack commit already carried; the stack commits 1660fed4 to 25b48aef are on origin/codex/governed-handoff-root-r3, and the carried copies are on this landing branch only; each carried commit's `git patch-id --stable` equals its stack commit's. The landed product tree is the cut 25b48aef's exactly outside exchange/, evidence/ and session/HANDOFF_LOG.md (git diff --quiet 25b48aef HEAD with those three excluded: exit 0). 10 product paths (git diff --name-only origin/main..HEAD before this commit: 1 product source, packages/spine/notify/send.py; 3 new test modules and 1 new model module under packages/spine/tests/; 4 new tools/ files; and the derived map; 8 added, 2 modified; +2359 −3 by numstat); no sealed path, no walled path; tools/archmap.py --check exit 0 at this landing's head; tools/stranger.py's check_source() PASS, 14 files bound. The map at the carried #56–#58 is stale and is regenerated at #59, as the R10 composition door found on the stack: "The first three integration commits (`1660fed`, `79a99d6`, `d2dfc6a`) include the new `test_stranger_ceremony.py` entry but retain the old header of **150 direct Python files / 142 `test*.py` files**, against an actual **151 / 143** census."; the carried copies of those three commits read the same 150/142 against the same 151/143 in their own trees. Ruling 123 does not apply: git diff --name-only 66325fbb 25b48aef (L2's cut to this one) names 10 paths, none of them one of the fourteen files tools/stranger_sources.json binds, nor that file; the R10 composition door: "All **164 incumbent paths under `packages/spine/tests/`**, all **126 migrations**, and the source-binding contract `tools/stranger_sources.json` retain exact R9 blobs."

The three units of exchange/session-prepared-2026-09-25/local-integration-inventory-r16.json (units 23, 24 and 25; the records branch claude/checkpoint-continuation-20260923, read at 4aa97d7c), each review in its report's own words. bounded_synthetic_ceremony_cure, #56–#58 (the originals 73717c11, b0208d8b and b9a4a9ef; #58 carries the signed b9a4a9ef): maker 4650; ordinary door 4645 refused the first form, "REFUSED for the bounded simulated-bookkeeping contract at b0208d8bd7ca400d7a0b82512598effb931a0d4f.", "This is an independent nonbuilder source/synthetic review"; the root's bypass refused it, "REFUSED for the advertised exact simulated model predicate. This root reviewer built no candidate source"; on the cure, door 4645: "SAFE for the bounded finite synthetic bookkeeping cure at b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d only.", "I am the same independent nonbuilder ordinary checker", "This signature does not qualify a resource backend, actual redaction/privacy, retained original evidence, Stage2 ceremony, all capabilities, readiness, an integration gate or a landing."; the root's bypass: "SAFE for the corrected finite synthetic predicate at b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d, subject to the explicit limits below and separate ordinary review/admission. No real backend, runtime measurement, resource closure, redaction authenticity, M5 completion or readiness is signed. Root built none of this candidate and made no source correction." bounded_namespace_source_cure, #59–#61 (the originals 24438a0f, 3c87ab30 and 452bc9c7; #61 carries the signed 452bc9c7): maker 4651; ordinary door 4645 refused the first form, "REFUSED as an exact finite record validator at frozen 24438a0fbbb0a73fbee6b84e607e085f858b1b65.", "I am the independent nonbuilder, T2/proof-truth reviewer, report-only."; the root's bypass refused it, "REFUSED for exact process-identity typing at source24438a0fbbb0a73fbee6b84e607e085f858b1b65", "No candidate source was made or corrected by this reviewer."; on the cure, door 4645: "Bounded SAFE at frozen 452bc9c79443b44a71e70373ec014683884e6b08 for the strict start-identity cure, finite held-record protocol and reviewed source design. No actual namespace/runtime qualification, Stage2 backend, full M5 completion or admission follows."; the root's bypass: "SAFE only for this bounded source/pure predicate review", "I built none of the candidate tool, its tests or documentation.", "Runtime qualification and ceremony completion remain false." The qualification controller and its launcher are scratch files and are not in this landing — the controller's cure maker: "No git commit was made: this is scratch-only source, with no tracked source permission implied." Their reviews are carried because each names the landed supervisor 452bc9c7 as its target; none signs a byte of this landing: door 4645, "REFUSED for runtime release as written.", then "PR60 r2: SAFE for the four source predicate corrections and their integration in the finite proposed controller." and "PR61 fixed launcher: SAFE for the separately requested ordinary source-only outer-custody check."; the root, "REFUSED for a bounded source/evidence correction before any runtime release.", then "Bounded SAFE for the four source predicate corrections only"; bypass 4651, on the root-authored launcher, "Bounded source SAFE for this fixed outer recorder; no runtime release or qualification."; and door 4645 on the one run's retained evidence, "SAFE as evidence of the six concrete PR61 normal/loss experiments and their recorded owned-container closure, within the exact reviewed toy profile.", "`runtime_qualified` and `ceremony_complete` remain false. These results do not complete a backend, Stage2, M5, a real workload or hostile-history authentication." Nothing in this landing is a runtime release or a namespace qualification. delivery_receipt_recovery, #62–#64 (the originals 91b29587, fab50cd5 and 2e140b58; #64 carries the signed 2e140b58): maker 4650; ordinary door 4645, "SAFE for the bounded PR59 local candidate at `2e140b58cd1e5432bf1260c780740799262f2356`; no blocking source finding in the reviewed scope.", "Checker: door4645, nonbuilder", "This signature is neither a landing nor a capability/ledger/register admission. It is not full AC3, a full oracle, Stage1 replay, real delivery, provider authentication, external anchoring, whole-request atomicity, or automatic recovery without another receipt invocation."; #63 is the isolated red's control, whose send.py door 4645 says was "installed send.py byte-identical to refused `e676fb82bc8238feb1aa0bac975b8d278de42829`"; that refused candidate is not carried, and its maker's account is (MAKER-4650-matrix-held.md). The R10 composition door 4645 signed this landing's cut exactly: "bounded SAFE for the final local source composition only", "at `25b48aef2bdf9ff39e5f97ef9dab211c354ff136`, tree `15bb061cb1a7ac63765df02cffec658fdf252f5b`.", "I built none of this integration."; it is also L1's #41's maker and says so: "My earlier accessibility-matrix maker role supplies no substantive signature for that inherited unit". Units 23 and 24 each have two reviewers that built none of them, door 4645 and the root, each saying so in its own words above; unit 25 has one unit reviewer, door 4645, which also signed the R10 composition and the R10 runtime evidence; no bypass report for unit 25 is in the records.

Evidence, 24 new files, copied from the records branch at 4aa97d7c through copy-report.py (the same blob, 88cc30ac, as exchange/session-prepared-2026-09-25/scripts/copy-report.py there), each source first checked byte-equal to that branch's blob: evidence/doors/stranger-stage2-2026-09-30/ DOOR-4645-refused.md, BYPASS-HAND-refused.md, DOOR-4645.md and BYPASS-HAND.md, and evidence/makers/stranger-stage2-2026-09-30/ MAKER-4650.md and MAKER-4650-cure.md; evidence/doors/stranger-namespace-2026-09-30/ the same four names for the supervisor, then DOOR-4645-controller-refused.md, BYPASS-HAND-controller-refused.md, DOOR-4645-controller.md, BYPASS-HAND-controller.md, BYPASS-4651-launch-custody.md and DOOR-4645-runtime-evidence.md, and evidence/makers/stranger-namespace-2026-09-30/ MAKER-4651.md, MAKER-4651-cure.md and MAKER-4651-controller-cure.md; evidence/doors/delivery-receipt-recovery-2026-09-30/DOOR-4645.md, and evidence/makers/delivery-receipt-recovery-2026-09-30/ MAKER-4650.md and MAKER-4650-matrix-held.md; and evidence/doors/r16-part3-2026-09-30/ R10-COMPOSITION-DOOR-4645.md and R10-RUNTIME-EVIDENCE-DOOR-4645.md. copy-report.py redacted nothing in them; all 24 are byte-equal to their sources: 16 of the 24 sources carry a first-line disclosure of an earlier redaction, kept unchanged, and the other 8 are unredacted, for which copy-report.py writes none. None carries a `<64 hex digits>  <path>` line, so none is transformed. The repository's person-data guard over every line of the 24 copies and of the appended text: 0 flagged.

The cut's recorded oracle: exchange/session-prepared-2026-09-25/reviewed-local-integration-r10-oracle.log reads "Exact source 25b48aef2bdf9ff39e5f97ef9dab211c354ff136" and "== RESULT: GREEN ✅ ==", with judgment-invariants and exit-drill WAIVED as on every run, and reviewed-local-integration-r10-closure.json reads oracle_exit 0, source_clean true, finished 2026-09-28T11:34:54.201237+00:00; it is the integrating Codex hand's record, and the R10 runtime-evidence door 4645 audited it: "bounded SAFE for the recorded exact-source oracle result, Stage1 evidence completeness, custody and observed-resource accounting described here.", "The original R10 oracle records GREEN with its two standing waivers; the fresh six-test Stage1 replay passes the unchanged original-byte validator." L3 changes no path under web/: the web/ tree is b9aab38b at the cut 25b48aef, at main's a53fc6a8 and at this landing's head. Vitest's evidence for that tree: "console witnesses (vitest)" read completed/success on main's push CI at a53fc6a8 (read by the raw API at 10:58 IST); this pull request's CI runs it again.

Register entries 15 and 16 are appended to exchange/CHECKER_CHANGES.md, main's bytes a byte-prefix: #56–#58's new instrument tools/stranger_ceremony.py and #59–#61's tools/stranger_namespace.py, each with its account, its witness module, the doors' own words on what it does not qualify, and its revert (ruling 64). #62–#64 changes no checker, gate, guard, workflow or tools/ file (its four paths: packages/spine/notify/send.py, a new witness module and its model, and the derived map), so it gets a note after entry 16 and no entry; its maker's register text is a "Draft for parent's instrument register, not enacted", and it is not enacted here. No ledger row moves: exchange/CAPABILITY_LEDGER.md is untouched. session/HANDOFF_LOG.md gains one entry line after a blank line.

The backup refs: the three signed tips and the three refused forms were on no remote ref; the local branches holding them were pushed from the product checkout's object store (their remote-tracking refs' reflogs, "update by push"): codex/stranger-stage2-cure-4650 (b9a4a9ef) at 10:53:58 IST, codex/stranger-namespace-cure-4651 (452bc9c7, which contains 3c87ab30) at 10:54:01, codex/delivery-receipt-recovery-4650 (2e140b58, which contains 91b29587 and fab50cd5) at 10:54:03, and the refused forms codex/stranger-stage2-synthetic-4650 (b0208d8b, which contains 73717c11) at 10:54:05, codex/stranger-namespace-4651 (24438a0f) at 10:54:08 and codex/delivery-receipt-matrix-4650 (e676fb82) at 10:54:10; this cut's branch was created from main at 10:53:24 IST and carried at 10:54:24 IST, after all six (the branch's reflog).

The carried commits keep their makers' trailers — each `Landing-Basis` there is the maker's own dated declaration at the time it was made (9 of 9 say `unattended`, 9 of 9 say pending, counted with git interpret-trailers --parse), and each carried commit's two `-x` lines name the maker's original and the candidate's sha; this landing's own basis and review are on this records commit. Merged by --rebase, as L1 and L2 were (L2's three commits stand one by one on main from afa45e80 to a53fc6a8), where exchange/THE_HANDOFF.md §4.6 and scripts/land.sh say --squash (PR-149 (5)), so that each carried commit keeps its own trailers and -x lines; the landed shas are assigned by the rebase merge. Two statements depend on how the merge is made, and both are disclosed: "Merged by --rebase" holds only if the live turn merges with --rebase (a --squash would fold away the -x lines); and §4.6 (3)'s letter reads a libration-door COMMENT as a refusal, while this landing's merge conditions (PR-157 (4), in exchange/PRESUMED_RULINGS.md on the records branch at 4f71ecb5) rest on ruling 89, in which the CI door is advisory, and on ruling 28 (rule 28 of exchange/STANDING_AUTHORITY.md, lines 69–71 at main, line-wrapped there), under which "A checker that **cannot** judge is recorded as could-not-judge and does not block, provided the oracle is green and at least two checkers that built none of it signed." — that divergence is disclosed here as the --squash one is.

The doored bytes are the landed bytes, measured at the cut (git rev-parse <commit>:<path>, the blob id of each file the unit's commits touch, at the last picked commit touching it, the generated map excepted): identical for 9 of 9 compared files between the picked commits and this landing's head; 0 file(s) differ only by main's own movement in the file since the maker's base, and 0 file(s) only because several picked commits from separate branches touch the same file, the picked hunk lines (the + and − lines of git diff <commit>^ <commit> -- <path>) byte-identical to each maker's, compared per picked commit at the cut; 1 generated file(s) not compared — regenerated at the landing head and checked byte-equal by tools/archmap.py --check.
- `ARCHITECTURE_MAP.md` — a generated file: the blob at the maker commit `91b29587` is not compared; it is regenerated at the landing head and checked byte-equal by tools/archmap.py --check
- `packages/spine/notify/send.py` — blob `1b8860d44421` at the maker commit `2e140b58` (the last of the picked commits touching it), `1b8860d44421` at the landing head (identical)
- `packages/spine/tests/delivery_receipt_model.py` — blob `2e43365a34c7` at the maker commit `91b29587` (the last of the picked commits touching it), `2e43365a34c7` at the landing head (identical)
- `packages/spine/tests/test_delivery_receipt_matrix.py` — blob `bc4ff47a60b0` at the maker commit `91b29587` (the last of the picked commits touching it), `bc4ff47a60b0` at the landing head (identical)
- `packages/spine/tests/test_stranger_ceremony.py` — blob `212e97b41f58` at the maker commit `b9a4a9ef` (the last of the picked commits touching it), `212e97b41f58` at the landing head (identical)
- `packages/spine/tests/test_stranger_namespace.py` — blob `c85860473d18` at the maker commit `452bc9c7` (the last of the picked commits touching it), `c85860473d18` at the landing head (identical)
- `tools/STRANGER_NAMESPACE.md` — blob `a795d266ed74` at the maker commit `452bc9c7` (the last of the picked commits touching it), `a795d266ed74` at the landing head (identical)
- `tools/STRANGER_STAGE2.md` — blob `2ee55fd8b630` at the maker commit `b9a4a9ef` (the last of the picked commits touching it), `2ee55fd8b630` at the landing head (identical)
- `tools/stranger_ceremony.py` — blob `1a2dd6b464b2` at the maker commit `b9a4a9ef` (the last of the picked commits touching it), `1a2dd6b464b2` at the landing head (identical)
- `tools/stranger_namespace.py` — blob `5961f819b0a3` at the maker commit `452bc9c7` (the last of the picked commits touching it), `5961f819b0a3` at the landing head (identical)

The landing checker over this cut (evals/check_landing.py --base origin/main --head HEAD): check_landing: ✓ all five checks clean — exit 0 over the records commit as first made, whose tree is cbcd051dd72252128be5b6ede153faf5e86a3a0b, this commit's own tree (10 commits, 36 paths; 0 digest claims added, 0 checkable; person-data clean over 3847 added lines in 36 files); it ran again, exit 0, over the amended commit that carries this sentence, before the push, which was gated on that exit status.

Landing-Basis: founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)
Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
```

## What I did not do, and where I departed
1. **I pushed a sixth backup branch the brief did not list:** `codex/delivery-receipt-matrix-4650` (`e676fb82`), at 10:54:10 IST.
   - Door 4645 calls it "refused". The carried unit-25 matrix maker account names it too. Nothing else held it on the remote.
   - The brief listed only `b0208d8b` and `24438a0f` as refused forms. I read its intent ("so the refusals are retrievable") as covering this third one.
   - Your call whether it should stay.
2. **I carried all 13 unit-2 reports**, including the reviews of the scratch controller, the scratch launcher and the PR61 run.
   - The brief's rule was "carry every one that names a sha in the stack", and all 13 name `452bc9c7`.
   - The controller and launcher bytes are not in the stack. The controller cure maker says "No git commit was made: this is scratch-only source…". The message and entry 16 say these reviews sign no landed byte.
3. **Unit 25 gets a note, not register entry 17.** It has no bypass report in P; the only other file there is a root source-audit JSON, which I did not carry. Its maker says "Existing enforcing instruments were not altered." The note follows entry 13's precedent.
4. **Not carried from P:**
   - `stranger-stage2-PLAN-4651.md`, `stranger-stage2-REVIEW-4645.md`, `stranger-stage2-backend-INVESTIGATE-4651.md` and `delivery-matrix-INVESTIGATE-4650.md` (predecessors the brief did not name);
   - the root's probe scripts, observation files and audit JSONs, and all `-artifacts/` directories;
   - the R10 oracle log and closure JSON themselves. They are quoted in the message, as L2 did for R9.
5. **No attribution line in the PR body,** per the ceremony.
6. **Slips, disclosed:**
   - My first backup-push loop used `$b:refs`. zsh read that as a modifier, so every refspec failed ("does not match any") and nothing was pushed. I re-ran it with `${b}`.
   - A read-only loop hit the same class of error (`$c:ARCHITECTURE…`, the `:A` modifier) and was re-run with braces.
   - Two read-only commands began with `cd /;`. That is a `cd` in a command chain, an errors-ledger item. It was harmless, but it was a slip.
   - One redirect wrote `/tmp/claude-501/l3changed.txt`, outside `S/4715/`. I removed it at once; it held only the 10 changed path names.
   - I ran one `git fetch origin` in C. It printed nothing, and C's HEAD equalled its remote (`2cabf7ab`) before and after. C's worktree and branches were not touched.
   - An unquoted `=====` separator broke one read-only command, which I re-ran.
7. **No merge, no wait, no poll, no force-push, no push to main.** I touched no sealed file and did not edit W2 or C. I spawned no agents and did not run `cut-unit.sh`, the full oracle or `land.sh`.
8. **The L3 worktree is left in place,** clean at `779af58f`: `~/Work/.libration-platform-worktrees/land-l3-2026-09-30`.

## Could not verify
- **Unit 25's reviewer count, for your adjudication.** It has one unit reviewer that built none of it, door 4645. The same agent id also signed the R10 composition and runtime evidence. Ruling 28's proviso on a could-not-judge requires "at least two checkers that built none of it". The message states the count plainly and claims nothing beyond it. Whether the landing door 4716 supplies the second checker is your call.
- **The map at the carried #56–#58 is stale** (150/142 against 151/143). It is disclosed in the message but not cured: curing it would change doored bytes. `archmap --check` on those intermediate commits would fail; it passes at the head.
- **The R10 oracle, R10 replay and PR61 run were not re-run by me.** They are recorded evidence audited by door 4645.
- **Whether the CI door accepts this body shape.** The body is the message's body paragraphs plus one final newline. That matches the shape of merged #307, but I cannot know the door's verdict in advance.
- **CI outcome and the door's verdict on #308:** still running when read.

## Closure
- **Revert:**
  - Before merge: close #308 unmerged and leave the branch.
  - After a rebase merge: `git revert` the ten landed commits newest first (the records commit, then #64 … #56), then run `python3 tools/archmap.py --check` and regenerate the map if it differs. The six backup refs are additive; delete none.
- **Branch sha pushed:** `779af58f48c1a4e877e835f5e13aab569a1a99f9` (tip built on: `a53fc6a8c467dd510fa77d1684bdf1631350be12`).
- **Container:** `spine-intake-test-pg-4715` was never created. `docker ps -a --filter name=4715` counts `0`. No background work remains.
- **Scratch:** everything is under `S/4715/`: `copy_l3.py`, `register_entries_l3.md`, `quotecheck_l3.py`, `manifest_l3.py`/`manifest_l3.txt`, `l3-msg-first.txt`, `l3-msg-final.txt`, `l3-msg-committed.txt`, `pr_body_l3.py`, `l3-pr-body.md`, `l3-pr-title.txt`, `check_l3_first.txt`, `check_l3_final.txt`, `check_l3_prepush.txt`, `unittest_l3.txt`, `scan_branches_l3.py`, `l3-cp.log`, `copy_l3.log`.
