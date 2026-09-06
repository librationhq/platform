# Records door — pull request #121, the evidence migration's third attempt

*Transcribed from the door's returned message on 2026-09-05. Dispatched with
`../briefs/records-door-121-prompt.md`, read-only, made none of the work. Its
verdict closed the pull request unmerged. All three grounds are cured in the fourth
attempt; none was a security, provenance or founder-lane defect.*

---

**DO NOT LAND**

Three grounds. Two are hard and both are in figures that the cure rounds themselves invalidated; the third is a shipped command that returns the wrong answer.

## R1 — a bound the tree exceeds, stale by the mechanism its own clause names

The banner: *"plus seven navigation files totalling under 80 KB, a bound rather than a figure because the exact total moves every time one of them is edited."* Measured over the seven that are exactly `163 − 156`: **87,294 bytes = 85.25 KiB**, over 80 KiB by 5,374. `MANIFEST.md` states the same figure a second way — *"roughly 75 KB"* — which is 16% low.

> This is the cure rounds eating their own figure. Records door #119 measured these seven at 76,332 bytes and passed the bound; records door #120 recorded "986 bytes of headroom." Three rounds of rewriting then grew `MANIFEST.md` to 41,913 bytes — **48% of the seven** — and neither the banner's bound nor the manifest's estimate was re-measured. **The banner's own hedge names the mechanism and the banner did not re-run it.**

## R2 — zero telephone numbers declared, three present, in a file the manifest pins

`MANIFEST.md`'s table declares `| any telephone number | 0 | 0 | 0 | no digit sequence in any phone shape — 555-01xx or otherwise. |`, and two prose passages repeat the zero. `evidence/briefs/arc-d03-dispatch-prompt.md` — row 2 of `manifest.tsv`, one of the 156 moved — carries `555-0199` twice and `tel:+15550199`. Re-derived with the repository's own `ALLOWED_PHONE = 555[ .-]?01\d\d`: **1 file, 2 lines, 3 occurrences** over the 156, the 163 and the 172 alike.

> **Why this is the recurring defect and not a typo.** The two sentences immediately above it are the cure a banner door forced at its eleventh pass, where the private-key disclosure was refused for naming matches-versus-mentions as the cause when the regex was the other half. The very next sentence then asserts *"The same holds for the fictional telephone register"* — **with no pattern named** and a zero that is wrong under the only shape it does name. For private keys the gap really is mentions-only. For telephones it is not. **The cure carried the very defect it was curing into the next sentence, for the sibling pattern.**

Nothing leaks: the range is reserved, the number is the product's own demo already tracked in `web/src/EmergencyHelp.tsx` and `packages/spine/tests/test_member_surface_floor.py`, and `pii-lint` admits it by design. The banner's own scoping — *"telephone numbers outside the fictional 555-01xx register"* — is correct and survives. What fails is the manifest, in the section that discharges ruling 3.

## R3 — a shipped command that returns nothing for 2 of the 14 files it is written for

`doors/README.md`'s *"Find the verdict. `grep -n 'VERDICT' <file>`"* returns 0 for `records-door-115.md`, which writes `**Verdict: SAFE.**`, and for `cold-exam-run2.md`, which renders no verdict at all — refuting the sentence above it that a report comes *"in a fixed shape: … then a verdict."* Stated as the weakest of the three: it returns an empty result rather than a wrong one.

---

## What held — everything else, and it drove a great deal

The banner's every other figure: 163 / 156 / 7 with the seven identified by set difference; 3,176,619 bytes summed from the manifest; 692 → 855 tracked; `fix_plan.md` at 1,285,736 in the parent; largest landing file 79,292; the gzip estimate at 731,936 bytes, correctly hedged. **The 44/15/1 accounting rebuilt from scratch** — hashing every blob at `b677677` (692 files, 677 distinct sha256) against every source file gives exactly 44, twelve at the source root and thirty-two under the staging directory. `handoff-sections/` concatenates to the tracked handoff's sha, thirteen sections. The counting rule at 43 / 42 / 7 / 6. The sweep table over the 172 — **every cell exact**, including the `sk-` split of 9 + 5 + 2 + 13 whose thirteen-occurrence residue it located file by file.

**Append-only proved twice**: one hunk, zero deletions; and deleting the 216 inserted lines from the HEAD blob reproduces the parent **byte for byte**.

**No secret, key, token or person-data** across the 163, swept for fifteen credential shapes with zero hits, one distinct e-mail string, and `fix_plan.md` at HEAD carrying zero occurrences of it — so the pin was not widened to cover the banner. **Nothing of the founder's moved**; the four hold-close lane names appear on exactly two lines, both citations. **The PII pin narrows**: 12 tests OK, one address, one tree, byte-exact, `anthropic.com` not admitted, `evidence/` scanned by derivation. **`manifest.tsv` verifies**: 156 rows, 0 mismatches, sizes summing exactly, and the 156 per-file rows inside `MANIFEST.md` cross-checked against it with 0 discrepancies.

## Its own errors, four, none reaching a finding

It nearly filed a false refusal on the landings README, reading `grep -c '^```'` → 0 as the cure having failed, and settled it by **running the recipe** instead of trusting the grep — *"the campaign's own 'my own script is a claim', committed by me against a cure."* A consuming regex merged adjacent `sk-` hits and gave 27 against a total of 29, caught because the residue was two short. Its first telephone pattern required a literal separator and **understated its own finding** at 2 rather than 3. And a `&&` chain broke silently on a `grep -c` returning zero.
