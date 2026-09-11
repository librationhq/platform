# MAKER REPORT — landing B, the EVIDENCE landing

> *Landed copy, marked redaction: the one ten-digit run quoted in this report is written with a middle dot after its fifth digit (51636·04680, a GitHub review id, 1 span) because the tree's fictional-register guard reads a ten-digit run as a telephone number. The original at `build/evidence2/MAKER-REPORT.md` in the campaign directory carries it whole; nothing else differs.*

*The verification campaign's own records and the report backlog, under the founder's
ruling 3 of 2026-09-05. Written by the maker. **I made this; I did not judge it.** Every
number below was measured on 2026-09-10 against `main` at `2961a1f`; where a number is
mine rather than a guard's, the command that produced it is beside it.*

- **Package:** `/Users/deepankerseth/Work/libration-campaign/build/evidence2/pkg/`
- **Scratch (mine alone):** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/ev2-maker/`
- **Worker id:** `SPINE_TEST_WORKER=787`
- **The founder's checkout was never written to.** Proof at the end.

---

## 1. THE SHAPE

**40 staged files: 38 ADDS and 2 APPENDS.** The window writes four more — the banner at
the top of `fix_plan.md`'s `## Now`, one `session/HANDOFF_LOG.md` entry of type
`landing`, and the two `evidence/` READMEs re-derived by the shared generators — for
**44 dirty paths**, which is the exact count the window asserts in its read-back.

| set | count | where |
|---|---|---|
| `evidence/verify/` | 33 | 9 documents, 23 artifacts, 1 authored README |
| `evidence/doors/` | 4 | the report backlog |
| `evidence/captures/` | 1 | `land-capture-ruling.txt` |
| APPENDS | 2 | the probe note and the D-132 record |

**902,135 bytes of records.** *(`sum(os.path.getsize(...))` over the package, printed by
`build/fill-banner-evidence.py` as `PKGBYTES`.)*

**No landed line is edited.** Both appends are proven append-only by BYTE PREFIX, not by
a deletion count: `main`'s copy is a strict prefix of the staged copy. That is the only
test a file whose lines were rewritten and re-added in order cannot pass, and the window
drives it twice — once on the staged bytes before the copy, once on the tree after it.

| # | staged path | bytes | sha256 | kind | identical to source? |
|---|---|---|---|---|---|
| 1 | `evals/records/door-d132-2026-08-26.md` | 12104 | `08b42165261983d07b4fc7eb0beee03f67680e06ed76e1389917c03bd629525d` | APPEND | main's bytes + append (see below) |
| 2 | `evidence/captures/land-capture-ruling.txt` | 53537 | `c93d21fe6b519fd4bac5927fdc0bfaa85a04384f03bdcfa697c19083c0d45835` | ADD | byte-identical to `captures/land-capture-ruling.txt` |
| 3 | `evidence/doors/banner-door-ruling.md` | 103787 | `d1d09ca61e0457473c892e91837582c83873eaea1f0332fb1f06eeada5669d5e` | ADD | byte-identical to `build/ruling/doors/banner-door-ruling.md` |
| 4 | `evidence/doors/code-door-ruling.md` | 155544 | `052c61336d35b2b6ecd022de3b6f80e57e16c6f7d946be7e6497580969ea8925` | ADD | byte-identical to `build/ruling/doors/code-door-ruling.md` |
| 5 | `evidence/doors/records-door-146.md` | 66611 | `e44ee1e628c20e618ca83c2a6f2a17b701de1e86dff5aa307a3806a12cc7cf6e` | ADD | byte-identical to `build/ruling/doors/records-door-146.md` |
| 6 | `evidence/doors/scripts-door-phase2.md` | 187190 | `c1a4a15349060710ea6dc2dfabf76b7d95d533a61cf9f326126f05e70ff8cb4f` | ADD | byte-identical to `build/identity/doors/scripts-door-phase2.md` |
| 7 | `evidence/identity/harness/research/probe-best-after-ci.md` | 6121 | `75e1c316007c569be4bb8ad3616b71d966096232a5303e18f797a3c67ff94eee` | APPEND | main's bytes + append (see below) |
| 8 | `evidence/verify/DOOR-continuity.md` | 34483 | `1b95962a2f61c5ce5e0a3e589135219064b39e64e151810a8409d3f0df68c535` | ADD | byte-identical to `build/verify/DOOR-continuity.md` |
| 9 | `evidence/verify/DOOR-enforcement.md` | 45012 | `c8b0abb8b69ecb0f352c5779a8838675cc5bd939319813ebdecc58c2316ea8a3` | ADD | byte-identical to `build/verify/DOOR-enforcement.md` |
| 10 | `evidence/verify/ENFORCEMENT-AUDIT.md` | 24079 | `3ddd008fc6955cde4af6fbce864cad58a20a9800d44009ca6ea322dc7eb52648` | ADD | byte-identical to `build/verify/ENFORCEMENT-AUDIT.md` |
| 11 | `evidence/verify/MATRIX.md` | 23730 | `a050a117b44b132da444ede908484c06a2a38aeb8f1192c414da63caed1a9dd3` | ADD | byte-identical to `build/verify/MATRIX.md` |
| 12 | `evidence/verify/PROMISES.md` | 54865 | `62ffb2bbdbbafae9ff7de141f75e2aeb068d3783cf1dcb1085683cc617bf2ffe` | ADD | byte-identical to `build/verify/PROMISES.md` |
| 13 | `evidence/verify/READINESS.md` | 5243 | `372546ca5ae56d06ab3b04d5ec713929f8029e3604305af84aa1ecfbaa2493d8` | ADD | byte-identical to `build/verify/READINESS.md` |
| 14 | `evidence/verify/README.md` | 12803 | `d2c229206cfa72474c48fa75be8922c65c06780f4a9d7c7fccc26c56d41e80a5` | ADD | authored by this landing |
| 15 | `evidence/verify/artifacts/codex-0.145.0-attempt1-gpt-6-astra.txt` | 3183 | `36ff8cb047b9ce70ddb35eb548897292eac6a2eb0d199cac04e082c97b6c442b` | ADD | byte-identical to `build/verify/artifacts/codex-0.145.0-attempt1-gpt-6-astra.txt` |
| 16 | `evidence/verify/artifacts/codex-0.145.0-attempt2-gpt-5-codex.txt` | 2972 | `228566f2ddd7bdefb0e541732ad8746b06ffdc733c4523657db54bc5817e4fa1` | ADD | byte-identical to `build/verify/artifacts/codex-0.145.0-attempt2-gpt-5-codex.txt` |
| 17 | `evidence/verify/artifacts/codex-0.145.0-attempt3-gpt-5.txt` | 3095 | `5a694e55b1aeb70e79ea3e46c5afce86f74e921b78c756ac0b2f19d8400190a0` | ADD | byte-identical to `build/verify/artifacts/codex-0.145.0-attempt3-gpt-5.txt` |
| 18 | `evidence/verify/artifacts/codex-coldboot-prompt.txt` | 1969 | `e49bc6726f7324a379ba5550bc423e66224e5ffca9f0ccc92d981b14fa02b732` | ADD | byte-identical to `build/verify/artifacts/codex-coldboot-prompt.txt` |
| 19 | `evidence/verify/artifacts/continuity-pause-does-not-travel.txt` | 1068 | `cf122cbc3008eb8fc2ea3750493ad54d7f05ec76deb7d0c87c3da04dfd054069` | ADD | byte-identical to `build/verify/artifacts/continuity-pause-does-not-travel.txt` |
| 20 | `evidence/verify/artifacts/defect-A-selftest-green-over-red.txt` | 1406 | `5d76a35d2ff876f6f90e0c4823f29e5464ac00d6f139538e7d3efcc08054ee10` | ADD | byte-identical to `build/verify/artifacts/defect-A-selftest-green-over-red.txt` |
| 21 | `evidence/verify/artifacts/defect-B-state-reads-through-never-open-wall.txt` | 603 | `ec4bdc4023f980deea9d3dcbee64c2a157cd612b947e9f955625cf639b336a3c` | ADD | byte-identical to `build/verify/artifacts/defect-B-state-reads-through-never-open-wall.txt` |
| 22 | `evidence/verify/artifacts/edge-t1-chars.diff` | 719 | `5311e56546189a1c90afa6ffe5f6b6231cb5ac5edaccc5b87a0871a82ed79c92` | ADD | byte-identical to `build/verify/artifacts/edge-t1-chars.diff` |
| 23 | `evidence/verify/artifacts/edge-t1-isolate.py` | 2971 | `6aa11dcd04b25eddd9ba55b18f08a68047942b213d3a638e7db6d76c37ec314d` | ADD | byte-identical to `build/verify/artifacts/edge-t1-isolate.py` |
| 24 | `evidence/verify/artifacts/edge-t1-lines.diff` | 619 | `185268e81699b4f4a367deeb56c91b1aaed5a217b0885546ae50443a46d413b6` | ADD | byte-identical to `build/verify/artifacts/edge-t1-lines.diff` |
| 25 | `evidence/verify/artifacts/edge-t1-probe-py312-unicode15.json` | 959 | `ee41088923d645bc9df143e9c12f2df3362b611f98be9500028777d3d799bc3c` | ADD | byte-identical to `build/verify/artifacts/edge-t1-probe-py312-unicode15.json` |
| 26 | `evidence/verify/artifacts/edge-t1-probe-py314-unicode16.json` | 958 | `ca4753772885f42e84b27f753e1b72d6429dcce0f1450c313975134a04fa05d9` | ADD | byte-identical to `build/verify/artifacts/edge-t1-probe-py314-unicode16.json` |
| 27 | `evidence/verify/artifacts/edge-t1-probe.py` | 4141 | `da7588ffcae9e6005471e5c22c380857dc226a52eb7b392085186cdab1d247c8` | ADD | byte-identical to `build/verify/artifacts/edge-t1-probe.py` |
| 28 | `evidence/verify/artifacts/edge-t1-suite-matrix.txt` | 1279 | `d548329ecf97a30e83051d71534a7e1b0c8ccd9247bfb4df97a18577d2a3f92b` | ADD | byte-identical to `build/verify/artifacts/edge-t1-suite-matrix.txt` |
| 29 | `evidence/verify/artifacts/edge-t2-armA-exit2-report.md` | 306 | `8f103ffab83700817fa8de9161add2255db065fe5351e9fb82292db528fb264f` | ADD | byte-identical to `build/verify/artifacts/edge-t2-armA-exit2-report.md` |
| 30 | `evidence/verify/artifacts/edge-t2-armB-header.txt` | 420 | `7a587cb78edc7dec4ffbec9551c3dbeb9f5912a7a0024772209d2314848f69b8` | ADD | byte-identical to `build/verify/artifacts/edge-t2-armB-header.txt` |
| 31 | `evidence/verify/artifacts/edge-t2-armC-brief.txt` | 784 | `815fd4d2d27314c49976b2b3a8c4e23d798fe9ec5112009ef59780858d0a3ebc` | ADD | byte-identical to `build/verify/artifacts/edge-t2-armC-brief.txt` |
| 32 | `evidence/verify/artifacts/edge-t3-clock-audit.py` | 2660 | `b04850f5fde961ce9e693f98579360a41b0d2879c52d398ad4d3a668b9e6d0a4` | ADD | byte-identical to `build/verify/artifacts/edge-t3-clock-audit.py` |
| 33 | `evidence/verify/artifacts/edge-t3-clock-audit.txt` | 4181 | `08a1fbd98996611ac1b8527b1b14542acce7f2168c1b044a8e77e67c6b72cc50` | ADD | byte-identical to `build/verify/artifacts/edge-t3-clock-audit.txt` |
| 34 | `evidence/verify/artifacts/edge-t4-repo-guard-inventory.txt` | 4444 | `4fe6d85dd7cddcef00dc6794c4c67038e227cb5760ab465d4d37a038f7e4857e` | ADD | byte-identical to `build/verify/artifacts/edge-t4-repo-guard-inventory.txt` |
| 35 | `evidence/verify/artifacts/instrument-fresh-clone-empty-HOME.txt` | 9332 | `e2e6f58035f3ac5a0b4f7352f142d7bff9376f533b50d22f573780f8830ebd8f` | ADD | byte-identical to `build/verify/artifacts/instrument-fresh-clone-empty-HOME.txt` |
| 36 | `evidence/verify/artifacts/instrument-fresh-clone-normal-env.txt` | 9264 | `c203402e84ec2d7673c7eed7c0400e7a99174e7690c9db1291420f2ced618990` | ADD | byte-identical to `build/verify/artifacts/instrument-fresh-clone-normal-env.txt` |
| 37 | `evidence/verify/artifacts/unicode-table-3.12-vs-3.14.txt` | 45 | `dc94c4900ab82465c0cd699c46ca746aeb5a1cc46e873761fcec7d990b9f04e1` | ADD | byte-identical to `build/verify/artifacts/unicode-table-3.12-vs-3.14.txt` |
| 38 | `evidence/verify/cold-exam-claude.md` | 17604 | `1b2c3195c5a34d463f490a7e79540e7e7eaf34e995030eb973cfe97037a07de6` | ADD | byte-identical to `build/verify/cold-exam-claude.md` |
| 39 | `evidence/verify/edge-cases.md` | 28440 | `b291c66021e6045883a6f455845953ad436173fc0ee7d04b60e137f74e5b6d6d` | ADD | byte-identical to `build/verify/edge-cases.md` |
| 40 | `evidence/verify/resume-exam.md` | 13604 | `76da91bcc9326a6a3cb4beedf0491e8aba1e39a7c20bc95ed4ac52c58244723b` | ADD | byte-identical to `build/verify/resume-exam.md` |

**37 of the 40 are byte-identical to their source.** The other three: the README I
authored, and the two appends. Re-derive rather than believe this line:

```sh
grep -c '^| [0-9]* | .* | byte-identical to ' build/evidence2/MAKER-REPORT.md    # 37
```

*Table rows only. A bare `grep -c 'byte-identical to'` over this file returns **39** — it
counts this paragraph and the sentence above it. That is the third time in this landing a
count of mine had to be anchored to the rows rather than to the phrase; the other two are
in §7c, and both were caught the same way: by running the command I had printed.*

---

## 2. THE TWO APPENDS

### 2a. `evidence/identity/harness/research/probe-best-after-ci.md` — +3,576 bytes, +46 lines

`main`'s 2,545 bytes are a strict prefix of the staged 6,121. Appended: the campaign
copy's `## Addendum, 2026-09-10` section — the experiment its landed text left open was
run, and `DOOR_MODEL=fable` served Fable on the runner.

**ONE MARKED REDACTION, FORCED BY A GUARD, NOT BY A REGEX OF MINE.** The section quotes a
ten-digit GitHub review id. The repository's own `PHONE` pattern in
`packages/spine/pii.py` matches a bare ten-digit run starting 2–9, so it reds. It is
written with a middle dot after its fifth digit — the form this same file already used on
`main` — and the appended section declares it in its own text. **The note under the
file's title is a landed line and is NOT edited**; my note is inside the append and says
so. Quoted verbatim:

> *Landed copy, marked redaction — this section only: the GitHub review id quoted below is
> written with a middle dot after its fifth digit (51663·07677, 1 span) because the tree's
> fictional-register guard reads a ten-digit run as a telephone number. The original under
> `build/harness/research/` in the campaign directory carries it whole; nothing else in this
> section differs. The note under this file's title covers the other id, in fact 1; it was
> written before this section existed, so its "the one GitHub review id" and "nothing else
> differs" are true of the file as pull request #145 landed it and not of this copy.*
>
> *One sentence below is stale in this copy and is left standing rather than reworded: it says
> this addendum "is in the campaign original only", which was true when it was written and is
> not true here. An evidence file amended after the fact stops being evidence, so the
> correction is stated beside it. Appended 2026-09-10; nothing above this heading is edited.*

**HOW THE TWO COPIES DIFFER, MEASURED RATHER THAN ASSERTED.** The landed copy and the
campaign copy `build/harness/research/probe-best-after-ci.md` are equal after (a) removing
every blockquote line and (b) dotting the campaign copy's two ten-digit ids. Driven:

```python
strip_blockquotes(staged) == strip_blockquotes(camp.replace(id1, dotted1).replace(id2, dotted2))
# True
```

So the difference is **exactly two marked redactions and their two notes** — one pair
already on `main` from pull request #145 (fact 1's id, not mine), one pair added by this
landing (the addendum's id) — **and nothing else**. 13 blockquote lines in the landed
copy, 0 in the campaign copy; **0 undotted ten-digit ids survive in the landed copy.**

**DISCLOSED, FOR A DOOR TO RULE ON.** My brief said to append the section *verbatim*. Two
things stopped a literally verbatim append and I did not do either of them silently:

1. **The forced redaction** — the guard reds the id, and the campaign's rule is to mark
   the redaction, not to withhold the record. One span dotted, declared.
2. **One sentence of the section goes false on landing.** The section's own parenthetical
   reads *"this addendum is in the campaign original only"* — true when written, false the
   moment it lands. I did **not** reword it, because a record amended after the fact stops
   being a record. I stated the staleness in my dated note beside it. **A door may rule
   that the note is itself a deviation from *verbatim*; that is its call, not mine.**

### 2b. `evals/records/door-d132-2026-08-26.md` — +4,092 bytes, +68 lines

`main`'s 8,012 bytes are a strict prefix of the staged 12,104. **Line 38 is byte-identical
before and after** (`diff <(sed -n 38p main) <(sed -n 38p staged)` → no output). Appended:
a dated `# CORRECTION 2026-09-10` block in the record's own voice, using the same
`---` + heading shape the record already uses for its own micro-door section.

What it says, and every fact in it re-derived by me rather than copied from
`build/verify/edge-cases.md`:

| claim | how I drove it |
|---|---|
| `run62.sh` mints its default `OUT` with `date -u` | `git show main:evals/tranche/run62.sh` line 24: `OUT="${TRANCHE_OUT:-$REPO/evals/records/the-62-$(date -u +%Y-%m-%d).json}"` |
| the record's commit is `2026-08-26T03:47:33+05:30` = `2026-08-25T22:17:33Z`, author date = committer date | `git log --diff-filter=A --format='%aI %cI' -- evals/records/door-d132-2026-08-26.md` → `5ee1299`, both stamps equal |
| so a re-fire then writes `the-62-2026-08-25.json`, which already existed | `git ls-tree -r --name-only main -- evals/records/` lists it |
| **and the clause has since gone STALE as well as void** | `evals/records/the-62-2026-08-26.json` **does exist on `main` today**, added later by `a278670`, author `2026-08-26T12:54:32+05:30`, *"D-136: the Tenth Council"* — nine hours after this record was committed |

The block quotes TEST 3's count (*"19 timestamp/date pairs disagree. 8 are true +05:30
rollovers"*) and its summary (*"Six of the eight landed +05:30 rollovers name both
clocks…"*) **verbatim and attributed**, and says in its own text that the six-of-eight
count is TEST 3's over its own site table and is not re-derived there. C9's verdict is
explicitly left standing; only the "Additionally" leg is struck.

**Beyond the brief, disclosed:** the brief charged me with the clock defect. The staleness
of the same clause — the predicted file exists today — is a second, different defect that
a reader re-running the clause would hit first. I named both and said which one the
correction strikes. If a door judges the second fact out of scope, it is one paragraph and
removing it costs nothing.

---

## 3. THE GUARDS — THE ORACLE, NOT MY EYE

Run on a **clone of `main` at `2961a1f`** with the package applied, under
`SPINE_TEST_WORKER=787` (mine alone; no other worker's container was touched), with
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/venv/bin/python3` (3.14.3).

| run | result |
|---|---|
| `python3 -m unittest -k STALE_REFUSAL packages.spine.tests.test_corpus` | **`Ran 1 test · OK`** |
| `python3 -m unittest packages.spine.tests.test_pii` | **`Ran 14 tests · OK`** |
| `python3 -m unittest packages.spine.tests.test_fictional_register` | **`Ran 12 tests · OK`** — I ran the whole module, not only the two legs |
| all three re-run on the **full window output** (package + 4 generated files) | **`Ran 26 tests · OK`** and **`Ran 1 test · OK`** |

**The pre-screen's guesses were mostly wrong, and the guard settled it.** My brief listed
undotted ten-digit runs in seven places. Driven against the repository's own `PHONE`
pattern, exactly **one file reds** and it is not any of the ones the guard's bare-run
branch would have to see:

| pre-screened | what the guard actually says |
|---|---|
| `scripts-door-phase2.md` (6) | **no hit.** Every run sits inside sha256 hex or is an 11-digit run id; the pattern's `(?<![0-9A-Fa-f])…(?![0-9A-Fa-f])` boundaries kill both |
| two instrument artifacts (2 each), one `edge-t1` json (2), one `edge-t2` artifact (1) | **no hit**, same reason |
| `records-door-146.md` (1) | **no phone hit.** It does carry `noreply@anthropic.com` — the address the guard already **pins** under the `evidence/` prefix (`_COMMIT_TRAILER`), so it lands unredacted, exactly as the pin was written to allow. 3 occurrences across the package |
| the probe note (2) | **one hit that matters.** `51636·04680` is in fact 1, already dotted on `main` and untouched by me. `51663·07677` (dotted) is in my append and was the one real redaction |

**What I did NOT redact, deliberately:** anything a regex of mine suspected but the guard
passed. The campaign's rule is that the guard is the oracle, and a redaction nobody's
guard asked for is a record damaged for nothing.

**Retired claim strings: 0 occurrences** across the package, read from
`packages/spine/tests/test_corpus.py`'s own `stale` tuple rather than typed.

---

## 4. NOTHING WAS WITHHELD

**No file was withheld.** Every file my brief named is in the package, and no door's words
were changed to make a guard pass. `evidence/verify/README.md` says so in its own section
and names where the one forced redaction is instead.

---

## 5. THE PROVENANCE ADDITIONS

`build/doors-provenance.py` (machine-local tooling, edited in place; **not** part of the
package). Four rows added, every one `PROV_DOOR` — each was dispatched with its output
path and each wrote its own report:

```python
    # ADDED BY THE EVIDENCE LANDING (the report backlog: the ruling landing's three
    # doors and the identity landing's phase-2 scripts door): each was dispatched with
    # its output path and each wrote its own report.
    "code-door-ruling.md": PROV_DOOR,
    "banner-door-ruling.md": PROV_DOOR,
    "records-door-146.md": PROV_DOOR,
    "scripts-door-phase2.md": PROV_DOOR,
```

**Room for the later delta, left EMPTY on purpose.** A trailing comment says the cure
landing's and the manifest landing's own reports (`build/cure/doors/*`,
`build/manifest2/doors/*`) still need a row each before their window will run, and that a
row typed before the file exists would be a claim about a hand nobody has watched. The
shared generator **refuses** an undeclared file in `evidence/doors/`, so the gap is a
refusal, never a silent omission.

All four names place under the shared generator's own prefix rules — `code-door-` →
code doors, `banner-door-` → banner doors, `records-door-` → records doors,
`scripts-door-` → scripts doors — checked on the staged bytes before the copy and again
by the generator after it. Driven: `-- doors README re-derived: 54 files, 27 door / 10
coordinator / 17 unestablished`.

---

## 6. THE TOOLING WRITTEN

| file | sha256 | what it is |
|---|---|---|
| `build/fill-banner-evidence.py` | `770719358421ffb357d2f666956c7c9849aaa9c27ba61a4917c9c417cd639404` | derives every value in the banner and land message, `--write` only on request; also writes the package pins |
| `build/free-tree-window-evidence2.sh` | `f1e8c411e9b4f4377e42676edfc95149e832d769206a9c1bcbb3156e18212bb6` | the window |
| `build/banner-evidence-draft.md` | `c8a5a08074ba47ea2f5aed752626a2049e18809979268b0954ff1ac01a0b4432` | the banner draft, markers unfilled |
| `build/land-msg-evidence-draft.txt` | `4c6f7e8c56444cac342e029bd13c632e60396bdee8c1b7f33532951c3ecd619e` | the land-message draft |
| `build/banner-evidence2.txt` | `78fd2187308db6bf69b6250df940d68811b069e8139e26b2aae347e844c55683` | the filled banner, 5,565 bytes, 864 words |
| `build/land-msg-evidence2.txt` | `3978b42a99e0026e5f4379e75a940ecddaaf6a491fdfdaba41877c26f76762a6` | the filled land message, 4,940 bytes |
| `build/evidence2-package-pins.txt` | `69be41b7cef294314db7eda57b6fdafafe212dfb34f8d981c4bbd0884657849e` | 40 sha256 pins of the package the banner was filled from |
| `build/doors-provenance.py` | `4da6a9c5ff2e9f68a375d92b027a1d75cd09eb6c3140619466dcd93de776e148` | after my four additions |

**What the window refuses on**, in order, every one before a single file is copied: not on
`main`; `HEAD` ≠ `$SHA`; a dirty tree; an open pull request; a missing package, provenance,
banner, land message, pins or doored snapshot; a banner that has moved since it was doored;
a surviving placeholder in either; **a staged file whose sha256 has moved since the fill**;
a sealed or never-open path in the package; a new placeholder token in any file outside the
two verbatim-record trees; an edit set that is not exactly the two named files; **an append
whose base is not a byte prefix**; any telephone hit or any unpinned address under `main`'s
own `pii.py` patterns; either retired claim string; a door name the shared generator cannot
place or whose provenance is undeclared; a `evidence/verify/` README whose headline
disagrees with the directory beside it; a banner with a duplication splice; a staged path
outside the allowed sets; a generated log entry under the measured word floor; a `## Now`
anchor that is not unique. Then it writes, then it reads back: `fix_plan.md` deletions must
be 0, both appends must still be prefix-extensions **in the tree**, dirty paths must equal
44 exactly, the banner sentinel must be present wrap-safe, and the captures section must be
present exactly once.

**Dry run, end to end, on a fresh clone** (`LIBRATION_DRYRUN=1`, `LIBRATION_REPO=<clone>`,
`SHA=2961a1f`): every check passed, 40 files copied (38 added, 2 appended to), log entry
451 words, banner inserted, `fix_plan: +87 -0`, **dirty paths 44 = expected 44**.

---

## 7. THREE DEFECTS I FOUND WHILE BUILDING, AND WHAT I DID ABOUT EACH

### 7a. The captures-README generator deletes landed rows — FIXED IN MY COPY

`build/free-tree-window-proof.sh`'s `PYCAPS` block, copied as briefed, **fails twice**:

1. **It is not idempotent.** Its anchor regex requires `…and N others.**` while its own
   replacement writes `…and N others** — 51 when the migration landed…` **without the
   period**. Driven against `main` at `2961a1f`: `REFUSE: the captures README's
   whole-directory sentence matched 0 times, not once`. It rewrote the sentence out of its
   own reach and would refuse every later landing.
2. **Its population is wrong, and it destroys the record.** Its own prose says the section
   covers *"the `land-capture-*.txt` files that are NOT among the 43 the migration
   moved"*; its code says *everything untracked at `HEAD`*. Those agree only on a landing
   that carries the whole backlog at once. Run unmodified here it rewrote the table from
   **34 rows to 1** and deleted 34 landed rows (`numstat 4 38`).

**My copy carries both fixes, disclosed in the script's own comment.** The period is
optional and only the bolded span is rewritten (idempotent, matches its own output,
preserves the trailing clause); and the excluded population is read from
`evidence/manifest.tsv`, whose whole job is to pin the moved set — it parses **43**
`captures/land-capture-` rows, and the generator refuses if it parses none. Result:
**37 rows, 25 GREEN / 7 RED / 5 no-`RESULT`, `numstat 7 3`, zero rows lost.** It also
**restores two captures no landing had ever listed** —
`land-capture-evidence-5.KILLED-LOW-MEMORY.txt` and `land-capture-evidence-6.txt` — which
had fallen between the migration's manifest and the section's own table.

**I did NOT edit `build/free-tree-window-proof.sh`.** It is another landing's artifact.

### 7b. My own word floor was a guess — MEASURED

The `HANDOFF_LOG` floor was written as `FLOOR = 379` with a comment claiming the entry ran
385 words. Nobody had run it. I sed-extracted the `PY2` block, ran it standalone against a
clean clone, and it printed **451 words**. The floor is now **445**, and the comment says
what an earlier draft claimed and why a floor describing a different entry passes
everything.

### 7c. Two of my own README numbers were wrong — CAUGHT BY RUNNING THE COMMANDS I PRINTED

`evidence/verify/README.md` prints the command behind every count. Two of them, as first
written, returned the wrong answer:

- `ls artifacts/ | grep -E 'out5|sol'` returned **1**, not 0 — `edge-t1-i`**`sol`**`ate.py`
  matches. Replaced with `find … -name 'codex-*out5*' -o -name 'codex-*sol*'`, which is
  also shell-independent (an unmatched glob errors in `zsh` and is a literal in `bash`).
- the "artifacts named by no document" loop returned **3**, not 8, because it grepped
  `*.md` including the README, which names every artifact it discusses. It now excludes
  itself, and the README says why. Driven in `zsh` and `bash`; both return 8.

Both are named in the README beside the fix, because the second one is exactly the shape
of the finding that section reports.

---

## 8. WHAT `evidence/verify/README.md` STATES THAT A DOOR SHOULD DRIVE

I authored it; it is a claim. Its load-bearing findings, each with the command:

1. **32 files besides the README** — 9 documents + 23 artifacts.
   `find evidence/verify -type f ! -name README.md | wc -l` → 32.
2. **Two citations in `MATRIX.md` resolve to nothing in the directory that lands.** Its
   witness table rows 20–21 cite `artifacts/codex-*out5*` and `artifacts/codex-*sol*`;
   **neither glob matches any file there.** What is there under `codex-` is the cold-boot
   prompt and **three Codex CLI 0.145.0 attempts of 2026-09-10 on `gpt-6-astra`,
   `gpt-5-codex` and `gpt-5`, all three ending in a vendor HTTP 400 — none completed a
   boot.** The README says a reader may **not** read those three as the two witnesses that
   table names. The only Codex cold-boot transcripts in the repository are the landed
   `evidence/doors/arch-cold-exam-codex-run1.md` / `-run2.md`, both 2026-09-05 and both
   `-m gpt-5.6-sol`; **the README does not assert that those are what the two rows mean**,
   because nothing in the directory establishes it. The artifacts the globs name are not in
   the repository and I did not find them anywhere in the campaign directory
   (`find /Users/deepankerseth/Work/libration-campaign -iname '*codex*out5*' -o -iname
   '*codex*sol*'` → nothing).
3. **One artifact is named by no document in any form**: `instrument-fresh-clone-normal-env.txt`.
4. **Authorship is declared per file, never inferred.** `READINESS.md` carries no author
   line and the README says so rather than guessing.

**Neither (2) nor (3) is fixed.** `MATRIX.md` and `READINESS.md` land byte-identical; a
record edited after the fact stops being a record. Both are stated in the README and in the
banner.

---

## 9. EVERY DEVIATION, DISCLOSED

1. **`build/free-tree-window-evidence2.sh`, not `-evidence.sh`.** The briefed name is
   TAKEN: `build/free-tree-window-evidence.sh` (2,744 B, 2026-09-05) is the earlier
   evidence migration's own window and exists **nowhere else** — not in `evidence/briefs/`
   and not on `main`. Writing over it destroys the only copy. Same reason the fill's
   outputs are `banner-evidence2.txt` / `land-msg-evidence2.txt`: `banner-evidence.txt`
   and `land-msg-evidence.txt` are that landing's paperwork. **The two DRAFT names are
   exactly as briefed** — `banner-evidence-draft.md` and `land-msg-evidence-draft.txt`
   were free — and so is `fill-banner-evidence.py`.
2. **The probe append is not literally verbatim** — one forced redaction and one dated
   note declaring it plus the sentence that goes stale on landing. §2a, in full.
3. **The D-132 correction names a second defect** (the predicted file exists today) beyond
   the clock defect I was charged with. §2b.
4. **The placeholder-token exemption is widened** from `evidence/doors/` to
   `evidence/verify/` as well. Reason in the window's own comment: these are verbatim
   records, and one of the four executed edge-case tests has the token shape itself as its
   SUBJECT — `edge-t4-repo-guard-inventory.txt` is an inventory of every occurrence of that
   regex in the tree. **25 token names across 4 files, all counted and named, none
   filled.** TEST 4 establishes that **no landed guard in the repository objects to them**;
   the only guard that would is a window's own.
5. **The captures generator carries two fixes** rather than being copied unchanged. §7a.
6. **I ran the whole `test_fictional_register` module**, not only the two named legs — 12
   tests, all OK.
7. **`__pycache__` under `build/`:** I created none. `build/evidence2/` has none and no
   `.pyc`. Other landings' directories (`build/arch/`, `build/cure/work/`) carry some; they
   are not mine and I did not touch them.
8. **`build/banner-evidence2-as-doored.txt` was created for the dry run and DELETED.** No
   door has seen this banner. The window refuses without that snapshot, and it must be
   written by the hand that runs the banner door — not by me.

---

## 10. WHAT I COULD NOT DO

- **I did not gate, and I opened no pull request.** Staging only, as charged.
- **I could not run the door's own model check or CI.** Nothing here says anything about
  what CI will do.
- **I could not recover the two `codex-*` artifacts `MATRIX.md` cites.** They are not in
  the repository and not in the campaign directory. The README records the gap.
- **I did not verify any claim inside the nine campaign documents.** They land as records.
  This landing carries them; it does not re-drive them, and both the banner and the README
  say so in those words.

---

## 11. THE FOUNDER'S CHECKOUT

`/Users/deepankerseth/Work/Libration AI Platform`, measured after all work:

```
HEAD:   2961a1f
branch: main
git status --porcelain --untracked-files=all   →   (empty)
dirty count: 0
```

**Unchanged and clean.** Every clone, every guard run and every window dry run happened
under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/ev2-maker/`. No other agent's
directory was written to.

**Re-driven at close, after the last edit to anything.** All 40 package pins still hold
(`moved since the fill: none`). Every sha256 in §6 was re-hashed and matches this file.
The final window dry run on a fresh clone printed `40 file(s) copied (38 added, 2 appended
to)`, `dirty paths: 44 (expected 44)`, `fix_plan: +87 -0`, and both READMEs re-derived; the
three guards on that same tree printed `Ran 26 tests · OK` and `Ran 1 test · OK`.
`build/banner-evidence2-as-doored.txt` does not exist.

---

# DELTA — 2026-09-10, after the coordinator's message

**The package was over the records door's inlined-diff cap.** `tools/door.py`
sets `MAX_DIFF_BYTES = 800_000` and manifests only `MANIFEST_PREFIXES =
("evidence/captures/",)`; everything else is inlined into the door's brief and a
hit is **exit 2 — could not judge**, which is unmergeable under a protection that
requires the door's `APPROVE`. Every §1–§11 number above describes the
**pre-split** package and is left standing rather than rewritten; this section is
the correction, stated beside it.

## D1. THE SPLIT — 2 reports out, 2 artifacts in

**`build/evidence3/pkg/evidence/doors/`** is a new staging directory for the next
evidence landing. Moved there, out of this package:

| moved | bytes | sha256 |
|---|---|---|
| `scripts-door-phase2.md` | 187,190 | `c1a4a15349060710ea6dc2dfabf76b7d95d533a61cf9f326126f05e70ff8cb4f` |
| `code-door-ruling.md` | 155,544 | `052c61336d35b2b6ecd022de3b6f80e57e16c6f7d946be7e6497580969ea8925` |

`banner-door-ruling.md` and `records-door-146.md` stay. **342,734 bytes held
back**, derived by the fill from that directory, never typed.

## D2. THE TWO CODEX ANSWERS — added, unredacted, one truncation disclosed

| added to `evidence/verify/artifacts/` | bytes | sha256 |
|---|---|---|
| `codex-coldboot-gpt-6-astra-answer.txt` | 30,460 | `827d3131b58b655d32a4a984bb2e9e5d106ac34b9ededf831298dd799c469b69` |
| `codex-coldboot-gpt-5.6-sol-answer.txt` | 18,417 | `ea0b8d4f3fdfa204de652857aadcee35471899d7083cce31f14c57d7f4d9bc45` |

Both arrived already ANSI-stripped (`grep -c $'\033'` → 0 each) and already
carrying the required header: model, provider, sandbox, reasoning effort, session
id, and the sentence that the full run transcript is machine-local and not
landed. **I added no header and changed no byte of either.**

**NOTHING WAS REDACTED IN EITHER, AND NOTHING WAS WITHHELD.** Driven against
`main`'s own `packages/spine/pii.py` before staging and again by the guards after:
**0 telephone hits, 0 unregistered e-mail addresses, 0 fictional-local numbers, 0
retired claim strings, 0 placeholder tokens** across both files. A foreign model's
prose about this repository turned out to quote nothing the guards object to. No
model's words were changed.

**ONE TRUNCATION, DISCLOSED IN THE README RATHER THAN REPAIRED.**
`codex-coldboot-gpt-6-astra-answer.txt` begins **mid-word**: its first content line
is `tant limit: the four-phase order has ended…`. The extraction sliced at a byte
offset, not a line boundary. The missing head, read from the machine-local
transcript and given in the README as a lead-in **outside** the file — the form
`evidence/captures/README.md` already uses for its own excerpt — is *"The latest
human-written state adds an impor"*. Measured: the answer region runs from
transcript line ~11,532 to its end at 11,759, and the landed file is 237 lines, so
what is missing is that fragment and not a section. The README says the file is
**not** a complete answer and must not be read as one.

## D3. THE README'S GLOB SECTION — REWRITTEN, BECAUSE IT WENT FALSE

Its old heading — *"Two citations in `MATRIX.md` resolve to nothing in this
directory"* — was true when written and is false now. **The corrected statement,
as it stands in `evidence/verify/README.md`:**

> **Both witnesses are here; one glob resolves and one does not.**
> `codex-*sol*` **matches exactly one file** — `codex-coldboot-gpt-5.6-sol-answer.txt`.
> `codex-*out5*` **matches nothing**: the `gpt-6-astra` witness lands as
> `codex-coldboot-gpt-6-astra-answer.txt`, which that glob cannot see.

And **why** the spelling misses, which the old section could not know: both globs
were written against the names those runs had on the machine that made them — the
answers' own headers record the transcripts as `codex-coldboot-out5.txt` and
`codex-coldboot-sol.txt`, so `*out5*` and `*sol*` were exact **there**. What lands
is named for the model, and `sol` survives that rename while `out5` does not.
**`MATRIX.md` is not edited**; it is a campaign record this hand did not write.

The section also now separates the two answers from the three
`codex-0.145.0-attempt*` files, which are failures and not witnesses, and states
that a reader may conclude what each model *answered* but may **not** reconstruct
what it read, ran or reasoned — that is in the transcripts, and the transcripts
are not here.

**EVERY COMMAND THE README PRINTS, RE-DRIVEN AFTER THE EDIT** (each returns what
the README now says):

| command | returns | README says |
|---|---|---|
| `find evidence/verify -type f ! -name README.md \| wc -l` | 34 | 34 |
| `ls evidence/verify/*.md \| grep -vc README` | 9 | 9 |
| `ls evidence/verify/artifacts \| wc -l` | 25 | 25 |
| `find … -name 'codex-*out5*' \| wc -l` | **0** | 0 |
| `find … -name 'codex-*sol*' \| wc -l` | **1** | 1 |
| the uncited-by-exact-name loop (`zsh` and `bash`) | **10** | 10 |
| `REFUTED` plain / in the bolded recipe | 8 / 0 | eight / zero |

The counts changed with the two adds: **32 → 34 files, `9 + 23 = 32` → `9 + 25 =
34`, eight uncited → ten** (the uncited set gains both answers, since no document
names them — `MATRIX.md` cites them by the globs above). The ten enumerate and
sum: **3 + 6 + 1 = 10**.

## D4. RE-DERIVED — the window needed no edit

`EXPECTED_DIRTY = n + 4` is derived from the staged count, so the split carried
itself. Full scratch dry run, fresh clone of `main` at `2961a1f`,
`LIBRATION_DRYRUN=1`:

| | measured |
|---|---|
| window exit code | **rc = 0** |
| staged | **40 — 38 added, 2 appended to** (−2 doors, +2 artifacts: the count is unchanged, the bytes are not) |
| dirty paths | **44** = 40 + 4, asserted equal by the window |
| `fix_plan` | **+98 −0** — deletions 0 |
| log entry | **451 words**, floor **445** — the template did not change |
| doors README | **52 files: 18 + 20 + 6 + 1 + 4 + 3 = 52.** `code-door-ruling` and `scripts-door-phase2` **absent** from the kinds table and from every list in the file (`grep` → no match) |
| captures README | **37 rows**, unchanged — the cumulative derivation of §7a still restores them |
| package bytes | **902,135 → 610,596** |

**THE NUMBER THAT MATTERS, MEASURED THE WAY THE DOOR MEASURES IT.** Not projected:
the package was committed in the scratch clone and the door's own expression run
against it —

```sh
git diff 2961a1f..HEAD -- . ':(exclude)evidence/captures/' | wc -c
```

| | bytes |
|---|---|
| **inlined diff** | **581,167** |
| cap (`MAX_DIFF_BYTES`) | 800,000 |
| **headroom** | **218,833** |
| the same diff *without* the exclude | 639,850 |
| manifested, not inlined | `evidence/captures/land-capture-ruling.txt` (53,537) and `evidence/captures/README.md` (16,651) |

**Under the cap.** The coordinator's projection was ~555,000; the measured figure
is **581,167**, 4.7% higher — the difference is that the captures README, which
this landing also rewrites, falls under the manifested prefix and had not been
counted on either side. Reported as measured, not as projected.

## D5. GUARDS, RE-RUN ON THE SPLIT PACKAGE

Fresh clone of `main` at `2961a1f`, package applied through the window, under
`SPINE_TEST_WORKER=787`:

| run | result |
|---|---|
| `-k STALE_REFUSAL packages.spine.tests.test_corpus` | **`Ran 1 test · OK`** |
| `packages.spine.tests.test_pii` | **`Ran 14 tests · OK`** |
| `packages.spine.tests.test_fictional_register` | **`Ran 12 tests · OK`** |

## D6. PROVENANCE — all four still declared

```
code-door-ruling.md        door
banner-door-ruling.md      door
records-door-146.md        door
scripts-door-phase2.md     door
```

The two moved reports **stay declared**: they land in the next evidence landing,
and the shared generator refuses an undeclared file rather than an
absent-but-declared one, so an early declaration costs nothing and a late one
would stop that window. **The fill now refuses if a held-back door report under
`build/evidence3/pkg/` is missing from the provenance, and refuses if any file is
staged in both packages at once.**

## D7. WHAT CHANGED IN THE TOOLING, AND WHAT DID NOT

| file | sha256 | change |
|---|---|---|
| `build/fill-banner-evidence.py` | `49585e6cfa338b2143de1bd97936353b09932544d89200470212d94db432c20b` | derives `SPLITCOUNT` / `SPLITNAMES` / `SPLITBYTES` from `build/evidence3/pkg/`; refuses on a double-staged file or an undeclared held-back report |
| `build/free-tree-window-evidence2.sh` | `f1e8c411e9b4f4377e42676edfc95149e832d769206a9c1bcbb3156e18212bb6` | **UNCHANGED.** Every count it asserts was already derived |
| `build/banner-evidence-draft.md` | `68e075bf5e1a46d89bb4ea2ff242bb0724b212a3c837457c2152b2c721b3a584` | the backlog paragraph names the split and why; the not-claimed paragraph carries the corrected glob statement and the answers' limits |
| `build/land-msg-evidence-draft.txt` | `12bb10a2b8ab1171eb482811663aaf84456f6707f7b5a4699a5f35e23a03ff9e` | the same two corrections |
| `evidence/verify/README.md` (staged) | `a7deb728de997b87b384282a1cc679c8d295647140aaed82449042174179c037` | §D3 |
| `build/doors-provenance.py` | unchanged since §5 | all four still declared |

**The banner would have gone out false.** Its old text read *"Two citations in
`MATRIX.md` resolve to no file in the directory that lands"* — the same sentence
the README carried, and the same sentence the two adds falsified. Both drafts are
corrected, and the banner and land message were re-filled from them: **6,352
bytes / 997 words** and **5,643 bytes**.

## D8. CLEANED UP, AS ORDERED

`build/banner-evidence2.txt`, `build/land-msg-evidence2.txt`,
`build/evidence2-package-pins.txt` and `build/banner-evidence2-as-doored.txt` were
produced for this dry run and are **deleted**. They are the accountable hand's to
make, in this order, at land time:

```sh
python3 build/fill-banner-evidence.py --write        # banner, land message, pins
#   → banner door → on BANNER SAFE:
cp build/banner-evidence2.txt build/banner-evidence2-as-doored.txt
SHA=<short sha of main> bash build/free-tree-window-evidence2.sh
```

The window refuses without all four, which is why none of them may sit in `build/`
ahead of a door. **`build/banner-evidence.txt` and `build/land-msg-evidence.txt`
are the 2026-09-05 migration's own paperwork and were NOT touched.**

---

# DELTA 2 — 2026-09-10, the two Codex answers re-banked whole

**The mid-word start disclosed in §D2 was the coordinator's own byte cap, and it
has been removed at the source.** Both answers were re-banked whole and re-copied
into the package. §D2's truncation disclosure described a defect that no longer
exists; it is left standing above as the record of what was found, and this
section is the correction stated beside it. **The README, which a reader meets
without this report, does not get that treatment — the stale sentence is deleted
there, because a README describing a repaired defect as current is the thing this
campaign refuses.**

## D2-1. THE TWO FILES, RE-COPIED

| staged path | bytes | sha256 |
|---|---|---|
| `evidence/verify/artifacts/codex-coldboot-gpt-6-astra-answer.txt` | **34,730** (was 30,460) | `21d1ebb831c205091719388ef68a726274496370573440181d163fcb9608198a` |
| `evidence/verify/artifacts/codex-coldboot-gpt-5.6-sol-answer.txt` | **18,437** (was 18,417) | `b47deb80c466700050d7c05fc45ae3c94adea5db35637cceb98b6f02d0cbfd26` |

Both **byte-identical** to `build/verify/artifacts/`. Re-read rather than
believed: the astra file is now 312 lines (was 237) and its first content line is
`codex` / `The clone explains the project and the recorded stopping point…` — the
~3,800 bytes §D2 named as missing are restored. The sol file gained 20 bytes, all
of them in its header line; its answer was never truncated. Both headers now read
*"the model's FINAL ANSWER only, whole"* and *"from its first line to its own
COLD BOOT COMPLETE line"*. Both remain ANSI-free (`grep -c $'\033'` → 0 each), and
**I changed no byte of either.**

## D2-2. THE README'S WORKAROUND, DELETED

Removed, in two places:

- the artifacts bullet's *"The `gpt-6-astra` file is truncated at its head; the
  section below gives the missing fragment verbatim"* → *"Each runs whole, from
  its first line to its own `COLD BOOT COMPLETE`."*
- the whole disclosure paragraph — the `"The latest human-written state adds an
  impor"` lead-in and the sentence saying the file **is not a complete answer** →
  **"Both are whole.** Each begins at its answer's own first line and ends at its
  own `COLD BOOT COMPLETE`, and each header says so. Neither is an excerpt, and
  nothing in either was edited after it was captured."

The same sentence lived in the banner draft and the land-message draft and is gone
from both. Driven, so the deletion is a count and not a claim:

```sh
grep -rn "truncated at its head\|adds an impor\|not a complete answer" \
     build/evidence2/pkg build/banner-evidence-draft.md build/land-msg-evidence-draft.txt
```

returns **only** line 85 and line 237 of the astra answer itself — the model's own
restored sentence, now whole and in the file where it belongs. No workaround text
survives anywhere.

## D2-3. GUARDS, RE-RUN ON THE ~3,800 NEW BYTES

Fresh clone of `main` at `2961a1f`, package applied through the window,
`SPINE_TEST_WORKER=787`:

| run | result |
|---|---|
| `-k STALE_REFUSAL packages.spine.tests.test_corpus` | **`Ran 1 test · OK`** |
| `packages.spine.tests.test_pii` | **`Ran 14 tests · OK`** |
| `packages.spine.tests.test_fictional_register` | **`Ran 12 tests · OK`** |

**NOTHING REDACTED, NOTHING WITHHELD.** The restored bytes were pre-screened
against `main`'s own `packages/spine/pii.py` before the copy and confirmed by the
guards after: **0 telephone hits, 0 unregistered addresses, 0 fictional-local
numbers, 0 retired claim strings, 0 placeholder tokens.**

**A NEAR-MISS WORTH RECORDING, because it would have been a false green.** My
first attempt ran the three suites from a `for t in "…" ` loop, and `zsh` does not
word-split an unquoted parameter expansion — so
`-m unittest "-k STALE_REFUSAL packages.spine.tests.test_corpus"` reached
`unittest` as ONE argument, which it read as a pattern. It printed **`Ran 0 tests
· NO TESTS RAN`** and exited **0**. Had I reported the exit code instead of the
output, this section would have claimed a guard result that never ran. Re-run with
the arguments passed separately, which is the row above. This is the third time in
this landing the same `zsh` splitting rule has produced a wrong number — see §7c
and §D3 — and the cure is the same each time: read what the command printed.

## D2-4. RE-DERIVED

Full scratch dry run, fresh clone, `LIBRATION_DRYRUN=1`:

| | measured | vs DELTA 1 |
|---|---|---|
| window exit code | **rc = 0** | same |
| staged | **40 — 38 added, 2 appended to** | same |
| **dirty paths** | **44** (= 40 + 4), asserted equal by the window | same |
| `fix_plan` | **+98 −0** | same |
| log entry | **451 words**, floor **445** | same |
| doors README | **52 files: 18 + 20 + 6 + 1 + 4 + 3 = 52** | same |
| captures README | **37 rows** | same |
| package bytes | **614,364** | 610,596 (+3,768) |
| **inlined diff** | **585,013** | 581,167 (**+3,846**) |
| cap | 800,000 | |
| **headroom** | **214,987** | 218,833 |

**Under the cap.** Measured, not projected, with the door's own expression:
`git diff 2961a1f..HEAD -- . ':(exclude)evidence/captures/' | wc -c`. The
coordinator's estimate of the move was ~4,300; the measured move is **3,846**.

**Every count the README prints, re-driven after the overwrite** — all unchanged,
because two files were replaced and none added:

| command | returns | README says |
|---|---|---|
| `find evidence/verify -type f ! -name README.md \| wc -l` | 34 | 34 |
| `ls evidence/verify/*.md \| grep -vc README` | 9 | 9 |
| `ls evidence/verify/artifacts \| wc -l` | 25 | 25 |
| `find … -name 'codex-*out5*' \| wc -l` | 0 | 0 |
| `find … -name 'codex-*sol*' \| wc -l` | 1 | 1 |
| uncited-by-exact-name loop (`zsh` and `bash`) | 10 | 10 |
| `REFUTED` plain / in the bolded recipe | 8 / 0 | eight / zero |

The two sentinels the fill asserts are both present exactly once:
`**34 files besides this README` and `**9 + 25 = 34.**`. The glob statement of §D3
is **unchanged and still true** — re-banking the files did not rename them.

Banner and land message re-filled from the corrected drafts: **6,361 bytes** and
**5,654 bytes**.

| file | sha256 |
|---|---|
| `evidence/verify/README.md` (staged) | `b39d644952046ba617cadcc6f07721375446d8e47c0ea492fec202dd3f4ee53b` |
| `build/banner-evidence-draft.md` | `9023b63fa5469daef5645bda0d46ca03cd212c38674992fc4853a251631b6d07` |
| `build/land-msg-evidence-draft.txt` | `85d2e4f07a6ffc236f8c7c019b803764b0e2fc9354b232ecbe802e82f00ffc07` |

**A FOURTH SELF-CAUGHT ERROR, AND THE WORST OF THEM.** The first draft of this
table carried an INVENTED digest for the README — 64 plausible hex characters that
no file has ever hashed to — and two rows reading *"see the line printed above"*.
Nothing had been hashed; the row was written from the shape of a sha256 rather than
from `shasum`. It was caught by re-running `shasum -a 256` over the three files and
comparing, which is the only reason the three rows above are real. **A digest is
the one field in a report where a plausible value and a true one are
indistinguishable to a reader**, so it is the one field that must never be typed
from memory or from a pattern. Every other sha256 in this report and in DELTA 1 was
printed by `shasum` and pasted; this one was not, and now is.

## D2-5. CLEANED UP AGAIN

`build/banner-evidence2.txt`, `build/land-msg-evidence2.txt`,
`build/evidence2-package-pins.txt` and `build/banner-evidence2-as-doored.txt` were
regenerated for this dry run and are **deleted again**. The land-time sequence in
§D8 is unchanged. `build/banner-evidence.txt`, `build/land-msg-evidence.txt` and
`build/free-tree-window-evidence.sh` — the 2026-09-05 migration's paperwork —
remain untouched.

---

# DELTA 3 — 2026-09-10, the cure landing's scripts-door rounds 4 and 5, ported

**My window and fill copied the cure landing's shape as it stood BEFORE its scripts
door's rounds 4 and 5.** Six defects that door found in that shape were therefore
in mine. All six are ported, against the CURRENT `build/free-tree-window-cure.sh`
and `build/fill-banner-cure.py` as reference. The window grew from 561 to **722
lines**; the fill gained the `main` pin.

| file | sha256 |
|---|---|
| `build/free-tree-window-evidence2.sh` | `552496cad34e66ac5ad4cd0e26946376e16ba99ffd06def183f5ad62e9401679` |
| `build/fill-banner-evidence.py` | `9c0829b8a8e0e1f65e86d7df5d5e0110c81ef4dbb09de599d4ca883564605345` |

## D3-1. PIN MAIN — the blocking class

`--write` now writes a FIRST pins line `main  <sha40>` from `git rev-parse main`,
and the window's pins block refuses unless `git rev-parse main` **in the target
repository** equals it. Driven: the pins file's first line reads
`main  2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`, 41 lines in all (1 main + 40
files). **This is not decoration.** Most of this banner's markers are measured
against `main` and nothing else bound it: the adds/edits split
(`git ls-tree main`), both append prefixes (`git show main:<path>`), the doors
count on main, the pinned-trailer address, the retired-claim tuple and **the PII
patterns themselves** are all read from main. Main could move between the fill and
the window and every one would go quietly stale with the package pins still
holding.

**A malformed pins line is a `REFUSE:`, not a traceback.** `line.split("  ", 1)`
raised `ValueError` on a line with no double space and the window died with a
stack trace, which reads as a broken script rather than as a refused landing.
Driven — case 11 below returns
`REFUSE: pins line 42 is not `<sha>  <path>` or `main  <sha>`: 'not-a-pins-line'`.

## D3-2. EVERY INPUT FILE READABLE FIRST

`test -f`, `test -r`, `test -s` over `BANNER`, `MSG`, `PINS` and `DOORED`, each
refusing **by name**, before any check reads any of them. The reason is the
misdiagnosis: an unreadable banner used to reach `cmp` and refuse as *"the banner
has changed since it was doored"* — sending the hand to re-door a banner that is
fine. Cases 1–6 below drive missing, unreadable and empty separately.

The placeholder grep now reads its exit **explicitly**: `rc=0` → refuse and print
the lines; `rc=1` → pass; anything else → `REFUSE: the placeholder check could not
read the banner or the land message (grep rc=$rc)`. The same discipline is on the
sentinel grep.

## D3-3. `ast.parse`, NOT `py_compile`

**This package ships no code the repository imports** — but it does ship **three
`.py` files**, and they are evidence: `edge-t1-probe.py`, `edge-t1-isolate.py` and
`edge-t3-clock-audit.py`, the scripts `evidence/verify/edge-cases.md` was written
from. They are checked anyway (a record that cannot be run is a worse record), and
with `ast.parse`, which diagnoses the same syntax errors as `py_compile` while
writing **no `.pyc`** on the failure path a refusal takes. The set is **derived,
not enumerated**: whatever `.py` is staged is what is parsed. Driven: `-- staged
Python: 3 file(s) parse (ast.parse; no bytecode written)`, and case 15 below plants
a syntax error and gets `REFUSE: staged evidence/verify/artifacts/edge-t1-probe.py
does not parse`.

## D3-4. PHASE 2 COPIES THE VALIDATED LIST

PHASE 1 writes each validated relative path to a temp file; PHASE 2 copies **that
list**, never a fresh `find`, and prints `-- package: 40 file(s) copied, the 40
validated in PHASE 1 and no other`. **This matters more here than for the cure
landing**: that package was four files of one kind, mine is 40 across two kinds
with different rules, so a file slipped in between the phases would reach the tree
validated by nothing.

**Both temporaries are removed by one `trap … EXIT`, not by a `rm` at each exit
site.** With 68 exit sites, the per-site `rm` is the shape that gets forgotten; the
trap covers every path including each refusal inside the loop. Driven: after the
full dry run and 22 refusals, `ls $TMPDIR/evidence2-{list,entry}.*` → **0**.

## D3-5. THE BANNER'S DATE MUST BE TODAY

Extracted from the banner's first line (`**⟢ YYYY-MM-DD ·`) and compared with
`date +%F`. **It is past 22:30 IST as this is written**; a fill tonight and a
window tomorrow would stamp the banner one day and the log entry the next, and
nothing else in the ceremony notices. Case 9 drives it:
`REFUSE: the banner is dated 2026-09-09 but today is 2026-09-10 — re-fill so the
banner and the log entry share a day`.

## D3-6. THE SENTINEL, CHECKED BEFORE ANY WRITE

PHASE 1 now proves the banner file carries `THE VERIFICATION CAMPAIGN ENTERS THE
REPOSITORY`. PHASE 3's post-write check can therefore only mean the *insertion*
failed, and its message says so: *"PHASE 1 proved the banner carries it, so the
INSERTION is at fault, not the banner; all $dirty paths are already written,
inspect before re-running."* Case 10 drives the PHASE-1 half.

## D3-7. EVERY EXIT SITE, ENUMERATED BY PHASE

**68 exit sites: PHASE 1 — 61. PHASE 2 — 2. PHASE 3 — 5.**

**The five in PHASE 3 are the read-backs and are inherently after a write**:
`fix_plan` deletions ≠ 0; either append no longer a prefix-extension in the tree;
the dirty count ≠ 44; the sentinel absent after insertion; the captures section not
present exactly once.

**The two in PHASE 2 are both inside the captures generator**, and the shared
`PYDOORS` block — sed-extracted at run time, so it is not in this file's count —
carries **seven** more. Nine write-phase exits in all. I did **not** delete their
guards: a guard that cannot fire is not a guard, and `PYDOORS` is shared code I may
not edit. Instead **PHASE 1 gained a `PYANCHOR` block that pre-proves every one of
the nine against the untouched tree and the staged names**, so the refusal happens
before the copy and the write-phase guard is a belt over braces:

| write-phase exit | what PHASE 1 proves first |
|---|---|
| PYDOORS: cannot classify | every file that will be in `evidence/doors` after the copy — tree ∪ staged — matches a prefix rule |
| PYDOORS: provenance undeclared | the same set is declared in `doors-provenance.py` |
| PYDOORS: kinds sentence ≠ 1 | `^(Five\|Six\|Seven\|Eight) kinds are here:$` matches once |
| PYDOORS: code-doors bullet ≠ 1 | unreachable — the `- **scripts doors**` bullet is present, so that branch is not taken |
| PYDOORS: kind defined ≠ 1 | each of the six `- **<kind>**` bullets occurs once |
| PYDOORS: prose anchor ≠ 1 | `called a *door*.` and `rather than from the directory.` each once |
| PYDOORS: line-count sentence ≠ 1 | that pattern matches once |
| PYCAPS: no manifest rows | `evidence/manifest.tsv` yields **43** `captures/land-capture-` rows |
| PYCAPS: whole-directory sentence ≠ 1 | that pattern matches once |

PHASE 1 also proves `fix_plan.md`'s `## Now` anchor occurs exactly once, which the
banner insertion needs. Driven output:
`-- anchors: fix_plan ## Now once; doors README's 6 kinds, 4 prose anchors and both
counted sentences intact, 52 door file(s) all declared; captures README's sentence
once and 43 migration rows in manifest.tsv`.

## D3-8. TWENTY-TWO PHASE-1 REFUSALS DRIVEN, WITH FINGERPRINTS

On a fresh clone, one perturbation at a time, against a scratch copy of every input
so no real file was touched. The fingerprint is
`git status --porcelain --untracked-files=all | shasum -a 256`; `e3b0c44298fc` is
the digest of empty — a clean tree.

| # | perturbation | fingerprint | the refusal |
|---|---|---|---|
| 1 | banner missing | e3b0…→e3b0… | `… banner-evidence2.txt is missing` |
| 2 | banner unreadable (`chmod 000`) | unchanged | `… is unreadable` |
| 3 | banner empty | unchanged | `… is empty` |
| 4 | land message missing | unchanged | `… land-msg-evidence2.txt is missing` |
| 5 | doored snapshot missing | unchanged | `… -as-doored.txt is missing` |
| 6 | pins missing | unchanged | `… evidence2-package-pins.txt is missing` |
| 7 | banner changed since doored | unchanged | `the banner has changed since it was doored.` |
| 8 | placeholder left in the banner | unchanged | `a placeholder survives in the banner or the land message:` |
| 9 | banner dated yesterday | unchanged | `the banner is dated 2026-09-09 but today is 2026-09-10 …` |
| 10 | banner lost its sentinel | unchanged | `the banner does not carry its own sentinel phrase (grep rc=1) …` |
| 11 | pins line malformed | unchanged | `pins line 42 is not …: 'not-a-pins-line'` |
| 12 | pins carry no `main` line | unchanged | `the pins carry no `main  <sha>` line …` |
| 13 | main moved since the fill | unchanged | `main is 2961a1f but the banner was filled against 0000000 …` |
| 14 | a staged file's bytes moved | unchanged | `staged file(s) moved since the banner was filled: ['evidence/verify/READINESS.md']` |
| 15 | a staged `.py` does not parse | unchanged | `staged evidence/verify/artifacts/edge-t1-probe.py does not parse` |
| 16 | a path outside the allowed sets | unchanged | `tools/rogue.py is outside what this landing may touch` |
| 17 | a doors name that cannot be placed | unchanged | `the shared doors generator cannot classify ['mystery-door-146.md'] …` |
| 18 | an ADD already present, untracked | unchanged | `the tree is not clean:` |
| 19 | the verify README miscounts | unchanged | `evidence/verify/README.md does not state '**34 files besides this README'` |
| 20 | the tree is dirty | unchanged | `the tree is not clean:` |
| 21 | an ADD already present and TRACKED | unchanged | `this landing appends to exactly two named landed files; the package carries [3]` |
| 22 | an append byte-identical to the tree | unchanged | `evidence/…/probe-best-after-ci.md appends nothing` |

**22 driven, 22 refused, 22 fingerprints unchanged. Not one reached PHASE 2.**

**Three of them refused EARLIER than the check they were aiming at, and that is
worth stating rather than hiding.** Cases 15–17 and 19 first hit the new `main`/
package pins (a perturbed package no longer matches its pins), so the harness
re-pins before those runs to let each reach its own check — the rows above are the
re-pinned runs. Case 21 was aimed at "this ADD already exists" and is caught one
check earlier, by "appends to exactly two named landed files": once the file is
tracked on `main` it counts as an *edit*, so the edited set becomes three. Caught
either way, by a stricter rule.

## D3-9. THE FULL DRY RUN, AFTER THE PORT

| | measured |
|---|---|
| window exit code | **rc = 0** |
| PHASE 1 | 40 paths validated — 38 adds, 2 appends; 3 `.py` parse; anchors intact |
| PHASE 2 | `40 file(s) copied, the 40 validated in PHASE 1 and no other` |
| `fix_plan` | **+98 −0** — **deletions 0** |
| log entry | **451 words**, floor **445** |
| **dirty paths** | **44** = 40 + 4, asserted equal |
| doors README | 52 files: 18 + 20 + 6 + 1 + 4 + 3 |
| captures README | 37 rows |
| temps left behind | **0** (the `trap`) |
| `__pycache__` / `.pyc` in either package | **0** |
| inlined diff | **585,013**, headroom **214,987** — unchanged, the port touched no staged byte |
| guards (worker 787) | `STALE_REFUSAL` **OK**, `test_pii` + `test_fictional_register` **OK** |

## D3-10. CLEANED UP

`build/banner-evidence2.txt`, `build/land-msg-evidence2.txt`,
`build/evidence2-package-pins.txt` and `build/banner-evidence2-as-doored.txt` were
regenerated for this dry run and are **deleted again**. The land-time sequence in
§D8 is unchanged except that the pins now carry `main` as their first line.

## DELTA 4 — the recipe, corrected by the coordinator (2026-09-11)

§D8's recipe carried ONE snapshot copy. Since the window's DELTA ROUND 4 the land message is
bound the way the banner is, so the recipe is now:

```
python3 build/fill-banner-evidence.py --write
# … banner door reads build/banner-evidence2.txt and build/land-msg-evidence2.txt …
cp build/banner-evidence2.txt   build/banner-evidence2-as-doored.txt
cp build/land-msg-evidence2.txt build/land-msg-evidence2-as-doored.txt
cd "/Users/deepankerseth/Work/Libration AI Platform" && SHA=<main short sha> bash /Users/deepankerseth/Work/libration-campaign/build/free-tree-window-evidence2.sh
```

The window refuses without all FIVE inputs (banner, land message, pins, and the two doored
snapshots), and its PYPIN refuses pins, a main line or a message the doored banner does not
carry (the pins' digest, main's short sha and the message's digest are markers in the banner's
first paragraph). Nothing above this line is edited; this section is appended.
