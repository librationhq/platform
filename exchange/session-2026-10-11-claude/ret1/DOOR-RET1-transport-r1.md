*Saved verbatim by the orchestrating hand from worker 4935's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 10:54 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed. This file is cited by sha as the admissions' review_ref and stays unedited.*

DOOR 4935: maker 4934's RET-1 host-transport unit. Commit `5b3be7726` over `a2eed0dfb`.

Abbreviations: U = `exchange/ret1-install-2026-10-11/` in the subject worktree; P = C:`exchange/session-prepared-2026-09-25`; R3 = `P/source/ret1-u4-fixture-2026-10-03/ret1_owned_backend.py` (33,934 B, `98f793dc…`); R4 = `U/ret1_owned_backend_r4.py`. All 12 files re-hashed (`shasum -a 256 U/*`); every 16-hex prefix matches the maker's table. Subject worktree `git status --porcelain --ignored` was empty before and after my run. HEAD stayed `5b3be7726…`.

## Mandate

**1. Every check R3 makes, before and after.** difflib opcodes: `equal 0–363`, `replace R3:364 → R4:364–371`, `insert R4:390–399`, `insert R4:429–462`, `equal R3:412–513 = R4:463–564`. That is 52 lines added and 1 removed, in three hunks, which is the whole delta. The line maps are R3 1–363 = R4 1–363, R3 365–382 = R4 372–389 and R3 383–411 = R4 400–428.
- **Unchanged, byte for byte:**
  - config schema and version (:57–60)
  - worker binding (:61–62) and port formula 5501+worker (:155–156)
  - image pin (:63) and image identity check (:338–341)
  - docker path and host (:65–66)
  - both admission gates (:67–92)
  - baseline binding: `ddb88213…`, `f05c1bc6…`, count 128, 973,880 B (:95–100), and baseline order (:101–117)
  - successor `9ac2ae95…`, 206,470 B (:113)
  - installer and preinstall bindings (:118–140) and supplier pins (:129)
  - driver pin, 105+2 files (:141–152)
  - names and labels (:157–159) and `_reconcile`/`_absent`/`_label` (:275–315)
  - `--pull never`, read-only, cap-drop ALL, no-new-privileges, user 70:70 (:316–330)
  - init container on `--network none` (:360)
  - loopback publish (R3:369 = R4:376)
  - readiness (R4:380–389)
  - baselines, preinstall and successor (R4:400–410, 464–523)
  - failure path and `stop` (R4:413–428, 525–547)
- **Removed:** `--internal` (R3:364). This is a construct change, not a check; it is judged under item 2.
- **New:** the effective-Ports assertion (R4:393–398) and the host identity probe (R4:399, 430–462).
- **Weakened checks:** none.

**2. The construct change against the isolation promise.**
- **What the accepted backend's door promised.** R3 door :30: "one new volume, UID/GID 70 initialization, a separate internal network, read-only container filesystem and loopback host publication". It also said "it does not prove these operations have succeeded". The door missed that the two cannot coexist.
- **What the gap record bounds.** :21: "A source-reviewed transport design must preserve the actually binding isolation/no-provider requirements. This record neither authorizes deleting --internal nor asserts that changing that flag is sufficient."
- **Founder rulings and settlement.** I searched `--internal|\begress\b|plpython3u|untrusted` with `git grep -P -i` (walls excluded) over:
  - `exchange/RULINGS_2026-09-*.md` in this tree and in C;
  - C's `RULINGS_2026-10-*` (none exist) and `SETTLEMENT-2026-10-01.md`;
  - `PRESUMED_RULINGS.md`;
  - the RET1 briefs, doors and investigations.

  The only ruling hit is `RULINGS_2026-09-25.md:43`, a standing egress *grant* for a production timestamp authority, which is unrelated. **No founder ruling or settlement line requires egress denial for the owned fixture.**
- **The hand's own lines that do.** Two records in the hand's lineage name the boundary. `P/briefs/CODEX-RET1-U4-OWNED-BACKEND-FOUR-CURES-2026-10-03.md:22`: "Preserve … new labelled volume/internal network, loopback-only publication, no provider access". `P/investigations/CODEX-RET1-U4-BASELINE-INSTALLER-INVENTORY-2026-10-03.md:55`: "The isolated fixture must enforce its actual no-egress/resource boundary".
- **What the egress could reach.** The R2 SQL's five `plpython3u` bodies import only `json`, `datetime` and `uuid` (UNALLOCATED.sql:317–318, 344, 1439, 1472, 1510–1511). A count for `socket|urllib|http.client|requests|subprocess|os.system|COPY…PROGRAM|dblink|postgres_fdw|lo_import|pg_read_file` returns 0. Host Python never had the denial: ACT0 apparatus-plan door :59 says "Internal Docker networking alone does not deny host Python outbound access".
- **Judgment: an honest cure of a contradiction, and an acceptable, disclosed narrowing.** It is not a weakening a door must refuse.
  - R3 promised a host transport its own construct prevented. The red witness measures that on Docker 29.8.1.
  - What is given up is the container's egress denial. That is defence in depth over fictional data and reviewed SQL with no network calls. Inbound access stays loopback-only, and R4:397 now *asserts* it.
  - The "no-provider" behaviour is preserved: nothing calls a provider.
  - The boundary was the hand's, so retiring it is the hand's decision to record (A1).
- **The `ponytail:` alternatives** (R4:367–370):
  - *Keep `--internal` plus a host relay.* The ACT0 sister unit took this road (network-none plus an owned relay). Its implementation door :3 found "concrete corrections required". It is far larger, so trying it first was not owed.
  - *`com.docker.network.bridge.enable_ip_masquerade=false`.* This is the cheap one. Measuring it needs an outbound probe that nobody authorized, so it is a follow-up, not a precondition.

**3. The new checks.**
- **Ports check** (R4:394–398). It reads the effective `NetworkSettings.Ports`. It refuses on duplicate keys or bad JSON (→ None), on any extra port or binding, on an IPv6 entry, and on anything not exactly `{'5432/tcp':[{'HostIp':'127.0.0.1','HostPort':str(port)}]}`. It is fail-closed.
- **Identity probe** (R4:430–462):
  - It runs a fresh `/opt/homebrew/bin/python3 -I -S -B` child. The runner path is checked as absolute and non-symlink and the runner is authenticated by sha (:437–439).
  - It uses the runner's own `pairs` and `load_driver` (:442–444; R5:46, :212–266, whose guards cover version 3.3.4, binary, `PSYCOPG_IMPL` and private distributions).
  - The connect arguments are character-identical to R5:378 and the query is identical to R5:379.
  - The bound is `timeout_seconds`, pinned to 120 at :121.
  - Acceptance (:460): a 5-element list; role, port and database exact; the address must be a `str`. R5:383 accepts any address, None included, so R4 is strictly tighter.
- **Keeping the bridge address as observed is honest.** It mirrors R5:380–383 and R3 door :49 ("retained truthfully"). The Ports check already ties 127.0.0.1:port to this container. A Unix-socket connection would return a NULL address and fail the `str` test.
- **No admission path without a real host TCP connection exists.** A child that exits non-zero fails (allowed=(0,)), and so does a timeout or unparsable stdout.

**4. The witnesses and my run.**
- **Committed files** (`U/TRANSPORT-WITNESS-*.json`):
  - RED: effective `{"5432/tcp":[]}`, requested `127.0.0.1:5595`, `RET1_BACKEND_PORTS_UNPUBLISHED` at `HOST_TRANSPORT`, `baseline_commands_fired` 0, `final_absence` four ABSENT.
  - GREEN: effective `127.0.0.1:5595`, identity `["postgres","postgres","172.18.0.2/32",5432,"postgres"]`, 32 rows all EXITED rc 0, stopped at `BASELINE_1`.
  - The sabotage copy differs from R4 by exactly line 371 (`diff`), sha `3f847baa…`.
- **I re-ran the green witness once.** I read the script first: it derives accepting copies into a new scratch only, refuses the first `BASELINE_` call before it fires, and lets R4's own `stop()` clean up. The run was 05:19 UTC: `env -i PATH=/usr/bin:/bin LANG=C LC_ALL=C python3 -I -S -B U/transport_witness.py R4 scratchpad/4935/witness-green-door RET1_WITNESS_STOP_BEFORE_FIRST_BASELINE` → `exit=0`, stderr 0 B.
  - Ports: `{"5432/tcp":[{"HostIp":"127.0.0.1","HostPort":"5595"}]}`
  - Identity (seq 19, rc 0, 2.31 s, stderr 0): `["postgres", "postgres", "172.18.0.2/32", 5432, "postgres"]`
  - 32 rows all EXITED rc 0; 0 baselines; `remaining_resources []`; four names ABSENT (instance `0b9d1bec-…`).
  - Afterwards I listed `docker ps -a`, `network ls` and `volume ls`, once by name `ret1-fixture-94-` and once by label. All six printed nothing, exit 0. `lsof -iTCP:5595` exited 1. `docker ps -a` shows only the two older `spine-intake-test-pg-*` containers, untouched.
  - My run's constructor re-verified every pin (129 SQL files, 9 modules, 107 driver files) at 05:19 UTC.
- **Records class.** The two witness JSONs each carry the scratch path, which embeds the account name (1 line each). That is the known local-only class (A2). They carry no password and no key.

**5. The admissions gate.**
- **As committed, the dispatch refuses.** Both admissions read `PREPARED_PENDING_DOOR`. R4:79–80 raises `RET1_BACKEND_QUALIFICATION_SCOPE` inside the constructor, before the output home is created at :165. The maker's capture (scratchpad `4934/refusal.stdout`, stderr 0 B) holds exactly that line with `result_path null`.
- **Consequence of this verdict: the hand may turn both admissions** to `SOURCE_READY_FOR_NATIVE_QUALIFICATION`, citing this report as saved verbatim.
  - **BACKEND-ADMISSION** keeps exactly six keys: `version` 1, `kind` `BACKEND_ADMISSION`, `source_sha256` `3f04cc413e8b6d2d06d4280ed3790af8c47deb3fc4a7b6730d03a382e6bb961f`, `image_id` `sha256:be00fbbf…30bd`, the new `verdict`, and `review_ref` = {absolute path, sha256} of the saved report.
  - **INSTALLER-ADMISSION** changes only `verdict` and `review_ref`. `ordered_sql`, `preinstall`, `preinstall_source`, `preinstall_kind` `PYTHON`, `baseline_manifest` (`ddb88213…`) and `successor_sha256` (`9ac2ae95…`) must stay unchanged; they currently equal CONFIG (checked).
  - Then make the three cascading digest edits in DISPATCH.md §0 (new commits), and nothing else.

**6. The prepared dispatch.**
- **argv.** DISPATCH-ARGV `argv[0..5]` equal MANIFEST-R2's (`013d9e82…`) element by element; only [6] and [7] differ (the launcher path and its sha). The environment is exactly PATH, LANG and LC_ALL, and the launcher re-enforces it (`launch-r4.py:101–113`, unchanged).
- **Launcher.** The launch-r2→r4 diff changes five constants (`CONFIG_PATH`, `CONFIG_SHA`, `BACKEND_PATH`, `BACKEND_SHA`, `OUTPUT`; :7–11) and three literals (worker 94 twice, host_port 5595; :121–122). Both are required: the backend refuses a mismatched worker at :61–62.
- **Output home.** It is the same scratch path in CONFIG `output_dir` and `OUTPUT`.
- **Cleanup and expected failure.** The cleanup listings are DISPATCH.md:69–77; the expected-failure note is :79–81.
- **Reach.** Nothing in the bytes reaches beyond the installation: local Docker over the Unix socket, no pull, no provider, no git. Writes go only to the scratch output home and to the two stream files.

**7. Disclosure.**
- `packages/spine/pii.py` `non_fictional_pii` returns `[]` on all 12 committed blobs.
- **Correction to the brief's expectation:** the account name appears on **308 lines in 11 files**. Only **1** is the driver pin (R4:142, R3's class). The other 307 are absolute worktree, C and scratch paths, forced by the absolute non-symlink rule (:30, :163). CONFIG and INSTALLER-ADMISSION hold 145 each.
- That class is already on main: 999 lines in 327 files at `a2eed0dfb` (`git grep -c`, walls excluded).
- Nothing from the private invocation: there is no INVOCATION/CUSTODY sha or path, only HANDOFF.md:92's disclaimer.

## BLOCKING

**None.**

## Advisory

- **A1. Record the egress narrowing as the hand's decision.**
  - Cure: one appended record line, dated, that retires the two lines named in item 2 (four-cures brief :22 and baseline-inventory :55) for this fixture, points back to gap record :21, and cites this report. It must say that no founder ruling requires egress denial (my search, item 2).
  - R4:367–368 cites "INV-M section 2" for "no ruling found". That finding is INV-G :70 (C18), plus this door's search. Correct it in the record; leave R4's bytes alone.
  - The ACT0 sister unit keeps network-none with a relay, so the two fixtures now have different postures. Say so in the same line.
- **A2. Account-path class (308 lines, item 7).** It is local-only by design (INV-M §5: an `exchange/` qualification, not a product landing). Cure: if the unit is ever proposed for a public branch, name the class and count in that landing; no byte change is needed now.
- **A3. Optional tightening of the address.** Compare `identity[2]` to the container's own bridge IP plus `/32`, read from `container inspect`. That is not owed, since the Ports check already binds the route.
- **A4. Stale digests after the admission turn.** HANDOFF.md, R4-DIFF.md and DISPATCH.md cite the pre-turn CONFIG and launcher digests, and DISPATCH.md:10 calls the turn "a door's act" when the hand does it.
  - Cure: the turn commit adds one line listing the new digests and naming this report.
  - The saved report must stay unedited at its path until the dispatch, because R4:86 re-hashes `review_ref` at construction. The current session path has no symlink component (checked).

## Could not verify

- That the R4 container actually has egress, or that R3's `--internal` actually denied it. Neither was measured: no outbound probe was run. Both statements rest on Docker semantics.
- Whether the masquerade-off option keeps publication working and denies egress (unmeasured).
- Whether R2 installs, or whether the R5 seed and allocator run natively. My run proves only Ports, the driver load and one SCRAM connection.
- My network-call search over R2 is a bounded pattern count, not proof.
- I did not read the private invocation (walled), any part of the ACT0 doors beyond the lines cited, or HANDOFF.md beyond the disclosure scan.

SAFE
