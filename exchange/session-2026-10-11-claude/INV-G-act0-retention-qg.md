# INV-G (worker 4860): ACT0, retention and restore, QG — what is accepted, what stops each, the smallest next unit

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

Clock: 2026-10-10 22:12:12 UTC (`date -u`). Report-only: I ran no test, started no container, made no network call and listed nothing outside the named checkouts. I opened no walled path, and no search printed a walled line.
Tips (C1): main `a2eed0dfb`, T `820f50b88`, C `e884b36e9`.
Abbreviations: **MAP** = C:`exchange/session-prepared-2026-09-25/investigations/CODEX-PHASE1-FOUNDER-STATUS-INVENTORY-2026-10-02.md`; **SET** = C:`exchange/SETTLEMENT-2026-10-01.md`; **P** = C:`exchange/session-prepared-2026-09-25`; **LEDGER** = `a2eed0dfb:exchange/CAPABILITY_LEDGER.md`; **PROG** = P/`investigations/roadmap-after-cut-c-INV-4681/PROGRAM-PHASE-1.md`.

**File save:** not attempted. I have no write tool, and this harness forbids a sub-agent from writing report files. The root saves this text verbatim.

## 0. Corrections to the brief and its sources
1. The support26 door is at P/`doors/CODEX-ACT0-A2-26-RESULT-INDEPENDENT-DOOR-2026-10-05.md`, not under `briefs/`. Its sha256 `654d926e…` matches the pin (C2). The wrong path comes from T:`exchange/CODEX-CLOSEOUT-INVENTORY-2026-10-11.md:32`.
2. **Q94 r3 is answered, with the first option.**
   - Record: T:`exchange/FOUNDER-RELEASES-Q92-Q93-Q94-2026-10-11.json`, 5090 B / `945a60e9…` (C3), answers item 2, label "Authorize one bounded temporary-parent discovery exception (Recommended)".
   - The closeout appends agree: T:`exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md:147,153`.
   - The closeout inventory still says "Q94 … is unanswered" (inventory:29). That is stale.
   - The release's `record_basis` says Codex root conveyed the founder's selections. Beyond that record I cannot verify his words.
3. **REC-1 is not a retention or restore unit.** It reconciles the old question lists (SET:160,182). Retention is RET-1 → RX-2 (SET:78,158). Backup restore is RX-5 (PROG:632–636).
4. **"R5 source qualified" refers to the runner** `legacy_seed_runner_r5.py`, 29833 B / `1874398e…` (P/`doors/CODEX-RET1-U4-R5-DIRECTORY-INDEPENDENT-DOOR-2026-10-04.md:7,33`). The two anchors the inventory gives (inventory:33) are different packages, each with its own source-ready door (§B).

## A. ACT0

**What it is.** The ACT-0 card reads: "one enclosure function and its flip inventory; activation refuses while a campus's values, seat names, numbers or seats are unset" (SET:161). It falls under PR-195, "built behind its fake with an activation line" (SET:63).
- The plan's activation-sheet addition is "proposed…; not applied" (P/`investigations/CODEX-ACT0-PLAN-2026-10-01.md:35`). The common function is marked "planned" (plan:59).
- `ACTIVATION_SHEET.md` has zero ACT-0 lines on main and in C (C13).

**What is accepted:**
- **support26.** 26 methods passed at native exit 0. The door limits the scope: it "is not an ACT E1–E4 product baseline, actual database/container enclosure…" (door:5,11). The negative controls ran "against scripted native fixtures, not observations of live Docker or database protection" (door:13). Concretely: the host was this machine's tool session (root launch), there was **no transport**, and the fixture was **scripted**.
- **pure19.** Three CreationAcknowledgement and sixteen StageComposition methods passed. Scope is `PURE_CREATION_AND_PR307_CONSUMER_STATE_ONLY`. The door says "No STARTUP, BYTE27, real SQL or ordinary E stage ran" (P/`doors/CODEX-ACT0-PR307-PURE19-RESULT-INDEPENDENT-DOOR-2026-10-05.md:5,35`).
- **Source facts only:**
  - The R5 reader identified Debian 12 (bookworm) as the OS of the cached linux/arm64 image `2ba9ca5f…` (R5 result door:18,20).
  - Stage 06 established the fixed Perl ELF source (Perl result door:3,37).
  - The Q66 image-integrity record was accepted at preservation scope (Q66 door:3,11).

**The E1–E4 product baseline, concretely:**
- **Witness:** `test_activation_enclosure.py`, 25999 B / `32163f19…` (pin verified, C17). E1 is flip-before-selection with restored proof; E2 a committed flip after selection; E3 tenant-lock writer ordering; E4 direct closable-context refusal (P/`doors/CODEX-ACT0-E1-E4-R244-R1-INDEPENDENT-RESULT-2026-10-05.md:13`).
- **How it reaches the database:** it imports `packages.spine.tests.db_util`, calls `start_db()` and makes a host psycopg connection to `db_util.DSN` (witness:46,51,70).
- **What was actually run:** in both runs that module was overlaid by an owned helper, 28876 B / `bf2b795d…`. Product source was `f05c1bc6`; 230 files were materialized, including 128 migrations (E-R2 door:23,25).
- **R1:** class setup refused with `ACTSupportRefused: OWNERSHIP_MISMATCH` (the tmpfs Mounts predicate). Native exit 2, zero methods (R1 door:5,25).
- **R2:** psycopg raised `OperationalError: Connection refused` at witness:70. Native exit 1, `tests_run=0` (E-R2 door:5,13,15).
- **Diagnosis of R2:**
  - The helper created its network with `--internal` and requested a 127.0.0.1 publication, but the effective `NetworkSettings.Ports` was empty.
  - Readiness and all 128 migrations ran through `docker exec` on the container's Unix socket, so host TCP was never proved (P/`investigations/CODEX-ACT0-E-R2-HOST-CONNECTION-DIAGNOSIS-2026-10-05.md:7–11`).
  - The diagnosis states its own limit: it "does not claim a measured Docker-engine rule" (:11).

**ACT00–04.** These stages read the cached image only; they never brought up a working database or connection.
- 00: metadata, native 0.
- 01: image export of 156818432 B, native 0.
- 02: `SourceStop: CONFIG_DIGEST_MISMATCH`, native 1.
- 03: identity diagnostic, native 2.
- 04: the R4 reader refused with `SOURCE_REFUSED / FINAL_PATH_LINK_OR_NONREGULAR` on the `etc/os-release` link, native 1.
- Source: P/`makers/CODEX-ACT0-IMAGE-OS-SOURCE-R3-RESULT-2026-10-05.md:5,39–43,59,65`. MAP:570 summarises them as "closed without OS/transport fact".

**STARTUP/BYTE/SQL/E.** These stages belong to an alternative transport designed to keep isolation: a container with no network, a Perl relay run through `docker exec` to the container's loopback port 5432, and a host loopback listener (P/`source/act0-fixed-cached-relay-2026-10-05/HANDOFF.md:11–15`).
- The 53-file source is frozen and has never run. It earns only the pure19 result; STARTUP, BYTE27, SQL, fault retirement, final admission and E behaviour remain unearned (HANDOFF:128).
- Still to bind: container environment, user, tmpfs and security settings; the cached Docker/Python/psycopg suppliers; the numbered commands, bounds and resource absence (HANDOFF:67,80).
- MAP:692: "native STARTUP/BYTE/SQL/E remain UNRUN".

**Can it run on this machine with the project's own fixture and fictional data?**
- **Main's fixture is different.** Main's `db_util` starts `pgvector/pgvector:pg18` on the default bridge with `-p {PORT}:5432` and a DSN on 127.0.0.1, password `test`. It uses **no `--internal` network** (`a2eed0dfb:packages/spine/tests/db_util.py:10,27,60–61`).
- **The gate trusts it.** Every statespec shard goes through that module. MAP:488 records that DL1 (#323) passed local gates and main CI. That is the record's claim; I ran nothing.
- **The witness can use it.** The witness reaches its fixture only through that module name (witness:46–51), so it can be pointed at the incumbent fixture with no new apparatus.
- **One precondition.** The witness's own header says its import closure must be qualified first (witness:3). That is not established at `a2eed0dfb`, and whether it would run red or green is unknown.
- **The data are fictional:** the synthetic tenant, contacts `+1555010x` and the secret `fictional-act0-session-secret` (witness:31–36,55).
- **What that route gives up.** It drops the owned-resource custody and the "no-provider/outbound-denial" promise that `--internal` was meant to serve (diagnosis:38).
  - The apparatus plan door had already recorded that "Internal Docker networking alone does not deny host Python outbound access" (P/`doors/CODEX-ACT0-OWNED-APPARATUS-PLAN-INDEPENDENT-DOOR-2026-10-04.md:59`).
  - The `--internal` choice was made in the apparatus preparation (P/`investigations/CODEX-ACT0-OWNED-APPARATUS-PREPARATION-2026-10-04.md:35`).
  - I found no founder ruling that requires it (C18). That search covered the ACT0 records and the Q42–Q45 release, not every ruling.

**A declared fake versus a real activation.** A local Docker PostgreSQL with a synthetic tenant is neither. Real activation is Part VII act 13 at a real campus's seating (SET:207) plus the provider acts (plan:69–70); all are off. The declared fake is the ACT-0 refusal function running on the fictional campus with every real setting UNSET (plan:43,59).

**Ledger rows.** No row on main's capability ledger mentions activation (`grep -c activat` = 0, C12). ACT-0 serves its card (SET:161) and the proposed activation-sheet line (plan:59); neither is a ledger row.

**Smallest honest next unit (the orchestrator's choice).**
- **First:** one E1–E4 baseline run under main's incumbent `db_util`, after a fresh qualification of the witness's import closure at `a2eed0dfb`.
  - Any setup failure counts as nothing (T closeout:109).
  - It adds no apparatus.
  - It reverses an apparatus decision recorded by Codex root. That is the orchestrator's call; I found no founder reservation on it.
- **Second:** the diagnosis's own one-file transport cure to the helper, made by a different maker. It would require the effective `NetworkSettings.Ports` and be checked against the isolation promises (diagnosis:36–40).
- Neither option moves a ledger row. What would move one is the ACT-0 product function landing through the gate with E1–E4 green.

## B. Retention and restore

**Units and rows.**
- **RET-1** writes one fictional schedule. **RX-2** builds its performers and is "not blocked on him" (SET:78,158).
- **Retention row:** G-A15-c is RED (LEDGER:199); RX-2 moves it to AMBER (PROG:618–619).
  - PROG:622 still lists his ratification of the values as a dependency. SET:78 is the later record.
- **Restore** means RX-5: rows G-A15-d, G-FM-4 and J-4 (LEDGER:200,221,225). It is "Plan first" and depends on RX-2 and "PR-15's box" (PROG:632–636). I found no RX-5 plan (C19).
- In the RET1 lifecycle plan, "restore" is one of the 0007 pause causes (plan:101), not a backup restore. I found no restore-drill design for these units, and no `pg_dump`/`pg_restore` design is established.

**What is accepted — all source-only, none of it run:**
- **Product source.** The RX2 Python tree plus D's `UNALLOCATED.sql`, 187643 B / `5403b7b9…` (P/`source/ret1-rx2-report-2026-10-03/SQL-HANDOFF.md:13`). Its door reads "Qualified PASS / SOURCE READY at this finite correction scope" (P/`doors/CODEX-RET1-U4-PRODUCT-SOURCE-R2-DOOR-2026-10-03.md:5,11–12`).
- **Completion witness r5.** Seven methods and ten scenarios. Its door says SOURCE_READY for the B01–B07 subset (P/`doors/CODEX-RET1-U4-COMPLETION-WITNESS-R5-INDEPENDENT-DOOR-2026-10-03.md:5,24`).
- **Runner R5.** A directory-creation cure, SOURCE-QUALIFIED; "R5 remains UNRUN" (R5 door:7,37).
- **Full-install invocation.** `INVOCATION.json` (167078 B) and `CUSTODY.json` (772 B) are frozen in a private home, "UNARMED pending different N/root qualification and a separate exact root dispatch" (P/`investigations/CODEX-RET1-U4-R5-FULL-INSTALLATION-INVOCATION-PREPARATION-2026-10-05.md:5,19–20`).
  - Their locations are "intentionally absent" from the records (:15).
  - No file of that size exists in T or C (C15).

**What installation would consist of.**
- An owned Docker PostgreSQL with a pinned image id (`ret1_owned_backend.py:63`).
- The 128 baseline migrations, then the genuine legacy Python seed and allocator through a projected psycopg driver, then the R2 SQL.
- Postchecks: twenty synthetic non-activated tenants, legacy joins, the retention schema and three function signatures (prep:28,38).

**What native proof would consist of.** After installation, the B05/B06 old-source observations through `prompts_for`, plus the B01–B04/B07 preservation observations (completion HANDOFF:37). Installation success alone "would not earn" the 20/71 report witnesses, B01–B07, the floors, CI or main (prep:42). None of this is `pg_dump`/`pg_restore`.

**What "host transport/fixture prerequisite is unproved" means.**
- MAP:480: "ACT/RET share a source-level host-readiness gap. ACT observed connection refusal; RET did not reach CONNECT."
- Concretely, RET's owned backend has the same construct as ACT's failed helper: `network create --internal` (`ret1_owned_backend.py:364`) and `--publish 127.0.0.1:{port}:5432` (:369) (C14).
- The completion witness forbids the escape route ACT has: "Runtime must not call the incumbent hardcoded image/removal harness" (completion HANDOFF:31).
- "The ACT allocation currently prevents concurrent RET execution" (prep:11).

**Smallest honest next unit.**
1. Fix the shared `--internal`/publish construct once, by a different maker, at `ret1_owned_backend.py:364–369` and in ACT's helper, with an N/root check.
2. Then N/root qualify the frozen private invocation and dispatch it once. This proves installation only.
3. G-A15-c moves only when the RX-2 report-family slice lands with its witnesses green.
4. Restore needs a plan before anything can run.

## C. QG

**The card and the row.** QG-1 reads: "every `/api/console/*` read refuses without an operator session; the guard test's open list is empty and fires both ways" (SET:130), under ruling 213 (SET:110).
- No RED or AMBER ledger row names it (C12 filters).
- The nearest row is R-OP.census, GREEN "except the named exemptions" (LEDGER:303).

**The three branches (C9, C10).** All three worktrees are clean.

| Branch | Tip | Base and size | State |
|---|---|---|---|
| `codex/qg1-session-guard-20261001` | `a77776208` | 5 commits on `f05c1bc6`; 66 files, the product change in `app.py`, `console_api.py`, `session.py`, the route-guard and session tests, `ConsoleShell` | Candidate only; "Full guarded application seam, current integration, binding, sabotage/design/oracle/CI/clone and unit acceptance remain" (MAP:13) |
| `codex/qg-api-custody-accounting-20261008` | `b2dc6b289` | Contains `a77776208`; 24 commits on `f05c1bc6`; 210 files | Pure apparatus accepted with eight methods and 36 contexts; "not console-protection acceptance" (MAP:1395) |
| `codex/qg1-estar-records-portable-20261006` | `5851311b5` | 1 commit on `a2eed0dfb`; 4 exchange files | Records only |

- Main has moved 4 commits past `f05c1bc6`. None of them touch `packages/spine/api`, the guard or session tests, or `db_util` (C10).
- **Other accepted QG evidence:** GUARD30 detected all 28 faults, C7 passed and the 25-selector restoration passed (MAP:876). The historical three-test result is also accepted (MAP:1366).
- **T preservation regions, local only (tracked/untracked, C11):** `qg-native-baseline-qualification-20261008` 31/29; `qg-api-accounting-repair` 0/5; `qg-api-exception-custody-repair` 0/25; `qg-native-same-process-caller` 0/14.

**The R291 fixture programme.**
- **Stage 1:** one modeled run of the separately authored witness (19594 B) — six methods, ten scenarios — against the original fixture (20175 B). The expected result is exactly four premature-writer-release assertion failures and six passing controls.
- **Stage 2:** the same witness against the corrected fixture (20647 B); everything must pass.
- Neither stage uses Docker or a database (T:`exchange/qg-native-baseline-qualification-20261008/source-cure-r1/MODELED-PREPARATION-HANDBACK.r1.md:11,25,29`). The run adapter is `MODELED-INVOKE.r2`, 8935 B (:7).
- **What is missing:** the cached runtime's 373-entry supplier map, startup record and native metadata. They are "a later field of that still-unlocated packet" of 62379 B (:17). The 52448-byte interpreter itself was recovered (MAP:1628).
- **Then** root must qualify the temporary parent, the capsule, the environment and the commands (:21).
- **After both stages:** the fixture is installed; the native R287 ten-stage programme still remains (:29).

**The three supplier identities: what the search found.**
- **The bytes are in no checkout.** No file in any of the six checkouts (main, T, C and the three QG worktrees, walled paths pruned) has any of the three sha256 values. One size match, C:`…/doors/hedged-linux-run-DOOR-4579.md`, has a different digest (C4). No file bears any of the three basenames in T, C or the QG worktrees (C6). **The checkouts do not make the discovery unnecessary.**
- **Records name them, but never where they are.** 9 files in T and 2 in C carry the digests (C5); every hit gives only size and digest.
  - The packet door says only "canonical owned0700 enclosure", with no basename or path (T:`exchange/CODEX-QG-HISTORICAL-SUCCESSOR-COMMAND-DOOR-2026-10-08.md:411–417`; the C copy is identical).
  - The renderer takes the packet path as an argument (`QG-CURRENT-FOUR-FILE-PREPARATION-2026-10-08.r2.py.proposed:30,40–41`). Its `CURRENT` constant names a run role, which the Q94 r3 packet's `source_basis` says is not the packet's parent.
  - The two path-like tokens among the hits (`MODELED-PREPARATION-PINS.r2.json:37,45`) are generic root words, not locators (C20).
- **The fallback operands are absent too.** The handback accepts the 373-map (85705 B), `STDLIB-PINS.json` (57080 B) and `STARTUP-BASIS.json` (13531 B) in place of the packet. None of them is in any checkout either (C8).
- **No capsule is tied to the packet.** Ordinary records name 14 distinct `libration-qg-*` capsule basenames (C7); no record ties any of them to the 62379-byte packet. The two `command-proposal` capsules are named by earlier transforms (`QG-BLAKE2-SUCCESSOR-DATA-TRANSFORM-2026-10-08.py.proposed:26`, `QG-PACKAGE-PARENT-SUCCESSOR-DATA-TRANSFORM-2026-10-08.py.proposed:35`). Those transforms carry different packets; for example the BLAKE2 successor's packet is 98232 B (`CODEX-QG-BLAKE2-SUCCESSOR-ACTUAL-SOURCE-DOOR-2026-10-08.md:13`).
- **So Q94's condition is undecidable from the records.** "Only if retained root custody cannot supply the locator" can be answered only by whoever holds Codex root's private custody.

**Smallest honest next unit.**
1. Ask root custody for the locator.
2. If it cannot supply it, a dispatched hand (not me) runs the Q94 r3 discovery as selected. First, a different checker and root must qualify the exact search source, request, runtime, temporary-parent identity and custody save (Q94 r3 `remaining_exact_gap`).
3. Then run the two modeled stages.

None of these moves a ledger row. The unit nearest a row is QG-1 landing through the gate. MAP:740 lists what QG-1 still owes: unit, bypass, rendering and E-star checks; two stale journey bindings; combined gates and CI; two final sign-offs; and reproduction. The card's acceptance text does not name the owned-database fixture. Making R291/R287 a precondition was Codex root's sequencing (MAP:1395,1549), not a founder ruling I found.

## D. Holds and walls

| | ACT0 | RET / restore | QG |
|---|---|---|---|
| Paid provider, real email/SMS | none (the fixture's contacts are fictional) | none | none |
| Activation | off; act 13 is his (SET:207) | off; a real campus's schedule is his at seating (SET:184,207) | off |
| Sealed files | none needed: `db_util.py`, the witnesses and the RET backend are not in `SEALED` (`a2eed0dfb:tools/session.py:108–121`, C16) | same | same; `evals/run_evals.py` and `statespec_shards.py` are sealed |
| Fictional data | yes | yes (20 synthetic tenants) | yes |
| Founder decision reserved | none found for the transport step (Q62–Q66 settled, MAP:698) | none for RX-2 (SET:78) | Q94 r3 and R291 answered (C:`exchange/ANSWERS-Q90-Q91-RELEASE-2026-10-09.json`, `babeb00f…`); no broader search, no automatic retry, no published coordinates |

## E. Unknowns
- Whether Codex root's retained custody names the packet's parent.
- Whether the three supplier files exist anywhere outside the checkouts (not searched, by brief).
- The Docker engine's rule for `--internal` combined with a published port: neither the records (diagnosis:11) nor I measured it.
- Whether the E1–E4 import closure is current at `a2eed0dfb`, and whether the witness would run red or green.
- Whether the QG branches pass the oracle at `a2eed0dfb`.
- Whether RET's private invocation bytes still exist.
- The founder's own words on Q94, beyond the record Codex root wrote.
- The served models of the Codex makers (their records call them unobserved).

## Commands
- C1 `git -C <main|T|C> log --oneline -1`
- C2 `shasum -a 256 P/doors/CODEX-ACT0-A2-26-RESULT-INDEPENDENT-DOOR-2026-10-05.md`
- C3 `shasum -a 256` and `wc -c` on the Q94 r3 packet (12467 / `bef08f11…`, matching its pin) and on the release record
- C4 `find <6 checkouts, walls pruned> -type f \( -size 62379c -o -size 15939c -o -size 58112c \) | xargs shasum -a 256`
- C5 `grep -rlI -e e82fdb66fc76a451 -e 3258bb805255418 -e 36d784b8ed74956f <T,C,3 QG> --exclude-dir=<walls>`
- C6 `find … -name PACKET.json -o -name ROOT-CONSTRUCTION.json -o -name ACTUAL-CONSTRUCTION.json` (T, C, 3 QG worktrees)
- C7 `grep -rhoI -E 'libration-qg-[A-Za-z0-9._-]+' T/exchange C/exchange | sort | uniq -c` (13 distinct in T, two further tokens being trailing-period variants; C adds one = 14)
- C8 C4's search with sizes 85705/57080/13531/52448; zero digest matches
- C9 `git rev-parse --abbrev-ref HEAD`, `merge-base`, `rev-list --count`, `status --porcelain`, `diff --stat` per QG worktree
- C10 `git rev-list --count f05c1bc6b..a2eed0dfb` (4); `git diff --name-only f05c1bc6b a2eed0dfb -- packages/spine/api <guard, session tests> db_util.py` (empty)
- C11 `git ls-files` / `git ls-files --others --exclude-standard` per T region
- C12 `git show a2eed0dfb:exchange/CAPABILITY_LEDGER.md | grep -c -i activat`; awk of status cells for rows 151, 199, 200, 221, 303; awk listing console rows that are RED or AMBER
- C13 `grep -c ACT-0` on `ACTIVATION_SHEET.md` (main and C; 0 and 0)
- C14 `grep -n` for `internal` and `-p` in main's `db_util.py` and in `ret1_owned_backend.py`
- C15 `find T C -size 167078c` (none)
- C16 `git show a2eed0dfb:tools/session.py | grep -A14 '^SEALED'`
- C17 `shasum -a 256` on the witness
- C18 `grep -rlI -i -e outbound -e --internal` over P's ACT0 records, plus a JSON scan of FOUNDER-RELEASES-Q42-Q45 (no match)
- C19 `grep -rlI -e RX-5` over C and T exchange
- C20 per-line path-token classification on the hit lines; nothing printed except "generic root token"

