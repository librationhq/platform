*Saved by the orchestrator from bypass door 4704 (ruling 123's question on #54)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4704 — bypass door, ruling 123's question, on stack commit #54 (`77475881def7f3594806c7e94623d0ab50b100c8`), carried to L2's product head `8b1996495ad7d25970cd037a87fcb54bebb2627a`

Door 4704 is Claude Opus 5.5, run at its defined effort (extra-high; the founder asked for high). I built none of #54, spawned no agents, pushed nothing, used no `gh` or network, started no container and ran no test suite. What I ran was `check_source()` plus read-only hashing and AST scripts over `git show` output. Everything I wrote is under `S/4704/`: `blobdigests.py`, `astdiff.py`, `check.py`, `main_sources.json`, `verifier_at_54.py`, `p54.patch`, `pde2.patch`. The harness refuses a report file, so this text is the whole report. Clock at the end: 2026-09-30 09:52:39 IST (`date`).

## Basis
**What I read.**
- **Door 4716's report:** `C/exchange/session-prepared-2026-09-25/doors/l1-LANDING-DOOR-4716/L2-REPORT.md`, read whole (230 lines, B1 at `:180–198`), at C `51f880a9`.
- **Ruling 123 on `origin/main` (`afa45e80`):** `git show origin/main:exchange/RULINGS_2026-09-30.md`, lines 15–19. It is the text the report quotes, ending "Applies tonight and to every later bound file."
- **The docket's last line:** `C/exchange/DOCKET-2026-09-26.md`, which records the root's refusal run at 09:46:01 IST.
- **The three reports on #54, whole.** P is `C/exchange/session-prepared-2026-09-25`.
  - `P/doors/stranger-explain-verdict-DOOR-4645.md`: "Bounded SAFE at `77475881def7f3594806c7e94623d0ab50b100c8`", candidate tree `99d2a765…`.
  - `P/doors/stranger-explain-BYPASS-root.md`: "Bounded SAFE … at 77475881 … Root did not build the candidate."
  - `P/makers/stranger-explain-verdict-CURE-4651.md`.

**The commit.**
- `cat-file -p 77475881`: tree `99d2a765…`, parent `0ae84714…`, author and committer Codex.
- `git diff --numstat 0ae84714 77475881`:
  - `27 8 packages/spine/tests/stranger_capture.py`
  - `98 0 packages/spine/tests/test_stranger.py`
  - `1 1 tools/stranger_sources.json`

**The carry.**
- `rev-list afa45e80..8b199649` is two commits: `de2d3e64` (#54 carried; parent `afa45e80`; trailer `(cherry picked from commit 77475881…)`), then `8b199649` (#55).
- `git patch-id --stable` gives `1e71c585eed0389dea3003fd63ae59870e13b916` for both `77475881` and `de2d3e64`.
- The capture file's blob is `03dcee25…` at both `77475881` and `8b199649`. The contract's blob is `1441a68bb…` at `77475881`, `de2d3e64` and `8b199649`.

**Where I worked.** Two detached scratch worktrees made from W2's store: `S/4704/wt54` at `77475881` and `S/4704/wt306` at `8b199649`. Both are now removed. I ran nothing from W2 or C.

## The bytes bound
- **The bound digest is the digest of the reviewed bytes.** My script `blobdigests.py` hashes each bound file at a commit, from its git blob, against the contract at a commit.
  - Files at `77475881` against `77475881`'s contract: `stranger_capture.py` is `d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14`, MATCH; `files 14 differ 0`, exit 0.
  - `77475881` is exactly the commit door 4645 signed.
- **The carried head binds the same bytes.** Files at `8b199649` against `77475881`'s contract: `files 14 differ 0`, exit 0.
- **The other thirteen are unchanged.** I compared `0ae84714`'s contract with `77475881`'s field by field (a script over `git show … | json`):
  - top-level keys, `reviewed_base` (`ac26388c`), the 6 `required_ids` and the 14 names (in order) are all equal;
  - exactly one digest differs: `stranger_capture.py` `110d6ddd7b51…` → `d1fc9c4d31d0…`.
- **The parent was consistent.** Files at `0ae84714` against `0ae84714`'s own contract: `differ 0`, exit 0. Files at `77475881` against `0ae84714`'s contract: `differ 1`, only `stranger_capture.py` (`bound=110d6ddd…`), exit 1.
- **One digest per changed bound file: yes, one.**
  - Of #54's three paths, only `stranger_capture.py` is among the 14 bound names.
  - `test_stranger.py` is not bound.
  - `tools/stranger_sources.json` is the contract itself.
- **The contract on `main` is the pre-#54 contract.** `git rev-parse origin/main:tools/stranger_sources.json` gives `39f736c64884…`, the same blob as `0ae84714`'s. `git hash-object` of my extracted copy also gives `39f736c64884…`.

## What the instrument refuses and admits, before and after
**`check_source` does not change.**
- `git diff --quiet 0ae84714 77475881 -- tools/stranger.py` → 0. Its bound digest `e5bb2bbf…` matches at `0ae84714`, `77475881` and `8b199649`.
- By AST, the capture module's seven module-level assignments are all identical, including `STAGE`, `STORIES`, `LEDGER`, `REQUIRED` and `CONTROLS`. The contract's `required_ids` are equal.
- The comparison itself (selection equality, coverage-set equality, per-file sha256) is byte-for-byte the same code.

**What #54 changes in the capture module.** `astdiff.py` over `stranger_capture.py` reports:
- only in `77475881`: `verifier_verdict`;
- changed: `Capture.complete_exports` and `audit_exports`;
- unchanged: 56 of 58 shared nodes.

**The old check, at four places:**
- live completion of the 14 original calls (old `:371–376`);
- live additional verification (old `:404`);
- retained original-cli (old `:462–467`);
- retained additional-cli (old `:483–487`).

At each it refused unless `returncode == expected` and stdout *began with* `GREEN:` (expected 0) or `RED [` (expected 1). The additional path also needed `head pinned and reached` somewhere in stdout.

**The new check, at the same four places** (`stranger_capture.py:49–66`, called at `:394`, `:422–424`, `:486`, `:505–506`). It refuses when any of these holds:
- the return code is not an `int`;
- the return code is not the expected one;
- the expected code is not 0 or 1;
- the count of lines that, after left-strip and case-insensitively, begin with `GREEN|RED|UNUSABLE` plus a word boundary is not exactly one;
- that one line, *unstripped*, does not fullmatch `GREEN: \S…` or `RED [canonical|chain|truncation|merkle|timestamp|coverage]: \S…`.

On the additional path, the head sentence must now sit on that GREEN line.

**Newly refused (the old check admitted them):**
- an empty body: `GREEN:`, `GREEN:   `, `RED [timestamp]:`;
- a missing colon (`RED [timestamp] fictional`), an empty layer (`RED []:`) or an invented layer (`RED [invented]:`);
- duplicate conclusions;
- contradictory conclusions (GREEN then RED, RED then GREEN, GREEN then a trailing `UNUSABLE:`);
- a lowercase or indented second conclusion;
- a `bool` return code;
- a head sentence borrowed from a diagnostic line rather than the GREEN line.

**Newly admitted (the old check refused them):** stdout in which non-conclusion lines come before a single well-formed conclusion of the expected polarity, with the return code equal to the expected one.

**Is any old refusal lost without a stricter one replacing it? No.** I read every stdout write in the bound verifier (`verifier/verify_libration_export.py`, digest `8efda8b7…`, unchanged by #54). There are three kinds:
- `UNUSABLE` early returns with exit 2 (`:620`, `:624`, `:644`, `:649`);
- the explain log, only with `--explain` (`:651`; log lines at `:298–341`, `:457`, `:471`, `:498`, `:585`, each starting `token:`, `canonical:`, `chain:`, `head:` or `merkle+timestamp:`);
- the verdict (`:653`), whose first line always starts at column 0 with `GREEN: …` (`:597`), `RED [<one of the six>]: …` (`:426–592`) or `UNUSABLE…` (`:175`, `:423`). Exactly those six layers occur in the source.

Three things follow:
1. **The real verdict line is always a candidate.** The single-conclusion rule therefore forces the accepted line to be the verifier's own verdict.
2. **An injected extra candidate can only cause a refusal**, never an admission.
3. **The return code is still tied to the verifier's own result.** It must equal the expected code (`:656`).

Without `--explain` nothing is printed before the verdict. There, what the new check admits is a subset of what the old one admitted: the accepted line is the first line, and it fullmatches a grammar that begins with the old prefix.

With `--explain`, the old check could never accept any output, so the only refusals lost are refusals of the real verdict when diagnostics precede it. That is the false refusal this unit exists to cure. `--explain` belongs only to the two ESS-emulation controls: `audit_exports:493–495` adds `--explain` to the expected argv only in that mode, and `:500` refuses any other argv. That code is unchanged.

**Retained evidence.** It trusts the stored stdout exactly as before; door 4645 names the limit ("does not authenticate a fabricated, consistently rehashed history"). The failed original replay cannot be completed after the fact under the new contract:
- `audit_exports:437–438` refuses provenance whose `source` differs from the current contract;
- the old evidence's provenance carries the old contract (`110d6ddd…`);
- `validate_child` also requires `evidence_complete is True`.

**The four new tests are additive only.** AST of `test_stranger.py`:
- only in `77475881`: 4 tests plus 2 helpers;
- changed: none; all 50 shared nodes are unchanged.

The diff is 1 hunk with 0 removed lines. The tests exercise both boundaries:
- lawful explained controls complete without the output being rewritten;
- lawful explained controls revalidate after integrity passes;
- 18 malformed, ambiguous or wrong-status outputs refuse at completion and at retained validation;
- the additional path refuses a contradiction or a borrowed head sentence.

I read them. I did not run them, because this brief forbids test suites.

## The refusal and the pass, reproduced
`S/4704/check.py` imports the tree's own `tools.stranger`, asserts the module path is the tree it was given, and calls `check_source()`. Each contract swap was undone by `git checkout -- tools/stranger_sources.json`; `status --porcelain --ignored` was empty afterwards.

| Tree | Contract | Result | Exit |
|---|---|---|---|
| head `8b199649` | its own (`1441a68bb`) | `PASSED: check_source returned the contract; files bound = 14` | 0 |
| head `8b199649` | `main`'s (`39f736c6`) | `REFUSED: Refused: source differs from reviewed contract: packages/spine/tests/stranger_capture.py` | 3 |
| #54 `77475881` | its own | `PASSED … files bound = 14` | 0 |
| #54 `77475881` | `main`'s | `REFUSED: Refused: source differs from reviewed contract: packages/spine/tests/stranger_capture.py` | 3 |

This reproduces the refusal and the pass the docket records.

## The bypass question, answered
NO

- **It binds no unreviewed bytes.** The one moved digest, `d1fc9c4d…`, is the sha256 of `stranger_capture.py` at `77475881`, the exact commit ordinary door 4645 signed. The same blob, `03dcee25`, stands at the patch-id-equal carry `de2d3e64` and at the head `8b199649`. The other thirteen digests, the 6 required ids, the 14 names and `reviewed_base` are unchanged.
- **It does not weaken the instrument.**
  - `check_source`, the required ids and the control table are byte- and AST-identical.
  - The capture's verdict check refuses strictly more malformed, duplicate, contradictory, invented-layer and borrowed-head outputs than the old prefix check did.
  - The only outputs it newly admits are real verdicts of the bound verifier preceded by its `--explain` diagnostics. The single-conclusion rule and the unchanged return-code equality keep a wrong outcome from passing.
  - The old failed replay cannot be completed under the new contract.
  - `main`'s contract still refuses the new bytes.

## BLOCKING
**None.**

## Advisory
- **A1. Where the carried commits live.**
  - `merge-base --is-ancestor` against `origin/codex/governed-handoff-root-r3` (`e07a3e9b`) returns 1 for `8b199649` and for `de2d3e64`, and 0 for `77475881` and for `66325fbb`.
  - `branch -a --contains 8b199649` lists only `claude/land-l2-r16-units-21-22-2026-09-30`, local and on `origin`.
  - So the root-r3 ref holds the originals, not the carry. The coordinator's message ("retrievable … on origin/codex/governed-handoff-root-r3") and door 4716's §1 ("Both are ancestors of the remote codex/governed-handoff-root-r3") read true only of the originals.
  - The bytes are unaffected: patch-ids are equal and the blob is identical.
  - `refs/pull/306/head` is not in W2's local store (`for-each-ref` printed nothing).
- **A2. An edge of the grammar, established by reading only.**
  - Conclusion detection strips leading whitespace with `str.lstrip()`, which does not strip an invisible non-space character such as U+FEFF. A line starting with such a character plus `RED […]` is therefore not counted; it is ignored rather than refused.
  - The bound verifier never writes one.
  - In retained evidence, forging it would take the same consistent rehash that could already write a clean `GREEN:` line under the old check.
  - So this is not a weakening relative to before. A future tightening could treat any line containing a conclusion token as a candidate.
- **A3. The helper fails closed if the verifier's vocabulary grows.** A seventh RED layer, or an explain line beginning with GREEN, RED or UNUSABLE, would be refused as a false refusal. Because the verifier's digest is bound, any such change is itself a re-binding under ruling 123.
- **A4. `reviewed_base` is unchanged (`ac26388c`),** as in my NO on #148. Door 4645 records this as deliberate ("retained rather than relabelled"). The whole contract, including this field, is carried into every replay's provenance and `source_id`.
- **A5. The records moved while I worked.** C went from `51f880a9` (the pin at which I read door 4716's report and the docket) to `9c14dd92`. W2's checkout is now at `e07a3e9b`. Neither move was mine; both trees are clean.

## Could not verify
- **The prior doors' runs.** Door 4645's 42 tests, the root's 24-case probe, and the maker's red-first run and verifier calls were read, not re-run; this brief forbids test suites.
- **The helper's edge behaviour (A2).** Established by reading the code, not by executing it.
- **The original failed replay's retained archive**, and the claim that the old prefix check rejected exactly the honest-ess and planted outputs. The archive is private and not in the tree.
- **`refs/pull/306/head`.** Absent locally (A1).
- **Ruling 123's other conditions:** register entry 14 citing 123, the revert path and the digest line. They are the hand's, and outside my question.
- No command was refused by the harness.

## Closure
- Both scratch worktrees were removed with `git -C W2 worktree remove --force` → 0, 0. Each was clean first (0 porcelain lines, ignored included, at `77475881` and `8b199649`). `worktree list --porcelain | grep -c scratchpad/4704` → 0.
- **No container and no volume change of mine.** `docker ps -a --filter name=^/spine-intake-test-pg-4704$` printed nothing, and I started nothing.
- **No process of mine is alive:** `pgrep -fl scratchpad/4704` → exit 1.
- **W2 and C untouched by me:** W2 is at `e07a3e9b` with 0 porcelain lines; C is at `9c14dd92` with 0 porcelain lines.
- I opened no walled path and no vault path.

SAFE
