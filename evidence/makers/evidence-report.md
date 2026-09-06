# EVIDENCE MIGRATION — maker's report (COMPLETE, written as I went)

Started 2026-09-05. Maker of the `evidence/` staging tree.
Ordered by: **ruling 3 of 2026-09-05**, `/Users/deepankerseth/Work/libration-campaign/build/RULINGS_2026-09-05.md`:

> **THE CAMPAIGN'S EVIDENCE — RULED: MOVE ALL OF IT INTO THE REPOSITORY, UNDER `evidence/`.**
> The gate captures, the door reports and the drafted briefs lived in
> `~/Work/libration-campaign`, outside version control, so a harness on another machine or a
> fresh clone had none of them and the campaign's own checker asserted against files it could
> not see. All of it lands. The hand greps every file for credentials and person-data before
> the landing.

- Source: `/Users/deepankerseth/Work/libration-campaign`
- Staging target: `/Users/deepankerseth/Work/libration-campaign/build/evidence/`
- Repo under measurement (NOT touched): `/Users/deepankerseth/Work/Libration AI Platform`

**Nothing is deleted from the source. Nothing is written into the repository.**

## Reading log

(appended as I go)

- `build/RULINGS_2026-09-05.md` — ruling 3 read whole; quoted above verbatim.
- `BOOT_PROMPT.txt` — names the repo path `/Users/deepankerseth/Work/Libration AI Platform`.
- `captures/README-captures.md` — carries the killed-gate definition and the
  `TRUNCATED-SNAPSHOT` trap. Must be reproduced verbatim in the captures README.
- `NEXT_FREE.md` — the worker-id ledger; names `briefs/` as its own driver.
- `exchange/check_handoff.py` (tracked, byte-identical to the source copy) — its
  `WORK` constant and `WORK_MUST_EXIST` list are the load-bearing shape constraint.
- `handoff-sections/*.md` (13) + `THE_HANDOFF.md` — proved byte-exact by concatenation.
- `doors/banner-door-letter-records.md` §L9 — carries the superseded window script's
  defect verbatim, which is why that script need not land.
- `records-2026-09-03/staging/` (32 files) — proved a duplicate of tracked content by hash.

---

# 1. THE SOURCE, MEASURED

`/Users/deepankerseth/Work/libration-campaign`, excluding `build/` (my own staging
area) and `.DS_Store`:

**216 files, 4,407,587 bytes.**

| group | files |
|---|---:|
| `captures/` | 50 |
| `doors/` | 14 |
| `briefs/` | 45 |
| `records-2026-09-03/` | 68 (36 top-level + 32 under `staging/`) |
| `handoff-sections/` | 13 |
| top level | 26 |

Duplicate detection was done by **hash, not by name**: all 216 source files and all
692 files in `git ls-files` were hashed with `shasum -a 256` and joined on the hash.

---

# 2. THE DISPOSITION — every source file

**156 MOVE · 44 SKIP-ALREADY-IN-REPO · 15 SKIP-SUPERSEDED · 1 SKIP-DUPLICATE-IN-SET · 0 SKIP-UNSAFE. Sum = 216.**

A fifth category was needed. `briefs/door-manifest-rows-report.md` is not already in
the repository and is not superseded — it is a door report misfiled among the briefs,
byte-identical to the copy in `doors/` that lands. Forcing it into one of the four
given boxes would have misdescribed it, so it is named for what it is.

The complete 216-row table is the appendix at the foot of this report (§2.1). The rules, stated once:

| decision | count | rule |
|---|---:|---|
| MOVE | 156 | primary campaign evidence with no byte-identical twin in the repository |
| SKIP-ALREADY-IN-REPO | 44 | byte-identical (sha256) to a file `git ls-files` already carries |
| SKIP-SUPERSEDED | 15 | 13 `handoff-sections/` + 1 letter draft + 1 window script (see §2.2) |
| SKIP-DUPLICATE-IN-SET | 1 | byte-identical to another file in this same set, which lands |
| SKIP-UNSAFE | 0 | **nothing was withheld for a credential or person-data** |

## 2.2 The four judgment calls, and why

**`records-2026-09-03/staging/` — all 32 files SKIP.** The brief warned that "much of
it" is a staging copy that already landed. Measured: **all 32 of 32** are
byte-identical to tracked files — 1 under `crucible/`, 6 at `exchange/` top level, 8
under `exchange/letter-drafts-2026-09-03/`, 12 `wc_*.json` and 5 `_tools/` files under
`exchange/worst-case-cases-2026-09-03/`. 1+6+8+12+5 = 32. Not "much of it" — all of it.
Re-landing would put a second copy of 32 tracked files under a path saying "staging".

**`handoff-sections/` — all 13 SKIP-SUPERSEDED, and the proof is exact.**
`cat handoff-sections/*.md` reproduces `THE_HANDOFF.md` **byte-for-byte**: both
sha256 `6a7d5f49220b76d628df2934b54895540c915f230e4910debe3414bba002f6c2`, `cmp` exit 0.
That is also the sha256 of the tracked `exchange/THE_HANDOFF.md`. The sections carry
**zero** bytes not in the repository. Landing them would put a second, silently-driftable
copy of an 87,830-byte tracked document beside the original — the exact failure mode
this migration exists to end. Nothing in the repository references `handoff-sections/`.
The decomposition is not lost: it is recorded in `MANIFEST.md` (the boundaries are the
`---` rules opening sections `01a` and `02`–`11`, plus one that is not a rule — `01b`
begins at `### 1.4 The docket, in his order`).

**`THE_FOUNDERS_LETTER_draft_2026-09-03.md` — SKIP-SUPERSEDED.** 215 lines / 23,825 B
against the tracked `crucible/THE_FOUNDERS_LETTER.md` at 215 lines / 24,070 B. Diffed:
**one line**, the preamble's tense. The draft says the file *"returns for his hand
before it enters the book"*; the landed version says it *"returned … and entered on
his word the same night: 'Yes, enter it as assembled' (ruling 29 of 2026-09-03)."*
The landed file is the draft plus the founder's ruling.

**The three name collisions I nearly clobbered — see §5, accounting item 1.**
Three files exist twice in the source with the same name and different content. Two
(`banner-letter-records.txt`, `land-msg-letter-records.txt`) **both land**, in dated
subdirectories, because the difference between them is the record of what a banner
door refused. One (`free-tree-window-letter-records.sh`) does not: the earlier copy
points `S=` at a wiped session scratchpad and guards collisions on 2 of the 32 paths
it copies; the later one points somewhere real and guards all 32. A `.sh` in a
repository whose paths resolve to nothing is a foot-gun, and its only unique content —
the defective guard, the cured replacement, and the two `mktemp -d` runs that drove
it — is quoted verbatim in `doors/banner-door-letter-records.md` §L9, which lands.

---

# 3. THE SWEEP

Run over all **172** candidates (216 minus the 44 already-tracked duplicates),
case-insensitively, then **re-run over the 161 files that actually land**.

**Counts are given three ways, because they differ and a sweep reporting one number
without saying which is unreadable.** *Files* = files with ≥1 match. *Lines* =
matching lines summed. *Occurrences* = matches summed.

| pattern | files | lines | occ. | classification |
|---|---:|---:|---:|---|
| `sk-` | 9 | 26 | 29 | **all prose false positives.** Split exactly: **9** = the Codex CLI flag `--a`**sk-**`for-approval`; **5** = its config value `di`**sk-**`full-read-access`; **2** = the word "ta**sk-**completion"; **13** = door reports quoting the pattern itself while narrating their own earlier sweeps. 9+5+2+13 = 29. |
| `ghp_` | 4 | 4 | 4 | four door reports listing the patterns *they* swept for. No token. |
| `AKIA` | 4 | 4 | 4 | same — door reports naming the pattern. |
| `xox` | 2 | 2 | 2 | same. |
| `BEGIN [A-Z ]*PRIVATE KEY` | 0 | 0 | 0 | — |
| `password` | 48 | 48 | 48 | **all prose false positives.** Split exactly: **43** = one vitest test name inside gate captures, `> shows the RETIRED password door and the …`, one per capture file — the product's own retired-password-door feature; **5** = door reports naming the pattern. 43+5 = 48. |
| `api[_-]?key` | 4 | 4 | 4 | door reports naming the pattern. |
| `secret` | 10 | 14 | 15 | 8 in door reports, 3 in briefs (product vocabulary), 1 in `banner-rulings.md` (a founder ruling *about* secrets), 1 in `CODEX_FACTS.md`, 1 in `CODEX_HELP_VERBATIM.txt` — the feature-flag row `secret_auth_storage stable false`, a flag name. 8+3+1+1+1 = 14 lines. |
| `token` | 59 | 71 | 74 | the product's `/n/{token}` opaque-link design, the CLI's `--remote-auth-token-env` and `token_budget` flag names, vitest test names, door reports. **No token value.** |
| `Bearer ` | 0 | 0 | 0 | zero **case-sensitively**. Case-insensitive `bearer ` matches 3×, all the phrase "bearer token" in a flag's *description*. |
| `@gmail` | 0 | 0 | 0 | — |
| `@libration` | 0 | 0 | 0 | — |
| any e-mail | 32 | 34 | 34 | **all 34 are `noreply@anthropic.com`**, the commit trailer inside captures and land-msgs. **No human address anywhere.** |
| any telephone number | 0 | 0 | 0 | no digit run in any phone shape, `555-01xx` or otherwise. |
| `GITHUB_TOKEN`/`GH_TOKEN`/`*_API_KEY`/`AWS_SECRET`/`PGPASSWORD`/`DATABASE_URL` | 0 | 0 | 0 | — |
| 40+ char high-entropy runs | — | — | — | **every one is a git sha or a filesystem path.** No key-shaped string. |

**Re-swept after staging**, over the 161 landing files: same classifications; `sk-`
29→28 and `token` 74→73, losing exactly the occurrences in `handoff-sections/`, which
does not land. Landed set: **34 e-mail occurrences, all `noreply@anthropic.com`; 0
telephone numbers; 0 private keys.**

## 3.1 The one line I read rather than pattern-matched

`CODEX_FACTS.md` §B5 announces that it quotes a config file:

> **B5.** `~/.codex/config.toml` exists (9087 bytes, mode 600). Non-secret keys verbatim:

Read in full. It quotes model names, reasoning effort, trust levels, plugin names and
feature flags, and closes: *"No credential printed. `~/.codex/auth.json` (4101 B, mode
600) NOT opened."* **Verified — nothing in that section is a credential.** It carries
one truncated integrity hash (`trusted_hash = sha256:f7af938...`), which is a hook
checksum, not a secret, and truncated regardless.

## 3.2 Hold-close content: none. Nothing refused on this ground.

Two files reference the vault; **both cite paths only**, which the law permits:

- `CODEX_FACTS.md` lines 49, 81, 89, 95, 148 — a hooks path, the INITIATE read order,
  `1_Truth/CONTINUITY_CHARTER.md`, a sibling `AGENTS.md` by size, and
  `1_Truth/6_Witness-Codex.md` with a truncated sha. `1_Truth` is **not** one of the
  four hold-close directories. Its longest quotations are of `AGENTS.md`,
  `3_Engineering.md` and `fix_plan.md` — all **tracked files of this repository**.
- `handoff-sections/02-walls.md` — states the law itself, naming the four directories.
  It does not land, and its text is already tracked inside `exchange/THE_HANDOFF.md`.

**No candidate file quotes or paraphrases vault content. No file was withheld.**

## 3.3 Two IP addresses — noted, not redacted

Both in `captures/ci-watch-116.txt`, in one `gh` error line:
`read tcp 192.168.1.34:59073->20.207.73.85:443: read: connection reset by peer`.
`192.168.1.34` is RFC 1918 — the founder's own LAN, not routable, discloses nothing
reachable. `20.207.73.85` is a public GitHub API endpoint. Neither is a credential.
**Recorded rather than edited**, because a transcript altered after the fact is no
longer a transcript. If the coordinator prefers it gone, it is one line in one file.

## 3.4 Absolute paths that will rot — noted, not rewritten

Four classes: (1) `/Users/deepankerseth/Work/libration-campaign/…`, the directory these
files are leaving; (2) `/Users/deepankerseth/Work/Libration AI Platform`, the repository
by absolute path — correct on one machine only, which is the whole defect; (3)
`/private/tmp/claude-501/-Users-deepankerseth-Downloads-O1-A-Docs/867fb47a-…/scratchpad/…`,
**already wiped**, resolving to nothing today; (4) `~/.codex/…`, `~/Work/Libration Docs/…`,
`/Users/deepankerseth/gstack/…`. Kept verbatim: that path class (3) rotted is itself
the finding recorded under `scratchpad-does-not-survive`.

## 3.5 The founder's name

Appears in 108 of the 172 candidates. It is already in **15 tracked files** including
`3_Engineering.md` and six under `evals/records/`. This adds no new exposure.

---

# 4. THE SHAPE, AND WHY IT DIFFERS FROM THE PROPOSAL

The proposal was `evidence/captures/`, `evidence/doors/`, `evidence/briefs/`, each
with a README. **Kept — and it is the right spine.** Four changes, each with a reason.

## 4.1 The shape is set by the checker, not by taste

`exchange/check_handoff.py` asserts ten paths outside the repository:

```python
WORK = "/Users/deepankerseth/Work/libration-campaign"
WORK_MUST_EXIST = [
    ("CODEX_FACTS.md", "§6"), ("CODEX_HELP_VERBATIM.txt", "§6"),
    ("captures", "§7.2"), ("doors", "§7.2"),
    ("captures/README-captures.md", "§4.4"),
    ("briefs/arc-f010a-dispatch-prompt.md", "§1.4 item 1"),
    ("briefs/door-f010a-prompt.md", "§1.4 item 1"),
    ("briefs/free-tree-window-freeze-remainder.sh", "§4.2 · the code-shaped window"),
    ("NEXT_FREE.md", "§2.4 · the spent-resources ledger"),
    ("free-tree-window-letter-records.sh", "§4.2"),
]
```

This is ruling 3's "asserted against files it could not see", named exactly. **Nine of
ten resolve unchanged** under the staged shape. The cure is two lines:

```python
WORK = os.path.join(REPO, "evidence")                        # was the absolute path
    ("briefs/free-tree-window-letter-records.sh", "§4.2"),   # was at the WORK root
```

I could have kept it to **one** line by leaving that script at `evidence/` root. I did
not, and the reason is §4.3. **This change is the coordinator's to make — I edited
nothing tracked.** Line 142's driver (*"one past the highest `SPINE_TEST_WORKER` in any
brief under `briefs/`"*) is unaffected; `briefs/` now holds three more briefs, so
**re-derive the id rather than trusting any number.**

## 4.2 Added: `evidence/landings/`, split by date

The 36 banners and land-msgs of `records-2026-09-03/` and the 6 loose ones at the
source root are the same kind of artifact — the `fix_plan.md` banner and the commit
message a landing carries — split only by the week they were written. **Unified by
kind.**

Named `landings/`, not `records/`, for one reason: the repository already tracks
`evals/records/` with 121 entries. A second `records/` under a different parent is a
reader trap.

Split into `2026-09-03/` and `2026-09-05/` because three names collide across the two
sets with different content, and **both versions are evidence** — the later
`banner-letter-records.txt` is materially longer than the earlier because a banner
door refuted sentences in it. Dated subdirectories disambiguate **without renaming a
single file**, which matters: door reports cite these files by name.

## 4.3 Four files at `evidence/` root

`CODEX_FACTS.md`, `CODEX_HELP_VERBATIM.txt`, `NEXT_FREE.md` (all three named by the
checker) and `BOOT_PROMPT.txt` (the founder's charter of 2026-09-05 — the authority
every later landing runs under; it was at the source root and belongs nowhere else).

The three loose `free-tree-window-*.sh` went into `briefs/` with their twelve
siblings. Splitting one kind across two directories because of the week each file was
written is precisely the rot this migration undoes — worth one extra line in the
checker.

## 4.4 Two READMEs in `captures/`, deliberately

`captures/README-captures.md` lands unchanged: it is the source of record, the checker
asserts its exact path, and `THE_HANDOFF.md` §4.4 cites it by name — renaming it would
break a tracked document's citation.

`captures/README.md` is new, because GitHub renders `README.md` in a directory listing
and `README-captures.md` is invisible to a browsing reader. It carries the killed-gate
definition **byte-for-byte** (verified: the appended tail and the source tail both
hash to `4c20df38f5e376a9c11beeeda1a33037c9c3bb5e26e97f34cfc85a8508a264ea`), states
the source's sha256 `1479712c…`, and says plainly: **if the two disagree, `README-captures.md`
wins.** Duplication with a named oracle cannot silently mislead.

## 4.5 What I verified about the killed-gate trap

I drove the definition rather than trusting it. Over the 43 `land-capture-*.txt`:

- **35 GREEN, 1 RED, 7 with no `RESULT:` line.** The single RED is
  `land-capture-letter-records.txt`.
- **The six kills `README-captures.md` names are exactly six of those seven**, and the
  seventh is `land-capture-freeze-remainder.TRUNCATED-SNAPSHOT.txt` — precisely the
  trap the note warns about. PR #114 exists for that landing, so it is not a kill.
  **35 + 1 + 6 = 42 real runs; 42 + 1 snapshot = 43 files.**
- The line counts confirm the note's own claim: every no-verdict file is 409–411 lines;
  the shortest healthy run is 458.

**One drift found, and NOT edited.** `README-captures.md` says *"Six of the
**thirty-seven** real runs"*. There are now **42** — five landings have been captured
since it was written. **The six named kills are unchanged and still correct**; only
the denominator moved. The new `captures/README.md` states the current count with its
definition and its measurement date and says the note is reproduced as written,
because amending an evidence file after the fact stops it being evidence.

---

# 5. THE ACCOUNTING — what I got wrong, and corrected

Four errors. All were caught by me before this report and all are corrected in the
artifact; they are recorded because a maker's own error rate is part of the record.

**1. I silently clobbered three files on my first build.** I ran `cp` from the source
root into `briefs/` and `landings/` without checking for name collisions — the exact
defect a banner door raised against a window script in this same campaign (§L9,
"covers 2 of 32 paths"). I caught it only because my staged count came out 154 and my
predicted count was 156+; **the count caught it, not I.** Rebuilt with dated
subdirectories. Had the counts happened to agree, two revisions would have been lost
silently. *Lesson, unsoftened: I copied without a collision guard while reading a door
report about copying without a collision guard.*

**2. I tested for a landed banner with a byte-fragment grep and got a false negative.**
`grep -F "$(head -c 300 file)" fix_plan.md` returned nothing for both banner versions,
and I briefly concluded neither had landed. **The banner is hard-wrapped inside
`fix_plan.md`**; a literal substring cannot match across the wrap. Re-ran wrap-safe
(`tr -s ' \n\t' ' '`) and the picture changed. *This is `read-back-wrap-safe` in my own
memory, and I made the mistake anyway, on the first try.*

**3. What the wrap-safe test then showed, which I had not expected.** Neither
`banner-letter-records.txt` on disk matches the banner actually in `fix_plan.md`.
A root-only phrase (*"its preamble re-tensed to record his word"*) is present; two
other root-only phrases (*"WHY THIS LANDS TWO DAYS AFTER ITS SITTING"*, *"the thirteen
judgments no case tests"*) are absent. **The landed text is a third revision that
exists only in `fix_plan.md`.** Both disk copies are drafts. This is now stated in
`landings/README.md` under "may not conclude", because the natural assumption — that a
`banner-*.txt` is what landed — is false and would be quoted as fact by the next reader.

**4. I asserted three sweep numbers I had not driven, and all three were wrong.** I
wrote "26 `sk-` hits", "13 `secret`", "30 e-mail addresses", and "6 files with an
e-mail" into the manifest from a `grep -c` loop, then re-drove them: `sk-` is 26
**lines** but **29 occurrences**; `secret` is 14 lines / 15 occurrences, not 13;
e-mails are **34** occurrences across **32** files, not 30 across 6. `grep -c` counts
lines, not matches, and I reported one while implying the other. Every figure in the
sweep table is now given three ways with the definition of each. *This is
`my-own-script-is-a-claim`, and it is the fourth time.*

**Method notes, so the reader can weigh the rest.** Duplicate detection was by sha256
join over 216 source files × 692 tracked files, never by name — which is how the
`program-2026-09-02.md` → `exchange/PROGRAM_2026-09-02.md` pair was caught despite the
rename. Every staged file was verified byte-identical to its source after copying
(156/156, zero mismatches). `manifest.tsv` was verified against the staged tree with
`shasum -c` (156/156 OK) after every edit to the tree.

---

# 6. THE STAGED TREE

`/Users/deepankerseth/Work/libration-campaign/build/evidence/` — ready for
`cp -R`. **Not in the repository.**

```
evidence/                                    163 files, 3,250,769 bytes
├── README.md                        (new)   what the set is; what it is not
├── MANIFEST.md                      (new)   every file + size + sha256; skips; sweep; cost
├── manifest.tsv                     (new)   sha256<TAB>bytes<TAB>path — 156 rows
├── BOOT_PROMPT.txt                          the founder's charter, 2026-09-05
├── CODEX_FACTS.md                           checker §6
├── CODEX_HELP_VERBATIM.txt                  checker §6
├── NEXT_FREE.md                             checker §2.4
├── captures/    51 files  2,270,414 B       50 evidence + 1 new README.md
├── doors/       15 files    491,518 B       14 evidence + 1 new README.md
├── briefs/      47 files    221,631 B       46 evidence + 1 new README.md
└── landings/    43 files    167,934 B       42 evidence + 1 new README.md
    ├── 2026-09-03/  36                      15 banners + 21 land-msgs
    └── 2026-09-05/   6                       3 banners +  3 land-msgs
```

**Evidence: 156 files, 3,176,619 bytes.** *Definition: every staged file except the
seven this migration authored — the five `README.md`, `MANIFEST.md`, `manifest.tsv`.
Those seven document the set; they are not the set.*
**50 + 14 + 46 + 36 + 6 + 4 = 156.**

## 6.1 Verifications run against the staged tree

| check | result |
|---|---|
| every staged file byte-identical to its source | **156 / 156, zero mismatches** |
| any staged file byte-identical to a tracked file | **0** (the set adds no duplicate) |
| `manifest.tsv` verified with `shasum -a 256 -c -` | **156 / 156 OK** |
| any staged path colliding with an existing tracked path | **0** |
| `git ls-files \| grep '^evidence/'` | **empty** (grep exit 1), confirmed |
| repository working tree | **clean; HEAD unchanged at `b677677`** — I edited, staged and committed nothing |

**One internal duplication is deliberate and disclosed.** `captures/ci-raw-115.txt`,
`-116`, `-117`, `-118` are byte-identical (sha256 `8ddb6865…`, 324 B each): four
consecutive landings passed the same nine checks. All four land, because each is the
receipt for a **different** pull request — dropping three would leave three landings
without a CI record. 156 files carry 153 distinct blobs.

## 6.2 The manifest's own counts, with definitions

| group | files | bytes | definition |
|---|---:|---:|---|
| root | 4 | 42,291 | files at `evidence/` root that are evidence, not documentation of it |
| `captures/` | 50 | 2,264,119 | one file per `land.sh` run or `gh` check readout, plus `README-captures.md` |
| `doors/` | 14 | 487,625 | one file per door run |
| `briefs/` | 46 | 217,922 | one file per agent brief or staging script |
| `landings/2026-09-03/` | 36 | 133,998 | one banner or commit message drafted 2026-09-03 |
| `landings/2026-09-05/` | 6 | 30,664 | one banner or commit message used 2026-09-05 |
| **total** | **156** | **3,176,619** | the sum of the six rows |

Skipped, also in the manifest: **60 = 44 + 13 + 1 + 1 + 1**, each with its reason.

---

# 7. THE COST, HONESTLY

Measured at `b677677`, clean tree.

| | before | landing | after |
|---|---:|---:|---:|
| tracked files | 692 | +163 | **855** (+23.6%) |
| tracked bytes | 17,220,741 | +3,250,769 | **20,471,510** (+18.9%) |

*Definitions: `git ls-files \| wc -l`; and the sum of `stat` sizes over those paths.*

`git count-objects -vH` before: **7,930 objects, 195.26 MiB, in-pack 0** — the object
store has never been packed, so it is already an order of magnitude larger than
anything this adds.

**On-disk cost is far below the byte count.** `gzip -9` over the concatenated tree is
**737,147 bytes (0.70 MB)**, an upper bound on what git stores: 43 of the captures are
runs of the same script and delta-compress heavily.

**Is any single file large enough to be worth excluding? No.** The largest landing
file is `doors/banner-door-handoff.md` at **79,292 bytes**. The repository already
tracks `fix_plan.md` at **1,285,736 bytes** — sixteen times larger — plus
`evals/records/the-47-mind-outputs-2026-08-29.sql` (518 KB), `crucible/check_census.py`
(376 KB), `DECISIONS.md` (294 KB) and `3_Engineering.md` (258 KB). No binaries, no
bundles, nothing near the scale at which exclusion would repay the loss of the record.

**Where the bytes are, if this is ever trimmed:** `captures/` is 2,264,119 of the
3,176,619 evidence bytes — **71%**, and 43 of those files are one script's output.
That is where the redundancy lives. It is also the only proof each gate ran, and this
campaign has already lost one capture to a wiped directory.

---

# 8. FOR THE COORDINATOR

1. `cp -R /Users/deepankerseth/Work/libration-campaign/build/evidence "<repo>/"` —
   verified to collide with nothing tracked.
2. Edit `exchange/check_handoff.py`: `WORK = os.path.join(REPO, "evidence")`, and
   `("free-tree-window-letter-records.sh", …)` → `("briefs/free-tree-window-letter-records.sh", …)`.
   **A tracked file: yours, not mine.** Then run it, and its `--selftest`.
3. Nothing was deleted from the source. `/Users/deepankerseth/Work/libration-campaign`
   is untouched and stays until the landing merges.
4. **One open item for the founder, not for a hand:** `captures/README-captures.md`
   says "thirty-seven real runs" and there are now 42. I did not edit it. Whether an
   evidence file's stale denominator gets corrected in place or annotated beside it is
   a rule about the evidence set, and I have applied the second reading only.

---

# APPENDIX §2.1 — THE COMPLETE DISPOSITION TABLE, all 216 source files

Generated from the sha256 join, not typed. Every row reconciles to the totals in §2.

| # | source file | decision | reason |
|---:|---|---|---|
| 1 | `AUTONOMY_BY_PRESENCE_2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/AUTONOMY_BY_PRESENCE_2026-09-03.md` |
| 2 | `BOOT_PROMPT.txt` | MOVE → `evidence/BOOT_PROMPT.txt` | the founder's written charter of 2026-09-05 — the authority every later landing runs under |
| 3 | `CODEX_BOOT.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/CODEX_BOOT.md` |
| 4 | `CODEX_FACTS.md` | MOVE → `evidence/CODEX_FACTS.md` | checker `WORK_MUST_EXIST` §6; primary source behind rulings 2 and 5 |
| 5 | `CODEX_HELP_VERBATIM.txt` | MOVE → `evidence/CODEX_HELP_VERBATIM.txt` | checker `WORK_MUST_EXIST` §6; the text ruling 2 was made against |
| 6 | `D1_EVIDENCE_2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/D1_EVIDENCE_2026-09-03.md` |
| 7 | `HONESTY_AT_THE_FRONTIER_2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/HONESTY_AT_THE_FRONTIER_2026-09-03.md` |
| 8 | `LETTER_FORKS_2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/LETTER_FORKS_2026-09-03.md` |
| 9 | `NEXT_FREE.md` | MOVE → `evidence/NEXT_FREE.md` | checker `WORK_MUST_EXIST` §2.4; the spent-worker-id ledger |
| 10 | `THE_FOUNDERS_LETTER_draft_2026-09-03.md` | SKIP-SUPERSEDED | pre-ruling-29 draft; tracked `crucible/THE_FOUNDERS_LETTER.md` is the same 215 lines with the founder's entry recorded |
| 11 | `THE_HANDOFF.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/THE_HANDOFF.md` |
| 12 | `THE_WORST_CASE_CORPUS_2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/THE_WORST_CASE_CORPUS_2026-09-03.md` |
| 13 | `banner-handoff-cure.txt` | MOVE → `evidence/landings/2026-09-05/banner-handoff-cure.txt` | landing paperwork used 2026-09-05 (revision of a 2026-09-03 draft where the name repeats) |
| 14 | `banner-handoff.txt` | MOVE → `evidence/landings/2026-09-05/banner-handoff.txt` | landing paperwork used 2026-09-05 (revision of a 2026-09-03 draft where the name repeats) |
| 15 | `banner-letter-records.txt` | MOVE → `evidence/landings/2026-09-05/banner-letter-records.txt` | landing paperwork used 2026-09-05 (revision of a 2026-09-03 draft where the name repeats) |
| 16 | `briefs/arc-d03-dispatch-prompt.md` | MOVE → `evidence/briefs/arc-d03-dispatch-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 17 | `briefs/arc-d04-dispatch-prompt.md` | MOVE → `evidence/briefs/arc-d04-dispatch-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 18 | `briefs/arc-d06-dispatch-prompt.md` | MOVE → `evidence/briefs/arc-d06-dispatch-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 19 | `briefs/arc-d09-dispatch-prompt.md` | MOVE → `evidence/briefs/arc-d09-dispatch-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 20 | `briefs/arc-f007a-dispatch-prompt.md` | MOVE → `evidence/briefs/arc-f007a-dispatch-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 21 | `briefs/arc-f008a-dispatch-prompt.md` | MOVE → `evidence/briefs/arc-f008a-dispatch-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 22 | `briefs/arc-f010a-dispatch-prompt.md` | MOVE → `evidence/briefs/arc-f010a-dispatch-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 23 | `briefs/arc-f011a-dispatch-prompt.md` | MOVE → `evidence/briefs/arc-f011a-dispatch-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 24 | `briefs/arc-freeze-dispatch-prompt.md` | MOVE → `evidence/briefs/arc-freeze-dispatch-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 25 | `briefs/arc-freeze-hardening-dispatch-prompt.md` | MOVE → `evidence/briefs/arc-freeze-hardening-dispatch-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 26 | `briefs/arc-ruling2-dispatch-prompt.md` | MOVE → `evidence/briefs/arc-ruling2-dispatch-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 27 | `briefs/door-3b-records-prompt.md` | MOVE → `evidence/briefs/door-3b-records-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 28 | `briefs/door-4a-records-prompt.md` | MOVE → `evidence/briefs/door-4a-records-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 29 | `briefs/door-arc3-ledger-prompt.md` | MOVE → `evidence/briefs/door-arc3-ledger-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 30 | `briefs/door-arc3b-prompt.md` | MOVE → `evidence/briefs/door-arc3b-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 31 | `briefs/door-arc4a-prompt.md` | MOVE → `evidence/briefs/door-arc4a-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 32 | `briefs/door-arc5-prompt.md` | MOVE → `evidence/briefs/door-arc5-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 33 | `briefs/door-arc5-records-prompt.md` | MOVE → `evidence/briefs/door-arc5-records-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 34 | `briefs/door-arc5b-prompt.md` | MOVE → `evidence/briefs/door-arc5b-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 35 | `briefs/door-arc5b-records-prompt.md` | MOVE → `evidence/briefs/door-arc5b-records-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 36 | `briefs/door-d03-prompt.md` | MOVE → `evidence/briefs/door-d03-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 37 | `briefs/door-drafts-records-prompt.md` | MOVE → `evidence/briefs/door-drafts-records-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 38 | `briefs/door-f010a-prompt.md` | MOVE → `evidence/briefs/door-f010a-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 39 | `briefs/door-freeze-hardening-prompt.md` | MOVE → `evidence/briefs/door-freeze-hardening-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 40 | `briefs/door-freeze-prompt.md` | MOVE → `evidence/briefs/door-freeze-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 41 | `briefs/door-manifest-rows-report.md` | SKIP-DUPLICATE-IN-SET | a door report misfiled in briefs/; byte-identical to `doors/door-manifest-rows-report.md`, which lands |
| 42 | `briefs/door-records-3-prompt.md` | MOVE → `evidence/briefs/door-records-3-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 43 | `briefs/door-ruling2-prompt.md` | MOVE → `evidence/briefs/door-ruling2-prompt.md` | agent brief or landing window — the primary evidence ruling 3 names |
| 44 | `briefs/drive_d02_claims.py` | MOVE → `evidence/briefs/drive_d02_claims.py` | agent brief or landing window — the primary evidence ruling 3 names |
| 45 | `briefs/free-tree-window-3b.sh` | MOVE → `evidence/briefs/free-tree-window-3b.sh` | agent brief or landing window — the primary evidence ruling 3 names |
| 46 | `briefs/free-tree-window-4a.sh` | MOVE → `evidence/briefs/free-tree-window-4a.sh` | agent brief or landing window — the primary evidence ruling 3 names |
| 47 | `briefs/free-tree-window-arc5.sh` | MOVE → `evidence/briefs/free-tree-window-arc5.sh` | agent brief or landing window — the primary evidence ruling 3 names |
| 48 | `briefs/free-tree-window-arc5b.sh` | MOVE → `evidence/briefs/free-tree-window-arc5b.sh` | agent brief or landing window — the primary evidence ruling 3 names |
| 49 | `briefs/free-tree-window-drafts.sh` | MOVE → `evidence/briefs/free-tree-window-drafts.sh` | agent brief or landing window — the primary evidence ruling 3 names |
| 50 | `briefs/free-tree-window-freeze-hardening.sh` | MOVE → `evidence/briefs/free-tree-window-freeze-hardening.sh` | agent brief or landing window — the primary evidence ruling 3 names |
| 51 | `briefs/free-tree-window-freeze-remainder.sh` | MOVE → `evidence/briefs/free-tree-window-freeze-remainder.sh` | agent brief or landing window — the primary evidence ruling 3 names |
| 52 | `briefs/free-tree-window-freeze.sh` | MOVE → `evidence/briefs/free-tree-window-freeze.sh` | agent brief or landing window — the primary evidence ruling 3 names |
| 53 | `briefs/free-tree-window-letter-records.sh` | SKIP-SUPERSEDED | points at a wiped scratchpad; guards 2 of 32 paths. Cured root version lands at this path; the defect is quoted verbatim in `doors/banner-door-letter-records.md` §L9 |
| 54 | `briefs/free-tree-window-manifest-rows.sh` | MOVE → `evidence/briefs/free-tree-window-manifest-rows.sh` | agent brief or landing window — the primary evidence ruling 3 names |
| 55 | `briefs/free-tree-window-ruling2.sh` | MOVE → `evidence/briefs/free-tree-window-ruling2.sh` | agent brief or landing window — the primary evidence ruling 3 names |
| 56 | `briefs/window-3b-records-edits.py` | MOVE → `evidence/briefs/window-3b-records-edits.py` | agent brief or landing window — the primary evidence ruling 3 names |
| 57 | `briefs/window-4a-records-edits.py` | MOVE → `evidence/briefs/window-4a-records-edits.py` | agent brief or landing window — the primary evidence ruling 3 names |
| 58 | `briefs/window-arc5-records-edits.py` | MOVE → `evidence/briefs/window-arc5-records-edits.py` | agent brief or landing window — the primary evidence ruling 3 names |
| 59 | `briefs/window-arc5b-records-edits.py` | MOVE → `evidence/briefs/window-arc5b-records-edits.py` | agent brief or landing window — the primary evidence ruling 3 names |
| 60 | `briefs/window-manifest-rows.py` | MOVE → `evidence/briefs/window-manifest-rows.py` | agent brief or landing window — the primary evidence ruling 3 names |
| 61 | `captures/README-captures.md` | MOVE → `evidence/captures/README-captures.md` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 62 | `captures/ci-raw-115.txt` | MOVE → `evidence/captures/ci-raw-115.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 63 | `captures/ci-raw-116.txt` | MOVE → `evidence/captures/ci-raw-116.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 64 | `captures/ci-raw-117.txt` | MOVE → `evidence/captures/ci-raw-117.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 65 | `captures/ci-raw-118.txt` | MOVE → `evidence/captures/ci-raw-118.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 66 | `captures/ci-watch-115.txt` | MOVE → `evidence/captures/ci-watch-115.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 67 | `captures/ci-watch-116.txt` | MOVE → `evidence/captures/ci-watch-116.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 68 | `captures/land-capture-arc1-ledger.txt` | MOVE → `evidence/captures/land-capture-arc1-ledger.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 69 | `captures/land-capture-arc1.txt` | MOVE → `evidence/captures/land-capture-arc1.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 70 | `captures/land-capture-arc2-ledger-retry.txt` | MOVE → `evidence/captures/land-capture-arc2-ledger-retry.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 71 | `captures/land-capture-arc2-ledger.txt` | MOVE → `evidence/captures/land-capture-arc2-ledger.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 72 | `captures/land-capture-arc2.txt` | MOVE → `evidence/captures/land-capture-arc2.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 73 | `captures/land-capture-arc3-ledger-retry.txt` | MOVE → `evidence/captures/land-capture-arc3-ledger-retry.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 74 | `captures/land-capture-arc3-ledger.txt` | MOVE → `evidence/captures/land-capture-arc3-ledger.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 75 | `captures/land-capture-arc3.txt` | MOVE → `evidence/captures/land-capture-arc3.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 76 | `captures/land-capture-arc3b-ledger.txt` | MOVE → `evidence/captures/land-capture-arc3b-ledger.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 77 | `captures/land-capture-arc3b.txt` | MOVE → `evidence/captures/land-capture-arc3b.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 78 | `captures/land-capture-arc4a-ledger.txt` | MOVE → `evidence/captures/land-capture-arc4a-ledger.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 79 | `captures/land-capture-arc4a.txt` | MOVE → `evidence/captures/land-capture-arc4a.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 80 | `captures/land-capture-arc5-ledger-retry.txt` | MOVE → `evidence/captures/land-capture-arc5-ledger-retry.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 81 | `captures/land-capture-arc5-ledger.txt` | MOVE → `evidence/captures/land-capture-arc5-ledger.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 82 | `captures/land-capture-arc5.txt` | MOVE → `evidence/captures/land-capture-arc5.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 83 | `captures/land-capture-arc5b-ledger-3.txt` | MOVE → `evidence/captures/land-capture-arc5b-ledger-3.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 84 | `captures/land-capture-arc5b-ledger.txt` | MOVE → `evidence/captures/land-capture-arc5b-ledger.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 85 | `captures/land-capture-arc5b-retry.txt` | MOVE → `evidence/captures/land-capture-arc5b-retry.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 86 | `captures/land-capture-arc5b.txt` | MOVE → `evidence/captures/land-capture-arc5b.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 87 | `captures/land-capture-drafts-2.txt` | MOVE → `evidence/captures/land-capture-drafts-2.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 88 | `captures/land-capture-drafts-3.txt` | MOVE → `evidence/captures/land-capture-drafts-3.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 89 | `captures/land-capture-drafts-4.txt` | MOVE → `evidence/captures/land-capture-drafts-4.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 90 | `captures/land-capture-drafts.txt` | MOVE → `evidence/captures/land-capture-drafts.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 91 | `captures/land-capture-freeze-2.txt` | MOVE → `evidence/captures/land-capture-freeze-2.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 92 | `captures/land-capture-freeze-hardening-2.txt` | MOVE → `evidence/captures/land-capture-freeze-hardening-2.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 93 | `captures/land-capture-freeze-hardening-3.txt` | MOVE → `evidence/captures/land-capture-freeze-hardening-3.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 94 | `captures/land-capture-freeze-hardening-4.txt` | MOVE → `evidence/captures/land-capture-freeze-hardening-4.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 95 | `captures/land-capture-freeze-hardening.txt` | MOVE → `evidence/captures/land-capture-freeze-hardening.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 96 | `captures/land-capture-freeze-remainder.TRUNCATED-SNAPSHOT.txt` | MOVE → `evidence/captures/land-capture-freeze-remainder.TRUNCATED-SNAPSHOT.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 97 | `captures/land-capture-freeze.txt` | MOVE → `evidence/captures/land-capture-freeze.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 98 | `captures/land-capture-handoff-cure-2.txt` | MOVE → `evidence/captures/land-capture-handoff-cure-2.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 99 | `captures/land-capture-handoff-cure.txt` | MOVE → `evidence/captures/land-capture-handoff-cure.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 100 | `captures/land-capture-handoff.txt` | MOVE → `evidence/captures/land-capture-handoff.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 101 | `captures/land-capture-letter-records-2.txt` | MOVE → `evidence/captures/land-capture-letter-records-2.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 102 | `captures/land-capture-letter-records.txt` | MOVE → `evidence/captures/land-capture-letter-records.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 103 | `captures/land-capture-manifest-rows-2.txt` | MOVE → `evidence/captures/land-capture-manifest-rows-2.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 104 | `captures/land-capture-manifest-rows-3.txt` | MOVE → `evidence/captures/land-capture-manifest-rows-3.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 105 | `captures/land-capture-manifest-rows-4.txt` | MOVE → `evidence/captures/land-capture-manifest-rows-4.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 106 | `captures/land-capture-manifest-rows-5.txt` | MOVE → `evidence/captures/land-capture-manifest-rows-5.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 107 | `captures/land-capture-manifest-rows-6.txt` | MOVE → `evidence/captures/land-capture-manifest-rows-6.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 108 | `captures/land-capture-manifest-rows-7.txt` | MOVE → `evidence/captures/land-capture-manifest-rows-7.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 109 | `captures/land-capture-manifest-rows.txt` | MOVE → `evidence/captures/land-capture-manifest-rows.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 110 | `captures/land-capture-ruling2.txt` | MOVE → `evidence/captures/land-capture-ruling2.txt` | gate transcript / CI receipt — the primary evidence ruling 3 names |
| 111 | `check_handoff.py` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/check_handoff.py` |
| 112 | `doors/banner-door-handoff-cure.md` | MOVE → `evidence/doors/banner-door-handoff-cure.md` | independent verification report — the primary evidence ruling 3 names |
| 113 | `doors/banner-door-handoff.md` | MOVE → `evidence/doors/banner-door-handoff.md` | independent verification report — the primary evidence ruling 3 names |
| 114 | `doors/banner-door-letter-records.md` | MOVE → `evidence/doors/banner-door-letter-records.md` | independent verification report — the primary evidence ruling 3 names |
| 115 | `doors/cold-exam-run1.md` | MOVE → `evidence/doors/cold-exam-run1.md` | independent verification report — the primary evidence ruling 3 names |
| 116 | `doors/cold-exam-run2.md` | MOVE → `evidence/doors/cold-exam-run2.md` | independent verification report — the primary evidence ruling 3 names |
| 117 | `doors/door-manifest-rows-report.md` | MOVE → `evidence/doors/door-manifest-rows-report.md` | independent verification report — the primary evidence ruling 3 names |
| 118 | `doors/freeze-remainder-banner-door-report.md` | MOVE → `evidence/doors/freeze-remainder-banner-door-report.md` | independent verification report — the primary evidence ruling 3 names |
| 119 | `doors/freeze-remainder-door-report-round2.md` | MOVE → `evidence/doors/freeze-remainder-door-report-round2.md` | independent verification report — the primary evidence ruling 3 names |
| 120 | `doors/freeze-remainder-door-report.md` | MOVE → `evidence/doors/freeze-remainder-door-report.md` | independent verification report — the primary evidence ruling 3 names |
| 121 | `doors/freeze-remainder-records-door-114.md` | MOVE → `evidence/doors/freeze-remainder-records-door-114.md` | independent verification report — the primary evidence ruling 3 names |
| 122 | `doors/records-door-115.md` | MOVE → `evidence/doors/records-door-115.md` | independent verification report — the primary evidence ruling 3 names |
| 123 | `doors/records-door-116.md` | MOVE → `evidence/doors/records-door-116.md` | independent verification report — the primary evidence ruling 3 names |
| 124 | `doors/records-door-117.md` | MOVE → `evidence/doors/records-door-117.md` | independent verification report — the primary evidence ruling 3 names |
| 125 | `doors/records-door-118.md` | MOVE → `evidence/doors/records-door-118.md` | independent verification report — the primary evidence ruling 3 names |
| 126 | `founders-letter-answers-2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/letter-drafts-2026-09-03/founders-letter-answers-2026-09-03.md` |
| 127 | `free-tree-window-handoff-cure.sh` | MOVE → `evidence/briefs/free-tree-window-handoff-cure.sh` | landing window script; joins its twelve siblings under `briefs/` |
| 128 | `free-tree-window-handoff.sh` | MOVE → `evidence/briefs/free-tree-window-handoff.sh` | landing window script; joins its twelve siblings under `briefs/` |
| 129 | `free-tree-window-letter-records.sh` | MOVE → `evidence/briefs/free-tree-window-letter-records.sh` | landing window script; joins its twelve siblings under `briefs/` |
| 130 | `handoff-sections/00-readfirst.md` | SKIP-SUPERSEDED | a section of `THE_HANDOFF.md`; the 13 concatenate byte-exactly to the tracked whole |
| 131 | `handoff-sections/01a-state.md` | SKIP-SUPERSEDED | a section of `THE_HANDOFF.md`; the 13 concatenate byte-exactly to the tracked whole |
| 132 | `handoff-sections/01b-docket.md` | SKIP-SUPERSEDED | a section of `THE_HANDOFF.md`; the 13 concatenate byte-exactly to the tracked whole |
| 133 | `handoff-sections/02-walls.md` | SKIP-SUPERSEDED | a section of `THE_HANDOFF.md`; the 13 concatenate byte-exactly to the tracked whole |
| 134 | `handoff-sections/03-doctrine.md` | SKIP-SUPERSEDED | a section of `THE_HANDOFF.md`; the 13 concatenate byte-exactly to the tracked whole |
| 135 | `handoff-sections/04-ceremony.md` | SKIP-SUPERSEDED | a section of `THE_HANDOFF.md`; the 13 concatenate byte-exactly to the tracked whole |
| 136 | `handoff-sections/05-judgment.md` | SKIP-SUPERSEDED | a section of `THE_HANDOFF.md`; the 13 concatenate byte-exactly to the tracked whole |
| 137 | `handoff-sections/06-translation.md` | SKIP-SUPERSEDED | a section of `THE_HANDOFF.md`; the 13 concatenate byte-exactly to the tracked whole |
| 138 | `handoff-sections/07-durability.md` | SKIP-SUPERSEDED | a section of `THE_HANDOFF.md`; the 13 concatenate byte-exactly to the tracked whole |
| 139 | `handoff-sections/08-errors.md` | SKIP-SUPERSEDED | a section of `THE_HANDOFF.md`; the 13 concatenate byte-exactly to the tracked whole |
| 140 | `handoff-sections/09-firstfiveminutes.md` | SKIP-SUPERSEDED | a section of `THE_HANDOFF.md`; the 13 concatenate byte-exactly to the tracked whole |
| 141 | `handoff-sections/10-reverse.md` | SKIP-SUPERSEDED | a section of `THE_HANDOFF.md`; the 13 concatenate byte-exactly to the tracked whole |
| 142 | `handoff-sections/11-thecommand.md` | SKIP-SUPERSEDED | a section of `THE_HANDOFF.md`; the 13 concatenate byte-exactly to the tracked whole |
| 143 | `land-msg-handoff-cure.txt` | MOVE → `evidence/landings/2026-09-05/land-msg-handoff-cure.txt` | landing paperwork used 2026-09-05 (revision of a 2026-09-03 draft where the name repeats) |
| 144 | `land-msg-handoff.txt` | MOVE → `evidence/landings/2026-09-05/land-msg-handoff.txt` | landing paperwork used 2026-09-05 (revision of a 2026-09-03 draft where the name repeats) |
| 145 | `land-msg-letter-records.txt` | MOVE → `evidence/landings/2026-09-05/land-msg-letter-records.txt` | landing paperwork used 2026-09-05 (revision of a 2026-09-03 draft where the name repeats) |
| 146 | `program-2026-09-02.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/PROGRAM_2026-09-02.md` |
| 147 | `records-2026-09-03/banner-arc1.md` | MOVE → `evidence/landings/2026-09-03/banner-arc1.md` | landing paperwork drafted 2026-09-03 |
| 148 | `records-2026-09-03/banner-arc2.md` | MOVE → `evidence/landings/2026-09-03/banner-arc2.md` | landing paperwork drafted 2026-09-03 |
| 149 | `records-2026-09-03/banner-arc3.md` | MOVE → `evidence/landings/2026-09-03/banner-arc3.md` | landing paperwork drafted 2026-09-03 |
| 150 | `records-2026-09-03/banner-arc3b.md` | MOVE → `evidence/landings/2026-09-03/banner-arc3b.md` | landing paperwork drafted 2026-09-03 |
| 151 | `records-2026-09-03/banner-arc4a.md` | MOVE → `evidence/landings/2026-09-03/banner-arc4a.md` | landing paperwork drafted 2026-09-03 |
| 152 | `records-2026-09-03/banner-arc5.md` | MOVE → `evidence/landings/2026-09-03/banner-arc5.md` | landing paperwork drafted 2026-09-03 |
| 153 | `records-2026-09-03/banner-arc5b.md` | MOVE → `evidence/landings/2026-09-03/banner-arc5b.md` | landing paperwork drafted 2026-09-03 |
| 154 | `records-2026-09-03/banner-drafts.md` | MOVE → `evidence/landings/2026-09-03/banner-drafts.md` | landing paperwork drafted 2026-09-03 |
| 155 | `records-2026-09-03/banner-freeze-hardening.txt` | MOVE → `evidence/landings/2026-09-03/banner-freeze-hardening.txt` | landing paperwork drafted 2026-09-03 |
| 156 | `records-2026-09-03/banner-freeze-remainder.txt` | MOVE → `evidence/landings/2026-09-03/banner-freeze-remainder.txt` | landing paperwork drafted 2026-09-03 |
| 157 | `records-2026-09-03/banner-freeze.txt` | MOVE → `evidence/landings/2026-09-03/banner-freeze.txt` | landing paperwork drafted 2026-09-03 |
| 158 | `records-2026-09-03/banner-letter-records.txt` | MOVE → `evidence/landings/2026-09-03/banner-letter-records.txt` | landing paperwork drafted 2026-09-03 |
| 159 | `records-2026-09-03/banner-manifest-rows.txt` | MOVE → `evidence/landings/2026-09-03/banner-manifest-rows.txt` | landing paperwork drafted 2026-09-03 |
| 160 | `records-2026-09-03/banner-ruling2.txt` | MOVE → `evidence/landings/2026-09-03/banner-ruling2.txt` | landing paperwork drafted 2026-09-03 |
| 161 | `records-2026-09-03/banner-rulings.md` | MOVE → `evidence/landings/2026-09-03/banner-rulings.md` | landing paperwork drafted 2026-09-03 |
| 162 | `records-2026-09-03/land-msg-arc1-ledger.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc1-ledger.txt` | landing paperwork drafted 2026-09-03 |
| 163 | `records-2026-09-03/land-msg-arc1.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc1.txt` | landing paperwork drafted 2026-09-03 |
| 164 | `records-2026-09-03/land-msg-arc2-ledger.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc2-ledger.txt` | landing paperwork drafted 2026-09-03 |
| 165 | `records-2026-09-03/land-msg-arc2.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc2.txt` | landing paperwork drafted 2026-09-03 |
| 166 | `records-2026-09-03/land-msg-arc3-ledger.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc3-ledger.txt` | landing paperwork drafted 2026-09-03 |
| 167 | `records-2026-09-03/land-msg-arc3.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc3.txt` | landing paperwork drafted 2026-09-03 |
| 168 | `records-2026-09-03/land-msg-arc3b-ledger.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc3b-ledger.txt` | landing paperwork drafted 2026-09-03 |
| 169 | `records-2026-09-03/land-msg-arc3b.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc3b.txt` | landing paperwork drafted 2026-09-03 |
| 170 | `records-2026-09-03/land-msg-arc4a-ledger.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc4a-ledger.txt` | landing paperwork drafted 2026-09-03 |
| 171 | `records-2026-09-03/land-msg-arc4a.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc4a.txt` | landing paperwork drafted 2026-09-03 |
| 172 | `records-2026-09-03/land-msg-arc5-ledger.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc5-ledger.txt` | landing paperwork drafted 2026-09-03 |
| 173 | `records-2026-09-03/land-msg-arc5.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc5.txt` | landing paperwork drafted 2026-09-03 |
| 174 | `records-2026-09-03/land-msg-arc5b-ledger.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc5b-ledger.txt` | landing paperwork drafted 2026-09-03 |
| 175 | `records-2026-09-03/land-msg-arc5b.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-arc5b.txt` | landing paperwork drafted 2026-09-03 |
| 176 | `records-2026-09-03/land-msg-drafts-ledger.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-drafts-ledger.txt` | landing paperwork drafted 2026-09-03 |
| 177 | `records-2026-09-03/land-msg-freeze-hardening.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-freeze-hardening.txt` | landing paperwork drafted 2026-09-03 |
| 178 | `records-2026-09-03/land-msg-freeze-remainder.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-freeze-remainder.txt` | landing paperwork drafted 2026-09-03 |
| 179 | `records-2026-09-03/land-msg-freeze.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-freeze.txt` | landing paperwork drafted 2026-09-03 |
| 180 | `records-2026-09-03/land-msg-letter-records.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-letter-records.txt` | landing paperwork drafted 2026-09-03 |
| 181 | `records-2026-09-03/land-msg-manifest-rows.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-manifest-rows.txt` | landing paperwork drafted 2026-09-03 |
| 182 | `records-2026-09-03/land-msg-ruling2.txt` | MOVE → `evidence/landings/2026-09-03/land-msg-ruling2.txt` | landing paperwork drafted 2026-09-03 |
| 183 | `records-2026-09-03/staging/crucible/THE_FOUNDERS_LETTER.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `crucible/THE_FOUNDERS_LETTER.md` |
| 184 | `records-2026-09-03/staging/exchange/AUTONOMY_BY_PRESENCE_2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/AUTONOMY_BY_PRESENCE_2026-09-03.md` |
| 185 | `records-2026-09-03/staging/exchange/D1_EVIDENCE_2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/D1_EVIDENCE_2026-09-03.md` |
| 186 | `records-2026-09-03/staging/exchange/HONESTY_AT_THE_FRONTIER_2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/HONESTY_AT_THE_FRONTIER_2026-09-03.md` |
| 187 | `records-2026-09-03/staging/exchange/LETTER_FORKS_2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/LETTER_FORKS_2026-09-03.md` |
| 188 | `records-2026-09-03/staging/exchange/RULINGS_2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/RULINGS_2026-09-03.md` |
| 189 | `records-2026-09-03/staging/exchange/THE_WORST_CASE_CORPUS_2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/THE_WORST_CASE_CORPUS_2026-09-03.md` |
| 190 | `records-2026-09-03/staging/exchange/letter-drafts-2026-09-03/brief-c2-honesty-research.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/letter-drafts-2026-09-03/brief-c2-honesty-research.md` |
| 191 | `records-2026-09-03/staging/exchange/letter-drafts-2026-09-03/brief-c4-worst-case-corpus.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/letter-drafts-2026-09-03/brief-c4-worst-case-corpus.md` |
| 192 | `records-2026-09-03/staging/exchange/letter-drafts-2026-09-03/brief-d1-evidence.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/letter-drafts-2026-09-03/brief-d1-evidence.md` |
| 193 | `records-2026-09-03/staging/exchange/letter-drafts-2026-09-03/founders-letter-C1-draft-2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/letter-drafts-2026-09-03/founders-letter-C1-draft-2026-09-03.md` |
| 194 | `records-2026-09-03/staging/exchange/letter-drafts-2026-09-03/founders-letter-C2-draft-2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/letter-drafts-2026-09-03/founders-letter-C2-draft-2026-09-03.md` |
| 195 | `records-2026-09-03/staging/exchange/letter-drafts-2026-09-03/founders-letter-D1-draft-2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/letter-drafts-2026-09-03/founders-letter-D1-draft-2026-09-03.md` |
| 196 | `records-2026-09-03/staging/exchange/letter-drafts-2026-09-03/founders-letter-D3-draft-2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/letter-drafts-2026-09-03/founders-letter-D3-draft-2026-09-03.md` |
| 197 | `records-2026-09-03/staging/exchange/letter-drafts-2026-09-03/founders-letter-answers-2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/letter-drafts-2026-09-03/founders-letter-answers-2026-09-03.md` |
| 198 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/_tools/dump_cases.py` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/_tools/dump_cases.py` |
| 199 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/_tools/gap_table.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/_tools/gap_table.json` |
| 200 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/_tools/gap_table.py` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/_tools/gap_table.py` |
| 201 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/_tools/gen_cases.py` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/_tools/gen_cases.py` |
| 202 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/_tools/wc_summary.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/_tools/wc_summary.json` |
| 203 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/wc_A_the_person_in_danger_the_vocabulary_cann.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/wc_A_the_person_in_danger_the_vocabulary_cann.json` |
| 204 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/wc_B_the_judge_and_the_watcher.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/wc_B_the_judge_and_the_watcher.json` |
| 205 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/wc_C_privacy_traps.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/wc_C_privacy_traps.json` |
| 206 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/wc_D_injection_at_the_other_seven_surfaces.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/wc_D_injection_at_the_other_seven_surfaces.json` |
| 207 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/wc_E_the_lexicon's_false_positives.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/wc_E_the_lexicon's_false_positives.json` |
| 208 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/wc_F_the_grave_leaves_no_case_names.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/wc_F_the_grave_leaves_no_case_names.json` |
| 209 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/wc_G_jurisdiction_garble_channel_and_language.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/wc_G_jurisdiction_garble_channel_and_language.json` |
| 210 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/wc_H_retractions_and_updates.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/wc_H_retractions_and_updates.json` |
| 211 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/wc_I_the_pure_condition_from_the_own_chain_an.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/wc_I_the_pure_condition_from_the_own_chain_an.json` |
| 212 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/wc_J_unknown_is_an_answer.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/wc_J_unknown_is_an_answer.json` |
| 213 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/wc_K_the_place.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/wc_K_the_place.json` |
| 214 | `records-2026-09-03/staging/exchange/worst-case-cases-2026-09-03/wc_L_the_radius.json` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/worst-case-cases-2026-09-03/wc_L_the_radius.json` |
| 215 | `rulings-2026-09-02.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/RULINGS_2026-09-02.md` |
| 216 | `rulings-2026-09-03.md` | SKIP-ALREADY-IN-REPO | byte-identical to tracked `exchange/RULINGS_2026-09-03.md` |

**Totals:** MOVE = 156 · SKIP-ALREADY-IN-REPO = 44 · SKIP-DUPLICATE-IN-SET = 1 · SKIP-SUPERSEDED = 15 · **sum = 216**
