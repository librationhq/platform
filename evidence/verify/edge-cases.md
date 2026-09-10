# RUNTIME EDGE-CASE TESTS — four cases, executed

**Model:** Claude Opus 5 (1M context) — `claude-opus-5[1m]`
**Effort:** highest
**Commit under test:** `2961a1f` (`2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`), `main`, clean
**Run:** 2026-09-10, `SPINE_TEST_WORKER=751`
**Working copies:** throwaway clones under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/edge751/`
(`repo` = 2961a1f for the test runs; `t2` = 2961a1f + four synthetic rename/filename arms).
The real repository was never written to; no git command changed its state.
Artifacts: `/Users/deepankerseth/Work/libration-campaign/build/verify/artifacts/edge-t*`.

---

## TEST 1 — THE ORACLE GAP, LIVE

### Environments built

```
/opt/homebrew/bin/python3.12 -m venv v312   →  Python 3.12.14, unicodedata 15.0.0
/opt/homebrew/bin/python3.14 -m venv v314   →  Python 3.14.3,  unicodedata 16.0.0

# the repo's real declared dependencies (packages/spine/pyproject.toml, and the
# same pins ai-code-gates.yml installs), into BOTH venvs:
v3XX/bin/pip install "psycopg[binary]==3.3.4" "fastapi==0.141.1" \
    "uvicorn==0.52.0" "procrastinate==3.9.0" "httpx==0.28.1"
```

Both installs resolved to byte-identical package sets (psycopg 3.3.4 + psycopg-binary
3.3.4 + psycopg-pool 3.3.1, fastapi 0.141.1, starlette 1.6.0, pydantic 2.13.5, …).
So `test_pii`'s `import psycopg` resolves under both — no bare-interpreter false red.

Live Postgres for the DB-backed suites: `spine-intake-test-pg-751` on port 6252,
started and torn down by `db_util` itself. No other worker's container was touched
(`spine-intake-test-pg-732` was up throughout and is untouched).

### What I ran

```
# from the clone root, for each of v312 and v314:
SPINE_TEST_WORKER=751 NO_COLOR=1 PYTHON_COLORS=0 \
  <venv>/bin/python -m unittest -v <suite>
```

Suites chosen by grepping the tree for the sensitive surfaces —
`grep -rln 'unicodedata' --include='*.py' .` →
`packages/spine/reasons.py`, `packages/spine/intake/tripwire.py`,
`packages/spine/intake/damper.py`, `packages/spine/tests/corpus_harness.py`,
`test_corpus.py`, `test_intake.py`, `test_damper.py`; plus
`grep -rln 'isalpha\|casefold\|normalize(\|NFKC\|NFKD\|isprintable\|isalnum'` →
adds `packages/spine/api/app.py`, `test_console_design.py`, `test_health_seam.py`.

| suite | py3.12 / Unicode 15.0.0 | py3.14 / Unicode 16.0.0 |
|---|---|---|
| `test_fictional_register` | Ran 12 — OK | Ran 12 — OK |
| `test_console_design` | Ran 20 — OK | Ran 20 — OK |
| `test_pii` | Ran 14 — OK | Ran 14 — OK |
| `test_corpus -k STALE_REFUSAL` | Ran 1 — OK | Ran 1 — OK |
| `test_corpus` (whole file) | Ran 53 — OK | Ran 53 — OK |
| `test_damper` | Ran 60 — OK | Ran 60 — OK |
| `test_intake` | Ran 18 — OK | Ran 18 — OK |
| `test_health_seam` | Ran 31 — OK | Ran 31 — OK |
| `test_reason_visible` | Ran 22 — OK | Ran 22 — OK |
| `test_api` | Ran 20 — OK | Ran 20 — OK |
| `test_suite_integrity` | Ran 6 — OK | Ran 6 — OK |

**Every suite green on both oracles: 11 invocations, 257 test executions per
interpreter, 0 failures, 0 errors, counts identical.**
Artifact: `artifacts/edge-t1-suite-matrix.txt`.

### The suites are not the whole question — so I differenced the tree itself

A green suite only proves no *assertion* moved. The founder's question is whether
the *tree* diverges. So I ran the tree's own text through the tree's own live
predicates on both interpreters and compared digests
(`edge751/probe.py`, then `edge751/iso.py` for isolation):

* every distinct character occurring anywhere in 979 UTF-8 files of the tree
  (446 of them), scored on `isalpha/isdigit/isnumeric/isalnum/isprintable/isspace`,
  `category/combining/east_asian_width`, `casefold/lower/upper`,
  `NFC/NFD/NFKC/NFKD`, `numeric`;
* every one of 381,562 lines, plus all 5,894 strings in the 13 corpus JSON files,
  fed through the **imported production functions**: `tripwire.tripwire_hit`,
  `tripwire._fold`, `damper.priority_of`, `damper.content_key`,
  `damper._script_evidence`, `damper._looks_lep_or_low_confidence`,
  `reasons.has_visible_character`.

Excluded from the walk by my ground rules, and stated so it is not read as a
whole-tree claim: `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`,
`DOSSIER*`, `crucible/ANSWERS*`, `.env*`. Two files were undecodable on both.

**Digests (artifacts `edge-t1-probe-py312-unicode15.json` / `-py314-unicode16.json`):**

| digest | 15.0.0 vs 16.0.0 |
|---|---|
| character-property table over the tree's 446 chars | **DIFFERS** |
| `tripwire.tripwire_hit` over 387,456 strings | **DIFFERS** |
| `tripwire._fold` | **DIFFERS** |
| `damper.priority_of` | **DIFFERS** |
| `damper.content_key` | **DIFFERS** |
| `damper._script_evidence` | identical |
| `damper._looks_lep_or_low_confidence` | identical |
| `reasons.has_visible_character` | identical |

### Isolated: four code points, three lines

`artifacts/edge-t1-chars.diff` — exactly four of the tree's 446 characters moved:

| code point | 15.0.0 | 16.0.0 |
|---|---|---|
| **U+0897** ARABIC PEPET | `Cn`, combining 0, `isprintable` **False** | `Mn`, combining **230**, `isprintable` **True** |
| **U+1C89** CYRILLIC CAPITAL LETTER TJE | `Cn`, `isalpha` **False** | `Lu`, `isalpha` **True**, casefolds to U+1C8A |
| **U+1C8A** CYRILLIC SMALL LETTER TJE | `Cn`, `isalpha` **False** | `Ll`, `isalpha` **True** |
| **U+5146** CJK IDEOGRAPH-5146 (兆) | `unicodedata.numeric` = **10^12** | `unicodedata.numeric` = **10^6** |

Where they live in the landed tree:

```
U+0897  evals/records/door-the-unicode-table-round-2026-08-30.md:549
        exchange/QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md:152
U+1C89  packages/spine/intake/tripwire.py:215
U+1C8A  evals/records/door-the-unicode-table-round-2026-08-30.md:87
U+5146  packages/spine/tests/corpus_harness.py:1815
        packages/spine/tests/test_corpus.py:1073
```

`artifacts/edge-t1-lines.diff` — exactly three lines of the tree produce different
output from the live guards. Verdict fields are `tripwire_hit / priority_of /
sha1(content_key) / sha1(_fold)`:

```
< tripwire.py:215                                  True   tripwire_lexicon    edacbb1ff36c  c9fa16119319
> tripwire.py:215                                  False  lep_low_confidence  0a10a6394259  a24bc5ef36bc
< door-the-unicode-table-round-2026-08-30.md:549   False  lep_low_confidence  0679ba5ca9c3  baf82b464fbf
> door-the-unicode-table-round-2026-08-30.md:549   False  lep_low_confidence  0679ba5ca9c3  9c5a117c6043
< QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md:152      False  lep_low_confidence  8d515ab5ad8f  98b49c211f79
> QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md:152      False  lep_low_confidence  8d515ab5ad8f  0f4c9987b713
```

(`<` = 3.12/15.0.0, `>` = 3.14/16.0.0.)

The two U+0897 lines move only the `_fold` digest: `_fold` drops characters by
combining CLASS, and U+0897's class went 0 → 230, so 16.0.0 folds it away and
15.0.0 keeps it. Neither flips a verdict.

**The one that flips a verdict is `packages/spine/intake/tripwire.py:215` — the
production tripwire's own source comment.** It carries the specimen
`tripwire_hit('<U+1C89>gas')`, and running the real imported `tripwire_hit` over
that line reproduces the divergence the comment above it documents:

* **3.12 / Unicode 15.0.0 → `tripwire_hit` TRUE, `priority_of` `tripwire_lexicon`**
* **3.14 / Unicode 16.0.0 → `tripwire_hit` FALSE, `priority_of` `lep_low_confidence`**

U+1C89 is unassigned at 15.0.0 (not `\w`, so `\bgas\b`'s boundary holds and the
lexicon term fires) and a letter at 16.0.0 (`\w`, so the boundary is killed and it
does not fire). The tree's own comment at `tripwire.py:207-231` states this,
with its own measured counts (5,026 code points disagree through the real
function). My run is an independent reproduction of that claim on the landed bytes.

### Verdict — TEST 1: **CONFIRMED** (the gap is real, it bites the tree's bytes today, and it does not bite any assertion)

The two oracles do not merely differ in theory: four code points present in the
landed tree carry different Unicode properties under them, and three landed lines
— one of them the safety tripwire's own source — score differently through the
production guards, with one flipping a live safety verdict from `tripwire_lexicon`
to `lep_low_confidence`. **But no test feeds tree source text through those
predicates, so all 11 suites (257 test executions) are green with identical counts on both.**
Consequence: `land.sh`'s warning is accurate and load-bearing — the tree contains
inputs the two oracles read differently — yet a green local gate at 2961a1f is not
today hiding a CI red, because nothing asserts on those three lines.

---

## TEST 2 — A RENAME INTO A MANIFESTED PREFIX

Four arms, each a real commit on a throwaway clone of 2961a1f, each judged by
**the door's own entry point** (`python tools/door.py --dry-run --base … --head …`),
which runs `build_brief` and writes the brief without calling any model and
without a token. Nothing was posted anywhere.

### Arm A — a 1.39 MB file renamed INTO `evidence/captures/`

```
git mv fix_plan.md evidence/captures/fix_plan.md          # 1,391,597 bytes
git diff --name-status BASE...armA                        →  R100  fix_plan.md  evidence/captures/fix_plan.md
git diff --name-status BASE...armA -- . ':(exclude)evidence/captures/'   →  D  fix_plan.md
git diff BASE...armA                                  |wc -c  →         143
git diff BASE...armA -- . ':(exclude)…'               |wc -c  →   1,412,266
```

**The worry is real and measured: the EXCLUDED diff is 1,412,266 bytes against a
FULL diff of 143 — 9,876× larger.** The `:(exclude)` pathspec filters the *new*
side out, git can no longer pair the rename, and what was a one-line `R100` header
becomes the whole old body as deletion lines.

`tools/door.py --dry-run`:

```
-- could not judge: the diff is 1,412,266 bytes, over the 800,000-byte cap this
   door can read whole; it needs a door with a human hand
EXIT=2
```

Report written (`artifacts/edge-t2-armA-exit2-report.md`) says in the door's own
words: *"exit 2 — this is not a verdict and the workflow posts it as a COMMENT,
never an APPROVE or a REQUEST_CHANGES."* **The claimed failure direction holds.**

### Arm B — a 189 KB file renamed INTO the prefix (under the cap)

```
git mv packages/spine/tests/test_confession.py evidence/captures/test_confession.py
full diff 213 bytes  ·  excluded diff 193,003 bytes  ·  3,251 deletion lines (file is 3,250 lines)
tools/door.py --dry-run  →  EXIT=0, brief written, 196,569 bytes of user turn
```

Header: `manifested: 1`. The manifest block reads

```
MANIFESTED EVIDENCE (1 path(s); their bytes are not in this brief — …):
R  evidence/captures/test_confession.py  189531 bytes  sha256 19d15c26…76eb
```

**and the same 189,531 bytes ARE in the brief**, inlined under the old path as a
full deletion (probed by grepping a distinctive interior line of the file in the
written brief: found). So under the cap the rename produces a brief that (a) tells
the judge those bytes are absent while they are present, and (b) shows the judge a
3,250-line test file being deleted with no addition anywhere in `THE DIFF`. The
mitigation, and it is real: the `PATHS CHANGED` block is built *without* the
exclude pathspec, so it still shows `R100 old → new` and a careful judge can
reconcile the two. Artifact: `artifacts/edge-t2-armB-header.txt`.

### Arm C — capture filenames git C-quotes

Four files added under `evidence/captures/` in one commit: a name with a **space**,
one with **non-ASCII** (`é`), one with a **double-quote**, one with a **backslash**.

```
git -c core.quotePath=false diff --name-status BASE...armC     # what door.py runs
A  "evidence/captures/back\\751.txt"
A  evidence/captures/land capture 751.txt
A  evidence/captures/land-capture-é-751.txt
A  "evidence/captures/quote\"751.txt"

git diff BASE...armC -- . ':(exclude)evidence/captures/'  →  0 bytes
tools/door.py --dry-run  →  EXIT=0, header says `manifested: 2`
```

| filename | manifested? | inlined? |
|---|---|---|
| space | **yes** (323 bytes + sha256) | no — correct |
| non-ASCII `é` | **yes** (324 bytes + sha256) | no — correct; `core.quotePath=false` does its job |
| double-quote | **NO** | **NO** — neither |
| backslash | **NO** | **NO** — neither |

`core.quotePath=false` suppresses quoting of *non-ASCII* only. Git still C-quotes a
path containing `"`, `\`, or a control character, so `path.startswith("evidence/captures/")`
is False (the string starts with `"`) and the path is not manifested — while the
`:(exclude)` pathspec, which matches real paths, still keeps it out of the inlined
diff. The name appears in `PATHS CHANGED` (quoted) and **nowhere else: no size, no
digest, no bytes.** The brief's own sentence to the judge — *"the diff below is
`git diff base...head` in full for every path outside the manifested prefixes; if
it is not, refuse"* — is false for these two, and this arm **exits 0**, i.e. it is
a brief the door would go on to judge. Artifact: `artifacts/edge-t2-armC-brief.txt`.

### Arm D — the reverse: a capture renamed OUT of the prefix

```
git mv evidence/captures/README.md packages/README-moved-751.md
full diff 173 bytes  ·  excluded diff 16,495 bytes  ·  header says `manifested: 0`
tools/door.py --dry-run  →  EXIT=0
```

Symmetric and benign: the old path is under the prefix but `field[-1]` is the new
path, so nothing is manifested, and the body is inlined whole as an addition —
counted against the cap and visible to the judge.

### Verdict — TEST 2: **CONFIRMED, with one qualification the record does not carry**

The rename-into-a-manifested-prefix worry is real and reproduced: the excluded diff
was 9,876× the full diff, it breached the cap, and it failed toward **exit 2 / a
COMMENT — never a false approve**, exactly as claimed. The qualification: *under*
the cap (arm B) it does not fail at all — it produces an exit-0 brief whose manifest
tells the judge bytes are absent that are inlined a few kilobytes below under the
old name; and the sibling filename case is worse than "manifested or inlined" — a
capture whose name contains `"` or `\` is **neither**, on an exit-0 brief.
Consequence: the claimed safety holds only for the over-cap case; two exit-0 paths
put a false sentence, or an entirely unjudged file, in front of the door.

---

## TEST 3 — CLOCKS

### The mechanism, confirmed at its source

`RECORD_TZ` is not in the repository at all (`grep -rn RECORD_TZ` over the tree →
zero hits). It lives in the campaign's fill script,
`/Users/deepankerseth/Work/libration-campaign/build/fill-banner-ruling.py:32`:

```python
RECORD_TZ = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
...
note("PROOFDATE",    _putc.astimezone(RECORD_TZ).date().isoformat(),
     "…rendered at +05:30 — the day the record itself dates that run")
note("PROOFDATEUTC", _putc.date().isoformat(),
     "the same stamp's calendar day in UTC — the marker's own clock")
```

So the fill deliberately renders **both** and the banner is meant to print both.
The repository's own commit stamps are a third clock and are all `+05:30`
(`git log --format=%cI` → `…+05:30` throughout), which is offset-labelled and
unambiguous.

### What I ran

```
edge751/clocks.py <clone>        # saved as artifacts/edge-t3-clock-audit.py
```
It walks every UTF-8 file in the landed tree (same ground-rule exclusions as
TEST 1), finds every `YYYY-MM-DDTHH:MM:SSZ`, collects every bare `YYYY-MM-DD`
within ±3 lines, and reports each that disagrees with the timestamp's **UTC**
date — flagging whether it equals the **+05:30** date instead.
Full output: `artifacts/edge-t3-clock-audit.txt`.

**19 timestamp/date pairs disagree. 8 are true +05:30 rollovers.** Five
unparseable specimens (deliberate bad stamps in `test_workorder.py`,
`contract.py`, `BOOK_0_MANIFEST.md`, `test_crucible_boot.py`) were skipped and named.

### Every rollover site, checked by hand

| site | stamp | date printed | discloses its clock? |
|---|---|---|---|
| `fix_plan.md:214` | `2026-09-09T22:55:27Z` | 2026-09-10 | **YES, fully** — *"2026-09-09 by UTC, 2026-09-10 by the clock the campaign's records keep"* |
| `evidence/doors/banner-door-proof.md:276-277` | same | 2026-09-10 | **YES** — the door re-derived it: *"22:55:27Z on 2026-09-09 is 04:25 IST on 2026-09-10; the banner states both rather than choosing"* → OK |
| `evidence/doors/scripts-door-proof.md:523,592,596` | same | 2026-09-10 | **YES** — quotes the both-clocks sentence and adds ADVISORY A8 on the derivation's warrant |
| `evidence/identity/harness/research/live-judgement.md:3` | `2026-09-09T23:30:09Z`–`23:41:49Z` | **2026-09-10** | **PARTIAL** — the instants are labelled `UTC`; **the date is not** |
| `evidence/identity/harness/research/api-cost.md:133` | `2026-09-09T22:58:05Z` | 2026-08-11 (window start) | n/a — no rendering of that stamp; false positive |
| `evals/records/door-d132-2026-08-26.md:38` | `2026-08-25T21:16:22Z` | 2026-08-26 | **NO** — and it changes the meaning; see below |

### The one that is actually wrong: `evals/records/door-d132-2026-08-26.md:38`

Verbatim (a landed door record, check C9 — "NO TRANCHE RE-FIRE: CONFIRMED"):

> `cmp` → the-62-2026-08-25.json byte-equals the-62-2026-08-25-stop3.json;
> `cases_run: 13`, `ran_at` frozen at 2026-08-25T21:16:22Z. Additionally,
> run62.sh's default OUT is `evals/records/the-62-$(date -u +%Y-%m-%d).json`
> and no `the-62-2026-08-26.json` exists — a re-fire today would have created one.

The corroborating leg names the file a re-fire *would* have written. `run62.sh`
names it with **`date -u`**. The record's own commit is
`author 2026-08-26T03:47:33+05:30 = 2026-08-25T22:17:33Z` (author date equals
committer date — no rebase artifact), so at every moment the door could have been
writing, **`date -u +%Y-%m-%d` printed `2026-08-25`**. A re-fire then would have
written `the-62-2026-08-25.json` — **a file that already existed and is the very
file the sentence's own `cmp` is about.** The absence of `the-62-2026-08-26.json`
therefore corroborates nothing; the check is void, because "today" was taken on
the +05:30 clock while the filename it predicts is minted on UTC. The record names
no clock anywhere — its header is *"DOOR VERDICT — D-132 landing …, 2026-08-26"*
and carries no time-zone statement. No correction exists anywhere in the tree
(`grep -rn "the-62-2026-08-26"` over all `.md` returns only this line).
The C9 verdict's primary grounds (`cmp` byte-equality, frozen `ran_at`) are
untouched; only the "Additionally" leg is void.

### Already found and cured — recorded so it is not re-reported as new

`evidence/doors/banner-door-arch-round4.md:722` (V86) reads
`#119, created 2026-09-05T14:12:38Z = 07:12 local — so the ruling was made before
07:12 local on 2026-09-05, which is the morning`. Driven: `gh pr view 119
--json createdAt` → `2026-09-05T14:12:38Z` (the UTC half is right); at `+05:30`
that is **19:42:38 — evening**, and 07:12 local would be `01:42:38Z`. A 12.5-hour
error, not a day. **Round 5 caught it** (`banner-door-arch-round5.md:525-548`,
CNV7: *"its arithmetic used the wrong clock … COULD NOT VERIFY"*) and the maker
recorded the correction (`evidence/makers/COORD-BANNER_DOORED_2026-09-07.md:58-62`).
Round 4's own text still carries the wrong sentence with **no in-file pointer** to
the correction — deliberate, since door reports land verbatim, but a reader who
opens round 4 alone meets a false hour.

There is **no landed statement of a repository-wide clock convention.** Every
disclosure is local to the sentence that needs it.

**Scope limit, stated so this is not read as more than it is:** this audit can only
see a date that sits within ±3 lines of a UTC timestamp. A date rendered at +05:30
with no UTC stamp nearby is invisible to it, and there is no way to detect one from
the text alone.

### Verdict — TEST 3: **CONFIRMED, one live defect**

Of the 8 landed +05:30 rollovers, six disclose both clocks explicitly (the
well-known `22:55:27Z` / `2026-09-10` pair is stated in both registers at every one
of its five sites and was already re-derived by a door), one discloses partially
(`live-judgement.md:3` labels its UTC instants but not its date), and **one is
wrong with a consequence and undisclosed and uncorrected**:
`evals/records/door-d132-2026-08-26.md:38` predicts a `date -u`-named file using
the local date, so its no-re-fire corroboration checks a filename that could not
have appeared. Consequence: one landed door's supporting leg is void; its verdict
still stands on its other two grounds, and a one-line correction closes it.

---

## TEST 4 — THE PLACEHOLDER GUARD AND CARRIED DOOR REPORTS

### What I ran (repository tree only, as asked)

```
grep -rn '__\[A-Z\]\[A-Z0-9_\]\*__\|__\[A-Z_\]\*__' <clone>          # every token-regex site
grep -rn 'evidence/doors/' --include='*.py' --include='*.sh' --include='*.yml' | grep -i 'startswith|exempt|verbatim'
# and, for every landed file carrying the regex: does it also walk a tree?
grep -c 'os.walk\|rglob\|find \.\|git ls-files' <each>
```
Full inventory: `artifacts/edge-t4-repo-guard-inventory.txt`.

### The answer, from the repository tree alone

**There is no `evidence/doors/` exemption anywhere in the repository at 2961a1f —
and there is no whole-tree placeholder guard either.** Every one of the 28
token-regex occurrences in the landed tree is one of:

* **`tools/session.py:277`** — `_FILL_MARKER`, consumed only by `fill_markers()`,
  called only at `session.py:1808` over
  `FILL_WATCHED = ("START_HERE.md", "session/HANDOFF_LOG.md", "session/STATE.toml")`.
  **Three named files. It never looks at `evidence/`.**
* **10 landed window scripts under `evidence/briefs/`** — each greps a *named*
  banner/land-message pair, and the largest
  (`free-tree-window-arch.sh:65-90,730`) greps `START_HERE.md`,
  `session/STATE.toml` and `session/HANDOFF_LOG.md`. Its own comment says why:
  *"a package-wide sweep flags `tools/session.py`, which contains the marker pattern
  inside the code that implements this very check … A checker that cries wolf on its
  own implementation is a checker someone turns off."*
* **`exchange/THE_HANDOFF.md:933`** — a documented example line.
* **16 lines inside 8 landed door reports** quoting the pattern as prose.

**Zero landed files combine a tree walk with the token regex.** `os.walk`/`rglob`
count is 0 in both `tools/session.py` and `free-tree-window-arch.sh`.

The whole-tree guard **and** its cure both live only in the machine-local campaign
directory. The cure is at
`/Users/deepankerseth/Work/libration-campaign/build/free-tree-window-ruling.sh:88-93`
(the newest window script, written today):

```python
if rel.startswith("evidence/doors/"):
    # A carried door report is a verbatim record: §4.7 check 2 compares its
    # bytes to the door's own original, and a token it carries is a quotation
    # …, not a blank this landing left. Counted and reported, never filled.
    quoted += len(found); continue
```

Nothing byte-like to it exists in the repository. The landed tree already carries
**29 token-bearing files under `evidence/doors/` and `evidence/briefs/`** — proof
that the guard the campaign runs did let them through, and that no landed guard
objects to them.

### Would the campaign's unlanded door reports trip it?

Three campaign files quoting token names are **not yet in the repository**, and
they are exactly what the next landing carries:

| file | tokens quoted | stages into | under the CURED guard |
|---|---|---|---|
| `build/ruling/doors/banner-door-ruling.md` | 2 (incl. one of the two the refusal was about) | `evidence/doors/` | **exempt — passes** |
| `build/ruling/doors/code-door-ruling.md` | 8 (`__FLIPDATE__`, `__PROOFDATE__`, `__STALESIX__`, `__NEWTOKEN__`, `__TOKEN__`, `__LIKE_THIS__`, `__PR__`, `__SHA__`) | `evidence/doors/` | **exempt — passes** |
| `build/ruling/briefs/records-door-ruling-prompt.md` | 7 (`__BASE__ __CAPTURE__ __DOORNAMES__ __HEAD__ __NDOORS__ __PR__ __TOTAL__`) | **`evidence/briefs/`** | **REFUSES** |

The exemption is `rel.startswith("evidence/doors/")` — **`evidence/briefs/` is not
covered**, and the guard's other escape ("the token is already in the same file on
`main`") cannot save a file entering `main` for the first time: `git show main:<rel>`
exits non-zero, `on_main` is empty, and every token found is `bad`. That third file
is not hypothetical — `evidence/briefs/` already holds 12 landed door-prompt `.md`
files carrying tokens, every one of which is on `main` and therefore silently kept.

(`build/banner-door-draft.md`, 6 tokens, is an unstaged working draft.)

### Verdict — TEST 4: **CONFIRMED that the exemption is machine-local only; the feared recurrence is REFUTED, and replaced by a narrower live one**

No exemption and no whole-tree placeholder guard is landed at 2961a1f, so nothing
in the repository can produce that refusal — the buildout's first landing will not
hit it *from the tree*. It recurs only if the next window script is re-derived with
a whole-tree sweep and without the exemption; copied from
`build/free-tree-window-ruling.sh` it inherits the cure, copied from a landed brief
it inherits no sweep at all. Consequence: the real exposure is not the two carried
door reports (both exempt) but `build/ruling/briefs/records-door-ruling-prompt.md`,
which quotes 7 token names into `evidence/briefs/` — outside the exemption — and
**will refuse the next landing** unless the exemption is widened to
`evidence/briefs/` or that brief is filled.

---

## The four verdicts

1. **TEST 1 — CONFIRMED.** The oracle gap is real and it reaches this tree's bytes: four code points present in the landed tree moved between Unicode 15.0.0 and 16.0.0, and `packages/spine/intake/tripwire.py:215` flips a live safety verdict (`tripwire_lexicon` → `lep_low_confidence`) between the two interpreters — while all 11 suites stay green with identical counts on both, because nothing asserts on it.
2. **TEST 2 — CONFIRMED, with a qualification.** A rename into `evidence/captures/` made the excluded diff 9,876× the full diff and blew the cap, failing to exit 2 / a COMMENT exactly as claimed — but under the cap the same rename yields an exit-0 brief whose manifest tells the judge bytes are absent that are inlined below, and a capture named with `"` or `\` is neither manifested nor inlined.
3. **TEST 3 — CONFIRMED, one live defect.** Six of the eight landed +05:30 rollovers name both clocks; `evals/records/door-d132-2026-08-26.md:38` names none and predicts a `date -u`-minted filename from the local date, voiding its own corroboration.
4. **TEST 4 — CONFIRMED (machine-local only); the feared recurrence REFUTED.** No exemption and no whole-tree guard is landed; the live exposure is the unlanded records-door prompt, which stages into `evidence/briefs/`, outside the exemption, and will refuse.

---

## Hygiene, on the record

* `/Users/deepankerseth/Work/Libration AI Platform` is still at `2961a1f`, `main`,
  `git status --porcelain` empty. No git command ran against it that changes state;
  the only writes anywhere were to my own throwaway clones under
  `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/edge751/`. `cold-clone` and
  `awkward-clone` were never opened.
* Every test ran with `SPINE_TEST_WORKER=751`; the container
  `spine-intake-test-pg-751` (port 6252) was created and torn down by `db_util`
  itself and is gone. **`spine-intake-test-pg-732` was up before, during and after
  this work and was never touched.**
* No model was called and nothing was posted: `tools/door.py` was driven only with
  `--dry-run`, which the file's own docstring calls *"the one exit 0 that is not a
  model's verdict"*.
* Two `__pycache__` directories exist under `build/arch/` — `tools/` (5 Sep 22:07)
  and `packages/spine/tests/` (6 Sep 20:16). **They predate this session by four
  and five days and are not mine**; I ran every interpreter with `-B` and from a
  clone, and left them alone rather than deleting another hand's files.
* No secret, key, token or person-data is reproduced here. The two retired claim
  strings `test_corpus.py`'s `stale` tuple forbids are referred to by name only and
  appear nowhere in this report or its artifacts (verified by grep).
