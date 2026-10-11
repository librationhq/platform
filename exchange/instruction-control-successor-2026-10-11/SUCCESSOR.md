# The Q95 successor control: one prepared instruction control, the repository tree as its operand

*Maker 4978 (Opus 5.5), 2026-10-11, written 15:1x IST (`date` read 15:14:13 and 15:15:44 IST around the work). The unit is the one the founder chose in ruling 247: "One successor control, the repository tree as its operand". That ruling, with 235 and 236, is in `exchange/RULINGS_2026-10-11.md`. The ruling's basis is the Q95 packet `exchange/session-2026-10-11-claude/QUESTIONS-Q95-INSTRUCTION-CONTROL-SUCCESSOR-2026-10-11.json` and the investigation `exchange/session-2026-10-11-claude/INV-A-instruction-binding.md`. All three files are in the hand's `libration-phase-1-784211` working tree and are not on `main` at `a2eed0dfb`. Paths below are relative to this repository unless they start with `T:`, which means the Codex checkout, read-only, with its package committed at `4be994d6`.*

## 1. The control

- **The case:** `BODY_REMOVE_.github/workflows/ai-code-gates.yml`, the first of six in the frozen serial order (`NEXT-BODY-NATIVE-REQUESTS.r1.json.proposed`, `fixed_serial_order`).
- **The package:** `T:exchange/instruction-option2-focused-witness-20261009/`, committed at `4be994d6`.
- **The installer:** `NEXT-BODY-INSTALLER.r1.py.proposed`, sha256 `eba11d62…2a73`. This is the `--self-sha` the frozen request pins.

**What the control does, read from the installer as text (never imported).**
- **Reads first.** `main()` reads and checks everything before it writes:
  - its own bytes against `--self-sha`;
  - the runtime (Darwin, CPython 3.9.6, `-I -S -B`);
  - the parent `P` (a directory owned by the running uid, mode `0700`, whose dev/inode equal the `--parent-dev`/`--parent-inode` operands);
  - the sixty pinned identities (§3).
- **Then writes.** Only after all of that does it create a capsule `P/option2-body-remove-workflow-r1-20261010/`. The capsule holds 10 directories and 15 files, created with `O_CREAT|O_EXCL` only: `preparation.request.json`, `tmp/`, the 8-directory fixture `selected-structural.fixture/`, its 12 fixture files, `PREPARED.json` and `preparation.result.json`. The first write is the `mkdir(cap)` call that follows `cap=parent/spec["capsule"]` in `main()`.
- **What the fixture is for.** It prepares a witness. `CASES.r4.json` case 46 expects `ValueError` "incomplete executable structure or missing five-block member" from `evals/check_pins.py::_strict_section22 AND evals/run_evals.py::extract_blocks`, run against the fixture copies. Nothing is removed from the repository's own workflow. No file under the repository's own `.github/`, `evals/` or `tools/` is opened for writing.

**A correction to the hand's reading.** The packet's tier line, `"tier": "T2; activation cliffs off; no effect by this question"`, says the *question* has no effect. The installer itself is a writer: it writes into `P`. On this tree the control stays read-only only because it refuses before its first write (§6).

## 2. The files brought, as bytes

These are the twelve files the installer reads from its own directory (itself included), plus the frozen request that holds the literal command: thirteen files in all. "Before" is the blob at `T:4be994d6`, read with `git --no-optional-locks -C T show 4be994d6:<path> | shasum -a 256`. "After" is the file in this directory, read with `shasum -a 256`.

| file | bytes | sha256 before (blob at 4be994d6) | sha256 after (this directory) |
|---|---|---|---|
| `NEXT-BODY-INSTALLER.r1.py.proposed` | 21365 | `eba11d62048e2523f1efa4c5fd283e11f4bc93b65b4bc4a197537009fc182a73` | `eba11d62048e2523f1efa4c5fd283e11f4bc93b65b4bc4a197537009fc182a73` |
| `invoke_one.r7.py.proposed` | 13150 | `1f4812d82abfeddc736a6615f9654d055c8439710782e6eb589c1eaa45723e2f` | `1f4812d82abfeddc736a6615f9654d055c8439710782e6eb589c1eaa45723e2f` |
| `focused_witness.r6.py.proposed` | 30457 | `dd0ad01f54b805290ef17e9bf397f52cd7a516d46e193048dc9491f35231b82f` | `dd0ad01f54b805290ef17e9bf397f52cd7a516d46e193048dc9491f35231b82f` |
| `CASES.r4.json` | 84000 | `42c44fb07db8c0e1ed4829b012e8695e8c46ef59b1ddb5a0dc9bb3061321fcb5` | `42c44fb07db8c0e1ed4829b012e8695e8c46ef59b1ddb5a0dc9bb3061321fcb5` |
| `ENDPOINT-BINDINGS.r2.json` | 180323 | `f2c857bc32619b2d96468a47db0714020dcbff7c4cb53a94a41c69b62e0d6d74` | `f2c857bc32619b2d96468a47db0714020dcbff7c4cb53a94a41c69b62e0d6d74` |
| `SOURCE-BINDINGS.r1.json` | 34187 | `8004cacd64599679383ecc6150283cb0f8285302951a76fe6fdd85f51c4ec9de` | `8004cacd64599679383ecc6150283cb0f8285302951a76fe6fdd85f51c4ec9de` |
| `INDEPENDENT-INDEX.r1.json` | 44807 | `394ffd70b0d4c670735024679074f8542a670d57a84b6fadcec46d4225c20548` | `394ffd70b0d4c670735024679074f8542a670d57a84b6fadcec46d4225c20548` |
| `NEXT-BODY-PREPARED.remove-workflow.r1.json.proposed` | 6457 | `057600ff9003a483087c9daa0f6271a0c634f6bf341678c2775cf3c2027d73ea` | `057600ff9003a483087c9daa0f6271a0c634f6bf341678c2775cf3c2027d73ea` |
| `NEXT-BODY-COPY.remove-workflow.companion.r1.proposed` | 56313 | `995d20b7371f699eb9b24a622187aff1088582f32789fd9b907c19be34eead42` | `995d20b7371f699eb9b24a622187aff1088582f32789fd9b907c19be34eead42` |
| `NEXT-BODY-COPY.remove-workflow.guard.r1.proposed` | 40328 | `f5a1b7a466f93d892d57774160a89499e142ab6a34c5262242a2671e751fceaa` | `f5a1b7a466f93d892d57774160a89499e142ab6a34c5262242a2671e751fceaa` |
| `NEXT-BODY-COPY.remove-workflow.crosswalk.r1.proposed` | 2275 | `1c5423624ed17279876a9713f7f043690be1d14615581d2e3ab5126c40029cb3` | `1c5423624ed17279876a9713f7f043690be1d14615581d2e3ab5126c40029cb3` |
| `NEXT-BODY-COPY.remove-workflow.session.r1.proposed` | 209221 | `cbd8f8f2dd11bfd653f748f5e7a06caed84fb9fad347c80a058ff15037d8c409` | `cbd8f8f2dd11bfd653f748f5e7a06caed84fb9fad347c80a058ff15037d8c409` |
| `NEXT-BODY-NATIVE-REQUESTS.r1.json.proposed` | 12220 | `aaa6e073b5ecf8c628081a8a7fa9b2cf8900ed95aabc4637f63da49a2f034e09` | `aaa6e073b5ecf8c628081a8a7fa9b2cf8900ed95aabc4637f63da49a2f034e09` |

**Not brought:**
- the other 104 of the package's 117 files at `4be994d6`;
- `NEXT-BODY-CAPTURE.r1.py.proposed`, the second step, which needs an accepted installation first;
- the other five cases' prepared and postimage files;
- the runtime nomination, which is cited through INV-A Task 3;
- the 35 tree sources that are missing here (§3). They are tree inputs, not package files, and bringing them in at their paths would create the match by construction.

## 3. The sixty identities on this tree at `a2eed0dfb`, recomputed

**What is counted.** There are 60 rows over 48 unique paths. The same derivation as INV-A Task 1 produces them from the installer (read with `ast`) and `SOURCE-BINDINGS.r1.json`:
- 49 rows are resolved from **TREE**: 35 selected sources, 2 support files and 12 COPY sources;
- 11 rows are resolved from **PACKAGE**: 6 package pins, 1 prepared file and 4 postimages.

Each TREE row was checked twice: in the file system of this worktree, and as the git blob at `a2eed0dfb`. PACKAGE rows resolve to this directory.

**Result: 15 MATCH, 45 MISSING, 0 MISMATCH.**
- **TREE: 4 MATCH and 45 MISSING.**
  - The 4 matches cover two unique paths, `1_Vision.md` and `3_Engineering.md`.
  - The 45 missing rows cover 35 unique paths: 26 under `exchange/instruction-five-body-successor-20261008/` and 9 under `exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/`. Neither directory exists on `main`.
  - The file-system and git frames agree on all 49 rows.
- **PACKAGE: 11 MATCH.** These match by construction, because their bytes were copied (§2).

**A check that the script can find matches.** The same script run against T's root gives 60 MATCH in the file system. In git at `4be994d6`, 22 TREE rows match and 27 are missing, which agrees with INV-A's 60 MATCH and its 27 untracked rows.

| # | group | frame | path | pinned bytes/sha16 | file system | fs verdict | git a2eed0dfb | git verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | SEL | TREE | exchange/instruction-five-body-successor-20261008/.claude__hooks__libration-initiate.sh.successor-r1.proposed | 828/a017b210a1b08a42 | - | MISSING | - | MISSING |
| 2 | SEL | TREE | exchange/instruction-five-body-successor-20261008/.cursor__rules__libration-campaign.mdc.successor-r1.proposed | 296/01381fce8268902b | - | MISSING | - | MISSING |
| 3 | SEL | TREE | exchange/instruction-five-body-successor-20261008/.devin__rules__libration-campaign.md.successor-r1.proposed | 223/f6e3c1498560d65a | - | MISSING | - | MISSING |
| 4 | SEL | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__github__workflows__ai-code-gates.yml.proposed | 7391/1e177f380bd1ed95 | - | MISSING | - | MISSING |
| 5 | SEL | TREE | exchange/instruction-five-body-successor-20261008/.gitignore.successor-r1.proposed | 175/9abdd5c78c2ed3c9 | - | MISSING | - | MISSING |
| 6 | SEL | TREE | exchange/instruction-five-body-successor-20261008/.windsurf__rules__libration-campaign.md.successor-r1.proposed | 223/f6e3c1498560d65a | - | MISSING | - | MISSING |
| 7 | SEL | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__3_Engineering.md.proposed | 213826/fc98194e2cf55db1 | - | MISSING | - | MISSING |
| 8 | SEL | TREE | exchange/instruction-five-body-successor-20261008/AGENTS.md.successor-r1.proposed | 9963/fc88b684c258d8a2 | - | MISSING | - | MISSING |
| 9 | SEL | TREE | exchange/instruction-five-body-successor-20261008/CAMPAIGN_CONTRACT.md.successor-r1.proposed | 28088/179d175358aa6e83 | - | MISSING | - | MISSING |
| 10 | SEL | TREE | exchange/instruction-five-body-successor-20261008/CLAUDE.md.successor-r1.proposed | 11/336cc4fbf19beaad | - | MISSING | - | MISSING |
| 11 | SEL | TREE | exchange/instruction-five-body-successor-20261008/START_HERE.md.successor-r1.proposed | 2331/cb8e8e2bde3ca0b7 | - | MISSING | - | MISSING |
| 12 | SEL | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__constitution__EXECUTABLES.md.proposed | 78083/4eab27301bce07dd | - | MISSING | - | MISSING |
| 13 | SEL | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__evals__check_pins.py.proposed | 40328/9205f3bfe0f60fdb | - | MISSING | - | MISSING |
| 14 | SEL | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__evals__run_evals.py.proposed | 19679/42b1938ae5d911b2 | - | MISSING | - | MISSING |
| 15 | SEL | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__evals__statespec_shards.py.proposed | 31139/af88e9bce32b80e2 | - | MISSING | - | MISSING |
| 16 | SEL | TREE | exchange/instruction-five-body-successor-20261008/exchange__STANDING_AUTHORITY.md.successor-r1.proposed | 25209/ba17c135ad287780 | - | MISSING | - | MISSING |
| 17 | SEL | TREE | exchange/instruction-five-body-successor-20261008/exchange__THE_HANDOFF.md.successor-r1.proposed | 150640/07f3b143bcfa78f6 | - | MISSING | - | MISSING |
| 18 | SEL | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__exchange__constitution-history__R229-CROSSWALK.md.proposed | 67182/766db6d4ca99d7ed | - | MISSING | - | MISSING |
| 19 | SEL | TREE | exchange/instruction-five-body-successor-20261008/exchange__constitution-history__R229-PUBLIC-LAW-CASES.md.successor-r1.proposed | 48479/c5a349c61b719002 | - | MISSING | - | MISSING |
| 20 | SEL | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__loop.sh.proposed | 4922/0bdaba8b49244df7 | - | MISSING | - | MISSING |
| 21 | SEL | TREE | exchange/instruction-five-body-successor-20261008/packages__spine__tests__test_door_files.py.successor-r1.proposed | 5588/afeb0426be35df21 | - | MISSING | - | MISSING |
| 22 | SEL | TREE | exchange/instruction-five-body-successor-20261008/packages__spine__tests__test_section22_seal.py.successor-r1.proposed | 35883/4081d3a75530a1a5 | - | MISSING | - | MISSING |
| 23 | SEL | TREE | exchange/instruction-five-body-successor-20261008/packages__spine__tests__test_session_tool.py.successor-r1.proposed | 178918/6e2b950f18906eaa | - | MISSING | - | MISSING |
| 24 | SEL | TREE | exchange/instruction-five-body-successor-20261008/scripts__land.sh.successor-r1.proposed | 32928/6e518212fbebd153 | - | MISSING | - | MISSING |
| 25 | SEL | TREE | exchange/instruction-five-body-successor-20261008/session__harness__aider.md.successor-r1.proposed | 1651/213afcf1b63fe1b4 | - | MISSING | - | MISSING |
| 26 | SEL | TREE | exchange/instruction-five-body-successor-20261008/session__harness__bare-terminal.md.successor-r1.proposed | 1667/747f1d231ed71971 | - | MISSING | - | MISSING |
| 27 | SEL | TREE | exchange/instruction-five-body-successor-20261008/session__harness__claude-code.md.successor-r1.proposed | 1670/0c5bf388fda03c6f | - | MISSING | - | MISSING |
| 28 | SEL | TREE | exchange/instruction-five-body-successor-20261008/session__harness__codex.md.successor-r1.proposed | 1883/89913c1944fb14fc | - | MISSING | - | MISSING |
| 29 | SEL | TREE | exchange/instruction-five-body-successor-20261008/session__harness__copilot.md.successor-r1.proposed | 1655/e7cf52cda854df89 | - | MISSING | - | MISSING |
| 30 | SEL | TREE | exchange/instruction-five-body-successor-20261008/session__harness__cursor.md.successor-r1.proposed | 1653/02b265d1bd477f75 | - | MISSING | - | MISSING |
| 31 | SEL | TREE | exchange/instruction-five-body-successor-20261008/session__harness__devin.md.successor-r1.proposed | 319/7950137d249ca3d0 | - | MISSING | - | MISSING |
| 32 | SEL | TREE | exchange/instruction-five-body-successor-20261008/session__harness__generic.md.successor-r1.proposed | 1655/086cb74e98d22a9b | - | MISSING | - | MISSING |
| 33 | SEL | TREE | exchange/instruction-five-body-successor-20261008/session__harness__windsurf.md.successor-r1.proposed | 1657/2ba4ef085a6eb630 | - | MISSING | - | MISSING |
| 34 | SEL | TREE | exchange/instruction-five-body-successor-20261008/tools__mirror_check.py.successor-r1.proposed | 6595/64ab8550137289aa | - | MISSING | - | MISSING |
| 35 | SEL | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__tools__session.py.proposed | 209221/d57b1d841aca774b | - | MISSING | - | MISSING |
| 36 | SUP | TREE | 1_Vision.md | 24786/512407f882187748 | 24786/512407f882187748 | MATCH | 24786/512407f882187748 | MATCH |
| 37 | SUP | TREE | 3_Engineering.md | 261483/e305f312586468e3 | 261483/e305f312586468e3 | MATCH | 261483/e305f312586468e3 | MATCH |
| 38 | COPY[.github/workflows/ai-code-gates.yml] | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__github__workflows__ai-code-gates.yml.proposed | 7391/1e177f380bd1ed95 | - | MISSING | - | MISSING |
| 39 | COPY[.gitignore] | TREE | exchange/instruction-five-body-successor-20261008/.gitignore.successor-r1.proposed | 175/9abdd5c78c2ed3c9 | - | MISSING | - | MISSING |
| 40 | COPY[1_Vision.md] | TREE | 1_Vision.md | 24786/512407f882187748 | 24786/512407f882187748 | MATCH | 24786/512407f882187748 | MATCH |
| 41 | COPY[3_Engineering.md] | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__3_Engineering.md.proposed | 213826/fc98194e2cf55db1 | - | MISSING | - | MISSING |
| 42 | COPY[constitution/EXECUTABLES.md] | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__constitution__EXECUTABLES.md.proposed | 78083/4eab27301bce07dd | - | MISSING | - | MISSING |
| 43 | COPY[evals/check_pins.py] | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__evals__check_pins.py.proposed | 40328/9205f3bfe0f60fdb | - | MISSING | - | MISSING |
| 44 | COPY[evals/run_evals.py] | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__evals__run_evals.py.proposed | 19679/42b1938ae5d911b2 | - | MISSING | - | MISSING |
| 45 | COPY[evals/statespec_shards.py] | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__evals__statespec_shards.py.proposed | 31139/af88e9bce32b80e2 | - | MISSING | - | MISSING |
| 46 | COPY[exchange/constitution-history/3_Engineering.f05c1bc6.md] | TREE | 3_Engineering.md | 261483/e305f312586468e3 | 261483/e305f312586468e3 | MATCH | 261483/e305f312586468e3 | MATCH |
| 47 | COPY[exchange/constitution-history/R229-CROSSWALK.md] | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__exchange__constitution-history__R229-CROSSWALK.md.proposed | 67182/766db6d4ca99d7ed | - | MISSING | - | MISSING |
| 48 | COPY[loop.sh] | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__loop.sh.proposed | 4922/0bdaba8b49244df7 | - | MISSING | - | MISSING |
| 49 | COPY[tools/session.py] | TREE | exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__tools__session.py.proposed | 209221/d57b1d841aca774b | - | MISSING | - | MISSING |
| 50 | PKGPIN | PACKAGE | invoke_one.r7.py.proposed | 13150/1f4812d82abfeddc | 13150/1f4812d82abfeddc | MATCH | - | n/a (package) |
| 51 | PKGPIN | PACKAGE | focused_witness.r6.py.proposed | 30457/dd0ad01f54b80529 | 30457/dd0ad01f54b80529 | MATCH | - | n/a (package) |
| 52 | PKGPIN | PACKAGE | CASES.r4.json | 84000/42c44fb07db8c0e1 | 84000/42c44fb07db8c0e1 | MATCH | - | n/a (package) |
| 53 | PKGPIN | PACKAGE | ENDPOINT-BINDINGS.r2.json | 180323/f2c857bc32619b2d | 180323/f2c857bc32619b2d | MATCH | - | n/a (package) |
| 54 | PKGPIN | PACKAGE | SOURCE-BINDINGS.r1.json | 34187/8004cacd64599679 | 34187/8004cacd64599679 | MATCH | - | n/a (package) |
| 55 | PKGPIN | PACKAGE | INDEPENDENT-INDEX.r1.json | 44807/394ffd70b0d4c670 | 44807/394ffd70b0d4c670 | MATCH | - | n/a (package) |
| 56 | PREPARED | PACKAGE | NEXT-BODY-PREPARED.remove-workflow.r1.json.proposed | 6457/057600ff9003a483 | 6457/057600ff9003a483 | MATCH | - | n/a (package) |
| 57 | POST[constitution/EXECUTABLES.md] | PACKAGE | NEXT-BODY-COPY.remove-workflow.companion.r1.proposed | 56313/995d20b7371f699e | 56313/995d20b7371f699e | MATCH | - | n/a (package) |
| 58 | POST[evals/check_pins.py] | PACKAGE | NEXT-BODY-COPY.remove-workflow.guard.r1.proposed | 40328/f5a1b7a466f93d89 | 40328/f5a1b7a466f93d89 | MATCH | - | n/a (package) |
| 59 | POST[exchange/constitution-history/R229-CROSSWALK.md] | PACKAGE | NEXT-BODY-COPY.remove-workflow.crosswalk.r1.proposed | 2275/1c5423624ed17279 | 2275/1c5423624ed17279 | MATCH | - | n/a (package) |
| 60 | POST[tools/session.py] | PACKAGE | NEXT-BODY-COPY.remove-workflow.session.r1.proposed | 209221/cbd8f8f2dd11bfd6 | 209221/cbd8f8f2dd11bfd6 | MATCH | - | n/a (package) |

## 4. The replaced operand

| operand | frozen definition (`NEXT-BODY-NATIVE-REQUESTS.r1.json.proposed`, `typed_operands`) | successor value |
|---|---|---|
| `P`/`PDEV`/`PINO` | "root original qualified owned0700 nonsymlink private parent and retained identity" | **the repository checkout root** (here, this worktree at `a2eed0dfb`). When read for this record it was mode `0755`, owned by the running uid, dev `16777229`, inode `107351440`. Dev and inode are machine-specific; re-read them with `stat -f '%d %i'` before any run. |
| `TREE` | "existing admitted ordinary T tree" | the same repository checkout root, so that the control runs on this repository alone |
| `PACKAGE` | "existing instruction package" | `<TREE>/exchange/instruction-control-successor-2026-10-11` |
| `PY` | "unchanged root-nominated canonical CPython3.9.6 …" | unchanged: `/Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/bin/python3.9`. Metadata re-read here: regular file, nlink 1, uid 0, 102352 bytes, sha256 `9ea22c79baac7ee6906d807799f351ae5de25b74be3ead66370714ea5348ca9f`, which equals the nomination as INV-A Task 3 quotes it. It was not executed. |

No private custody was touched. This work read no path outside this repository and T, and T was read only. The only files written outside this worktree are the maker's scratch files in its session scratchpad.

## 5. The command that runs the control

This is the frozen install template (`operations[0].install_request_template`), run with shell `/bin/sh`, workdir `<PACKAGE>`, login false and tty false. The operands are substituted below.
- **`~` is a redaction of the account home, not shell syntax.** A run must spell the absolute checkout path.
- **One deviation from the template.** The two raw leaves are redirected to `<OUT>`, a directory outside the repository. The template writes them into `P`, and `P` is now the repository tree, which collides with the packet's unchanged condition "no publication of raw captures".

```sh
umask 077
set -C
PATH=/usr/bin:/bin LC_ALL=C TMPDIR='~/Work/.libration-platform-worktrees/q95-successor-4978' '/Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/bin/python3.9' -I -S -B '~/Work/.libration-platform-worktrees/q95-successor-4978/exchange/instruction-control-successor-2026-10-11/NEXT-BODY-INSTALLER.r1.py.proposed' --case 'BODY_REMOVE_.github/workflows/ai-code-gates.yml' --tree '~/Work/.libration-platform-worktrees/q95-successor-4978' --parent '~/Work/.libration-platform-worktrees/q95-successor-4978' --parent-dev '16777229' --parent-inode '107351440' --self-sha eba11d62048e2523f1efa4c5fd283e11f4bc93b65b4bc4a197537009fc182a73 > '<OUT>/next-body-remove-workflow-install-r1.stdout.raw' 2> '<OUT>/next-body-remove-workflow-install-r1.stderr.raw'
```

## 6. The verdict

**NOT RUN. The harness refused the run.** The maker's step was to write a one-shot runner that would have executed the installer above from this directory, once. The harness refused that step, verbatim:

> Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Code from External].

The refusal came between 15:14:13 and 15:15:44 IST by `date`. Under ruling 142 (its practice is recorded at `exchange/DOCKET-2026-09-26.md:1021` on `main`), no other route was taken. The run now waits on the founder: either a permission rule or his own run of the command in §5.

**The verdict as derived from reading the code. It was NOT observed.** This is the installer's check order in `main()` with the §4 operands:
1. **Self-sha check: passes.** The file is regular, nlink 1, owned by the running uid, and its sha256 is `eba11d62…`.
2. **Runtime check (`runtime qualification differs`): not established.** The interpreter's version and flags were not observed, which is the same gap INV-A records.
3. **Parent check: expected to refuse with `ValueError: parent nomination differs`.** The guard requires mode `0700`, and the checkout root is `0755`.
4. **Behind the parent check: refuses at the first source.** `source_state` would stop at row 1, the first missing selected source, with an uncaught `FileNotFoundError` from `p.lstat()` in `read()`.
5. **The first write (`mkdir(cap)`) cannot be reached on this tree** while 45 of the 49 TREE rows are missing.

**The finding, for the hand. It is a fork and is not settled here.** As ruled, the replacement makes the control refuse by construction on this repository, for two reasons:
- the parent guard demands an owner-only `0700` directory, and a checkout root is not one;
- 35 of the 37 tree sources exist only on T. INV-A records 26 of them as untracked there, with no commit established as reaching them.

If both conditions were ever met, the installer would write its capsule into the repository root. That capsule is 10 directories and 15 files, including fixture copies of the workflow, of the `check_pins.py` postimage and of the `session.py` postimage. All of them are new paths, and none is under the repository's own `.github/`, `evals/` or `tools/`, so the ruling-64 stop condition is not met. A capsule in a tree with a public remote does collide with "no publication of raw captures".

## 7. What remains for the other five controls (not this unit; ruling 247 chose one)

The five other cases are `BODY_REMOVE_.gitignore`, `BODY_REMOVE_evals/run_evals.py`, `BODY_REMOVE_evals/statespec_shards.py`, `BODY_REMOVE_loop.sh` and `BODY_CHANGED_SEAL`.
- **Each needs its own founder word.** "All six controls at once" was offered and not selected.
- **Each has five files of its own that were not brought:** one prepared file and four postimages, 25 files in all.
- **Each meets the same TREE rows.** The 49 TREE rows and the COPY table do not depend on the case, so on this tree each case meets the same 45 missing rows and the same parent-guard finding.
- **No capture step can run yet for any case.** Each capture is gated by `capture_requires_different_actual_installation_acceptance_and_root_concurrence: true`, and no case has an accepted installation.
- **The fixed serial order puts this case first.**

## 8. Scope and what was not done

- **No code change and no checker change.** Nothing under `.github/`, `evals/` or `tools/` was touched. The brought files are inert evidence (`.proposed` and `.json`).
- **No test and no oracle was run;** the brief allowed none.
- **Guards not run.** Two tree-walking guards will read these bytes at any landing: `packages/spine/tests/test_fictional_register.py` (over `git ls-files`) and `evals/check_record.py`'s census. A door or the oracle should run them.
- **Hygiene grep.** A grep of the thirteen files found:
  - one email-shaped token, `selftest@example.edu` (fictional), at line 2303 of the session postimage;
  - walled path names only as guard-list strings in the session, guard and companion postimages, as `main`'s own `tools/session.py` carries them;
  - no account path.
- **Pattern check.** The repository's own person-data patterns (`PHONE`, `ALLOWED_PHONE`, `EMAIL` and `registered_email` from `packages/spine/pii.py`) were applied to all fourteen files in this directory. They found no telephone-shaped hit outside the fiction band and no email outside the fiction domains. This was the patterns alone; the guard test was not run.
