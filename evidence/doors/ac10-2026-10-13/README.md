# `evidence/doors/ac10-2026-10-13/`: the doors on AC-10, carried under rule 38

*Written by maker 5021 on 2026-10-13, as part of AC-10's landing package. The landing's window copies this file and the sixteen reports into the landing clone. The landing carries the reports its words cite.*

**What these files are.** Every door report on AC-10, crash replay and ambiguous provider outcomes, from round 1 to round 8. Maker 5021 built it on branch `claude/ac10-crash-5021`:
- migration `0130_an_ambiguous_send_reconciles_or_resends.sql`;
- the beat's recovery and reconcile in `notify/send.py` and `worker.py`;
- the last-inch reason `outcome_unknown`;
- the witness `test_ac10_crash_replay.py`;
- the checker moves recorded in register entry 33, which was written as 32.

Ordinary door 5074, and door 5075 (rulings 64(b), 89, 235 and 123), read rounds 1 to 8. Each report is a **check**, made by an agent that built none of what it judged.
- **The signing reports are the two doors' round-8 reports, both at `dd03c699c`.**
- **Three reports refused, and they are carried as history:** door 5074's rounds 1 and 7, and door 5075's round 2. Each refusal was cured in the next round, and the same door signed the cure.
- Each file is byte-equal (`cmp` exit 0) to the file of the same name that the orchestrating hand saved at `exchange/session-2026-10-11-claude/floors/` in its session checkout. The window checks each against its pinned sha256, its last line and `cmp` before it stages it.
- Nothing in them is changed. Each file's own first line says how it was saved.

| file here | door | what it judged | last line | sha256 (16 hex) |
|---|---|---|---|---|
| `DOOR-AC10-a-5074.md` | ordinary door 5074, round 1 | tip `09c46cbf5`, the delta `a2eed0dfb..09c46cbf5` | REFUSED | `d9b0f5e3c04e8cdd` |
| `DOOR-AC10-b-5075.md` | door 5075 (rulings 64(b) and 123), round 1 | the same | SAFE | `f6bd123193bbe3c2` |
| `DOOR-AC10-a-r2-5074.md` | ordinary door 5074, round 2 | the delta `09c46cbf5..e4717859e` | SAFE | `5426d98b4738a9f0` |
| `DOOR-AC10-b-r2-5075.md` | door 5075 (rulings 64(b) and 123), round 2 | the same | REFUSED | `16a3fdf138b0393c` |
| `DOOR-AC10-a-r3-5074.md` | ordinary door 5074, round 3 | the delta `e4717859e..b53f41209` | SAFE | `164c4e490710d5f7` |
| `DOOR-AC10-b-r3-5075.md` | door 5075 (rulings 64(b), 89 and 123), round 3 | the same | SAFE | `deb71fb2408a298e` |
| `DOOR-AC10-a-r4-5074.md` | ordinary door 5074, round 4 | the delta `b53f41209..f2ae64dbd` | SAFE | `fb8ca5ec072a15cc` |
| `DOOR-AC10-b-r4-5075.md` | door 5075 (rulings 64(b), 89, 235 and 123), round 4 | the same | SAFE | `8f5f927ab31950be` |
| `DOOR-AC10-a-r5-5074.md` | ordinary door 5074, round 5 | the delta `f2ae64dbd..b999170f4` | SAFE | `0fac70782bcb7d4d` |
| `DOOR-AC10-b-r5-5075.md` | door 5075 (rulings 64(b), 89, 235 and 123), round 5 | the same | SAFE | `4e9b9148385fdec3` |
| `DOOR-AC10-a-r6-5074.md` | ordinary door 5074, round 6 | the re-key `b999170f4..77b93485c`, and the merge probe `d7e6c0bd2` (main `659efeedd` merged with `77b93485c`) | SAFE | `e03722c6b1e70824` |
| `DOOR-AC10-b-r6-5075.md` | door 5075 (rulings 64(b), 89, 235 and 123), round 6 | the same | SAFE | `efd9a258b901d098` |
| `DOOR-AC10-a-r7-5074.md` | ordinary door 5074, round 7 | the delta `77b93485c..436acf0de` and the landing package's second cut | REFUSED | `d066b7315084c08c` |
| `DOOR-AC10-b-r7-5075.md` | door 5075 (rulings 64(b), 89, 235 and 123), round 7 | the same | SAFE | `60a4d556322226e4` |
| `DOOR-AC10-a-r8-5074.md` | ordinary door 5074, round 8 | the package's third cut and the delta `436acf0de..dd03c699c` | SAFE | `96e8dbdbb10e6a8c` |
| `DOOR-AC10-b-r8b-5075.md` | door 5075 (rulings 64(b), 89, 235 and 123), round 8, re-issued as 8b | the same | SAFE | `4f113008e4b714b3` |

**The refusals, in the doors' own words.**
- Door 5074's round 1: "**Verdict: REFUSED, on one blocking finding.**" Its B1: "When two reconcilers overlap, a row can be resent twice, the second time with no window, and the chain records a wrong attempt number." Door 5074's round 2 signed the cure.
- Door 5075's round 2, B1: "The resend guarantees 0129 claims for `spine_app` have an undisclosed bypass through `spine.event_staging`. Measured: `spine_app` can resend a row twice, the first time unsealed." Door 5075's round 3 signed the cure. (0129 is the number 0130 then bore.)
- Door 5074's round 7, B1: "The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote." The window was cured in the package's third cut: on a real run the origin must match `^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$`. Door 5074's round 8 signed that cure.

**Door 5075's round 6 signed both stranger-source re-bindings under ruling 123.** In its own words: "Both re-bindings signed: each binds only reviewed bytes whose single change is `0129` → `0130` in a docstring or comment, and the instrument is not weakened." Both round-6 reports record their blocking findings as "**None.**" Door 5075's round 7 signed with four advisories, and its blocking findings read "**None.**" Its round 8 opens "**Verdict: SAFE, and I sign `dd03c699c`.**"

**Door 5075's round 8 is carried as its re-issue, 8b.** `DOOR-AC10-b-r8b-5075.md` is the same report with the three literal spellings of the GitHub SSH remote written descriptively; its own dated head note says so and names the original. The original (sha256 `7df9dcfc3189b435a7642d2f3346ceb57cdaa9c21f3a419420c553444e680e5a`) stays in the session's records as history and is not carried, because the person-data guard reads that user-at-host spelling as an email address, and it applies to every file under `evidence/`. The verdict, the signature of `dd03c699c`, the RULING 123 line and the last line are the same words in both.

**What a reader may conclude, and what not.**
- **These are checks on the maker's branch and on its merge with main, not on the landing commit.** The branch was read at each round's tip, from `09c46cbf5` to `dd03c699c`. The merge probe was `d7e6c0bd2`.
- **What the landing carries.** Every branch-side file lands with the tip's git blob, except the three files both sides changed: `exchange/CHECKER_CHANGES.md`, `ARCHITECTURE_MAP.md` and `packages/spine/tests/test_migrations.py`. Those three are resolved by one rule, both sides whole and main's first, with one ENABLE ALWAYS assertion kept. The map is then regenerated. Round 6 judged that resolution on the probe. AC-10 lands after RULINGS-1 and before MB-1; R-1, whose payload is eleven records under `exchange/` and no code, register, map or contract path, is held for the founder's word (the hand's batch item 13, `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826`, the hold at `:1834`, lines main's copy of that file predates). The window refuses a base that carries MB-1.
- **Each door lists what it could not verify, and that stands as written.**
- **Advisories:** the landing message says which of each round's advisories were taken.
- **Door 5074's round-1 report carries this machine's account name once,** in a path. The makers README says how the hand treats that class.
- A door's verdict covers what it read. It is never a verdict on the landing commit. The gate and CI judge that.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`) returned `[]` for fifteen of the sixteen reports, with or without the `_COMMIT_TRAILER` exemption. For door 5075's round 7 it returned `['email']`, from that exemption's single address alone (one occurrence), and `[]` once it is set aside. The window asks the same guard of every carried file and refuses to stage one that returns anything once that address is set aside.
