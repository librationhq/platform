*Saved verbatim by the orchestrating hand from door 5075's round-8b SubagentHandback message (DOOR-AC10-b round 8 re-issued with the GitHub SSH remote described instead of spelled, so the carried copy passes the person-data guard; the original round-8 file stays as history; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:44 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. This file is the one AC-10's window carries for door 5075's round 8.*

*Round 8b (2026-10-13): this is door 5075's round-8 report re-issued verbatim, except that the three literal spellings of the GitHub SSH remote (user-at-host form; lines 24, 30 and 36 of the saved original) are written descriptively, because the tree's person-data guard reads that spelling as an email address and the landing window carries this report under `evidence/`. The original, sha256 `7df9dcfc3189b435a7642d2f3346ceb57cdaa9c21f3a419420c553444e680e5a`, stays in the session's records as history. Nothing else moves: the verdict, the signature of `dd03c699c`, the RULING 123 line and the last line.*

DOOR 5075, round 8: rulings 64(b)/89/235 and 123 over AC-10's third-cut landing package and the branch delta `436acf0de..dd03c699c`. No module runs. Report-only.

**Verdict: SAFE, and I sign `dd03c699c`.** All three of my round-7 advisories are cured as I asked; the code's own lines are quoted below. I re-ran the resolver control in my own throwaway merge, in two variants, and both are refused. Apart from those cures and the new record count, the window's checks are what I read in round 7. The tip moved by two dated register lines and nothing else.

**What I measured first.** I read the clock with `date`: 21:29:35 IST at the start, 21:32:16 IST at the close, 2026-10-13.
- W HEAD was `dd03c699c6cd655817424d6db86c9a7ef0fd74cb` at start and close; porcelain plus ignored gave `0` both times.
- Containers named 5075: `0`.
- No `dry.*` temporary directory is left in the package.
- The window is `fa332166f92c190c…` and the resolver `84eeedcfaabfd557…`, the same at start and close.
- I read the maker's round-9 report in full.
- **The walls, this time:** my scratch clone was sparse (`sparse-checkout set --no-cone '/*' '!/sheets/' '!/exchange/founder-lane/' '!/exchange/sealed-lane/'`), so no walled path was ever written to disk or read. I made no export.
- All my writes went under `…/scratchpad/5075/r8/`, and I deleted the clone and the controls at close.

## 1 — My round-7 advisories, against the code's own lines

- **A1, the resolver (sha `84eeedcf…`), cured.**
  - `mig()` hunk 4 now requires `"".join(o[k:]) == head`, the three lines `self.assertEqual(` / `sum(len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", s, re.IGNORECASE))` / `for s in stripped), 107,`. Otherwise it exits with `REFUSE: test_migrations.py hunk 4 would drop more than main's single ALWAYS anchor head:` and the text.
  - It also requires `all kept lines of ours above it to be comments`. Otherwise: `REFUSE: … keeps a non-comment line of main's above the anchor`.
  - With no `self.assertEqual(` at all, `next()` raises: closed, though not by name.
- **A2, `ANCHOR`, cured.** The input is gone. The check is `if int(vals[0]) != measured: refuse(f"the ALWAYS anchor: the assertion's literal {vals[0]} is not the measured {measured}")` (window `:233`), with `measured` taken from the tree's own `sqltext.strip_comments`.
- **A3, the origin, cured.**
  - The regex is `GITHUB_ORIGIN` (`:41`), anchored at both ends: `^(https://github\.com/|` the SSH form (user `git`, host `github.com`, followed by `:`) `)librationhq/platform(\.git)?$`. A real run gives `REFUSE: origin is not the GitHub remote: <url>` (`:100`); a dry run prints the URL and goes on (`:97–98`).
  - **Measured by me:**

| URL | result |
|---|---|
| `https://github.com/librationhq/platform.git` | PASS |
| the SSH form (user `git`, host `github.com`, path `librationhq/platform.git`) | PASS |
| `https://github.com/librationhq/platform` | PASS |
| a local `…/stand/github.com/librationhq/platform.git` | REFUSE |
| `https://mirror.example.org/github.com/…` | REFUSE |
| `…platform.git.evil` | REFUSE |
| `…platform-evil.git` | REFUSE |
| the `ssh://` URL form of the same remote (user `git`, host `github.com`, path `librationhq/platform.git`) | REFUSE (closed) |

  - `insteadOf`, measured in my clone: with origin `https://github.com/librationhq/platform.git` and `url.<local>/stand/.insteadOf=https://github.com/`, `git remote get-url origin` printed `<local>/stand/librationhq/platform.git`, while `config remote.origin.url` printed the GitHub URL. So the redirect is seen and refused.

## 2 — The resolver control, in my own throwaway merge

**The merge.** My sparse clone at `659efeedd`, `merge --no-ff --no-commit dd03c699c`: exit **1**, conflicts in exactly the three files, hunks **1/1/4**. I copied the conflicted files into three control directories and ran the pinned resolver on each.

- **Extra assertion after the head** (`self.assertTrue(True, "door 5075: a check main added beside the anchor")` appended to main's side of hunk 4): exit 1.
  ```
  REFUSE: test_migrations.py hunk 4 would drop more than main's single ALWAYS anchor head:
          self.assertEqual(
              sum(len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", s, re.IGNORECASE))
                  for s in stripped), 107,
          self.assertTrue(True, "door 5075: a check main added beside the anchor")
  ```
- **The same line inserted above the head:** exit 1, `REFUSE: test_migrations.py hunk 4 keeps a non-comment line of main's above the anchor`.
- **The clean case:** exit 0, `anchor: main's assertion dropped: … for s in stripped), 107,`, and `hunk 4: ours 5 lines, theirs 12 lines -> 14 lines`. That is main's two comment lines plus the unit's twelve, so the three head lines are dropped and nothing else.
  - The same resolution in the real merge clone gives a register and `test_migrations.py` byte-equal (`cmp`) to the clean control.
  - My post-checks at `dd03c699c`:
    - 16 of 16 branch-side files are at the tip's blob, on disk and in the index;
    - the staged set equals the 19 branch-side files, and no conflict marker is left;
    - the register's HEAD is a byte-prefix, and its tail is the branch's entry;
    - one anchor assertion `110`, measured 110 over 130 migrations, contiguous to `0130`;
    - by AST from main to the merge: 10 tests, 34 calls and 0 markers on both sides, and only the anchor call changes;
    - the allowlist has 65 keys and no duplicate; every main value is kept; `0130` equals the tip's;
    - `KNOWN_WIDENINGS` adds exactly the one `0130` row.
  - The maker's control, `control-resolver-extra-assertion.txt`, shows the same refusal with its own inserted line.

## 3 — The rest of the window, unchanged from my round-7 reading

I diffed the window myself, round 8 (`969672a6…`, the copy in `land/round8/` that I read in round 7) against round 9 (`fa332166…`): 177 changed lines. The verification block (`:188–254`) changes only in these ways:
- `ANCHOR` removed, as in A2;
- the carried records go from 9 to **11** (`:208`), so the staged set must be 19 + 11;
- the `ends <last line>` print for carried door reports (`:251–252`).

The rest of the changes:
- Inputs and placeholders follow the new reports (`DOOR_5074_R8`, `MAKER_R9`).
- `CARRY_FIXED` now carries a required last line for each of the seven fixed records: r6 a and r6 b `SAFE`, r7 a `REFUSED`, r7 b `SAFE`, the maker reports `-`. It is checked with `tail -n 1` beside each sha pin (`:69–72`).
- The anchored origin check (A3).
- The banner and entry are now written into `$WORK`, which is the temporary clone on a dry run and `<clone>` on a real one, with the read-back done there. A dry run still writes nothing in `<clone>`; it exits at `:291–295` after printing the inserted bytes.

The merge, the hunk-shape refusal, `archmap`, `merge --quit`, the tip-blob checks, the register prefix and tail, the contiguity, the allowlist checks, the person-data guard over each carried record and README, the banner rules (insertion-only, wrap and person-data), the append-only entry and the residue check are all byte-identical to my round-7 reading.

The round-9 controls are consistent with the code: wrong SHA, a report not ending SAFE (`DOOR-AC10-a-r7-5074.md`), mirror URL, `insteadOf`, and a local origin on a real run. Each prints its REFUSE string exactly as the code writes it, and dry run (a) shows the origin print line before its rule-36 refusal.

## 4 — Ruling 123 over the third cut

- `git diff --name-only 436acf0de dd03c699c` lists only `exchange/CHECKER_CHANGES.md`. The same diff restricted to `db packages tools evals scripts web .github` is empty.
- Blob-equal between the two tips:
  - `test_journey_3_recipient_guided.py`, sha256/16 `0d02dd2609c9acc9`;
  - `test_journey_4_maintainer_recovers.py`, `58cf8c9fb3ed6ea2`;
  - `tools/stranger_sources.json`, `e42cce04115b2f20`.
  These are the bytes I signed in round 6 and confirmed in round 7.
- The window still stages these three at the tip's blob, and its `= tip's blob` check covers them.

## 5 — The branch delta, and the signature

**The two lines `dd03c699c` adds (register +2 −0):**
- **A-r7-1:** "the count is **+20/−0**, measured with `git diff --numstat 77b93485c 436acf0de -- exchange/CHECKER_CHANGES.md`". My round-7 measurement was also `20 0`.
- **A-r7-2:** what the ratified row `MERGED_FLOORS_PROPOSAL.md:62` carries and what it lacks. Checked by substring at `659efeedd`:
  - in the row: "1,000 = 5 kill points × 2 channels × 100", "100 concurrent CMMS search/create races on one correlation key", "15-minute ambiguity reconciliation window", "the 5 founder kill points are a subset of the 12";
  - not in the row: "at most one canonical foreign projection may result", and none of the five kill-point identifiers.
  - Both claims are true as far as I checked them.

No SQL, code or test moved.

**I sign `dd03c699c`**, so the basis may name both doors at that tip.

## BLOCKING

**None.**

## Advisory

- **A1. A resolver refusal leaves a real `<clone>` half-resolved.** The resolver writes the register and the map before it refuses on `test_migrations.py`. `set -e` stops the window, so this fails closed, but the hand must discard that clone before trying again.
- **A2. The origin check reads only the fetch URL.** A `remote.origin.pushurl` or `pushInsteadOf` could send `land.sh`'s push elsewhere while `get-url` shows GitHub. That would only make the landing fail, never land on GitHub wrongly. Adding `git remote get-url --push origin` to the same anchored check would close it.

## Could not verify

- A real run, which needs a clone whose origin is GitHub.
- Door 5074's round-8 verdict.
- The register's A-r7-2 statement about the "required results" the witness quotes. I checked only the phrases listed above and the kill-point identifiers.

RULING 123: the third cut stages `packages/spine/tests/test_journey_3_recipient_guided.py` (`0d02dd2609c9acc9…`), `packages/spine/tests/test_journey_4_maintainer_recovers.py` (`58cf8c9fb3ed6ea2…`) and `tools/stranger_sources.json` (`e42cce04…`) at the tip's blobs, unchanged from `436acf0de`; it touches no other bound file — NO.

SAFE
