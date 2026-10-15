*Saved verbatim by the orchestrating hand from maker 4976's round-17 SubagentHandback message (texts only: the runs' attribution moved to the carried signing report, the cure's reader named; the tip unchanged at c51a506d1; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:23 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4976, round 17: the runs' attribution moves to the carried banner-door report (texts only)

The landing message changed on two lines, 5 and 69, and nothing else in the five texts moved; the tip stays `c51a506d1`. The runs item now rests on the signing banner door's report, which is carried. The cure sentence names that report as the only door that read and ran `c51a506d1`. The makers README's "the texts rest on none of them" now holds for round 16.

One possible gap for the same reason is outside this brief, and I left it alone: two clauses of line 7 still rest on round 15's stand-in work, which is not carried. Details under "One finding".

`PIN_MSG` is re-pinned, and the window's dry run on SB2 passes with `test_capability_ledger` OK. The one-word control refuses.

- **No branch commit.** W is at `c51a506d1f5706796eff6d10c181aad4f39e77d8`, porcelain 0 with `--ignored`.
- **Untouched:** clone5, every capture, H, and the branch on origin. Nothing pushed, no fetch, `gh` reads only. Containers named 4976: 0.
- **Kept beside as `.r16`:** `land-msg-appeals.r16.txt`, `free-tree-window-appeals.r16.sh`, `README-makers-appeals.r16.md` (byte-identical to the current file, which did not move) and `SUMS-appeals.r16.txt`.
- **Not touched:** the banner, the entry and the doors README.
- **Not mine:** a file `records-door-brief-5137.r16.txt` sits in `<S>/4976/land/`; I left it as found.

## The changed sentences, before → after (`land-msg-appeals.txt`)

**1. Line 5, the cure sentence (A1 and A3).**
- **Before:** "c51a506d1 is the cure of the one red the appeals' first gate met, on the merged tree at main fafca3cf0, whose capture reads "- ['app.py', 'templates.py']" against "+ ['templates.py']": test_notice_templates' test_ONE_production_module_reads_a_template_BODY, which a stand-in of that merge turns red with 9d049f2f6 and green with c51a506d1 (below). packages/spine/api/app.py:645–647 reads the contest form's raw body through an alias, req, under a one-line comment naming the test, with behaviour unchanged (+3 −1)."
- **After:** "c51a506d1 is the cure of the one red the appeals' first gate met, on the merged tree at main fafca3cf0, whose capture reads "- ['app.py', 'templates.py']" against "+ ['templates.py']", as the signing banner door's report, carried, quotes it: test_notice_templates' test_ONE_production_module_reads_a_template_BODY, which that report turns red with 9d049f2f6 and green with c51a506d1 on its own merge of main fafca3cf0 (below). packages/spine/api/app.py:645–647 reads the contest form's raw body through an alias, req, under a one-line comment naming the test, with behaviour unchanged (+3 −1). The signing banner door read and ran the cure, and its report is carried; no other door read c51a506d1."
- **Grounds for the new words:**
  - Door 5123's round 3 quotes the capture lines at its `:138` (":672 "- ['app.py', 'templates.py']" and :675 "+ ['templates.py']"").
  - It reproduces the red and the green on its own merges of `fafca3cf0` (its item 2).
  - Its A1 says the change after edc2b102a "was read and run by this report only".
  - Doors 5063 and 5064 signed `edc2b102a`, and door 5063's round 10 read `9d049f2f6`.

**2. Line 69, the runs item.**
- **Before:** "- by maker 4976, round 16, on a stand-in of this base (main after STAGING-1, then MB-1's re-made landing run by its own window) merged with each tip by the window's rule: test_notice_templates' OnlyReader (2 tests) red with 9d049f2f6, "Lists differ: ['app.py', 'templates.py'] != ['templates.py']", and green with c51a506d1; then test_appeals (42 tests), test_member_door, both journeys, test_damper and test_human_act_actor, all green."
- **After:** "- by the signing banner door, in its report carried here, on its own merges of main fafca3cf0 with each tip by the window's rule: test_notice_templates' OnlyReader with 9d049f2f6, "AssertionError: Lists differ: ['app.py', 'templates.py'] != ['templates.py']", and with c51a506d1, "Ran 2 tests in 0.029s" and "OK"; then, with c51a506d1, test_appeals "Ran 42 tests in 38.164s", test_member_door "Ran 6 tests in 18.984s", journey 1 "Ran 1 test in 20.542s", journey 5 "Ran 1 test in 19.177s", test_damper "Ran 58 tests in 20.689s" and test_human_act_actor "Ran 10 tests in 16.458s", each "OK"; maker 4976's round-16 runs are the same results on a stand-in of this base, and its report is not carried."
- **Every quoted string** is in `DOOR-APPEALS-banner-r3-5123.md` exactly once (`grep -c -F`: `1` for each of the eight). Each is also in the message once.
- **The placeholder:** `__BANNER_DOOR__` is not added. The message still holds it once, in the doors block, and the window's count check passed.

**Everything else is byte-identical against `.r16`.** That covers the doors block, every refusal account, the basis paragraph and the three trailers. `diff` gives only `5c5` and `69c69`.

## Whole diffs against the `.r16` copies
- **`land-msg-appeals.txt`:** 8 diff lines, saved at `<S>/4976/land/r17/msg-r16-to-r17.diff`. They are `5c5` and `69c69`, each old and new line as quoted above; line 5 changes only in the sentence shown.
- **`free-tree-window-appeals.sh`:**
  ```
  51c51
  < PIN_MSG=587e1bf0df9266c3f6ba9626937c5c05ac976bcf2e9a136112b75c1e339813eb   # the message with its two placeholders
  ---
  > PIN_MSG=8a1cdafc614aa0eccaee5ecd5cc89b3dfad33d42af3bf38d653c15d1dc1c9b7a   # the message with its two placeholders
  ```
- **`README-makers-appeals.md`:** no diff (`cmp` equal); its line 38 stays as it is.

## The grep for round-16 references across the five texts
The pattern was `round[ -]16|round-16|rounds 14 to 16|stand-in of that merge|M-APPEALS-4976-round16|maker 4976, round 16`.

| file | hits |
|---|---|
| `land-msg-appeals.txt` | 1, at `:69`: "maker 4976's round-16 runs are the same results on a stand-in of this base, and its report is not carried." It is a disclosure, not evidence. |
| `banner-appeals.txt` | 0 |
| `log-entry-landing-appeals.txt` | 0 |
| `README-doors-appeals.md` | 0 |
| `README-makers-appeals.md` | 1, at `:38`, the "Not carried: … rounds 14 to 16 … the texts rest on none of them" line itself |

So no text names round 16's runs or report as evidence, and README line 38 is now true for round 16.

## One finding, not fixed: round 15 is not carried either
Message line 7 says "on each of two stand-ins of this base, eight files conflict" and "(banner door 5123's A2; each shape is proven on a stand-in)". The second stand-in, SB2, and the clean-register proof are round 15's work, and round 15's report is not carried. That would test the same README sentence ("rounds 14 to 16 … none of them").

The substance is retrievable through the carried door report: door 5123's round 3, item 2, measures on real main `fafca3cf0` that the plain merge conflicts in 8 files and the register merges clean (the TWO shape). The conflicted shape is round 13's SB, and round 13 is carried.

The brief requires line 7 to stay byte-identical, so I did not touch it. A one-clause re-attribution there would close it.

## New pins and digests
- `PIN_MSG=8a1cdafc614aa0eccaee5ecd5cc89b3dfad33d42af3bf38d653c15d1dc1c9b7a`. It is the only pin that moved: `pin_4976.py` printed the other five unchanged.

| file | sha256/16 |
|---|---|
| `land-msg-appeals.txt` (76 lines, 24957 bytes) | `8a1cdafc614aa0ec` |
| `free-tree-window-appeals.sh` (full `bfccd5eba9ee017fbc2c9703bb8defd19d148a16170817bc6bc474c7e9ca933b`) | `bfccd5eba9ee017f` |
| `banner-appeals.txt` (unchanged) | `15cb454f77a15e5b` |
| `log-entry-landing-appeals.txt` (unchanged) | `3371a0e1501595dd` |
| `README-doors-appeals.md` (unchanged) | `d334378a9a4a353e` |
| `README-makers-appeals.md` (unchanged) | `bba34d2207eeb462` |
| `resolve_4976_r15.py` (unchanged) | `d843ed4f1028971e` |
| **`SUMS-appeals.txt`** (regenerated with `sums_4976.py`) | **`6987103d42d3eb0b`** |

**Checks:**
- The wrap check, run although the banner is unchanged: rc 0, 84 lines, longest 78, `bad []`.
- `check_landing.py --message` on the filled SB2 copy: exit 0, opening "founder 2026-10-11 · ruling 252".
- `git interpret-trailers --parse`: `Landing-Basis Claude-Session Co-Authored-By`.
- The guard on the filled message: raw `['email']` (the trailer line only, line 76), net `[]`, account name 0.

## The load, and the dry run on SB2
**Before the run:**
- `uptime`, in its own command, at 22:21: **`load averages: 5.15 4.90 4.66`**. An earlier read at 22:19 gave 4.11.
- No gate capture had grown. The `find` matched 348 `land-capture-*.txt` files under `5147/r3/j6r4` and `5147/r3/stg`, all tracked copies in another worker's fresh checkouts: `git ls-files --error-unmatch` found none untracked.
- `run_evals.py` in `ps`: 0. Open PRs: none.

**The dry run** of the re-pinned window on SB2 (`sb2-remote.git`, main `2cf4f9ee7`), `DRY_RUN=1`, with `BANNER_DOOR` filled by the SAFE stand-in report `DOOR-RULINGS1-banner-r5-5115.md` (door 5123's round 3 is in `appeals/`, so the window's collision check would refuse it), at 22:21:13. Exit 0.
```
  merge: git merge-tree --merge-base=db89321a7 HEAD c51a506d1 -> tree 1875fcdcee52, conflicted: ARCHITECTURE_MAP.md tools/stranger_sources.json
  exchange/CHECKER_CHANGES.md: merged clean by git (no hunk); its bytes equal the rule's construction; dropped 0 lines; the result is HEAD's 1349 lines + the tip's 813 ov…
  staged: 72 paths = 27 branch-side + 45 carried records; no sealed path; the working tree equals the index
  test_capability_ledger on the merged tree: Ran 3 tests in 0.589s OK
DRY RUN — nothing written. Would insert 84 banner lines + 1 blank (+85 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-12 · THE RECEIPT'S DOOR OPENS ONE REPORT'S STA…
  first: > **⟢ 2026-10-13 · A PERSON TOLD A DISPOSITION SAYS IT IS WRONG THROUGH THE
  last:  > no ledger row, no activation, no real wire.
  longest line 78 chars; no line opens with a number, a list marker, a heading or a quote; no @; person-data [] for the banner and the entry
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1633: ## 2026-10-13 — product landing: the appeal — a person told a disposition says it is wrong
DRY RUN — every refusal passed and the merge, the carry, the ledger run and their checks held in a temporary clone (deleted); <clone> was not written
```

**The one-word control** on SB2 (the filled message with "a merged state." → "one merged state.", 2 diff lines): exit 1, "REFUSE: the message differs from the pinned bytes beyond its two fills".

`ma` was not used, per door 5123's A5.
