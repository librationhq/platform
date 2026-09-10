# SCRIPTS DOOR — proof's-evidence landing (L4b)

- **Door:** SCRIPTS (tooling + staged evidence), judged before the banner exists
- **Model:** claude-opus-5[1m] ("Opus 5", 1M context)
- **Effort:** max (ponytail full active for prose economy; not for depth)
- **Date:** 2026-09-10
- **Clone:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/scripts-door-proof-clone`, `main` = `d859d8260de750e3c043bfd77538ff5fb1424451` (d859d82)
- **Founder checkout:** read-only, untouched. No `git stash`, no `pkill`, no sealed paths opened.

## 0. Inventory (measured)

| Object | Count |
|---|---|
| `build/proof/pkg/` files | 42 (35 captures + 7 identity) |
| `build/proof/pkg-next/` files | 20 |

pkg-next enumerated: 1 capture (`land-capture-model.txt`), 10 identity top-level
(5 `proof-run-*.txt`, `proof-passed.marker`, 2 `protection-before-*.json`,
`protection-put-refused-20260910T071438Z.json`, `README.md`), 2 harness DESIGNs,
7 `harness/research/*.md` (api-cost, claude-code-github, codex-github,
live-judgement-report-142, live-judgement, probe-best-after-ci, probe-landed-argv).
Matches the coordinator's brief (20 files, research ×7).

## 1. The staged evidence is what the sources are

### 1a. sha256, staged vs source — 18 of 20 EQUAL, 2 differ exactly as declared

I hashed every one of the 20 pkg-next files against the source the maker names.
Result: **18 byte-identical, 2 different — and the 2 are exactly the two the
maker declared** (`probe-best-after-ci.md`, `README.md`). Every sha256 in the
maker report's §1 tables equals what I measured, and the staged total
**214,508 bytes** is the maker's own figure, re-measured.

| staged path | sha256 (staged) | vs source |
|---|---|---|
| `evidence/identity/proof-passed.marker` | `11abfe87…529d` | EQ |
| `evidence/identity/proof-run-20260909T211351Z.txt` | `3fd1743c…f44d` | EQ |
| `evidence/identity/proof-run-20260909T211410Z.txt` | `9e3c15c8…751c` | EQ |
| `evidence/identity/proof-run-20260909T211508Z.txt` | `9e3c15c8…751c` | EQ (byte-identical to the previous — two identical pre-flight refusals) |
| `evidence/identity/proof-run-20260909T213121Z.txt` | `0133b097…46b5` | EQ |
| `evidence/identity/proof-run-20260909T225355Z.txt` | `a4ac808b…b2d2` | EQ |
| `evidence/identity/protection-before-20260910T071438Z.json` | `7fb0a2e1…26ca` | EQ |
| `evidence/identity/protection-before-20260910T073008Z.json` | `7fb0a2e1…26ca` | EQ (**byte-identical to the other before-object** — the banner's central claim, re-measured) |
| `evidence/identity/protection-put-refused-20260910T071438Z.json` | `10abb466…ebd0` | EQ |
| `evidence/identity/harness/DESIGN.md` | `fac066a1…7645` | EQ |
| `evidence/identity/harness/manifest-DESIGN.md` | `fd41b9cd…370b` | EQ (source `build/manifest/DESIGN.md`) |
| `evidence/identity/harness/research/api-cost.md` | `30527674…9465` | EQ |
| `evidence/identity/harness/research/claude-code-github.md` | `0a13d953…39f8` | EQ |
| `evidence/identity/harness/research/codex-github.md` | `471b86f6…a7e6` | EQ |
| `evidence/identity/harness/research/live-judgement-report-142.md` | `5fe56341…15b9` | EQ |
| `evidence/identity/harness/research/live-judgement.md` | `347023af…ccf4` | EQ |
| `evidence/identity/harness/research/probe-landed-argv.md` | `1c355a25…a880` | EQ |
| `evidence/captures/land-capture-model.txt` | `66bf4062…2abf`(52,746 B) | EQ (source `captures/land-capture-model.txt`) |
| `evidence/identity/harness/research/probe-best-after-ci.md` | `08932d69…5a0d` | **DIFF — declared** |
| `evidence/identity/README.md` | `2f7fcee7…0fd1` | **DIFF — declared** |

### 1b. The two declared differences, enumerated

**`probe-best-after-ci.md`** — source sha `7d0e3dbc…a782` (the maker's figure,
confirmed). `diff -u` is **exactly**: two lines added (the marked-redaction note
+ the blank line under it) and **one** line changed — the quoted GitHub review id
gains a middle dot after its fifth digit. Nothing else moved. This is the
maker's declaration to the character.

**The redaction is load-bearing, and I proved it as a negative control.** With
the ORIGINAL file placed in the merged clone,
`packages.spine.tests.test_fictional_register` FAILS, naming exactly
`evidence/identity/harness/research/probe-best-after-ci.md` — *"these files carry
a TELEPHONE NUMBER outside 555-01xx"*. With the staged copy it passes. The maker
did not over-redact and did not under-redact.

**`README.md`** — a full copy of `pkg`'s README plus additions. `diff -u`:
**0 lines removed, 0 changed, 100 lines added** in one hunk at line 48 (93
non-blank + 7 blank); 66 lines → 166 lines. The additions are two whole sections
inserted BEFORE *"What a reader may conclude, and may not"*, so that section
still closes the file, exactly as claimed:

1. **"The flip, as it ran — two attempts, and the three JSON files here"** (28
   lines) — 07:14:38Z save + HTTP 422 refusal and its shape-not-permission cause;
   the refused body named as "the only file in this directory that is a body
   GitHub did not accept"; 07:30:08Z second save; the two objects byte-identical
   with the full sha256 spelled out; neither carrying
   `required_pull_request_reviews`; and why the ACCEPTED body is absent (the
   script writes one fixed name, `protection-put.json`, which the second attempt
   overwrote).
2. **"`harness/` — the records behind 'no API key, ever'"** (70 lines) — ruling 10
   in its consequence, then one bullet per harness file, carrying each file's own
   hedges.

> **ADVISORY A1 — the maker's own diff arithmetic is off.** MAKER-REPORT §3 says
> *"90 lines added, 0 removed, 0 changed."* Measured: **100 added** (93 non-blank),
> 0 removed, 0 changed. The direction and shape of the claim are right; the count
> is not. `build/proof/MAKER-REPORT.md` does not land, so this is an advisory,
> not a defect — but the coordinator should not relay "90".

### 1c. The repo's own guards, on a merged clone

Clone of `main` at `d859d82`; `pkg` then `pkg-next` copied in at repository-
relative paths; `git status --porcelain --untracked-files=all` shows **55 paths,
every one `??`** — 42 + 20 − 7 overlapping (the 5 proof-runs, the marker, the
README, all of which pkg-next supersedes). **Nothing tracked is modified: the
adds-only claim holds by measurement, not by assertion.**

`SPINE_TEST_WORKER=739`, Python 3.14.3:

| guard | result |
|---|---|
| `packages.spine.tests.test_pii` | **Ran 14 tests — OK** |
| `packages.spine.tests.test_fictional_register` | **Ran 12 tests — OK** |
| `packages.spine.tests.test_corpus -k STALE_REFUSAL` | **Ran 1 test — OK** |

(The maker reported the same three at worker 741. Independently reproduced at 739.)

### 1d. My own scan with the tree's patterns — counts only

I imported `PHONE`, `EMAIL`, `ALLOWED_PHONE`, `FICTIONAL_LOCAL_PHONE` and
`DIALLING_URI` from the clone's `packages/spine/pii.py` and ran them over the
bytes of **all 62 files** of pkg + pkg-next. No value was printed.

```
PHONE 0   EMAIL 0   ALLOWED_PHONE 0   FICTIONAL_LOCAL_PHONE 0   DIALLING_URI 0
```

Zero files with any hit. The window's own key-shape grep over the staged
identity tree also finds nothing (re-run below in the dry run).

## 2. The README's sentences

I checked the merged README (pkg-next's copy — the one that lands) sentence by
sentence against the staged files, `build/ruling/pkg/exchange/RULINGS_2026-09-08.md`
items 8–12, `build/identity/flip-protection.sh`, `build/identity/doors/scripts-door-phase2.md`
and `build/harness/research/*.md`.

### 2a. What is TRUE, measured

| README sentence | checked against | verdict |
|---|---|---|
| Q1 answered **no** with `contents: read` (4th record), **yes** with `contents: write` (5th) | `proof-run-…213121Z.txt` (`merge of B: no`, `NOT PROVED`) and `…225355Z.txt` (`contents: write`, `reviewDecision=APPROVED`, `merge of B: MERGED`); rulings item 9 | TRUE |
| the three short records are the founder's three pre-flight refusals | the three records (76 / 143 / 143 bytes: a missing model-key export, twice an unreadable key path); rulings item 8 names exactly those two causes | TRUE |
| the marker is written only on Q1 APPROVED+merged with Q2 posted **or** deferred | `proof-passed.marker` line 3–4 | TRUE |
| the two before-objects are byte-identical, sha256 `7fb0a2e1…26ca` | both hashed: identical, digest as printed | TRUE |
| neither before-object carries `required_pull_request_reviews` | parsed both: the key is **absent** from each | TRUE |
| the refused body is the only body GitHub did not accept, and carries both status-check forms | parsed: `contexts` AND `checks` both present, `checks` carrying the `app_id` pin | TRUE |
| the accepted body is absent because the script writes one fixed name `protection-put.json`, overwritten by the second attempt | `flip-protection.sh` writes `PUT="$HERE/protection-put.json"` — one fixed name | TRUE |
| HTTP 422, *"More than one subschema in oneOf matched"*, shape not permission | the script's own comment at its `checks`-only cure; rulings item 12 | TRUE |
| each research report ends `RESEARCH COMPLETE`; `api-cost.md` ends `MEASUREMENT COMPLETE`; report #142's last line is `RECORDS SAFE` | tails of all five | TRUE |
| `live-judgement-report-142.md`'s digest is the one `live-judgement.md` records | `live-judgement.md:28` records `5fe56341…15b9`; the staged file hashes to exactly that | TRUE (self-checking) |
| $5.23 notional, not billed | `live-judgement.md:26,36` | TRUE |
| revocation of a `setup-token` token undocumented → "mint again and let the old one expire" | `claude-code-github.md:48,52` — **COULD NOT VERIFY**, twice | TRUE, hedge carried |
| whether a PR-triggered judge is "ordinary, individual usage" — not verified | `claude-code-github.md:62,73,244` | TRUE, hedge carried |
| Codex-side gaps (per-plan Astra quota, `codex exec` exit codes) where the help centre answered **403** | `codex-github.md:13,25,62` | TRUE, hedge carried |
| a judge without tools cannot establish **two of §4.7's six checks** — an open item, not a pass | `live-judgement.md:43–47` marks checks **2 and 6** NOT ESTABLISHED / NOT AVAILABLE and still ends `RECORDS SAFE`; "six checks of §4.7" is the repo's own established phrase (`fix_plan.md:300`, `evidence/doors/records-door-137.md:10`) | TRUE |
| the SessionStart hooks ran because the cwd was a clone; the judge named them and did not obey them | `live-judgement.md:38` | TRUE |
| `api-cost.md` records a deviation: the brief's premise named the campaign's **staged** model rule while `main` still pinned another | `api-cost.md:170` — verbatim | TRUE |
| `DESIGN.md` recommends the CLI with the App still posting and records four other routes; of the seat, "the strongest independence money can buy here" | `DESIGN.md:144,153,160,165,168` — routes B, C, D, E | TRUE |
| the served-model hedge: entitlement likelier, headroom less likely, **NOT VERIFIED** whether a setup token can reach Fable at all; the settling experiment is one run with `DOOR_MODEL=fable`; ruling 7 held either way | `probe-best-after-ci.md` and rulings item 12, which carries the identical hedge in the founder's record | TRUE, hedge carried verbatim in substance |
| the marked redaction is stated in the README too | present, in the `probe-best-after-ci.md` bullet | TRUE |
| "the second landing under the flipped protection" | forward claim, enforced by the window's `ndoors ≥ 1` and the fill's `MANIFEST_PREFIXES` guard, both of which refuse until #144 has merged | TRUE **conditionally** — see §3/§4 |

**The maker's own 100 added lines are clean.** Every sentence in the two new
sections checks out, hedges carried, nothing resolved that the source leaves open.

### 2b. Three DEFECTS — all in the 66 lines the README INHERITED unexamined

> **DEFECT D1 — the README repeats the very overreach caveat 7 flags, and
> contradicts itself doing it.**
>
> The closing section, *"What a reader may conclude, and may not"* (pkg README
> lines 53–54, carried into pkg-next unchanged at line 151):
>
> > *"The proof shows the App's approving review satisfies the rule **and that the
> > landed door posts as the App** — on the day it ran, **on that throwaway**."*
>
> Q2 — "does the landed door workflow run and post a review under the App's
> identity" — was **DEFERRED** on that throwaway, in the marker and in both full
> runs (`== 4 · Q2 DEFERRED — no model key in this shell`). It was answered on
> `platform`, by the App's own verdict on #143, weeks-of-mechanism later and
> somewhere else. The same README says so 100 lines above: *"in every run here Q2
> is deferred to `platform`."* The file therefore asserts, in the section whose
> entire job is to bound what a reader may conclude, the one conclusion its own
> evidence does not support — and attributes it to the throwaway explicitly.
>
> The maker is right that **the banner and the land message avoid this half** (I
> checked: they do). The claim that the door was asked to check is that the maker
> "did not repeat" the overreach. It did not repeat it in the drafts. It also did
> not remove it from the README, whose closing section it says it deliberately
> left in place.
>
> **Cure:** one clause. `"…satisfies the rule — on the day it ran, on that
> throwaway; that the landed door posts as the App was deferred there and proven
> on `platform` instead."`
>
> **A correction to caveat 7 while I am here (ADVISORY A2).** Caveat 7 says
> *"`proof-passed.marker` ends 'PROOF: … and the landed door posts as the App'"*.
> It does not. The marker's last line is `record /Users/…/proof-run-…225355Z.txt`,
> and every marker line is accurate (`Q1 reviewDecision=APPROVED merged=MERGED`,
> `Q2 DEFERRED to platform`). The overreaching sentence is the last line of
> **`proof-run-20260909T225355Z.txt`** — the run record's `== 8 · the measurement ==`
> line. Same overreach, different file. Neither is edited (both are records, and
> must not be), but the coordinator should not repeat caveat 7's attribution.

> **DEFECT D2 — a headline count of five over an enumeration of four.**
>
> pkg README line 36–41, inherited: *"`flip-protection.sh` refuses without it, and
> refuses on **five live facts besides**: the three secret names on the repository,
> an installation of the App on the organisation, the workflow on `main`, and at
> least one review the App has already posted…"* — that list has **four** items.
>
> `flip-protection.sh`'s own header numbers its facts 1–5, where **#5 IS the
> marker**: *"…read LIVE from the repository … plus the throwaway's marker for the
> one fact only the throwaway can carry."* So "besides the marker" is four, not
> five, and the five was lifted from a list that already contained the marker. The
> script's body has more live refusals than the four listed anyway (the PUT
> transform refuses live on `required_pull_request_reviews` already existing and on
> push `restrictions` existing), so no reading of the script produces exactly five
> facts besides the marker.
>
> **Cure:** "four", or drop the count and keep the list.

> **DEFECT D3 — a stale round count, and the rulings themselves already cite the
> round that makes it stale.**
>
> pkg README line 30–33, inherited: *"the scripts door refused the first two
> versions and cleared the later ones across **eleven rounds**
> (`build/identity/doors/scripts-door-phase2.md`)."*
>
> Measured in that file today: **twelve** rounds (round 1 unlabelled plus
> `# ROUND 2`…`# ROUND 12`), twelve verdict lines — 2 `SCRIPTS REFUSED` (rounds 1
> and 2, so "refused the first two versions" is exactly right) and 10
> `SCRIPTS SAFE`. Round 12 is the 422 cure, run on 2026-09-10 after the README
> sentence was written — and `RULINGS_2026-09-08.md` item 12 cites it by name:
> *"`build/identity/doors/scripts-door-phase2.md` **round 12**"*. A landing whose
> package carries both files would ship a README saying eleven beside a ruling
> saying twelve.
>
> **Cure:** "twelve".

### 2c. Two ADVISORIES on precision

> **ADVISORY A3 — "in every run here Q2 is deferred" is true of the runs that
> reached Q2, not of every record.** Three of the five staged `proof-run-*.txt`
> stopped at the pre-flight and contain no Q2 line at all. The README's sentence
> and the banner's *"is `deferred` in every record staged here"* are both slightly
> wider than the records. The honest form is "in every run that reached it".
> Not blocking — nothing false is concluded from it.

> **ADVISORY A4 — the `contents: read` attribution rests on the ruling, not on the
> record.** The 4th proof-run's pre-flight line prints
> `installation: all · delete_repo: present` with **no** `contents` field; only the
> 5th prints `contents: write`. That the App held `contents: read` at the 4th run
> comes from rulings item 9, which states it plainly. The README's sentence is
> therefore corroborated, but by the ruling rather than by the file it cites
> beside it.

## 3. The window — `build/free-tree-window-proof.sh`

`bash -n`: **OK**. (No `shellcheck` on this machine.)

### 3a. Every refusal path it has, enumerated

| # | refusal | verified |
|---|---|---|
| 1 | not on `main` | read |
| 2 | `HEAD` short sha ≠ `$SHA` | exercised (dry run passed with `SHA=d859d82`) |
| 3 | tree not clean (`--untracked-files=all`) | read |
| 4 | an open pull request exists (`gh pr list … -q length` ≠ 0) — **skipped under `LIBRATION_DRYRUN=1`** | read; **and it would fire right now: #144 is OPEN** |
| 5 | `main`'s protection carries no `required_pull_request_reviews` — the flip undone; `gh api … --jq '.required_pull_request_reviews == null'` must read `false` — **before the package is opened** (line 43, package copy at line 80) | read; the `null`-as-empty-string trap (R12) is avoided by comparing the jq boolean, and a failed `gh api` aborts under `set -e` rather than passing |
| 6 | the staged package directory is absent | read |
| 7 | `build/doors-provenance.py` missing | read |
| 8 | the banner is not written | read |
| 9 | the land message is not generated | read |
| 10 | a `__PLACEHOLDER__` survives in either | read (regex `__[A-Z][A-Z0-9_]*__`, printed with `-on`) |
| 11 | the doored snapshot is missing | read |
| 12 | `cmp` banner vs doored snapshot differs (prints both byte counts) | read |
| 13 | any of **12 sealed paths** absent from the repo, or present in the package | read; the twelve are the `tools/session.py` SEALED set |
| 14 | the package touches `sheets/` or `infra/` | read |
| 15 | any of 4 must-files not staged (`identity/README.md`, `proof-passed.marker`, `harness/DESIGN.md`, `harness/research/probe-best-after-ci.md`) | read |
| 16–18 | no `proof-run-*.txt`, no `protection-before-*.json`, no `protection-put-refused-*.json` staged | read |
| 19 | key-shaped bytes in `evidence/identity/` (`BEGIN … PRIVATE KEY`, `sk-ant-…`, `ghp_…`, `ghs_…`) | **I ran the same regex over ALL of pkg + pkg-next: no hit anywhere** |
| 20 | a package path outside the three prefixes | read |
| 21 | a package path already exists in the repo — **adds only** | read |
| 22 | `ncaps < 33` ("the 33 captures measured missing on 2026-09-10") | measured 33 as staged, **34** with the manifest capture added |
| 23 | `nharness < 9` | measured 9 |
| 24 | `ndoors < 1` | measured 3 once the manifest landing's reports are copied |
| 25 | PY2: `git rev-parse --short HEAD` empty | read |
| 26 | PY: the `## Now` anchor occurs ≠ 1 time | exercised |
| 27 | PYCAPS: the whole-directory sentence matches ≠ 1 time | exercised |
| 28 | `fix_plan.md` lost lines (`numstat` deleted ≠ 0) | exercised: **+116 −0** |
| 29 | `dirty ≠ n + 4` | exercised: **63 = 59 + 4** |
| 30 | PY3: an adjacent duplicated word in the generated log entry | exercised: none |
| 31 | PY3: the entry is under the word FLOOR | exercised: 352 ≥ 346 |
| 32 | PY4: an adjacent duplicated word in the banner | exercised: none in 1,216 words |
| 33 | **PYDOORS (shared from the ceremony window): a file under `evidence/doors/` whose provenance is undeclared** | **FIRED — see DEFECT D4** |

Two mechanical notes I checked rather than assumed:

- The `test -e X && { echo REFUSE; exit 1; }` guard shape (lines 64, 90) is safe
  under `set -e`: bash does not exit on an AND-list whose left side fails
  (verified empirically), so a non-matching sealed path does not abort the run.
- The package loop reads from **process substitution**, not a pipe, so `exit 1`
  inside it really exits and `n` survives the loop. That trap is avoided.
- The `.pydoors-shared.py` temp file is written into `build/`, run as `__main__`
  (so no `__pycache__`), and removed. If PYDOORS refuses, `set -e` aborts before
  the `rm -f` and the temp file is left behind — cosmetic only (ADVISORY A7).

### 3b. The `PY2` log entry — FLOOR re-measured independently

I extracted the `PY2` heredoc with the same `sed` range the window itself uses,
and ran it standalone against a **fresh clean clone** of `main`
(`git status --porcelain --untracked-files=all` → **0 lines**, HEAD **d859d82**)
with the merged package as `A` (33 gate captures, 9 harness records — the state
the FLOOR comment describes). Counting the way the window's `PY3` block counts
(`split("\n## ")[-1]`, flatten, `len(flat.split())`):

```
words: 352      dup pairs: []      words - 6 = 346 = FLOOR
```

**FLOOR = 346 confirmed**, and the `FLOOR_MEASURED` comment names the right
clone, the right sha (**d859d82**), the right date and the right package
("33 gate captures, 9 harness records"). The floor is not sensitive to the
coordinator's additions: adding `land-capture-manifest.txt` moves `%d` from 33 to
34 (still one word) and the door reports do not enter `PY2` at all — I re-measured
the entry at 34/9 in the dry run and it is still **352 words**.

### 3c. The entry's sentences, against THIS landing

TRUE, checked: "the second landing under the founder's flip, after the one that
taught the door to list gate captures instead of reading them" (conditional on
#144 merging first, which guards enforce); "`main` requires one approving review"
(live since 07:30:08Z); "the two protection objects saved before the flip's two
attempts and the body GitHub refused on the first" (all three staged, verified);
"33 [34] gate captures that lived only in the campaign directory" (**derived** —
and exactly right: of the 78 `land-capture-*.txt` in `captures/`, 45 are on `main`
and every remaining one is staged); "their README keeps its counts over the
migration's 43 files … while gaining a re-derived section" (exercised); "what this
entry corrects" and "what is next" both match the rulings and the banner.

> **DEFECT D4 — the window REFUSES on this landing's own package, and nothing in
> the maker's report predicts it.**
>
> The dry run got as far as writing the package, the log entry and the banner,
> and then:
>
> ```
> REFUSE: evidence/doors holds file(s) whose provenance is undeclared:
> ['banner-door-manifest.md', 'code-door-manifest.md', 'records-door-144.md']
> ```
>
> `build/doors-provenance.py` — the shared `PROVENANCE` dict every window's
> `PYDOORS` block reads — ends at the **manifest** landing's additions
> (`banner-door-model.md`, `code-door-harness.md`, `records-door-143.md`). The
> three reports THIS landing carries are not declared, so `evidence/doors/README.md`
> cannot be re-derived and the window aborts.
>
> The maker's report names the wrong guard for this: MAKER-REPORT §1 says
> *"`free-tree-window-proof.sh` refuses on `[ "$ndoors" -ge 1 ]`"*. It does — but
> `ndoors` passes the moment the reports are copied; it is **PYDOORS** that then
> refuses, and `build/doors-provenance.py` is not on the maker's list of changed
> files. This is exactly what caveat 5 ("I did not run the window end to end")
> left uncovered.
>
> **The refusal is late.** It fires after the package has been copied, after the
> `HANDOFF_LOG` entry has been appended and after the banner has been inserted into
> `fix_plan.md`. The tree is left dirty and must be reset before a retry. Not
> dangerous (the window is run on a clean tree by contract) but worth knowing.
>
> **Cure — three lines in `build/doors-provenance.py`:**
> ```python
>     # ADDED BY THE PROOF'S-EVIDENCE LANDING (the manifest landing's doors): each
>     # dispatched with its output path; the door wrote it.
>     "banner-door-manifest.md": PROV_DOOR,
>     "code-door-manifest.md": PROV_DOOR,
>     "records-door-144.md": PROV_DOOR,
> ```
> With that patch applied to my **tmp copy** (the real file was not touched) the
> window runs to `READY`.

> **DEFECT D5 — the generated log entry claims nine records and names seven,
> and mis-attributes what one of the nine stands behind.**
>
> The `PY2` template, with `%d` filled from the staged directory:
>
> > *"Beside them, under `harness/`, **9** records stand behind the founder's
> > ruling that there is no API key ever and the door judges through Claude Code on
> > the subscription he already pays for — the design, the two research reports,
> > the cost measurement, one live judgement and two probes…"*
>
> The enumeration is 1 + 2 + 1 + 1 + 2 = **seven**. Reading "one live judgement" as
> the record *and* the report it produced gives eight. The ninth,
> **`manifest-DESIGN.md`**, is named nowhere — and it is not a record standing
> behind ruling 10 at all: the README says it is here *"because it is the reason
> this landing could be judged at all"*. So the sentence puts a **derived** count
> of 9 over a **typed** list of 7, and the count silently absorbs a file that
> belongs to a different claim.
>
> This is the failure mode the campaign refuses by name: a headline count must
> enumerate the N beneath it. It is worse here than in prose because `%d` moves
> with the directory while the list does not — add a tenth harness record and the
> gap widens with no signal.
>
> **Cure:** name the design note and pair the judgement with its report — *"…the
> design, the design note of the landing before this one, the two research reports,
> the cost measurement, one live judgement and the report it produced, and two
> probes"* — or drop `%d` from that sentence. (The banner's version of the same
> sentence does name the design note; see ADVISORY A6.)

### 3d. The captures README re-derivation, and the bold fix

Exercised on the dry run. The whole-directory sentence re-derives to
**"This directory holds 91 files: this README, and 90 others"** and the maker's
bold fix holds: the bold closes at `others**`, the migration's next clause
(`**43 are …**`) opens and closes its own, and `**` occurs **106 times over the
whole file — even, i.e. balanced.** The appended section is present exactly once,
carries `34 added captures: 23 GREEN, 7 RED, 4 with no RESULT: line`, and names
the 3 replay records separately as "not gate runs". The migration's paragraphs
above it are untouched.

### 3e. The DRY RUN, in full

Built under `$CLAUDE_JOB_DIR/tmp` — **`build/proof/pkg` was never modified**:

- `tmp/W/` — a stand-in campaign root holding a **merged copy** of the package
  (pkg + pkg-next), plus what the coordinator will add: `land-capture-manifest.txt`
  (see §3f) and the manifest landing's three door reports. 59 files.
- `tmp/fill-repo` — a clone whose `main` carries `build/manifest/pkg/tools/door.py`
  **committed** (the fill reads `git show main:tools/door.py`, so the worktree
  would not do), i.e. `main` as it will be after #144.
- `tmp/fill.py` — a copy of `build/fill-banner-proof.py` with `W` and `REPO`
  re-pointed. `OUT`/`MSG_OUT`/`DRAFT` derive from `W`, so re-pointing `W` alone
  redirects them. **`build/banner-proof.txt` and `build/land-msg-proof.txt` do not
  exist and were not created by me** (checked before and after).
- `tmp/window.sh` — a copy of the window with `W=` re-pointed.
- `tmp/win-repo` — a fresh clean clone at `d859d82`.

Run: `SHA=d859d82 LIBRATION_DRYRUN=1 LIBRATION_REPO=$T/win-repo bash tmp/window.sh`

Refusals hit: **one**, D4 above. After patching the tmp provenance file:

```
-- DRY RUN: skipping the open-pull-request and protection checks
-- package: 59 file(s) copied (34 captures, 3 replay records, 19 identity files
   of which 9 under harness/, 3 door reports)
-- HANDOFF_LOG: one entry appended
-- banner inserted at the top of ## Now
-- doors README re-derived: 44 files, 17 door / 10 coordinator / 17 unestablished
-- captures README: 3 replay record(s) named
-- captures README: whole-directory sentence re-derived (91 files); section over
   34 added captures (23 GREEN, 7 RED, 4 no RESULT)
=== read-back ===
   fix_plan: +116 -0  (removed must be 0)
   dirty paths: 63  (expected 63 = package + fix_plan + HANDOFF_LOG + doors README
                     + captures README)
   banner present whole and wrap-safe: 1
   captures README: added-section present: 1 (must be 1)
   generated log entry: well-formed (352 words)
   banner prose: no duplication splice (1216 words, 0 repeated)
   session.py verify (repo-relative, pre-gate):
     62 of 64 checks hold; 2 FAILED. 5 warnings, 1 note (neither is a check).
READY
```

**On the two `session.py verify` failures:** both are expected and neither is the
window's. `62 of 64` compares against **63 of 64 on a clean clone of `main`** — the
standing failure is `campaign.repo names …/Libration AI Platform … NOT the
repository being verified`, a clone artifact. The window adds exactly one more:
*"the state file declares `in_flight.status = "none"` but the world says the tree
is dirty: 62 paths … BELIEVE THE WORLD"* — which is the correct reading of a tree
the window has just opened. The window runs this line with `|| true`; it is
informational.

**Adds-only, proved by measurement:** with pkg + pkg-next applied at repository
paths, `git status --porcelain --untracked-files=all` shows **55 paths, every one
`??`** (59 with the coordinator's additions, all `??`). Not one tracked file is
modified by the package.

### 3f. Two of the maker's caveats are now STALE — the coordinator must re-read them

> **The state of the world, measured at ~15:35 on 2026-09-10:**
>
> - **Caveat 1 is stale.** `captures/land-capture-manifest.txt` is **finished**:
>   52,821 bytes (was 48,915 at 14:43), last written **15:03**, carrying
>   `== RESULT: GREEN ✅ ==` at line 440. The maker withheld it because it had no
>   `RESULT:` line; it has one now, and it is the **only** file in `captures/`
>   that is neither on `main` nor staged. Staging it is now correct and takes the
>   captures from 33 to 34.
> - **Caveat 2 is stale.** All three manifest-landing door reports now exist:
>   `banner-door-manifest.md` (last line `BANNER SAFE`), `code-door-manifest.md`
>   (`CODE SAFE`) and `records-door-144.md` — the last still being appended to at
>   15:25 (its last line is `---`, not a verdict). **The coordinator must wait for
>   the records door's verdict line before copying it**, or it will land a door
>   report with no last line.
> - **#144 IS OPEN.** The maker reported no open pull request; there is one now.
>   The window's `ONE LAND AT A TIME` refusal will fire until it merges — correct
>   behaviour, and the reason the real run waits.

## 4. The fill — `build/fill-banner-proof.py`

I ran the fill (a tmp copy, `W` and `REPO` re-pointed) both without and with
`--write`. It **resolved both drafts end to end**: 0 placeholders left in either,
0 duplication splices, banner 7,532 bytes / 1,216 words, land message 5,498 bytes.

### 4a. Every marker is derived by a command — 44 of 44

Nothing is typed. The `how` column is the fill's own, printed by the script:

| marker | value at my run | how (the fill's own words) |
|---|---|---|
| `CAPTURES` | 34 | staged `evidence/captures/land-capture-*.txt` absent from main |
| `REPLAYS` | 3 | staged `evidence/captures/replay-*.txt` |
| `CAPFILES` | 37 | every staged file under `evidence/captures/` |
| `CAPTURESBYTES` | 1,993,882 | their bytes, summed |
| `CAPSGREEN` / `CAPSRED` / `CAPSNONE` | 23 / 7 / 4 | containing `== RESULT: GREEN` / `RESULT: RED` / neither |
| `CAPSPRS` | 23 | distinct `pull/N` strings across the staged captures |
| `CAPSMAIN` / `CAPSAFTER` | 45 / 79 | `land-capture-*.txt` on main today; the same after |
| `IDENTITYFILES` / `PROOFFILES` / `HARNESSFILES` | 19 / 9 / 9 | staged under `evidence/identity/`, split |
| `PROOFNAMES` / `HARNESSNAMES` | (unused) | the same, by name/path |
| `NEWDOORS` / `DOORNAMES` | 3 / the three | staged door reports under `evidence/doors/` |
| `TOTALPATHS` | 63 | staged files plus the four the window writes |
| `PKGBYTES` | 2,277,132 | every staged file's bytes, summed |
| `PREFIXES` | `("evidence/captures/",)` | `MANIFEST_PREFIXES` in **main's** `tools/door.py` |
| `CAPBYTES` | 800,000 | `MAX_DIFF_BYTES` in main's `tools/door.py` |
| `PROOFDATE` / `PROOFSTAMP` | 2026-09-09 / 2026-09-09T22:55:27Z | the marker's first line |
| `Q2STATE` | deferred | the first word of the marker's `Q2` line |
| `FLIPDATE` (unused) / `FLIPSTAMP` / `FLIPFIRSTSTAMP` | 2026-09-10 / …T07:30:08Z / …T07:14:38Z | the staged `protection-before-<utc>.json` names |
| `BEFORECOUNT` / `BEFORESHA` / `BEFOREREVIEWS` | 2 / `7fb0a2e1…26ca` / none | the saved before-objects, hashed and parsed |
| `REFUSEDPUT` / `REFUSEDFORMS` | the file / 2 | the staged refused PUT body, parsed |
| `RULINGDATE` | 2026-09-10 | the date in the staged `harness/DESIGN.md` title line |
| `REVIEWCOUNT` / `DISMISSSTALE` / `CHECKSKEPT` | 1 / true / `success-condition (the oracle)` | **live** protection object |
| `SECRETS` | 3 | `gh api …/actions/secrets --jq .total_count` |
| `APPREVIEWS` / `APPVERDICTS` / `Q2PR` | 3 / 2 / 143 | **live** GraphQL over the last 30 pull requests |
| `DOORMODELVAR` | **unset** | **live** repository variable `DOOR_MODEL` |
| `EVIDENCEFILES` | 240 | `git ls-tree -r --name-only main \| grep -c '^evidence/'` |
| `MAINSHA` (unused) / `LANDDATE` | — / 2026-09-10 | `git rev-parse --short main`; the date the fill ran |

Four are measured and unused — `PROOFNAMES`, `HARNESSNAMES`, `FLIPDATE`,
`MAINSHA` — and the fill says so out loud on every run. Not a defect; dead
measurement, honestly reported.

**No number in either draft lacks a marker.** The only literals in the drafts are
citations and historical constants, each of which I checked against its source:
`§4.6`'s **ten** check runs (`exchange/THE_HANDOFF.md:1099`, §4.6 condition 2 —
the citation is right, §4.6 *requires* what §4.5 says how to read); `§4.7`'s
**six** checks (the repo's own phrase, `fix_plan.md:300`,
`evidence/doors/records-door-137.md:10`); the migration's **43** files (the
captures README's own record); the last **thirty** pull requests (the fill's own
`pullRequests(last:30)`); **two** attempts, **three** short records, **two**
research reports, **two** probes (all counted); HTTP **422** (the script's comment
and rulings item 12); RUNBOOK step **10** (`build/identity/RUNBOOK.md`: *"One
landing end to end. The next real landing must pass the door in CI and merge on
its review before phase 4 (ruling 5) may land."*); rulings items **8–11** and
rulings **3 / 5 / 7** (all read).

### 4b. The guards — each refuses rather than reports

Verified by reading and, where possible, by exercise:

- **`MANIFEST_PREFIXES` on main** — `main_text()` uses `git show main:tools/door.py`,
  i.e. the **commit**, not the worktree, so a hand-patched checkout cannot fool it.
  It **fires today** on the real `main`; I had to commit the manifest landing's
  `door.py` onto `main` in a throwaway clone to get past it. Correct, and exactly
  what the maker said.
- **The newest `protection-before` snapshot must have `reviews` absent** — the
  **R12 pattern** is honoured: the fill parses JSON in Python
  (`_before.get("required_pull_request_reviews") is not None`) rather than string-
  comparing a `gh --jq` result, which prints `""` for `null`. The window's
  live-protection check does the same by comparing the jq **boolean**
  `.required_pull_request_reviews == null` to `false`. Both traps avoided.
- **The "before" object's reviews absent** — I parsed both files: the key is not
  merely null, it is **absent**. TRUE.
- **Main's protection carries a reviews rule, live** — measured: it does
  (`required_approving_review_count: 1`, `dismiss_stale_reviews: true`,
  `success-condition (the oracle)` kept), since 07:30:08Z.
- **The marker records APPROVED + MERGED** — `Q1 reviewDecision=APPROVED merged=MERGED`
  is required by regex or the fill exits. Present.
- **All staged before-objects byte-identical** — enforced by a set of file bytes;
  independently re-measured identical.
- **Exactly one refused PUT body, whose stamp is the first attempt's** — enforced;
  true.
- **The refused body carries both status-check forms** — enforced; parsed: it does.
- **The served-model record must still contain `claude-opus-5`, `claude-fable-5-1`,
  `NOT VERIFIED`, `DOOR_MODEL=fable`** — enforced; all four present.
- **`evidence/identity/` must decompose into proof + harness + one README** —
  enforced; 9 + 9 + 1 = 19.
- **The package may not overwrite a tracked file** — enforced against
  `git ls-tree -r --name-only main`; independently re-measured (55/59 paths, all `??`).
- **The App must have posted at least one verdict** — enforced; live count 2.

### 4c. `PROOFSTAMP` / `RULINGDATE` — is the banner's use of each date honest?

**Yes.** The trap is real and the maker caught it: the marker's stamp is **UTC**
(`2026-09-09T22:55:27Z`) while every campaign record dates the same events
**2026-09-10** — because 22:55Z is 04:25 the next morning on the clock the records
keep. The banner says both out loud rather than picking one:

> *"The marker records the run as proved 2026-09-09T22:55:27Z — 2026-09-09 by UTC,
> 2026-09-10 by the clock the campaign's records keep."*

That is honest, and it is corroborated independently: `RULINGS_2026-09-08.md`
item 9 says *"The proof ran on 2026-09-10
(`evidence/identity/proof-run-20260909T213121Z.txt`)"* — the rulings themselves
carry the same UTC-filename / local-date split.

> **ADVISORY A8 — one provenance stretch.** `RULINGDATE` is derived from
> `harness/DESIGN.md`'s title line (*"the founder's ruling of 2026-09-10"*) and is
> then used in three places: for ruling 10's date (right — item 10 is RECORDED
> 2026-09-10), for the day the founder directed the hand to run the proof (right —
> item 8 says 2026-09-10), and for *"the clock the campaign's records keep"* on the
> proof run. All three are the same date and all three are true, but only the first
> is what the marker's `how` describes. The value is correct; its derivation carries
> less than the third sentence claims.

> **ADVISORY A5 — the one ordering dependency the fill does NOT guard, and it is
> the one that would land a self-contradicting pair.**
>
> `DOORMODELVAR` reads **`unset` today**, and the fill does **not** refuse on it —
> `_var()` returns the string `"unset"` and the banner prints *"for this pull
> request that variable reads unset."* That sentence is true, but the records
> brief that ships beside it asserts the opposite as a fact:
> *"The repository variable `DOOR_MODEL` **is set to `fable`** for this pull
> request's door run."* One of the two would be wrong on the day, with nothing
> mechanical to catch it at fill time.
>
> The maker names this as its one unclosable ordering dependency (§5 step 3) and
> the coordinator's brief carries it. The mechanism does close it **downstream** —
> the records brief tells its door to *"check that the banner's `DOOR_MODEL` figure
> is the variable's live value at fill time"* — so this is an advisory, not a
> defect. But the cure is one line in the fill, and it belongs there:
> refuse if `DOORMODELVAR == "unset"`.
>
> **Order, for the coordinator:** `gh variable set DOOR_MODEL --repo librationhq/platform
> --body fable` **before** the fill, not after.

## 5. The drafts and the briefs

### 5a. The banner, sentence by sentence, against its sources

I filled the banner in the dry run and drove every sentence. Everything below is
TRUE against the source named, unless marked.

**Headline.** 37 files under `evidence/captures/` (34 gate captures + 3 replay
records), 19 under `evidence/identity/` (9 + 9 + a README), 3 door reports, 63
paths, 2,277,132 bytes — all derived, all re-measured by me. *"Nothing tracked is
overwritten"* — **proved**: every one of the 59 package paths shows `??` in
`git status --untracked-files=all` on a clean clone.

**How this pull request was judged.** The cap (800,000) and `MANIFEST_PREFIXES`
read from main's door; the manifest line's shape — *"status, path, the bytes of
the blob at head, and the sha256 of those bytes"* — matches
`build/manifest/pkg/tools/door.py` exactly:
`"%s\t%s\t%s bytes\tsha256 %s" % (status, path, size, sha256(blob_bytes(root, head, path)))`.
The claim *"never as bytes"* is the door's own `:(exclude)` on the manifested
prefixes. ✓

**What this landing is.** Every field of the flip verified against the three
staged JSON objects and the live protection: 1 approving review since
07:30:08Z, `dismiss_stale_reviews` true, `success-condition (the oracle)` kept,
the first attempt at 07:14:38Z refused 422 for restating the checks in **2**
forms, the two before-objects byte-identical at `7fb0a2e1…26ca` with
`required_pull_request_reviews` **absent** in each, 3 Actions secrets.
*"RUNBOOK step 10 … was first met by the landing before this one; this is the
second"* — RUNBOOK step 10 reads *"One landing end to end."* ✓

**The three false claims the maker says it removed ARE gone.** I checked each:
"THE FIRST LANDING UNDER THE FLIP" → *"this is the second"*; "the founder ran
`prove-on-throwaway.sh` from his own shell … never the hand's" → *"he directed the
hand to run it (item 8), and the key passed through the maker's shell once"*;
"the landed door workflow ran on one pull request and posted `__Q2REVIEWS__`
review(s)" → Q2 is `deferred` and was *"answered on `platform` instead"*. The
`Q2REVIEWS` marker no longer exists in the fill. ✓

**The served-model sentence carries the hedge.** Banner: *"The staged record
reads the entitlement explanation as the more likely one and says in its own
words that whether a setup token can reach Fable at all is NOT VERIFIED."*
`probe-best-after-ci.md` says exactly that, and rulings item 12 carries the same
hedge in the founder's own record (*"**NOT VERIFIED either way**"*). **Softened
nowhere.** ✓

**The captures paragraph.** 34 = 23 GREEN + 7 RED + 4 no-RESULT (the split
matches the headline), 23 distinct pull requests, 45 → 79, `evidence/` at 240 —
every one re-derived by me. *"the vault landing's three among them"* — three
`land-capture-vault*` files, staged. ✓

**The strip rule holds.** No sentence about drafts, no door's refusal narrated as
process, no sentence about the coordinator's conduct. The one sentence that
mentions doors — *"each written by its door to the path it was dispatched with"* —
is the campaign's established provenance line, carried verbatim by the previous
landed banner (`build/banner-model.txt`). ✓

**Banner and land message do not contradict.** I compared the two number sets
mechanically: **identical, in both directions** — nothing in one that is not in
the other. Trailers present and matching the campaign's convention.

> **ADVISORY A6 — the harness sentence names eight things for nine files.**
> *"9 files land under `evidence/identity/harness/`: the design the ruling
> produced, the design note of the landing before this one, two research reports…,
> the cost measurement, the live judgement of a real brief on the founder's own
> machine, and two probes"* = 1+1+2+1+1+2 = **8**. It reads as 9 only if "the live
> judgement" covers both `live-judgement.md` and `live-judgement-report-142.md` —
> which the README does group as a pair, so the reading is available. Unlike the
> log entry (DEFECT D5) nothing is omitted or mis-attributed, so this is an
> advisory. Cure if you want it exact: *"…the live judgement of a real brief on the
> founder's own machine and the report it produced…"*

> **ADVISORY A9 — "37 captures" in a banner that just distinguished 34 from 3.**
> The judging paragraph says *"this pull request's 37 captures, 1,993,882 bytes"*.
> `CAPFILES` is captures **plus replay records**, and the headline paragraph is
> careful to separate them. The byte figure is right for 37 files; the noun is
> loose. Cure: *"37 files under `evidence/captures/`"*.

### 5b. The two briefs

Both are strong and both carry what they must:

| requirement | `banner-door-proof-prompt.md` | `records-door-proof-prompt.md` |
|---|---|---|
| the id-dot rule, with `packages/spine/pii.py` `PHONE` named as the reason | ✓ (lines 95–98) | ✓ (36–43), and it additionally tells the door to check the staged redaction note is exact and that nothing else differs |
| the retired-strings rule — never quoted, counts only, exemption scoped to `test_corpus.py`'s `stale` tuple and `fix_plan.md`, guard named | ✓ (99–103) | ✓ (31–35) |
| the flip-era §4.6 reading — the App's APPROVE must be the **latest** review | **absent** — see ADVISORY A10 | ✓ (107–115), with `dismiss_stale_reviews` reasoning and the displacement rule spelled out |
| the manifest reading — this PR's captures are **listed**, not read | ✓ (charge 2: read main's door, confirm exclusion + one manifest line, then compute this landing's inlined diff against the cap) | ✓ (charge 130: *"compute the inlined diff yourself against the cap"*) |
| read-only checkout, distinct clone dir, never-open set, no secret printed | ✓ | ✓ |
| distinct integer `SPINE_TEST_WORKER` | ✓ 743 | ✓ 746 |
| no DB suites · no `__pycache__` under `build/` · edit nothing but the report | ✓ | ✓ |
| §4.10 write-as-you-go, model + effort named, exactly one last line | ✓ `BANNER SAFE` / `BANNER REFUSED` | ✓ `RECORDS SAFE` / `RECORDS REFUSED` |
| reports directed at `build/proof/doors/` | ✓ | ✓ |

The records brief's **experiment** section matches the banner's sentence in
substance — it names `DOOR_MODEL=fable`, the probe file, what a served Fable
proves, what a COMMENT proves, that a COMMENT means the pull request cannot merge
("a cost of the experiment, not a refusal of the landing's records"), and that
the hedge must not be resolved further than the run supports. It also tells the
door to check the banner's figure against the live variable — which is the
downstream catch for ADVISORY A5. ✓

The banner brief's charge 5 explicitly asks its door *"say whether the banner
repeats that overreach or avoids it"* — good, and the answer is that the banner
avoids it. It inherits caveat 7's misattribution (see A2): it says *"the marker's
own final line"* when the sentence is the last line of
`proof-run-20260909T225355Z.txt`. A door following the brief literally will look
at the marker, find nothing, and may report the charge as unfounded.

> **ADVISORY A10 — the banner brief carries no §4.6 reading.** The banner asserts
> *"This pull request could merge only on the review of the GitHub App
> `libration-door` … and no other — GitHub's rule, not the hand's convention"*, and
> a door asked to drive that sentence has nothing in its brief telling it what
> §4.6 condition 3 now says under the flip. There is a defence — the banner door
> is dispatched before the pull request exists, so it has no review to read — and
> that is why I do not make this a defect. One sentence pointing at
> `exchange/THE_HANDOFF.md` §4.6 would close it.

> **ADVISORY A11 — and this is how D1/D2/D3 would reach the repository.** Both
> briefs instruct their doors to check the README's **new** sentences and to
> confirm the **old** ones survived: banner charge 7, *"no existing sentence may
> have been removed or altered. Then check every new sentence against the file it
> describes"*; records check 3, *"check that it kept every sentence of the copy
> staged before it."* Neither asks whether an inherited sentence is **true**. All
> three README defects I found are inherited sentences. If this landing is
> re-doored, both briefs should say: *every* sentence, inherited or new.

## 6. The account

### What I did, and what I did not touch

Everything was measured on clones under `$CLAUDE_JOB_DIR/tmp`. The founder's
checkout was never written (it sits on `door-gate-captures-are-listed-not-read…`
with 0 dirty paths, as I found it). `build/proof/pkg/` was never modified
(mtime still 01:46). **The only file I created anywhere is this report.**
`build/banner-proof.txt` and `build/land-msg-proof.txt` do not exist — the fill I
ran was a tmp copy writing to tmp paths. No `git stash`, no `pkill`, no sealed
path, no `sheets/`, no lane directory, no `DOSSIER`, no `.env`. No secret, key,
token or person-data value printed; every ten-digit id in this report is dotted
after its fifth digit or replaced by a placeholder; the two retired strings are
never written here — the repo's own `STALE_REFUSAL` test is what I ran instead,
and it passed. I created no `__pycache__` under `build/` (the `__pycache__`
directories under `build/harness/` and `build/arch/` predate this session and are
not in the staged set).

### DEFECTS — 5, all blocking

| # | where | what |
|---|---|---|
| **D1** | `evidence/identity/README.md`, closing section (inherited) | asserts *"The proof shows … **that the landed door posts as the App** — on that throwaway"*, which the throwaway never showed (Q2 `DEFERRED` in the marker and both full runs) and which the same README contradicts 100 lines above. It is the exact overreach caveat 7 flags, in the section the banner points readers at. |
| **D2** | same file (inherited) | *"refuses on **five** live facts besides"* over an enumeration of **four**; `flip-protection.sh` numbers five facts of which the fifth **is** the marker, and its body has more live refusals than the four listed. No reading yields five. |
| **D3** | same file (inherited) | *"across **eleven** rounds"* — `build/identity/doors/scripts-door-phase2.md` now has **twelve** (12 verdict lines, 2 `SCRIPTS REFUSED` + 10 `SCRIPTS SAFE`), and `RULINGS_2026-09-08.md` item 12 cites **round 12** by name. |
| **D4** | `build/doors-provenance.py` (not updated) | **the window refuses on this landing's own package**: `REFUSE: evidence/doors holds file(s) whose provenance is undeclared: ['banner-door-manifest.md', 'code-door-manifest.md', 'records-door-144.md']`. Three lines cure it. Not on the maker's changed-file list, not in its coordinator checklist, and it names the wrong guard (`ndoors`) for this failure. |
| **D5** | the `PY2` log entry in `build/free-tree-window-proof.sh` | a **derived** count of `9` harness records over a **typed** list of seven, with `manifest-DESIGN.md` unnamed — and the sentence says all nine *"stand behind the founder's ruling that there is no API key ever"*, which is not what that file stands behind. |

D1–D3 all live in the 66 lines of the README that pkg-next inherited without
re-reading. **The maker's own 100 added lines are clean** — every sentence in
them checks out, every hedge is carried, nothing is resolved that its source
leaves open. So is every one of the 18 byte-identical staged files, both declared
diffs, all three repo guards, and the fill's 44 markers.

### ADVISORIES — 11, none blocking

**A1** MAKER-REPORT §3 says the README gained 90 lines; measured **100** (93
non-blank), 0 removed, 0 changed. · **A2** caveat 7 attributes the overreaching
`PROOF:` sentence to `proof-passed.marker`; it is the last line of
`proof-run-20260909T225355Z.txt` — the marker's own lines are all accurate. ·
**A3** *"Q2 is deferred in every record staged here"* is true of the two runs that
reached Q2; three records stopped at the pre-flight and carry no Q2 line. ·
**A4** the `contents: read` attribution rests on rulings item 9, not on the record
cited beside it. · **A5** the fill does **not** refuse when `DOOR_MODEL` is
`unset`, and it is unset now — set it to `fable` **before** the fill or the banner
will contradict the records brief. · **A6** the banner's harness sentence names
eight things for nine files (defensible if the live judgement is read as its
record plus its report). · **A7** if PYDOORS refuses, `build/.pydoors-shared.py`
is left behind. · **A8** `RULINGDATE` is derived from `DESIGN.md`'s title and then
used for the clock the campaign's records keep — true, but by a different
warrant. · **A9** *"37 captures"* in a paragraph whose headline just separated 34
captures from 3 replay records. · **A10** the banner brief carries no §4.6
reading. · **A11** **both briefs ask their doors to check only the README's NEW
sentences** — which is precisely how D1, D2 and D3 would reach the repository.

### What the coordinator must do

1. **Cure D1, D2, D3** in `build/proof/pkg-next/evidence/identity/README.md`
   (three sentences, all in the inherited half) before merging pkg-next into pkg.
2. **Cure D4**: add the three `PROV_DOOR` entries to `build/doors-provenance.py`.
3. **Cure D5**: fix the `PY2` enumeration in `build/free-tree-window-proof.sh`.
   **Then re-measure FLOOR** — the sentence changes, and a floor that describes the
   wrong entry passes everything. (My measurement of the current template is
   352 → 346; a longer list raises it.)
4. Stage `captures/land-capture-manifest.txt` — **it is finished now**,
   `RESULT: GREEN`, 52,821 bytes (caveat 1 is stale).
5. Copy the manifest landing's three door reports **once `records-door-144.md`
   carries its verdict line** — it did not at 15:25 (caveat 2 is stale in the
   other direction).
6. `gh variable set DOOR_MODEL --repo librationhq/platform --body fable`
   **before** the fill (A5).
7. Wait for #144 to merge: the fill's `MANIFEST_PREFIXES` guard and the window's
   `ONE LAND AT A TIME` refusal both fire until it does. Both are correct.

Everything else in the tooling is sound, and I exercised it: `bash -n` clean, 33
refusal paths enumerated and the reachable ones exercised, FLOOR independently
re-measured at 352 − 6 = 346 on a clean clone at **d859d82**, the dirty-count
arithmetic exact at 63 = 59 + 4, `fix_plan.md` +116 −0, the captures README's bold
balanced at 106 `**`, the three repo guards green before and after the window, and
the fill resolving both drafts with zero placeholders and zero splices.

Five defects. They block.

SCRIPTS REFUSED

---

# ROUND 2 — 2026-09-10

**Same door, same model and effort:** `claude-opus-5[1m]` ("Opus 5", 1M context),
max effort, ponytail full. Successor to round 1 above. The coordinator declared
five cures and five world-changes; everything below is re-measured, read-only,
on fresh clones. `build/proof/pkg/` and the founder's checkout were not written;
the only file I touched is this report. No `git stash`, no `pkill`, no sealed
path, no lane directory, no value printed.

**The world, re-measured:** `main` = **a1b6a4f**, #144 **MERGED** at
2026-09-10T10:11:04Z, **0 open pull requests**, `MANIFEST_PREFIXES =
("evidence/captures/",)` and `MAX_DIFF_BYTES = 800_000` on main, `DOOR_MODEL`
reads **`fable`**, `build/proof/pkg-next/` is gone and `build/proof/pkg/` holds
**59 files**. `build/banner-proof.txt` sha256 **1358458a…7321** (7,532 bytes,
1,216 words), `build/land-msg-proof.txt` **9bb5ba0a…cfbb** (5,498 bytes) — both
exactly as declared. No doored snapshot yet, correctly (the banner door follows me).

## R2-0 · The merged package is still what its sources are

I re-verified **all 59 files** against their sources. **57 byte-identical**
(the 35 original captures and `land-capture-manifest.txt` against `captures/`;
the three door reports against `build/manifest/doors/` — **byte copies, as
declared**; the 9 proof records against `build/identity/`; the 9 harness records
against `build/harness/` and `build/manifest/DESIGN.md`). Two differ, both
expected: `probe-best-after-ci.md`, still exactly `08932d69…5a0d`, **unchanged
since round 1**; and `README.md`, cured below.

## R2-1 · D1, D2, D3 — CURED, and the cures are the only change

`diff -u` between the README I verified in round 1 and the cured one is **exactly
three hunks and nothing else** (166 → 167 lines, the extra line a rewrap):

| was | is | verified against |
|---|---|---|
| "across **eleven** rounds" | "across **twelve** rounds, **the twelfth on the flip's cure**" | `scripts-door-phase2.md` has 12 rounds (12 verdict lines: 2 REFUSED + 10 SAFE) and **ROUND 12's own header** reads *"One delta, declared: `build/identity/flip-protection.sh`, the `required_status_checks` hunk in the Python builder, **after the founder's run took an HTTP 422 from the live PUT**"* — the new clause is exact, not approximate |
| "**five** live facts besides" | "**four** live facts besides" | the four listed now equal `flip-protection.sh`'s pre-flight facts 1–4 (the marker is its #5) and RUNBOOK step 9's own list. Count = enumeration |
| "The proof shows … **and that the landed door posts as the App** — on the day it ran, on that throwaway." | "The proof shows the App's approving review satisfies the rule — on the day it ran, on that throwaway. **That the landed door judges and posts as the App was shown on `platform` itself, by the harness landing's own pull request (#143), not by any run recorded here.**" | **driven, not accepted:** `evidence/doors/records-door-143.md` line 833 records review **51636·04680, APPROVED, `libration-door[bot]` (Bot), 2026-09-10T06:49:28Z** on head `c65f3d48`, and line 893 says *"It is a **verdict**, not a COMMENT"* with last line `RECORDS SAFE` — so **both** halves of the new claim (judges *and* posts) are carried by #143. "not by any run recorded here" is true: the marker's `Q2 DEFERRED to platform`, and both full runs print `== 4 · Q2 DEFERRED`. #143 is the harness landing (`d859d82`'s subject) and is also the fill's independently derived `Q2PR` |

The word "judges" is the improvement I would not have asked for and is the
better sentence: the throwaway proved posting was never in question there — it
was never tested there at all — and #143 carries both.

## R2-2 · D4 — CURED

`build/doors-provenance.py` now holds **47 entries**, with
`banner-door-manifest.md`, `code-door-manifest.md` and `records-door-144.md` each
`PROV_DOOR`. The window's `PYDOORS` block, which refused in round 1, now
completes: *"doors README re-derived: **47 files, 20 door / 10 coordinator / 17
unestablished**"* — 20+10+17 = 47, and 47 is the dict's own size. The count the
README derives and the count the dict declares are the same number.

## R2-3 · D5 — the count is CURED; one clause is now over-broad (ADVISORY A12)

The `PY2` sentence, generated on a clean clone:

> *"…under `harness/`, **9** records stand behind the founder's ruling that there
> is no API key ever and the door judges through Claude Code on the subscription
> he already pays for, **and behind the two cures that ruling forced** — the
> harness design and the manifest design, two research reports on the two
> harnesses, the cost measurement, one live judgement with its report, and two
> probes…"*

**The enumeration is now exactly nine**: 1 + 1 + 2 + 1 + 2 + 2. The derived `%d`
and the typed list agree, `manifest-DESIGN.md` is named, and the live judgement
is correctly paired with its report. The half of D5 that mattered — a derived
count sitting over a list that did not add up, silently absorbing a file — is
gone.

> **ADVISORY A12 (new, NOT blocking) — "the two cures that ruling forced" gives
> ruling 10 a cure it did not force.**
>
> The manifest design's own §*The measured need* attributes itself to
> `MAX_DIFF_BYTES` — which landed in **#140, a landing before ruling 10 existed**
> (`git log -S MAX_DIFF_BYTES -- tools/door.py` → `dac8ebf … (#140)`) — plus the
> flipped protection, plus a 2.4 MB package of which **1,888,315 bytes are gate
> captures owed under ruling 3** and 138,543 are the harness records ruling 10
> produced. Its title even dates it *"after #143 merged"*, i.e. downstream in
> time, not caused by the ruling. Rulings item 12 says it plainly: *"**The diff
> cap** is why the landing order changed once more."* The banner and the README
> both attribute it the same way; only this entry attributes it to ruling 10.
>
> Why I do not block on it: the sentence's claim is a shading of causation, not a
> count or a fact about a file, and the true cause is stated correctly in the two
> artifacts a reader meets first (the banner and the README) and in the ruling
> record landing next. But the banner brief tells its door that the banner, the
> land message and the `PY2` entry *"may not contradict another"*, so I am
> flagging it for that door rather than swallowing it. **Cure, if taken:**
> *"…and behind the manifest cure the size of that record then forced —"*.

**FLOOR, re-measured independently.** I extracted the `PY2` heredoc with the
window's own `sed` range and ran it with the window's own argv (`D`, `A`) on a
**fresh clean clone at a1b6a4f** (`git status` → 0) with `build/proof/pkg` as `A`:

```
WORDS: 371 | dup: [] | words-6 = 365
```

**FLOOR = 365 confirmed**, and the `FLOOR_MEASURED` comment names **a1b6a4f**,
the date, and the package. The floor was re-measured for the changed template,
which is the step that is easy to skip and fatal to skip.

## R2-4 · The guards, the window, and the fill — re-run

**Guards, `SPINE_TEST_WORKER=739`, clone at a1b6a4f with `build/proof/pkg`
applied** — `git status --porcelain --untracked-files=all` shows **59 paths,
every one `??`**, so adds-only still holds against the *new* main:

| guard | on the applied tree | on the post-window tree |
|---|---|---|
| `packages.spine.tests.test_pii` | Ran 14 — **OK** | Ran 14 — **OK** |
| `packages.spine.tests.test_fictional_register` | Ran 12 — **OK** | Ran 12 — **OK** |
| `test_corpus -k STALE_REFUSAL` | Ran 1 — **OK** | Ran 1 — **OK** |

**My own count-only scan over the 59 files** (patterns imported from the clone's
`packages/spine/pii.py`): `PHONE 0 · EMAIL 2 · ALLOWED_PHONE 0 ·
FICTIONAL_LOCAL_PHONE 0 · DIALLING_URI 0`. The 2 EMAIL hits are both in
`evidence/doors/records-door-144.md`, identical to each other, and I drove the
exemption rather than trusting it: `_exempt_email(rel, hit)` returns **True** for
both, and the same hit at a path **outside `evidence/`** returns **False** — the
pin is as narrow as its own docstring claims. The three door reports dotted their
own ids (`PHONE 0` in each, including the two ids `records-door-144.md` quotes).

> **A correction to the coordinator's declaration (advisory, not a defect):**
> the `_COMMIT_TRAILER` pin is **not** in `packages/spine/pii.py` — it lives in
> `packages/spine/tests/test_fictional_register.py` (line 174, with its own
> witness `test_the_COMMIT_TRAILER_pin_is_ONE_ADDRESS_IN_ONE_TREE`). The guard
> that walks the tree and would have fired on that address is
> **`test_fictional_register`**, not `test_pii` — `test_pii` is a unit test of the
> module's API on synthetic strings and never touches the package. Both pass, so
> the conclusion is right; the mechanism named was not.

**Window dry run at a1b6a4f** (`SHA=a1b6a4f LIBRATION_DRYRUN=1
LIBRATION_REPO=<clean clone>`, `W` re-pointed at a tmp root holding a copy of the
package, the real banner and message, the cured provenance file, and a stand-in
doored snapshot). **No refusal. READY.**

```
-- package: 59 file(s) copied (34 captures, 3 replay records, 19 identity files
   of which 9 under harness/, 3 door reports)
-- HANDOFF_LOG: one entry appended
-- banner inserted at the top of ## Now
-- doors README re-derived: 47 files, 20 door / 10 coordinator / 17 unestablished
-- captures README: 3 replay record(s) named
-- captures README: whole-directory sentence re-derived (91 files); section over
   34 added captures (23 GREEN, 7 RED, 4 no RESULT)
   fix_plan: +116 -0        dirty paths: 63  (expected 63 = 59 + 4)
   generated log entry: well-formed (371 words)
   banner prose: no duplication splice (1216 words, 0 repeated)
READY
```

**The captures README derivation:** the whole-directory sentence re-derives to
**"This directory holds 91 files: this README, and 90 others"**, the bold fix
still holds (`**` occurs an even number of times over the file), the added
section appears **exactly once** over **34 added captures — 23 GREEN, 7 RED, 4
with no `RESULT:` line** (23+7+4 = 34, the split equals the headline), the three
replay records are named separately as "not gate runs", and the migration's
paragraphs above the section are untouched. `session.py verify` reads 62 of 64
against **63 of 64 on a clean clone** — the one added failure is the expected
"the tree is dirty … BELIEVE THE WORLD", and the standing one is a clone-path
artifact. Neither is the window's.

**The two checks `LIBRATION_DRYRUN=1` skips, run for real (reads only):**
`gh pr list … -q length` → **0**; `--jq '.required_pull_request_reviews == null'`
→ **false**. Both would pass a live run today.

**The fill, and the strongest check I can make on it.** I re-ran
`build/fill-banner-proof.py` with **no `--write`** (writes nothing): 44 markers,
all derived, the same four measured-and-unused. Three moved with the world since
round 1 — `EVIDENCEFILES` 240 → **243** (#144's own evidence), `PKGBYTES` →
**2,310,273** (the final `records-door-144.md`), `MAINSHA` → **a1b6a4f** — and
`DOORMODELVAR` now reads **`fable`**.

Then, rather than eyeball figure-by-figure, I **regenerated both artifacts**: a
copy of the fill with *only* `OUT`/`MSG_OUT` re-pointed to tmp (real `W`, real
`REPO`), run `--write`, and compared:

```
1358458a…7321  tmp/regen/banner-proof.txt
1358458a…7321  build/banner-proof.txt          BANNER: byte-identical
9bb5ba0a…cfbb  tmp/regen/land-msg-proof.txt
9bb5ba0a…cfbb  build/land-msg-proof.txt        LAND MSG: byte-identical
```

**Every figure in the banner and the land message is a printed marker, by
construction** — the files on disk are exactly what the fill produces from the
drafts against the world as it stands right now. 0 placeholders, 0 adjacent
duplicated words, 0 retired strings (the tree's own `STALE_REFUSAL` test, run on
the post-window tree, passes). The banner carries `243 files on main`,
`2,310,273 bytes staged`, and **"for this pull request that variable reads
fable"** — and so does the land message.

## R2-5 · The eleven advisories, re-assessed

| # | status |
|---|---|
| **A5** (`DOOR_MODEL` unset; fill does not refuse) | **RESOLVED.** The variable reads `fable`, the banner and the message read `fable`, and they now agree with the records brief. The missing guard remains a latent gap for a future landing, not a live one. |
| **A1** (maker's 90-vs-100 lines) | **moot** — pkg-next is merged; `MAKER-REPORT.md` does not land. |
| **A2** (caveat 7 names the marker; the overreach was in `proof-run-…225355Z.txt`) | **stands, and has grown teeth** — see below. |
| **A11** (both briefs check only the README's NEW sentences) | **stands, and has changed character** — see below. |
| **A3** ("deferred in every record staged here"), **A4** (`contents: read` rests on the ruling), **A6** (banner names 8 harness things for 9 files), **A7** (`.pydoors-shared.py` left on refusal), **A8** (`RULINGDATE` provenance), **A9** ("37 captures"), **A10** (banner brief has no §4.6 reading) | **all stand, all unchanged, none blocking.** The banner's prose is byte-for-byte what it was in round 1 (1,216 words, 7,532 bytes), so nothing about them moved. |

**Two I would fix before the banner door is dispatched — neither blocking, both
one line, and both are now about the BRIEF contradicting the artifact:**

1. **A11 has flipped from a hole into a possible false refusal.** Both briefs
   still say the README's inherited sentences must have **survived**: banner
   charge 7, *"no existing sentence may have been removed or altered"*; records
   check 3, *"check that it kept every sentence of the copy staged before it."*
   Three inherited sentences have now been **deliberately altered** — by this
   door's round 1 and the coordinator's cure. A door reading its brief literally
   will find exactly the thing the brief forbids and may refuse a correct
   landing. Both briefs should name the three cures and ask for **truth**, not
   survival.
2. **A2 now aims a door at an empty target.** Banner charge 5 says *"the marker's
   own final line asserts more than its run measured"*. The marker's lines are
   all accurate; the sentence is the last line of
   `proof-run-20260909T225355Z.txt`. With the README cured, a door that checks the
   marker will find nothing and may report the charge unfounded — or conclude the
   banner avoids an overreach that was never there.

## R2-6 · The account

Five defects raised in round 1; **five cured and verified by measurement, not by
declaration**: three README sentences driven against `records-door-143.md`,
ROUND 12's own header, and `flip-protection.sh`'s pre-flight; the provenance file
driven by a window that now runs to `READY`; the log entry driven by a fresh
`PY2` run whose enumeration equals its derived count and whose FLOOR I
re-measured at 371 − 6 = 365 on a clean clone at **a1b6a4f**. The cures touched
nothing else: the README diff is three hunks, the package is 57-of-59
byte-identical to its sources with both differences declared, and the banner and
land message regenerate byte-identically from the drafts.

One new advisory (**A12**, a causal clause in the log entry that gives ruling 10
a cure the record attributes to the diff cap), one resolved (**A5**), one
correction to the coordinator's own declaration (`_COMMIT_TRAILER` lives in
`test_fictional_register.py`, and `test_fictional_register` — not `test_pii` — is
the guard that walks the tree). Nothing left that blocks.

Twelve advisories, none blocking. The tooling and the staged evidence are sound.

SCRIPTS SAFE
