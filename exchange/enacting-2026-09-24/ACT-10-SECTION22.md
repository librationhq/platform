# ACT 10: THE §22 WORKFLOW SEAL, 2026-09-24, in your enacting commit (ruling 93)

*Prepared for the accountable hand by preparer 4433 under ruling 93. It carries a DRAFT and a
refusing applier (`apply_section22.py`). You read it, edit it in your own words, and commit
with your own authorship. The preparer changed no sealed byte in any real tree. The dry run
used throwaway overlays of `origin/main` at `555d21e4`, and every one has been removed
(preparer 4433's report to the hand has the transcript). Nothing in this file enacts
anything.*

## The final word

*Your step:* run `apply_section22.py` first, as step 0 of the README's sequence, on the
untouched branch. It applies the preparation of 2026-09-14 and then runs the seal tests and
the pin check. Read its three hunks and write the §18 row and the seal-history entry as you
would. The rest of the sequence is unchanged. *After the merge:* do the vault acts
listed below.

## What changes (three files; +45 −3 lines)

- **`.github/workflows/ai-code-gates.yml` (+12):** in the `gates` job (the six oracle
  shards), after the Python toolchain step, three comment lines and two steps:
  `actions/setup-node@v4` with Node `"22"` (npm cache keyed on `web/package-lock.json`),
  and `npm ci` with `working-directory: web`, which is the same install as
  `npm --prefix web ci`. The `web-tests` job already runs these two steps. Nothing else in
  the file moves. Block sha256 `8212386c…` becomes `694d3454…`.
- **`3_Engineering.md` (+17 −1):** §22's workflow block gains the same twelve lines, so the
  block and the file stay byte-identical, which the drift guard checks. The other four
  blocks do not move, and the Card stays byte-identical at `e6859954…`. In §18, the prior
  registry row is kept whole as a blockquote under a dated header line, and a new row
  carries the new seal and the five machine pairs.
- **`evals/check_pins.py` (+16 −2):** the workflow line of `CANON_SECTION22_MANIFEST`,
  `CANON_SECTION22_SHA256` (`631793ab…` becomes `ae2e290f…`), and one dated entry at the
  foot of the seal's history, above the closing law line. The applier compares the file's
  syntax tree and refuses if anything executable other than the two constants changed.

**What is reviewed bytes and what is my draft.** The applier first applies the reviewed
2026-09-14 hunks and checks that the result equals the reviewed candidate byte for byte
(`eb1a63a5…`, `83d41091…`, `694d3454…`). That covers the block, the workflow, the two
constants and the quoted old row. It then rewrites only the candidate's "PROPOSAL, NOT
ENACTED" wording (the §18 header line, the new row and the history entry) as a draft of your
enactment record. Committing "NOT ENACTED" in the act that enacts it would make the row
false, and the preparation's README said the final attribution would be written at
enactment. Every hash in the draft is computed by the tree's own `section22_manifest()`
when the script runs.

## Why

Ruling 70 enacted D10 v3. Ruling 92 has it land jointly with G-1, right after this commit.
The guard's copy extractor (`tools/console_strings.cjs` in the D10 candidate) reads the
console's TypeScript with the locked `web/` toolchain from inside the Python oracle. The
sealed workflow's shards have no Node step, so every shard fails on the guard until they
have one. The workflow is one of the five sealed §22 blocks. The block, the file and the seal
move together, by your hand, in one act (cliff 8; E4.2, E17.1, E19.7; ruling 20). Ruling 93
makes that act 10 of today's commit.

## The order, and why it composes

`apply_section22.py` (step 0) → step 1's check that the records are on `main` →
`apply_drafts.py` → your edits → `reseat_pins.py` and the final check → your commit.

- **Act 10 goes first** because its anchors are main's own bytes. On the untouched tree it
  reproduces exactly what the two doors read.
- **`apply_drafts.py` touches none of those anchors.** Its one `3_Engineering.md` edit is
  §22's bootstrap sentence, which sits outside every block. It allows exactly act 10's three
  files to differ from `origin/main`; the records land on `main` before the branch is cut,
  so no record file is copied into the commit.
- **`reseat_pins.py` goes last.** In `evals/check_pins.py` it moves only `VISION_SHA256` and
  `CONTRACT_SHA256`, by exact anchors, with the Vision's six other live sites, then records
  `check_pins.py`'s post-act sha256 in D-078. That binding covers the §22 constants only if
  act 10 came before it. After any later edit, run it again: it re-seats from the values in
  force and updates its own D-078 digests; with nothing changed it writes nothing.

## Your words: what to keep when you edit

- **The §18 row** must stay ONE line beginning `- **§22 executable manifest —`. It must carry
  exactly one `canonical-manifest sha256 **`…`**`, which is the seal in force, and the five
  `` `prefix…  path` `` pairs. No other text in the row may take that pair form. T9 reads
  exactly these. Leave the quoted old row as it is.
- **`check_pins.py`:** edit comments only. The two constants are the seal.
- **Quoting yourself:** any sentence attributed to you cites `exchange/RULINGS_2026-09-24.md`
  (ruling 1's rule, T8c).

## What you verify

- **Step 0 prints** `Ran 12 tests in …s · OK`, `• §22 seal: ✓ intact (5 blocks)`, five
  `drift: ✓` lines and `card: ✓ intact`. It then prints a table of every block hash, the
  seal and the Card beside `derivation.json`, each marked ✓. On any ✗ it refuses and prints
  the restore command.
- **Step 3's check** (`python3 evals/check_pins.py && python3 -m unittest
  packages.spine.tests.test_section22_seal`) shows every row ✓ and `Ran 12 tests … OK` on
  your final bytes.
- **`git diff --stat HEAD`** lists the twelve files in the README's step 3.

**The values after your commit, derived by the tree's own extractor (derivation.json):**

    CANON_SECTION22_MANIFEST =
    694d3454a53a1b88cf241ab4ff6d1b6ccfe7f05fa55b0fe5e535c9e04257054f  .github/workflows/ai-code-gates.yml
    9abdd5c78c2ed3c922f1e0ae25139e879c4ea0cbacdfc8fa626c0530ee86f9ac  .gitignore
    adb83571c3c7697d698f13c92eac6509acb750e383b12cc97d51ee69907d5d69  evals/run_evals.py
    581bd90c2f29225025e832c6612473fafcabf1fb7e5a25d59890d5078a7b2a89  evals/statespec_shards.py
    b80673ab1211c49c8b40583b134cecc18afc91f36d64655454880721b93a2fb8  loop.sh
    CANON_SECTION22_SHA256   = ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a
    Card (unchanged)         = e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a

`VISION_SHA256`, `CONTRACT_SHA256` and `check_pins.py`'s own sha256 come from your final
words and are not derived here.

## Your commit message

`COMMIT-MESSAGE-DRAFT.txt` does not yet carry act 10. In the editor, add ", the §22
toolchain seal" to the title, `93` to the Landing-Basis rulings, and this bullet:

    - .github/workflows/ai-code-gates.yml, 3_Engineering.md §22 and §18, evals/check_pins.py:
      the §22 workflow seal (ruling 93; rulings 70 and 92). The six oracle shards gain Node 22
      and npm ci in web/ for the D10 copy guard's extractor; CANON_SECTION22_SHA256 re-sealed
      631793ab… → ae2e290f… in the same act, and §18's row carries it. Mirrored to the vault
      master by my hand after this lands.

The D-078 block that `reseat_pins.py` appends names the contract, the covenant and the seven
Vision pin sites. Its
`check_pins.py` binding already covers the new seal. You may add a line naming the seal
yourself (optional).

## After the merge (yours)

1. Mirror the vault master's §18 row from the new traveler row by your hand (E4.1).
2. Update the master's template block for the workflow. The master holds templates, and a
   template is never proposed over a live gate, so whether it gains the Node step is your
   call.
3. Run `verify-pins.sh`, the vault's pin ceremony.
4. The witness office attests at its next run (ruling 82).

Then tell the hand the merge sha. G-1 and D10 land jointly right after it (ruling 92).

## The two reviews (2026-09-14; bounded, and they say so)

- `exchange/wording-enactment-2026-09-14/section22-preparation/independent-review-one.md`:
  "BOUNDED TECHNICAL/RECORD-FIDELITY DISPOSITION: APPROVE. ENACTMENT NOT REVIEWED."
- `exchange/wording-enactment-2026-09-14/section22-preparation/independent-review-two.md`:
  "SAFE — bounded mechanical proposal review"

Both read the supplement `379bd191…`, including its coupling to the D10 candidate
`3aa43154…`'s workflow hunk. Neither read the enactment wording drafted here. Your PR's one
review (ruling 89) reads the whole commit.

## What his PR's one door must cover

The preparation README's precondition 3
(`exchange/wording-enactment-2026-09-14/section22-preparation/README.md`, "Preconditions and
founder-reserved acts") asks for "E17.1's formal semantic review for the real arc", and says
the 12 tests and ordinary D10 mechanism reviews do not assert it; its precondition 2 says the
§22 change, materialized workflow, traveler registry, manifest and seal "must be reviewed and
enacted together". Neither 2026-09-14 review, nor the tests, nor either dry run is that
review. The door the hand dispatches on your PR (ruling 89's one review) is chartered to
cover each item below and to say in writing that it did:

1. **The exact whole-change diff and hashes:** the whole commit, with every block hash, the
   manifest and the seal recomputed from the PR's bytes by `section22_manifest()`.
2. **The applicable pre-change control text:** §22, §18's registry rows and E17.1 as they
   stand on `main` before the commit.
3. **The live guard scripts:** `evals/check_pins.py`, the drift and Card guards in
   `evals/run_evals.py`, and `test_section22_seal.py`, run on the PR's bytes.
4. **The latest witness evidence:** the witness offices' reports live in the vault (§18,
   `1_Truth/audits/`), which a delegated door never receives (ruling 68). The door says it
   could not read them; this item stays open for the witness office's next run (ruling 82)
   or your own reading.
5. **Together:** the §22 block, the materialized workflow, the traveler's §18 row, the
   manifest and the seal, as one change.
6. **The bypass question** (rulings 64 and 89): the workflow is an instrument, and so are
   `evals/check_pins.py` and `tools/session.py`, whose constants this commit moves. "Enumerate
   every check before and after; does any weaken or gain a bypass?" Every job, step, `needs:`
   edge and required context of `.github/workflows/ai-code-gates.yml`, and every pin those two
   files enforce, before and after; the answer in writing.

## If main has moved

On 2026-09-24, `main` at `555d21e4` carried all three files byte-identical to the 2026-09-14
baseline (`b7fdd1ac…`, `9d6764ac…`, `8212386c…`). The hunks applied unchanged and nothing
was re-derived. If step 0 refuses on an anchor, `main` has moved. Stop and have the hand
re-derive the supplement with `prepare.py`'s method: the block with the twelve lines, the
§18 row, the manifest from `section22_manifest()`, and the seal as the sha256 of the
manifest. Never run `prepare.py` itself in a real tree, because it writes into its own
directory.

## What is NOT established

- **No CI run.** GitHub has not run the new steps (setup-node and `npm ci` in each of six
  shards), and their added minutes are unmeasured. Python 3.12 on Linux was not run. The
  dry run used Python 3.14.3 on macOS only.
- **The D10 guard is not on `main`.** Nothing in this act runs it, and the toolchain goes
  unused until G-1 and D10 land.
- **E17.1's formal arc review** (the preparation README's precondition 3) is not
  established by the two bounded reviews, by the seal tests, or by either dry run. Your
  PR's door is chartered for it ("What his PR's one door must cover", above).
- **The vault master's current §18 row and template** were not read. No vault path was
  given.
- **Your own edits.** Only step 3's final check proves them.

*Added by the orchestrator after act 11 joined the package: the same door also reads act 11's amendment to `exchange/MERGED_FLOORS_PROPOSAL.md` (ruling 96; law 4's words untouched, the amendment appended) and the `FLOORS_SHA256` re-seat in `evals/check_pins.py`, and the seven-site Vision re-seat and `CONTRACT_SHA256`; every pin value it sees must equal the tree's own hash of the file it pins.*
