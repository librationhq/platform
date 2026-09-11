# MAKER REPORT — "the proof's evidence" (L4b), staged into `build/proof/pkg-next/`

**Model:** Opus 5, 1M context (`claude-opus-5[1m]`) — read from this session's own
system prompt, the only place it is stated to me.
**Effort:** `xhigh` — read from my own environment (`CLAUDE_EFFORT=xhigh`), not
asserted from memory.
**Date:** 2026-09-10.
**Working rule:** the founder's checkout was never written. Everything derived
from `main` was read through a clone
(`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/proof-maker-clone`, `main` at
`d859d82`). `build/proof/pkg/` was not touched — a door is measuring its bytes
for the landing in flight. Nothing was staged into it; everything I staged is
under `build/proof/pkg-next/`, for the coordinator to merge.

---

## 1 · EVERY FILE STAGED, with sha256 and source

20 files, 214,508 bytes, all under `build/proof/pkg-next/`. sha256 is of the
STAGED bytes.

### `evidence/identity/` — the proof records (9 files)

| sha256 | bytes | staged path | source |
|---|---|---|---|
| `11abfe876a1a83db7f1c16daf720f8fc1e6d49fa01be2f256cb788db06d8529d` | 599 | `evidence/identity/proof-passed.marker` | `build/identity/proof-passed.marker` |
| `3fd1743c0e108dd8ced627234e5831aea9db3d0ec72a70134c4923a07d78f44d` | 76 | `evidence/identity/proof-run-20260909T211351Z.txt` | `build/identity/` same name |
| `9e3c15c8deeeed50e390e5bce185873e662191df3b1ac62a9d7cbb0c1748751c` | 143 | `evidence/identity/proof-run-20260909T211410Z.txt` | `build/identity/` same name |
| `9e3c15c8deeeed50e390e5bce185873e662191df3b1ac62a9d7cbb0c1748751c` | 143 | `evidence/identity/proof-run-20260909T211508Z.txt` | `build/identity/` same name |
| `0133b097d4321c2e833ab8e98854eb29f3203322c423f3cdf7a1e50c57a546b5` | 2,276 | `evidence/identity/proof-run-20260909T213121Z.txt` | `build/identity/` same name |
| `a4ac808b4dc65eb5a5e1e7a27cde9c10fe1f03f58a83400969c013cfc790b2d2` | 2,440 | `evidence/identity/proof-run-20260909T225355Z.txt` | `build/identity/` same name |
| `7fb0a2e1919aedcc8c487b100d7b3f80292f59c92aa158f25c6da35c685a26ca` | 1,025 | `evidence/identity/protection-before-20260910T071438Z.json` | `build/identity/` same name |
| `7fb0a2e1919aedcc8c487b100d7b3f80292f59c92aa158f25c6da35c685a26ca` | 1,025 | `evidence/identity/protection-before-20260910T073008Z.json` | `build/identity/` same name |
| `10abb46630e007b51ac0938d8fd280e664ec493db682c6d28c72510c52eeebd0` | 708 | `evidence/identity/protection-put-refused-20260910T071438Z.json` | `build/identity/` same name |

Two facts worth naming, both derived, not typed:

- **The `…211410Z` and `…211508Z` proof-run records are byte-identical** (same sha256). They are two of the founder's three refusals at
  the script's pre-flight and produced the same stdout.
- **The two `protection-before-*.json` objects are byte-identical**
  (`7fb0a2e1…`). That is the evidence — the only evidence — that the refused
  first PUT changed nothing on `main` between 07:14:38Z and 07:30:08Z. The
  banner says exactly that and no more.

### `evidence/identity/harness/` — the records behind ruling 10 (9 files)

| sha256 | bytes | staged path | source |
|---|---|---|---|
| `fac066a19d37f781914062dd1387d4aa5ccf7904c381f923a324d52713c37645` | 16,293 | `evidence/identity/harness/DESIGN.md` | `build/harness/DESIGN.md` |
| `fd41b9cd4ffeaf9a7f48717ba519fb59a70bccf029bbe6056433e0398569370b` | 3,193 | `evidence/identity/harness/manifest-DESIGN.md` | `build/manifest/DESIGN.md` |
| `305276741c1dfd23f117c21f7997b6954bd7d7551c836883e74cc4020c3c9465` | 23,313 | `evidence/identity/harness/research/api-cost.md` | `build/harness/research/` same name |
| `0a13d95317dd5da8583533176e89ad92b768eb0fce130265886dc7506ac339f8` | 46,992 | `evidence/identity/harness/research/claude-code-github.md` | `build/harness/research/` same name |
| `471b86f63348530ae97c2fdd4ea0a26225351899395ff1f31069136f31ec7a6e` | 33,285 | `evidence/identity/harness/research/codex-github.md` | `build/harness/research/` same name |
| `5fe563410d5523eca10fa37255a453b950176323bdef3a709b53614aa82715b9` | 11,609 | `evidence/identity/harness/research/live-judgement-report-142.md` | `build/harness/research/` same name |
| `347023afb51f889d3ac9ab8726f69ce36a933c6bb54e31a8259c8bbdeb45ccf4` | 3,153 | `evidence/identity/harness/research/live-judgement.md` | `build/harness/research/` same name |
| `08932d69818199dd4de71992d3b20b28b2a689bf3fe42135e858f8a1411c5a0d` | 2,545 | `evidence/identity/harness/research/probe-best-after-ci.md` | `build/harness/research/` same name, **REDACTED — see §2** |
| `1c355a257a9e0df4bb31021a0e0e13403acd9860e2fc8d6e74be6e5d842da880` | 1,710 | `evidence/identity/harness/research/probe-landed-argv.md` | `build/harness/research/` same name |

`live-judgement-report-142.md`'s staged sha256 `5fe56341…` equals the digest
`live-judgement.md` itself records for that report — the record and the artifact
agree without my asserting it.

The seven `research/*.md` were staged under `harness/research/` rather than flat,
mirroring their source layout; the brief named `harness/manifest-DESIGN.md`
explicitly and that path is exact.

### `evidence/captures/` (1 file)

| sha256 | bytes | staged path | source |
|---|---|---|---|
| `66bf4062658d7784d2ad7e02f34ebfdc5fdd27ddf05284b622a1f8d93112abb9` | 52,746 | `evidence/captures/land-capture-model.txt` | `captures/land-capture-model.txt` |

**`land-capture-manifest.txt` is NOT staged, and this is a finding, not an
omission.** The file exists (`captures/land-capture-manifest.txt`, 48,915 bytes,
last written 14:43) but **carries no `RESULT:` line at all** — the gate of the
landing in flight has not finished writing it, and `gh pr list` shows no open
pull request on `librationhq/platform`, so that landing is between its gate and
its pull request. Staging a capture mid-write would stage a truncated record. The
coordinator adds it when the gate has ended and the file carries its `RESULT:`
line. The fill and the window both count captures from the directory, so nothing
needs editing when it appears — only the coordinator's copy.

### `evidence/identity/README.md` (1 file)

| sha256 | bytes | staged path | source |
|---|---|---|---|
| `2f7fcee79307ab1ee4e75b4b7613d26a254858a10facce4c4502ee12afac0fd1` | 11,234 | `evidence/identity/README.md` | full copy of `build/proof/pkg/evidence/identity/README.md` + additions (§3) |

### `evidence/doors/` — EMPTY, deliberately

The landing in flight's door reports are not final: its records door has not run,
and `build/manifest/doors/banner-door-manifest.md` and `code-door-manifest.md`
are still being appended to. Nothing was copied. **The coordinator must add them
before the fill and the window run** — `free-tree-window-proof.sh` refuses on
`[ "$ndoors" -ge 1 ]`, and with the directory empty the banner's `__NEWDOORS__`
fills as `0` and `__DOORNAMES__` as `none`, which the "WHAT IS CARRIED"
paragraph would then contradict.

---

## 2 · EVERY REDACTION SPAN

I ran the tree's own patterns, not a regex of my own: `packages/spine/pii.py`'s
`PHONE`, `ALLOWED_PHONE`, `FICTIONAL_LOCAL_PHONE`, `EMAIL` and `DIALLING_URI`
were imported from the clone and applied to every candidate file's bytes, and the
two retired strings were read out of `packages/spine/tests/test_corpus.py`'s
`stale` tuple rather than typed. Across all 20 staged files plus their sources:
**EMAIL 0, DIALLING_URI 0, FICTIONAL_LOCAL_PHONE 0, retired strings 0, PHONE 1.**

**The one span:**

| file | line | what | before | after |
|---|---|---|---|---|
| `evidence/identity/harness/research/probe-best-after-ci.md` | 7 (source line 5) | a GitHub review id | a bare ten-digit run beginning `51636` | `51636·04680` |

That is 1 span, in 1 file. A one-line note was inserted directly under the
title, in the same form the campaign's landed `records-door-143.md` uses:

> *Landed copy, marked redaction: the one GitHub review id quoted in this note is
> written with a middle dot after its fifth digit (51636·04680, 1 span) because
> the tree's fictional-register guard reads a ten-digit run as a telephone
> number. The original under `build/harness/research/` in the campaign directory
> carries it whole; nothing else differs.*

Source sha256 `7d0e3dbcc79c47f6e51b0868e5ea57464852bbbcb51afff4d330ea8cb7a82b82`;
staged `08932d69…`. `diff -u` between them is exactly two added lines (the note
and the blank line above it) and one changed line (the id). Nothing else moved.

**The redaction is load-bearing, and I proved it rather than assuming it.** With
the merged package applied to a clone and the ORIGINAL file in place,
`packages.spine.tests.test_fictional_register` fails naming that one path — *"these
files carry a TELEPHONE NUMBER outside 555-01xx"*. With the redacted copy in
place it passes. Full guard results on the merged package (pkg + pkg-next applied
to the clone at `d859d82`, `SPINE_TEST_WORKER=741`):

- `packages.spine.tests.test_fictional_register` — 12 tests, **OK**
- `packages.spine.tests.test_pii` — 14 tests, **OK**
- `packages.spine.tests.test_corpus -k STALE_REFUSAL` — 1 test, **OK**

**No transcript was edited.** The five `proof-run-*.txt` and all three JSON
objects tripped nothing; had one of them tripped the guard I would have stopped
for the coordinator rather than touching a record. One near-miss worth naming:
`probe-best-after-ci.md` also carries an **eleven**-digit door run id
(`3444…`). `PHONE`'s bare branch requires exactly ten digits with non-hex
boundaries, so it does not match and I left it whole; the campaign's rule names
ten-digit ids, and widening it silently would be my own invention.

The window's own key-shape grep (`BEGIN … PRIVATE KEY`, `sk-ant-…`, `ghp_…`,
`ghs_…`) over `pkg-next/evidence/identity/` finds nothing.

---

## 3 · WHAT THE README GAINED

`pkg-next/evidence/identity/README.md` is a **full copy** of the README staged in
`build/proof/pkg/`. `diff -u` between them: **90 lines added, 0 removed, 0
changed.** Every existing sentence stands. Two sections were inserted before
*"What a reader may conclude, and may not"*, so that section still closes the
file:

**"The flip, as it ran — two attempts, and the three JSON files here."** Dated
2026-09-10 throughout. What it says, and what each sentence rests on:

- The first attempt at **07:14:38Z** saved
  `protection-before-20260910T071438Z.json` and its PUT body was refused with
  **HTTP 422** — read from `build/identity/flip-protection.sh`'s own comment,
  which quotes GitHub's message *"More than one subschema in oneOf matched"*, and
  confirmed by the refused body itself carrying both `contexts` and `checks`.
- `protection-put-refused-20260910T071438Z.json` is described as "the only file
  in this directory that is a body GitHub did not accept".
- The second attempt at **07:30:08Z** saved
  `protection-before-20260910T073008Z.json`, "the object the flip that succeeded
  read and built from".
- The two saved objects are **byte-identical**, sha256 `7fb0a2e1…`, "which is the
  evidence that the refused PUT changed nothing on `main` between the two
  attempts" — I verified the digest against the staged copies, not the sources.
- Neither carries `required_pull_request_reviews`.
- **The accepted body is not in the directory**, and the README says why: the
  script writes its body to one fixed name, `protection-put.json`, which the
  second attempt overwrote; only the refused body was preserved under a
  timestamped name.

**"`harness/` — the records behind 'no API key, ever'."** It ties the README's
existing Q2 sentence (the harness credential is the subscription token, never an
API key) to ruling 10, then walks the nine files. It carries their hedges as they
carry them, and resolves none:

- revocation of a `setup-token` token is undocumented on any fetched page, so
  rotation is "mint again and let the old one expire";
- whether a pull-request-triggered judge is the "ordinary, individual usage" the
  limits page assumes — not verified;
- the Codex-side gaps (per-plan Astra quota, `codex exec` exit codes) where the
  help-centre answered HTTP 403;
- a judge without tools cannot establish two of §4.7's six checks — "recorded as
  an open item, not as a passing check";
- **the served-model fact**: the alias `best` served **Opus 5, not Fable** on the
  runner, and Fable 5.1 on the founder's keychain login two minutes later; the
  entitlement reading is the likelier one and the headroom reading the less
  likely; whether a setup token can reach Fable at all is **NOT VERIFIED**, in the
  note's own words, because the run "cannot distinguish 'the token lacks Fable'
  from 'Fable was briefly unavailable to that request'"; the experiment that
  settles it is one door run with `DOOR_MODEL=fable`; under ruling 7 the alias
  stayed inside the rule either way.
- the marked redaction on `probe-best-after-ci.md` is stated in the README too.

One sentence I deliberately did NOT inherit: `harness/DESIGN.md`'s own header says
"three research doors read the live documentation" while two research reports
carry `RESEARCH COMPLETE`. I did not resolve that count; the README describes the
files without asserting how many doors produced them.

---

## 4 · THE DRAFTS

Both were rewritten for the world as it is. What changed, claim by claim:

| was | is |
|---|---|
| "THE FIRST LANDING UNDER THE FLIP" | the **second**; the capture-manifest landing was first, and RUNBOOK step 10 "was first met by the landing before this one" |
| silent on how the pull request could be judged at all | a new paragraph: the cap, `MANIFEST_PREFIXES`, and this landing's captures reaching the judge "as names, a count and digests … and never as bytes" |
| "the founder ran `prove-on-throwaway.sh` from his own shell, the App's key on his disk and never the hand's" | **false since ruling 8** — now: his three attempts stopped at the pre-flight, he directed the hand, "the key passed through the maker's shell once", and he rotated the key the same day (ruling 11) |
| "the landed door workflow ran on one pull request and posted `__Q2REVIEWS__` review(s)" | **false against every staged record** — Q2 is `__Q2STATE__` (deferred) in all of them and was answered on `platform`: `__APPREVIEWS__` reviews, `__APPVERDICTS__` of them verdicts, earliest on `#__Q2PR__` |
| one `protection-before` object | two, byte-identical, plus the refused body and the 422's cause |
| nothing on the harness | a paragraph carrying the hedges verbatim in substance, and the served-model fact |
| no ruling-10 sentence | the denial as a ruling, in its consequence: the door judges through Claude Code on his subscription, no per-token billing |

**Every number is a marker.** The banner uses 40 markers, the land message 39;
none is typed. The five the brief required kept — `PROOFDATE`, `FLIPDATE`,
`BEFOREREVIEWS`, `REVIEWCOUNT`, `DISMISSSTALE` — kept with their guards intact
(`FLIPDATE` is now measured but unused in prose; `FLIPSTAMP` carries the full
stamp instead).

**A date trap I caught and did not ship.** `PROOFDATE` derives from the marker's
first line, which is **UTC**: `2026-09-09`. The rulings and every campaign record
date the same events **2026-09-10**. The old draft used `PROOFDATE` for both the
run and ruling 10's date, which would have printed a date the rulings contradict.
Fixed by adding two markers — `PROOFSTAMP` (the marker's full UTC stamp) and
`RULINGDATE` (derived from the staged `harness/DESIGN.md` title line, not typed)
— and saying both clocks out loud: *"proved 2026-09-09T22:55:27Z — 2026-09-09 by
UTC, 2026-09-10 by the clock the campaign's records keep."*

---

## 5 · THE FILL, AND WHAT IT NEEDS TO READ THE MERGED PACKAGE

I did **not** run `fill-banner-proof.py --write`. I did not run it in place
either: it reads `build/proof/pkg`, which is not my package. Instead I copied it
to a scratch path with `A` re-pointed at a temporary **merged** tree (pkg +
pkg-next) and ran that WITHOUT `--write`. It resolved both drafts end to end.

`build/fill-banner-proof.py` itself was edited (it is on my list). New and changed
measurements: `PROOFFILES`, `PROOFNAMES`, `HARNESSFILES`, `HARNESSNAMES`,
`CAPFILES`, `CAPTURESBYTES`, `PKGBYTES`, `PREFIXES`, `CAPBYTES`, `PROOFSTAMP`,
`RULINGDATE`, `Q2STATE` (replacing `Q2REVIEWS`, whose regex could never match a
deferred marker), `BEFORECOUNT`, `FLIPSTAMP`, `FLIPFIRSTSTAMP`, `BEFORESHA`,
`REFUSEDPUT`, `REFUSEDFORMS`, `APPVERDICTS`, `Q2PR`, `DOORMODELVAR`. `IDENTITYNAMES`
was dropped: 19 basenames in a banner is not a sentence.

New guards, each of which refuses rather than reports:

- `evidence/identity/` must decompose exactly into proof records + harness records
  + one README;
- `main`'s `tools/door.py` must carry `MANIFEST_PREFIXES` including
  `evidence/captures/` — **this guard fires today** (`REFUSE: main's door does not
  manifest evidence/captures/ — the landing before this one has not merged`),
  which is correct: this landing cannot be filled until that one lands;
- all staged before-objects must be byte-identical;
- exactly one refused PUT body, whose stamp equals the first attempt's;
- the refused body must carry both status-check forms;
- the served-model record must be staged and must still contain `claude-opus-5`,
  `claude-fable-5-1`, `NOT VERIFIED` and `DOOR_MODEL=fable`;
- the App must have posted at least one verdict.

**Dry-check values** (from the merged tree; the door-on-main guard was stood down
for the check by reading the staged manifest door instead, and everything else is
live):

```
CAPFILES 36   CAPTURES 33   REPLAYS 3   CAPSGREEN 22  CAPSRED 7  CAPSNONE 4  CAPSPRS 22
CAPTURESBYTES 1,941,061     PKGBYTES 2,102,823        CAPBYTES 800,000
IDENTITYFILES 19  PROOFFILES 9  HARNESSFILES 9        TOTALPATHS 59
CAPSMAIN 45   CAPSAFTER 78    EVIDENCEFILES 240       PREFIXES ("evidence/captures/",)
FLIPSTAMP 2026-09-10T07:30:08Z   FLIPFIRSTSTAMP 2026-09-10T07:14:38Z   BEFORECOUNT 2
BEFORESHA 7fb0a2e1…   BEFOREREVIEWS none   REFUSEDFORMS 2   REVIEWCOUNT 1  DISMISSSTALE true
PROOFDATE 2026-09-09  PROOFSTAMP 2026-09-09T22:55:27Z   RULINGDATE 2026-09-10  Q2STATE deferred
APPREVIEWS 2  APPVERDICTS 1  Q2PR 143   SECRETS 3   DOORMODELVAR unset   NEWDOORS 0
```

Filled banner: 7,394 bytes, 1,212 words, opens `**⟢`, **0 placeholders left, 0
duplication splices**. Filled land message: 5,360 bytes, same two checks clean.

**What the coordinator must do before running the fill for real, in this order:**

1. merge `pkg-next` into `pkg` (nothing collides except `evidence/identity/README.md`,
   which pkg-next's copy replaces — it is a superset);
2. add `captures/land-capture-manifest.txt` once its gate has ended and it carries
   a `RESULT:` line, and copy the manifest landing's three door reports into
   `pkg/evidence/doors/` once its records door has run;
3. **set the repository variable before the fill, not after** —
   `gh variable set DOOR_MODEL --repo librationhq/platform --body fable`. The
   banner and the records brief both name the experiment; if the fill runs first,
   `DOORMODELVAR` prints `unset` and the banner contradicts the brief. This is the
   one ordering dependency I could not close from here;
4. let the capture-manifest landing merge, so the `MANIFEST_PREFIXES` guard passes.

---

## 6 · THE WINDOW

`build/free-tree-window-proof.sh`, changed only where it had become false:

1. **Header** — "the first landing merged on the App's APPROVE" → the **second**,
   after the one that taught the door to list captures; the package description
   now names the two before-objects, the refused body, and `harness/`.
2. **The protection check's message** — it said this landing "is the first under
   the flip (RUNBOOK step 9)". The check is unchanged (the reviews rule must be
   live); the message now reads "the flip (RUNBOOK step 9) has been undone",
   which is what a failure there would actually mean now.
3. **What must be staged** — added `evidence/identity/harness/DESIGN.md` and
   `…/research/probe-best-after-ci.md` to the `must` list, and an `ls` check for
   `protection-put-refused-*.json`.
4. **The case list** — a new arm `evidence/identity/harness/*` **before**
   `evidence/identity/*` (bash `case` takes the first match, and `*` spans `/`),
   counting `nharness` as well as `nid`.
5. **Expected counts** — `ncaps >= 27` ("the 27 captures measured missing on
   2026-09-09") was stale; now `>= 33`, measured 2026-09-10. Added
   `nharness >= 9`. `ndoors >= 1` kept, its message now naming the
   capture-manifest landing's reports, because that check is what stops this
   landing from opening with an empty `evidence/doors/`.
6. **The captures README re-derivation** — the replacement string closed its bold
   at "others**" and then opened a second, unclosed `**` at the end, leaving the
   migration's next clause ("Of those 50, **43 are…") rendering as bold. Fixed,
   and the clause is now explicitly framed: *"— 51 when the migration landed, and
   every count in the rest of this paragraph is over that day's 50; the section
   at the end of this file … counts what came after."* Run standalone on a clean
   clone with the merged package: the sentence re-derives to 90 files, the
   appended section is present once, the `**` count over the whole file is even.
7. **The `PY2` log entry** — rewritten: the second landing under the flip; the
   two before-objects and the refused body; the harness records and what they
   stand behind; the captures reaching the door "as names, a count and digests
   rather than as bytes"; the correction now says the migration's counts are left
   standing beside the re-derived sentence; "what is next" names the rulings of
   2026-09-08, 2026-09-09 **and 2026-09-10**. It counts `nharness` from the staged
   directory, so that number is derived too.

**The new FLOOR, re-measured exactly as the other windows do it.** The `PY2`
heredoc was extracted with the same `sed` range the other windows use, run
standalone against a **fresh clean clone** of `main` at `d859d82` (`git status
--porcelain` → 0 lines) with the merged package as `A` (33 gate captures, 9
harness records). The generated entry is **352 words**, with **no duplicated word
in a row**. `FLOOR = 352 − 6 = 346`, and the `FLOOR_MEASURED` comment above it
now records that clone, that sha, that date and that package.

I did not run the window itself: it requires `build/banner-proof.txt` and
`build/land-msg-proof.txt`, which only `--write` produces, and it writes into a
repository. `PY2` and `PYCAPS` were each run standalone on throwaway clones; the
whole file passes `bash -n`.

---

## 7 · THE BRIEFS

`build/proof/briefs/banner-door-proof-prompt.md` and
`records-door-proof-prompt.md`, modelled on `build/manifest/briefs/`.

Both carry the id-dot rule (with `packages/spine/pii.py`'s `PHONE` named as the
reason) and the retired-strings rule (never quoted, counts only, the exemption
scoped to `test_corpus.py`'s `stale` tuple and `fix_plan.md`). Both name the
never-open set, the read-only checkout, a distinct clone directory, a distinct
integer worker (banner 743, records 746), no DB suites, no `__pycache__` under
`build/`, and §4.10 write-as-you-go with exactly one last line.

The records brief carries the tokens `__PR__`, `__HEAD__`, `__BASE__`,
`__TOTAL__`, `__NDOORS__`, `__DOORNAMES__`, `__CAPTURE__`, and says two things
the brief required:

- **the door's own review on this pull request must be an APPROVE and must be the
  LATEST review** — `dismiss_stale_reviews` is on, so a review posted before the
  last push does not count and a later COMMENT or REQUEST_CHANGES by the App
  displaces the APPROVE;
- **`DOOR_MODEL=fable` is set for this pull request's run**, as the experiment
  `probe-best-after-ci.md` names; the door must read the variable live, read what
  actually served from the meta line, record both, and resolve the hedge no
  further than the run supports — including that a COMMENT (the "lack" outcome)
  means the pull request cannot merge, which is a cost of the experiment and not
  a refusal of the landing's records.

The briefs point the doors' own reports at `build/proof/doors/`. I did not create
that directory; it is not on my list.

---

## WHAT I COULD NOT VERIFY

1. **`land-capture-manifest.txt` is unfinished, and I cannot tell why.** It has no
   `RESULT:` line, has not grown since 14:43, and no pull request is open on
   `platform`. Whether the gate is still running, buffered, or died is not
   something I can establish without touching the landing in flight. Not staged.
2. **The manifest landing's door reports do not exist yet**, so `evidence/doors/`
   is empty and `NEWDOORS`/`DOORNAMES` fill as `0`/`none`. I could not stage them
   and could not check their bytes.
3. **The fill's live half is measured against today's world.** `APPREVIEWS 2`,
   `APPVERDICTS 1`, `Q2PR 143`, `SECRETS 3`, `REVIEWCOUNT 1`, `DISMISSSTALE true`
   were read live at ~15:00 on 2026-09-10 and will be re-measured when the
   coordinator runs the fill. I did not re-verify them a second time.
4. **`CAPBYTES` and `PREFIXES` were read from the STAGED manifest door**
   (`build/manifest/pkg/tools/door.py`), because `main` does not carry
   `MANIFEST_PREFIXES` yet. The real fill reads `main` and refuses until that
   landing merges. If the manifest landing's door changes either value before it
   merges, my dry-check figure is stale — the guard, not my number, is what will
   be true.
5. **I did not run the window end to end**, for the reason in §6. Its two Python
   blocks were run standalone; the shell path around them was not exercised.
6. **`DOORMODELVAR` reads `unset` today.** I did not set the repository variable —
   that is a live change to `platform` and not mine to make.
7. **The marker's own last line overreaches its run.** `proof-passed.marker` ends
   *"PROOF: the App's approving review satisfies required_approving_review_count=1
   **and the landed door posts as the App**"*, on a run whose Q2 line says
   `DEFERRED`. I did not edit the marker — it is a record. The banner and the land
   message avoid repeating that half, and the banner door brief asks the door to
   check that I did.
8. **Whether the served-model question is settled.** It is not, and nothing I
   staged settles it. The banner says NOT VERIFIED because the record says NOT
   VERIFIED.
9. **The exact number of research doors** behind `harness/DESIGN.md` (its header
   says three; two reports carry `RESEARCH COMPLETE`). Unresolved; nothing I wrote
   asserts a count.

---

## EVERY FILE I CHANGED

Created (20 files under a new directory):

```
build/proof/pkg-next/evidence/captures/land-capture-model.txt
build/proof/pkg-next/evidence/identity/README.md
build/proof/pkg-next/evidence/identity/harness/DESIGN.md
build/proof/pkg-next/evidence/identity/harness/manifest-DESIGN.md
build/proof/pkg-next/evidence/identity/harness/research/api-cost.md
build/proof/pkg-next/evidence/identity/harness/research/claude-code-github.md
build/proof/pkg-next/evidence/identity/harness/research/codex-github.md
build/proof/pkg-next/evidence/identity/harness/research/live-judgement-report-142.md
build/proof/pkg-next/evidence/identity/harness/research/live-judgement.md
build/proof/pkg-next/evidence/identity/harness/research/probe-best-after-ci.md
build/proof/pkg-next/evidence/identity/harness/research/probe-landed-argv.md
build/proof/pkg-next/evidence/identity/proof-passed.marker
build/proof/pkg-next/evidence/identity/proof-run-20260909T211351Z.txt
build/proof/pkg-next/evidence/identity/proof-run-20260909T211410Z.txt
build/proof/pkg-next/evidence/identity/proof-run-20260909T211508Z.txt
build/proof/pkg-next/evidence/identity/proof-run-20260909T213121Z.txt
build/proof/pkg-next/evidence/identity/proof-run-20260909T225355Z.txt
build/proof/pkg-next/evidence/identity/protection-before-20260910T071438Z.json
build/proof/pkg-next/evidence/identity/protection-before-20260910T073008Z.json
build/proof/pkg-next/evidence/identity/protection-put-refused-20260910T071438Z.json
```

Created (3 more):

```
build/proof/briefs/banner-door-proof-prompt.md
build/proof/briefs/records-door-proof-prompt.md
build/proof/MAKER-REPORT.md          (this file)
```

Rewritten (4):

```
build/banner-proof-draft.md
build/land-msg-proof-draft.txt
build/fill-banner-proof.py
build/free-tree-window-proof.sh
```

Nothing else. `build/proof/pkg/` was not touched (verified by mtime). No
`__pycache__` or `.pyc` anywhere under `build/`. The founder's checkout was read
through clones only and never written. The founder's ⌁/⚑ marks were not moved.

MAKER DONE
