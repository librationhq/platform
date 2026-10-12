# DOOR QG-1r: may the replay's exchange records be published?

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Who checked.** Disclosure door, worker 4895. Read-only. I built none of these files.
**When.** Started 05:18:59 IST and finished 05:29:29 IST on 2026-10-11, both read from `date`.
**What I read.** The subject is `d87ac506f`, measured against main `a2eed0dfb`. All 48 files listed by `git diff --name-only a2eed0dfb d87ac506f -- exchange/` were read with `git cat-file`, line by line. For the large test captures I read each distinct output line; repeated traceback lines were read once.
**What I ran.** A scratch scanner that imports main's `pii.py` and prints only file:line:CLASS. Also byte and sha256 measurements, patch-id comparisons and `git grep` counts, all with the walled paths excluded. No fetch, no test, no container, no writes outside `scratchpad/4895/`.

**The report file was not saved.** The harness tells sub-agents not to write report `.md` files, and the system prompt tells a door to write nothing in any worktree. So I did not attempt `exchange/session-2026-10-11-claude/qg/DOOR-QG1r-disclosure.md`. The root can save this text verbatim.

**The set is 48 files, not 45.** The binding directory holds four files: `HANDOFF.md`, `REGISTER-POSTIMAGE.json`, `REGISTER.forward.diff` and `REGISTER.inverse.diff`. I judged all 48.

**The standard.** I applied R-1's §2 test: a line blocks if it carries an absolute path naming an account, an invocation with private operands, a credential, person-data or hold-close content.

## Per-file verdicts

Key to the classes:
- **AP**: an absolute path naming the account (`/Users/<account>/…`).
- **INV**: an invocation record with a private operand: cwd, PYTHONPATH, argv, or a hard-coded root path.
- **SOCK**: a verbatim harness refusal quoting a socket path under the account.
- **COPY**: private resource metadata (a copy of the main checkout's `node_modules`).
- **FIX**: the fixture `SPINE_SESSION_SECRET` value. It is in-repo and fictional: 24 test files on main carry it.
- **FP**: another hand's first person.
- **ROOT**: a `/root/<name>` actor label. It passes, as in R-1.
- **LNK**: a named record that does not exist on main.

Line numbers are file lines. "Pinned by" means another file in the set carries this file's full sha256.

| # | file | bytes | sha256[:16] | hits | verdict |
|---|---|---|---|---|---|
| 1 | product/MAKER.md | 12070 | 94c1ca4ca86e6eae | AP 7; SOCK 64 | REDACT |
| 2 | product/W1-W4.json | 3077 | eb4bc3c952f13355 | INV 13; AP 36 | LEAVE OUT (pinned by 9) |
| 3 | product/W5-corrected.json | 17011 | e814e268015d94cf | INV 3, 8; AP 31 | LEAVE OUT (9) |
| 4 | product/W5.json | 18500 | 4995bb717ad0e29c | INV 3, 8; AP 31 | LEAVE OUT (9) |
| 5 | product/W6.json | 2384 | 87abc8acbbc2f067 | INV 8; AP 31 | LEAVE OUT (9) |
| 6 | product/candidate.diff | 9249 | a1b4c61c978ad75d | none | AS-IS |
| 7 | product/pre-edit.json | 1276 | 65d111f15c91b8e2 | none | AS-IS |
| 8 | product/resource-final.json | 378 | 0018a69c5c095c13 | docker inspect of a fixture container name only | AS-IS |
| 9 | product/run-index.json | 4029 | 2687ed5140a9d214 | INV 41, 56, 87, 101 | LEAVE OUT (pins 2–5, 11, 13, 14) |
| 10 | product/run_product.py | 2774 | 9fc31279a9313df3 | INV 11 | REDACT |
| 11 | product/session-oidc.json | 8422 | 47d856f524bc63f4 | INV 9; AP 32 | LEAVE OUT (9) |
| 12 | product/source-manifest.json | 2748 | 95d7a49f383eaf49 | none | AS-IS |
| 13 | product/typecheck-final.json | 1995 | 5410a357cd6d627a | INV 3, 7 | LEAVE OUT (9) |
| 14 | product/typecheck.json | 1996 | 5f82b89a619c5f02 | INV 3, 7 | LEAVE OUT (9) |
| 15 | edge/COMMIT-MESSAGE.txt | 565 | fe275dc1c82b57aa | LNK 7 | AS-IS |
| 16 | edge/MAKER.md | 9143 | 8d4477708daa0e51 | INV 25, 31; FIX 34 | LEAVE OUT (26) |
| 17 | edge/capture.py | 2132 | 8299983012aaedf3 | INV 9 | LEAVE OUT (16, 19, 26; it self-checks its own sha at 16–17) |
| 18 | edge/first-run.json | 16313 | e46996875951df35 | AP 5; INV 16, 18; FIX 21 | LEAVE OUT (16, 23, 25, 26) |
| 19 | edge/frozen-inputs.json | 2999 | 406c1dfae69e6aac | INV 28, 45; FIX 31 | LEAVE OUT (16, 18, 26) |
| 20 | edge/preservation-checks.json | 1747 | dc8f4e098e85e0c7 | none | AS-IS |
| 21 | edge/witness.diff | 4587 | eef86c5be912f6c0 | synthetic zero-pattern UUIDs only | AS-IS |
| 22 | repair/COMMIT-MESSAGE.txt | 796 | c1f8a12e9b058779 | LNK 8; ROOT 9 | AS-IS |
| 23 | repair/MAKER.md | 7034 | a23c82ea35ba6bb3 | ROOT 5; FP 5; LNK 9 | AS-IS |
| 24 | repair/capture.py | 2140 | c8933f67df2de57a | INV 9 | LEAVE OUT (23, 25, 26) |
| 25 | repair/frozen-inputs.json | 3198 | 11a3cb07a04c9009 | INV 28, 45; FIX 31 | LEAVE OUT (23, 28) |
| 26 | repair/preservation-checks.json | 4348 | ba6bfd2e498b9fc8 | none | AS-IS |
| 27 | repair/repair.diff | 2568 | 61dbe668b7d8aef8 | none | AS-IS |
| 28 | repair/repaired-run.json | 1142 | d871949b1c820bde | INV 16, 18; FIX 21 | LEAVE OUT (23, 26) |
| 29 | witness/REPORT.md | 14510 | 0c64d2380509fb63 | AP 3; SOCK 72; FP 3, 75 | REDACT |
| 30 | witness/W1-first.json | 1700 | c472731b79790f15 | AP 13 | REDACT |
| 31 | witness/W2-W4.json | 6196 | cb91edd6e9a4cba8 | AP 28 | REDACT |
| 32 | witness/W3-matrix.json | 34434 | 165b244ed0991580 | AP 25 | REDACT |
| 33 | witness/W5-final.json | 37186 | 5ca83d71451fca31 | INV 3; AP 24 | REDACT |
| 34 | witness/W5-ui.json | 37186 | a1e9d6a7ff2faa1d | INV 3; AP 24 | REDACT |
| 35 | witness/W6-census.json | 18136 | c1b69b0b2a0cab19 | AP 25 | REDACT |
| 36 | witness/candidate.diff | 49807 | cdbf526e8ff67b30 | FIX 7, 525 (`PW` appears only as a name) | AS-IS |
| 37 | witness/final-calibrated.json | 23268 | 38c7b14c2025ed85 | AP 29 | REDACT |
| 38 | witness/final-python.json | 52516 | a21d11d40f6098e9 | AP 27 | REDACT |
| 39 | witness/partition-and-separation.json | 785 | 764905fd7a6af5fa | none | AS-IS |
| 40 | witness/run-index.json | 6070 | 080916c4884a55f3 | INV 63, 82, 163 | REDACT |
| 41 | witness/run_targeted.py | 2427 | 3460abc9c4b7d8a1 | INV 3 | REDACT |
| 42 | witness/source-manifest.json | 10123 | bc00e75c9d31759f | none | AS-IS |
| 43 | witness/typecheck.json | 363 | a69efb6b10ceefd7 | INV 3 | REDACT |
| 44 | witness/web-prerequisites.json | 550 | 426dbd3482cb77cc | AP + COPY 2, 3 | REDACT |
| 45 | binding/HANDOFF.md | 9035 | 0944689300216f11 | LNK 69 (names a file on another branch) | AS-IS |
| 46 | binding/REGISTER-POSTIMAGE.json | 2603 | 74d8b039ba838383 | none | AS-IS |
| 47 | binding/REGISTER.forward.diff | 1480 | 63207c668e107c01 | none | AS-IS |
| 48 | binding/REGISTER.inverse.diff | 1480 | 5b640939738c8600 | none | AS-IS |

**Totals.** 18 AS-IS (14 Codex, 4 binding), 15 REDACT, 15 LEAVE OUT; 18 + 15 + 15 = 48.

**What every REDACT means.** In each listed line, replace the account-home prefix with a role symbol:
- the Codex worktree path becomes `W`;
- the user Python site directory becomes `<user-site>`;
- the Docker socket becomes `<docker-socket>` (1:64, 29:72);
- the primary checkout becomes `<primary>` (44:2).

Each redacted file must then be filed as a labelled redacted copy that names the original sha256 from this table, written by a maker and doored. It is a new record, never an edit of Codex's evidence.

**Checked in every file, with nothing found:**
- **Person-data:** main's EMAIL, PHONE, DIALLING_URI and `non_fictional_pii` patterns hit 0 lines in all 48 files. FICTIONAL_LOCAL_PHONE also hits 0. Names have no machine check; I read for them and found none.
- **Private temp paths:** no `/private/tmp`, `/tmp` or `/var/folders` path.
- **Capture coordinates:** no capsule or capture coordinate.
- **Credentials:** no credential, token, cookie value or signed message. The only secret value is the fixture.
- **Hold-close:** no quotation or paraphrase. "vault", "held" and "private" appear only as restriction words (1:71, 16:74, 16:80, 29:16, 29:77). No walled path is named.

**The UUIDs are not person-data.** They are test-generated card ids (32:25, 38:27) or synthetic zero-pattern ids.

**Two files publish nothing the replay does not already publish:**
- All 682 lines added in #36 appear among the lines replay `ea89861cb` adds to tracked code.
- I read #6, #21 and #27 whole; they are code diffs.

## BLOCKING

**B1. Thirty of the 44 Codex records carry absolute paths that name the account, many inside invocation records.** These are the 30 rows marked AP, INV, SOCK or COPY above: the product directory 10, edge 4, repair 3, witness 13. They are the class the 2026-10-04 push refusal named ("absolute /Users … paths and private invocation/resource metadata", as R-1 §2 quotes it). Under R-1's test each such line blocks publication as-is. Several make the exposure worse than a bare path:
- two quote a harness refusal verbatim with the socket path (1:64, 29:72);
- one records a copy of the founder's primary checkout dependencies (44:2–3);
- four executable scripts hard-code the private worktree root (10:11, 17:9, 24:9, 41:3).

**B2. Fifteen of those 30 cannot be redacted without making clean records false. They must be left out.** The pins are:
- #9 pins the sha256 of #2–5, #11, #13 and #14.
- #26, which carries no hits, pins all seven edge files, including #16–19.
- #23, which carries no hits, pins #24, #25 and #28.
- #19 and #25 pin their capture scripts, and those scripts refuse to run on a sha mismatch (17:16–17).
- #18 and #28 pin their frozen-inputs files.

Redacting any of these makes a clean Codex record assert a sha it no longer matches. Rewriting the pins would be editing evidence, which the append-only law forbids. Because at least one file must be left out, the brief's rule makes the whole set REFUSED.

## Advisory

- **A1. The smallest honest landing shape: the binding directory alone, with all four replays re-cut to carry only their code.**
  - Every replay commit adds at least one file that cannot land as-is: `ea89861cb` adds 13 of the witness hits, `1d01b02a3` 10 product, `ccd8faf91` 4 edge, `8e168924f` 3 repair. So any shape short of all 48 means re-cutting all four.
  - The alternatives are worse:
    - "48 minus the 30" is lawful, but three of the four directories would land without their maker report, and #23 and #26 would pin seven unpublished files.
    - Adding redacted copies needs a new maker and door.
  - The binding directory is four files, not the HANDOFF alone, because #45 pins #46–48.
- **A2. What re-cutting costs.**
  - **Patch-ids change.** I measured `git show | git patch-id --stable` (16-character prefixes):
    - `438d4acfd` and `ea89861cb` are equal at `8ede67086e67b0d3`;
    - `9af00f684` and `1d01b02a3` are equal at `2c531b561e6fd6a9`;
    - `e41e0ff92` and `ccd8faf91` are equal at `808027baa0385fec`;
    - `a77776208` (`abeb9886…`) and `8e168924f` (`255e6d42…`) already differ, because the replay dropped Codex's hunk in `exchange/CHECKER_CHANGES.md`. Its message discloses this.
    - All four change on a re-cut.
  - **Provenance needs a new proof.** It must then be shown by path: `git diff <orig>^ <orig> -- packages/ web/` against the re-cut's diff.
  - **Commit ids change.** Every later commit gets a new id (the code-only ones keep their patch-ids).
  - **The HANDOFF needs a correction.** It cites `c7fd906c8` at 4–5, 25, 33, 96 and 111. The 14 digests stay true because no code changes, but the HANDOFF needs a dated appended correction naming the new sha.
  - **Re-cut on a new branch name; never force-push.** The old branch has no local remote-tracking ref. I did not fetch, so I have not established whether it exists on the remote.
- **A3. The four evidence directories are byte-identical to their Codex originals.** `git diff --quiet <orig> <replay> -- <dir>` exits 0 for all four. The branch head `b6b0eef4f` has moved past the pin, but it adds only `test_sms_help.py`, and `exchange/` is unchanged from `d87ac506f` (exit 0).
- **A4. Main already carries this class.**
  - 322 files on main contain this account's home path, and 229 contain `/private/tmp` or `/private/var/folders` paths. These are `git grep -l` file counts with the walled paths excluded.
  - That is context, not permission: R-1 relays Q55 R2's "Prior publication is not new disclosure permission."
  - Whether main's own tree should be cleaned is for the orchestrator.
- **A5. Notes for the 18 AS-IS files.**
  - 23:5 says "I authored neither…". The same line names its author, a Codex delegated session, so it does not read as this session's.
  - 22:9 and 23:5 carry `/root/<name>` labels, which pass as in R-1.
  - #15:7 and #22:8 contain `Landing-Basis:` lines inside text files. `check_landing` reads commit messages, so they bind nothing, but the landing message should say these are Codex records and not this landing's basis.
- **A6. Some references cannot resolve on main.**
  - Absent from main: the brief named at 15:7 and 16:5 (`CODEX-QG1-D1-INDEPENDENT-REGRESSION-WITNESS-2026-10-02.md`) and the brief named at 22:8 and 23:9 (`CODEX-QG1-D1-SEPARATE-PRODUCT-REPAIR-2026-10-02.md`).
  - 45:69 names the led2 HANDOFF on `claude/led2-guard-witness-4861`, which is not on main.
  - 45's ruling citations do resolve: `exchange/RULINGS_2026-09-30.md` lines 15 and 444–446 on main.
- **A7. Redaction would also cost the replays their byte-for-byte equality.** The witness and product directories would no longer equal the trees of `438d4acfd` and `9af00f684`. That changes nothing if A1 is taken.

## Could not verify

- **The refusal and Q55 R2 wording.** I took both as R-1 quotes them. Neither is on main or in this worktree, and I opened neither.
- **Pins outside these 48 files.** Records outside the set, such as Codex's closeout inventory on T, may also pin these files' shas, and redaction would break those too.
- **PR273 and PR274.** Whether they exist and are public on the remote; I fetched nothing and ran no `gh`.
- **The remote state of the subject branch.**
- **Names.** There is no machine check; I read by eye.
- **The card UUIDs at 32:25 and 38:27.** I judged them test-generated by form.
- **Whether a push classifier would accept any shape.**
- **Two slips of my own, neither of which wrote anything.**
  - My patch-id commands piped `git show` into `patch-id`, so `git show`'s exit status was hidden. All eight outputs were non-empty and consistent.
  - One W5 read was piped through `grep -v`; the producer's `pipestatus` was 0.

REFUSED
