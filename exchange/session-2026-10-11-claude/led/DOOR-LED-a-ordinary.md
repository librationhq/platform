# DOOR-LED-a — the ordinary door over the LED composition 73280ee0 (worker 4845)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule. Harness figures: 256,778 tokens, 82 tool uses, 1069 s.*

---

# DOOR LED-a (ordinary review): the LED composition `73280ee0`, worker 4845

**Who checked.** Ordinary door 4845, read-only. I built none of this composition and none of its sources. Model served: `claude-opus-5-5` (Opus 5.5). I cannot read back the effort level from inside the run.
**When.** Finished 2026-10-11 02:22:24 IST (2026-10-10 20:52:24 UTC), read from `date`.
**Subject.** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/led-integration-4842`, branch `claude/led-integration-4842`.
- HEAD `73280ee01b5bd9be2d0af9a5387afb13b1c7ef6e`, tree `a5ce8029986d97ae88661ec1906ea49b35995e99`, sole parent `a2eed0dfb42a3416b5ef437168285d245d555c81`. Measured: `git -C W log --format='%H %T %P' -1`.
- `git -C W rev-parse main` printed `a2eed0dfb42a3416b5ef437168285d245d555c81`.

**The law I checked against.**
- The Q93 packet. `shasum -a 256` printed `8fc8b0130bed3c220b5b583933fa59b0e46a96745a7b11455a1432d0ebb536ee`, 86669 bytes, so the pin holds.
- The release file: `945a60e91ebdec242893131c98f20285d6b5b038b9f99cfcac49e19aaf2a5c20`, 5090 bytes. Its Q93 answer reads `"selected_option": "first"`, `"Authorize complete LED lifecycle (Recommended)"`, and it binds the packet at 86669 bytes / `8fc8b013…`.
- Also: THE_HANDOFF §4.7 and §4.10 as they stand on main, read through `git show main:`; door 4841's §2 test; and ruling 64's text as it stands on main (`exchange/RULINGS_2026-09-24.md`).

**Report file.** Not saved. The harness tells sub-agents not to write report files, so this text is the report. The hand may save it verbatim. My evidence files are in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4845/`: `run-W.txt`, `run-copyA-*.txt`, `scan-out.txt`, `scan2-out.txt`, `register.txt`, `commitmsg.txt`, and the scripts.

## 0. The maker's own disclosures, checked again
- **"Did not push."** The branch has no upstream and no remote-tracking ref: `git rev-parse --abbrev-ref 'claude/led-integration-4842@{upstream}'` → `fatal: no upstream configured for branch 'claude/led-integration-4842'`, and `for-each-ref 'refs/remotes/**/led-integration*'` printed nothing. I did not check the remote itself, because the brief forbids network access.
- **"No `__pycache__` in the worktree."** True: `find W -name __pycache__` printed nothing, before and after my runs.
- **"Ran no tests, so a pass is not established."** True of the maker. I establish the module result in item 3.
- **"Did not read the founder-release file."** I read it (see above). Codex root is the only witness to the founder's selection (see Could not verify).
- **"The commit carries only two trailers and no `Landing-Basis`."** Confirmed. `git interpret-trailers --parse` returns `Claude-Session: libration-phase-1-784211` and `Co-Authored-By: Claude Opus 5.5 <attribution address>`.
- **"Two rows come from DataW's working tree."** Their bytes equal the packet's row pins (item 1). I did not open DataW.
- **"25 files changed, 78583 insertions(+), 17 deletions(-)."** `git diff --shortstat a2eed0dfb 73280ee0` printed exactly that.
- **The 25-row table in the commit message.** I parsed it and compared each row with the committed blobs: `message rows: 25 mismatches: 0`.

## 1. The composition equals the packet and nothing else
- **The diff is exactly the 25 rows.** `git -C W diff --name-status a2eed0dfb 73280ee0` printed exactly 25 rows: 5 `M` (CAPABILITY_LEDGER.md, CAPABILITY_LEDGER_IDS.txt, CHECKER_CHANGES.md, test_capability_ledger.py, stranger_sources.json) and 20 `A`.
- **Every row's bytes match.** `python3 -I item1.py <packet> W` reads the raw diff with full blob ids and every blob at HEAD. It printed `diff rows: 25` / `packet rows: 25 same path set: True` / `failures: 0`. That covers sha256, bytes, new mode, new blob, old blob, old mode and status, for the 21 postimage rows and the 4 row-pinned rows. Every mode is `100644`.
- **The working tree is clean.** `git -C W status --porcelain=v1 --untracked-files=all` printed nothing.
- **No other ancestry is merged.** `git rev-list --parents -n1 73280ee0` printed one parent, and `rev-list --count a2eed0dfb..73280ee0` printed `1`. `merge-base --is-ancestor ab26a7e1… 73280ee0` exited 1, so the DataW commit is not an ancestor. With one commit above main, no C ancestry can be present either.
- **No sealed path is touched.** `tools/session.py`'s `SEALED` has 12 entries; none of the 25 paths is among them, nor `1_Vision.md` or `CAMPAIGN_CONTRACT.md`.
- **The packet's other identities hold.**
  - The four `gate_source_identities` hash at HEAD to the packet's values and are unchanged from main.
  - All 32 `runtime_dependencies` match on sha256, bytes, mode and blob: `mismatches: []`.
  - The 11 `unchanged_main_dependencies` show `changed vs main: []`.

## 2. The five modified files, each against main
- **`exchange/CAPABILITY_LEDGER.md` (+157/−13).**
  - Rows go from 212 to 320. 108 rows are appended at the end of the table, and their ids are appended in the same order.
  - By class the new rows are loop 5, ac 27, journey 9, refusal 22, scope 45 and integration 0. By state they are RED 100, SCOPE-PHASE-2 6, SCOPE-PHASE-3 1 and SCOPE-PHASE-5 1. Every new row has mechanism `—`, no witness and no evidence.
  - Exactly two existing rows change, and only in the state cell, GREEN to AMBER: `R-S7.emergency` and `R-ALL.person-data`. No row becomes GREEN.
  - Six dated prose sections follow the table, the last headed "PR312 normal-entry data fidelity correction — 2026-10-06". Their "106 still-needed source-derived cells", plus "the two purpose-policy/constitution-loading rows", account for the 108.
  - The −13 lines are 11 counts lines and the 2 changed rows. The +157 lines are 12 counts lines, the 2 rows, 108 new rows and 35 prose or blank lines.
  - The `## Counts` block changes as follows: rows 212→320; loop 16→21; ac 72→99; journey 25→34; refusal 63→85; scope 17→62; integration 19; GREEN 59→57; AMBER 60→62; RED 63→163; SCOPE-PHASE-2 12→18; SCOPE-PHASE-3 is new at 1; SCOPE-PHASE-5 3→4; WAITS-FOUNDER 12, SCOPE-PHASE-4 2 and SUPERSEDED 1 are unchanged. Both sums equal 320.
  - **Rule 8 holds.** My own stdlib parse (`item2.py`, no checker import) compared the block with the table at main and at HEAD: `typed==parsed (nonzero): True … diffs: {}` both times.
- **`exchange/CAPABILITY_LEDGER_IDS.txt` (+108).** `ids-file lines 320 unique 320 == ledger ids in order: True`. The first 212 lines are unchanged and 108 are appended.
- **`exchange/CHECKER_CHANGES.md` (+19).**
  - The heading is `## LED operational checker binding — 2026-10-10 (local installation; landing pending)`.
  - It names the basis: "Basis: R64, R123, R124 and R142".
  - It names three doors by path, but only under "typed T/exchange/led-final-binding-20261009/", which is not in this tree: `git ls-tree -r --name-only 73280ee0 -- exchange/led-final-binding-20261009/ | wc -l` → `0`.
  - It does not name the landing.
  - For revert it gives a T-local `REGISTER.inverse.r1.diff` and "No automatic rollback is authorized", but no revert command.
  - The preimage it states, 2603 bytes / `5ad0f492…`, equals main's register (`shasum` printed `5ad0f49208a540157adc439c2d2c00d776074dcd4da9e7c72a93548acd16e818`, 2603 bytes).
  - So ruling 64(c) is only partly met. See A1.
- **`packages/spine/tests/test_capability_ledger.py` (+21/−3).**
  - `IDS_PINNED` moves from `(212, d32f7bb4…)` to `(320, "0aebd073…fe32")`. The new digest equals the sha256 of the id file's 320 lines joined by `\n`: `pin(all) 320 0aebd07356ad023166db1c4dbb32d626003bc8ffe035ef417745adc289bcfe32`.
  - `_refusals` keeps the incumbent `check(...) + _id_refusals(...)` and adds `ledger_disposition.load_disposition_inputs(REPO, approved_inputs=APPROVED_INPUTS)`. Its loader refusals are appended. When inputs load, `validate_disposition(...)` refusals are appended too. When the loader returns neither inputs nor refusals, it raises `RuntimeError`.
  - The change only adds checks. No self-check lie or rule is removed.
- **`tools/stranger_sources.json` (+1/−1).**
  - Exactly one value changes: `test_capability_ledger.py` moves from `ae3e9fed…5fe31` to `dc209f8b0c63df29aed07751069379547cfbcfab5c27872bcd1148f220d38f1c`.
  - `shasum -a 256 W/packages/spine/tests/test_capability_ledger.py` printed `dc209f8b0c63df29…f38f1c`, the composed checker.
  - The old value is main's checker. `cmp` against the snapshot `…/snapshots/CHECKER.py` exited 0, and that snapshot hashes to `ae3e9fed…`.

## 3. The checker module run alone, and the guard sabotaged
- **Run on W.** I ran from W's root by setting the working directory for one process, not with a shell `cd`:
  `env -C "$W" PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_capability_ledger -v`
  Result: exit 0, `Ran 3 tests in 1.396s` / `OK`. All three ran: `test_the_LEDGER_tells_the_truth`, `…every_planted_lie_is_refused_by_name` and `…the_honest_fixture_is_clean`. There were no failures, and no database or container was needed. Afterwards W's status, ignored files included and read with `--no-optional-locks`, printed nothing.
- **The scratch copy.** I made `copyA` with `rsync`, excluding the walled paths; it ran green as a control (`Ran 3 tests in 1.382s` / `OK`).
- **Sabotage 1: one approved input differs by one byte.** I changed the last byte of `copyA/exchange/LEDGER_OBLIGATION_BASELINE_2026-10-01.json` from `\n` to a space; the length stayed 1552676. Same command in `copyA`: exit 1, `FAILED (failures=1)`, refusal `LED1 BASELINE_MISMATCH [baseline]: Artifact bytes differ from the externally approved input pin.`
- **Sabotage 2: a ledger claim lie.** The input sabotage proves only the loader, so I also tested the validator. I changed one new row's capability cell (`G-A13-contest`, "Let the person" → "Let a person"). Result: `FAILED (failures=1)`, with the only refusal `LED1 ROW_CLAIM_MISMATCH [G-A13-contest]: Actual complete capability cell differs from its approved digest.` The incumbent rules let this lie through; only the new guard refused it.
- **A correction to the brief.** It says "six approved inputs". `APPROVED_INPUTS` names 3 artifacts and 25 sources, 28 entries in all. `item3a.py` found every one MATCH at HEAD and on disk, and `APPROVED_INPUTS == APPROVED-INPUTS-PR312.json` printed `True`.

## 4. The positive caller, qualified without running it
- **The command.** It is `python3 -B -c "from tools import stranger; c = stranger.check_source(); print('check_source OK; files bound:', len(c['files']))"`.
- **What it calls.** `tools/stranger.py::check_source(root=ROOT)`, where `ROOT = Path(__file__).resolve().parents[1]`. It reads `ROOT/tools/stranger_sources.json` and refuses on any of three conditions:
  - `required_ids` differ from `capture.REQUIRED`, which equals the register's six ids in order;
  - the file set differs from the 14 computed names;
  - a file's `capture.digest` differs. `digest` is `hashlib.sha256(data).hexdigest()`. The refusal raises `Refused('source differs from reviewed contract: ' + name)`.
- **Verdict on the command.** It calls the real function on the real register. Nothing is mocked or passed in, and it has no try/except, so a refusal propagates with exit 1. Nothing inverts success. It is not the old negative wrapper.
- **Import resolution.** `tools` has no `__init__.py`, so it is a namespace package, and with `-c` the working directory comes first on the path. No other `tools` package exists on this machine's default path: `find_spec("tools")` printed `None` from outside W, and `PYTHONPATH` is unset.
- **The register agrees with the packet.** `register files == packet register_files: True 14`, `required_ids … True`, `reviewed_base … True`, and the nine new reads are equal: `True`.
- **The fourteen digests at W.** I ran `shasum -a 256` on the working-tree file and on the HEAD blob of each; every one MATCHes on both:
  - `packages/spine/tests/__init__.py:ad311f83b4c98a853cddc637e45f5d6829f63ad687bfeaa342a65e8578e08ee4` MATCH
  - `packages/spine/tests/db_util.py:1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673` MATCH
  - `packages/spine/tests/local_tsa.py:cbcedbba1bcb196a74acf5358ecf7bc3f34a17cdb1011fad6aaa3186db01b457` MATCH
  - `packages/spine/tests/stranger_capture.py:d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14` MATCH
  - `packages/spine/tests/test_capability_ledger.py:dc209f8b0c63df29aed07751069379547cfbcfab5c27872bcd1148f220d38f1c` MATCH
  - `packages/spine/tests/test_journey_1_member_reports.py:65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d` MATCH
  - `packages/spine/tests/test_journey_2_operator_accepts.py:d9a7c75e87c6287c6db87180834c1ffcb448ee3c184b90107fdfe4cc6c1e393f` MATCH
  - `packages/spine/tests/test_journey_3_recipient_guided.py:6a16e7bf691cbac6b291f421f005abd085a5b1a404a487c6865d25d49f2285e5` MATCH
  - `packages/spine/tests/test_journey_4_maintainer_recovers.py:0856af7b33f126748034faedc25d8a3c5ceef50caec8fb3aba4dbb4ef5ba6618` MATCH
  - `packages/spine/tests/test_journey_5_verifier_establishes.py:f81a6049022ac2bb856fdc4463b5b7fabb2b137530fbce0ec67f9f977a96057c` MATCH
  - `packages/spine/tests/test_living_loop.py:2ad86c75ef65a5f532ffae6f2048d94db50995065f0487724a2ab7e0c541c8d6` MATCH
  - `packages/spine/tests/test_third_party_verifier.py:823143676d9b60593d9012948f98d7e8912676b9a8b1fb76faf46a8c05ca8e4a` MATCH
  - `tools/stranger.py:e5bb2bbf80e15a9193f4da662a3b4f19de5abe3da1cf65395f581f2460cebae5` MATCH
  - `verifier/verify_libration_export.py:8efda8b728381e0602aee9b0dbe945efe72a585383ced30d453ef57af5d5f049` MATCH

## 5. check_source attacked in the scratch copy
- I changed the last byte of `copyA/packages/spine/tests/test_capability_ledger.py` from `\n` to a space; the length stayed 71911, and `cmp` reported `differ: char 71911, line 1290`.
- I ran the caller's exact command with `env -C copyA`: exit 1. The verbatim exception line: `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_capability_ledger.py`. The traceback shows `copyA/tools/stranger.py` line 149 was the code that ran.
- I restored the copy (`cmp` exit 0), confirmed the whole copy equal to W apart from the walled exclusions and `.git`, then deleted it.

## 6. Outgoing-payload disclosure over the 25 files at HEAD
- **Method.**
  - I copied main's `packages/spine/pii.py` to scratch with `git show a2eed0dfb:`; its sha256 is `a7a18a8f…`. I imported it there and applied EMAIL with `registered_email`, PHONE with `ALLOWED_PHONE`, DIALLING_URI and FICTIONAL_LOCAL_PHONE line by line. I also applied door 4841's classes:
    - absolute paths: `/Users/`, `/home/`, `/private/`, `/var/folders`, `/tmp/`, `/Library`, `/usr`, `/opt`, `/etc`;
    - tilde paths, local-layout tokens, hostnames, IPv4;
    - credential shapes and key-variable names;
    - hold-close names and walled-path names;
    - the marks ⌁ and ⚑;
    - tool-call ids, `/root` labels, UUIDs, inode or PID words;
    - the account word.
  - Only path:line:CLASS was printed.
  - **The 10.4 MB `LEDGER_SOURCE_MAP_2026-10-01.md` is HTML numeric entities on 20,213 of its 20,217 lines.** A plain byte scan sees nothing in it. I therefore scanned again after `html.unescape`, and again after decoding the `\u` escapes on 715 lines of each JSON (`scan2.py`).
  - I searched separately for person-name words (`names.py`): `total keys: 0`.
  - I read by eye the headers of the two JSONs (`base_commit a2eed0df…`, `baseline_version 7`, `change_log…`) and the decoded header and tail of the view (a JSON-pointer/type/value table).
- **Result.**
  - 0 hits: EMAIL (fictional or not), PHONE (fictional or not), FICTIONAL_LOCAL_PHONE, `/Users/` or `/home/`, account word, hostname, IPv4, hold-close name, ⌁ or ⚑, call id, UUID, key-variable name. The same holds in the decoded view and the decoded JSON strings.
  - Every hit, with its class and why it passes:
    - `exchange/CAPABILITY_LEDGER.md:228,240:DIALLING_URI`: the scheme words "SMS:" and `sms::`, no digits; the lines are already on main.
    - `exchange/CHECKER_CHANGES.md:562:DIALLING_URI`, `:294:INODE_DEV_PID`: main's existing lines.
    - `exchange/CHECKER_CHANGES.md:736:ROOT_LABEL`: three `/root/<name>` actor labels (door 4841's label class).
    - `exchange/CHECKER_CHANGES.md:740:INODE_DEV_PID`: the prose "preserved inode/owner/group/mode", plus handles and private-event digests, no content.
    - `exchange/LEDGER_OBLIGATION_BASELINE_2026-10-01.json:4651,4672,5044,5065,8723,8774,9793,9830:DIALLING_URI` and `exchange/LEDGER_SOURCE_MAP_2026-10-01.json:4652,4673,5045,5066,8724,8775,9794,9831:DIALLING_URI`: "SMS:" and `tel:` scheme words.
    - The baseline JSON `:9278`, map JSON `:9279` and view `.md:7177`, all `CREDENTIAL_SHAPE`: false positives. The match is `sk-` inside "task-born-outside-the-clock-class".
    - `exchange/LEDGER_SOURCE_MAP_2026-10-01.md:3689,3705,3982,3998,6740,6782,7572,7600:DIALLING_URI` (decoded): scheme words.
    - `…/PROGRAM-PHASE-1.md:13,14:TILDE_PATH` and `:1,13,14:LOCAL_LAYOUT`: home-relative Codex and Claude worktree layouts that name no account; line 1 says the account name is written as `~`/`<user>`. Door 4841 counted the same layouts already public on main.
    - `…/PROGRAM-PHASE-1.md:1038:ABS_PRIVATE_PATH`: the bare system temporary directory, inside a slip disclosure.
    - `…/PROGRAM-PHASE-1.md:962:WALLED_PATH_NAME`: an exclusion list.
    - `…/SETTLE-4834-ledger-and-activation.md:276:DIALLING_URI`: "No `tel:` line".
    - `…/SETTLE-4834-ledger-and-activation.md:360:TILDE_PATH`: `~/.claude` settings.
    - `…/SETTLE-4834-ledger-and-activation.md:491:WALLED_PATH_NAME`: a wall-slip disclosure that names the two lanes; "no walled name or line was printed or used".
    - `…/snapshots/OLD_BRIEF-DERIVED.md:15:ABS_PRIVATE_PATH`: the restriction words "vault/private/secret".
    - `…/snapshots/CHECKER.py:795,938,954` and `packages/spine/tests/test_capability_ledger.py:795,938,954`: main's self-check fixtures (`sms::`, `/etc/hosts`, `exchange/founder-lane/notes.md`).
    - `tools/ledger_disposition.py:760:INODE_DEV_PID`: `st_ino` in code.
  - **None of these hits blocks publication.**

## 7. The four facts the landing message will claim
- **(a) The 25 rows**, as path, bytes, sha256, measured at HEAD:
  - exchange/CAPABILITY_LEDGER.md 166807 9d3ae04b592f5dcfb60f5dae6861ce92931c375f4f378ff2ba0174d67c5c6e4d
  - exchange/CAPABILITY_LEDGER_IDS.txt 4117 2e2e13b38f3596324ccc04a9ede6ebec6bee57050e89d1b452deef4c84031644
  - exchange/LEDGER_OBLIGATION_BASELINE_2026-10-01.json 1552676 caaff3c116bd2cc64d829054dfa95b6bd43913a63d49a0256b92e49f95bab7c2
  - exchange/LEDGER_SOURCE_MAP_2026-10-01.json 1552680 d4ca3fdaca145f6fef13b98e39c512d01688fdbf8db49e271bc985acb03fa03c
  - exchange/LEDGER_SOURCE_MAP_2026-10-01.md 10408392 154662e63e58c88a5b3d7c8719f05e9b1d45fd62de682251512c347c3144fb7a
  - exchange/SETTLE-4836-DISPOSITION-2026-10-01.md 12958 65fc468aeb5341ac12a768c99f016e3d6bc0dea2c323d07e1c77bf3fa15e2840
  - exchange/SETTLEMENT-2026-10-01-DECISIONS-DRAFT.md 30206 2278dd10018e6691787e3c30c8859dbf13f4d29547267d8540a78383e992ae95
  - exchange/session-prepared-2026-09-25/briefs/CODEX-LED1-NEW-CONTRACT-CURE-2026-10-05.md 5951 5e24e3367e8544056d041e62b2ab621ff1eb8bf4da2a69a3263e7236ec95991b
  - exchange/session-prepared-2026-09-25/doors/CODEX-LED1-ERRATUM-INDEPENDENT-RECHECK-2026-10-02.md 15576 ed49901d39fd43daabfb38fd6093065491cb94272d0420b7352d25c8e0aa246c
  - exchange/session-prepared-2026-09-25/investigations/CODEX-LED1-NEW-CONTRACT-CURE-2026-10-05.md 34765 b0fe0b7695129c57bc88f03d7670d182846c65134d32786e777f82e85099e143
  - exchange/session-prepared-2026-09-25/investigations/CODEX-LED1-PLAN-2026-10-01.md 63265 1efd5f146e474c0ec016d6e6512756f2e9be13652f2d6306d1395eda6fb6d1bf
  - exchange/session-prepared-2026-09-25/investigations/roadmap-after-cut-c-INV-4681/PROGRAM-PHASE-1.md 63765 5c6cc99843030ff5d1174fe1260fa6f23b8949e29c5c4d2a13175e4ae9024637
  - exchange/session-prepared-2026-09-25/investigations/settle-2026-10-01/SETTLE-4834-ledger-and-activation.md 74342 d3e3b1ed34b8baef538b252acf054ef91f5098a4ac2034e66c6cc5e6f98d9631
  - exchange/session-prepared-2026-09-25/source/led1-normal-integration-stage-2026-10-05/snapshots/CHECKER.py 70890 ae3e9fed63a07074aecd993f67c5ad3b84592e87a700b8fe684d1a3f5f44fe31
  - exchange/session-prepared-2026-09-25/source/led1-normal-integration-stage-2026-10-05/snapshots/ERRATUM-DERIVED.md 58386 7c04984733871772bcf18f05d32d3f653feb22e8336527b81eb4c6657420fb40
  - exchange/session-prepared-2026-09-25/source/led1-normal-integration-stage-2026-10-05/snapshots/IDS.txt 2112 0fa18bf4680dd1e554859f8f86e37f6af590b829b9b6ef64d4b9feeda48a2c5b
  - exchange/session-prepared-2026-09-25/source/led1-normal-integration-stage-2026-10-05/snapshots/LEDGER.md 125260 e8deb960ce026f768eba6a7a57675486cac864728947890a5c9f77dfe07bac9a
  - exchange/session-prepared-2026-09-25/source/led1-normal-integration-stage-2026-10-05/snapshots/OLD_BRIEF-DERIVED.md 4035 564c6a7a81dfab5f4c37a86d1a99602ae3a2a770e99bdef573ec9c6e3f632e2f
  - exchange/session-prepared-2026-09-25/source/led1-operational-data-2026-10-05/Q61-OPERATIVE-SOURCE.md 27089 016be7dcde4a061d5dfe612edbca2663c6899819e735ea7bc3c3e9a923296307
  - packages/spine/tests/test_capability_ledger.py 71911 dc209f8b0c63df29aed07751069379547cfbcfab5c27872bcd1148f220d38f1c
  - tools/ledger_disposition.py 53455 3e62511b7debecd31a0d41acfe7c22406ac6b506f9c7761a5daf8a2c2d8e434c
  - exchange/session-prepared-2026-09-25/doors/CODEX-LED1-ROOT-INPUT-PR312-APPROVAL-2026-10-06.json 5961 583782f3944495eb721bd35a53d9735fedc813287a98d8ee08a0398114feacd8
  - exchange/session-prepared-2026-09-25/source/led1-normal-data-binding-2026-10-06/APPROVED-INPUTS-PR312.json 7086 f49bc8929e0a3627b7fca05266d3580c5dce1aeb444d5e7e148651dcb8713a48
  - tools/stranger_sources.json 2603 288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3
  - exchange/CHECKER_CHANGES.md 192237 fcb39049a5e60c4479abeed87fff2377e6f6e9c3894ccaa80050556c72942cb9
- **(b) Commit and tree.** Commit `73280ee01b5bd9be2d0af9a5387afb13b1c7ef6e`, tree `a5ce8029986d97ae88661ec1906ea49b35995e99`, parent `a2eed0dfb42a3416b5ef437168285d245d555c81`.
- **(c) The module result** on W: `Ran 3 tests in 1.396s` / `OK`, exit 0. This is one module run on the build machine, not the gate.
- **(d) The fourteen register digests**: the list in item 4.

## BLOCKING

**None.**

## Advisory

- **A1. The register entry does not yet meet ruling 64(c), so it must be completed before merge.**
  - Ruling 64(c) asks for "an entry … naming the landing, its basis, the three doors by report path, and the revert path". The new entry gives only the basis.
  - It names no landing; its heading says "landing pending".
  - Its doors are T-local preparation reports that are absent from this tree (0 paths). They are not this landing's ordinary, bypass and third-vantage doors.
  - It gives no revert command. It offers only a T-local inverse diff and "No automatic rollback is authorized".
  - Its founder-digest sentence, "not yet committed or remotely backed up", stops being true once the entry is committed. Under append-only law it needs a dated correction.
  - The packet's `subsequent_records` provides exactly this completion append in the same file, under separate source, postimage and inverse review. A records door should refuse a merge that lacks it.
  - Clause 7 also requires ruling 123's written NO from a bypass door, and ruling 64's third vantage. Neither is this door.
- **A2. After this lands, routine record edits on main turn the gate red.** The gate is pinned to the exact bytes of 11 main files, and every run reads all of them.
  - `reads.py` measured that every one of the 25 approved sources is read on every run.
  - In the scratch copy, appending one line to `exchange/PRESUMED_RULINGS.md` turned the module red with `LED1 SOURCE_FORBIDDEN [PRESUMED]: Approved reader refused this source request.`
  - Commits on main since 2026-09-11 that touched these files: `PRESUMED_RULINGS.md` 9 (last 2026-10-05), `verifier/EXPORT_FORMAT.md` 14, `ARCHITECTURE.md` 4, `RULINGS_2026-09-30.md` 3.
  - So once LED is on main, any landing that touches those 11 files, or the ledger, must re-pin `APPROVED_INPUTS` in `tools/ledger_disposition.py` in the same landing. That is a `tools/` instrument change under ruling 64. Without the re-pin the landing goes red.
  - Order the work accordingly. LED should merge before any landing that touches them, and clause 1 forbids substituting a later main anyway.
  - The check fails closed, and the packet lists these files as `unchanged_main_dependencies`. That is why this is advisory and not blocking. The packet text I read never spells out this operational cost.
- **A3. Two stale comments sit in the founder-selected bytes.**
  - In `test_capability_ledger.py`, the `IDS` comment still says "the pinned 212 as the table stood at 7bd83e50" and "the pin freezes the 212 ids of 7bd83e50", but `IDS_PINNED` is now 320.
  - In `tools/ledger_disposition.py`, the comment above `APPROVED_INPUTS` says "Deliberately unbound … None always refuses", but it is now bound.
  - They can only be cured by a later reviewed delta under clause 8.
- **A4. Two of the new files are opaque to the repository's own person-data scanners.**
  - The view `.md` is HTML numeric entities on 20,213 of its 20,217 lines.
  - Each JSON has 715 lines with `\u` escapes, and pii.py itself says JSON-escaped text is "NOT CHECKED".
  - My decoded scan is clean today. Any regeneration of these files needs a decoded scan before publication.
- **A5. No test in the tree, apart from the real ledger, exercises the validator's refusal paths.**
  - The self-check plants no disposition lie, and only `test_capability_ledger.py` references `validate_disposition`. I found this with `git grep`, walls excluded.
  - So a sabotage that makes `validate_disposition` return `[]` would stay green. That is reasoned from the code; I did not run it.
  - I showed separately that the validator does bite: the `ROW_CLAIM_MISMATCH [G-A13-contest]` result in item 3.
  - Under the testing doctrine, a named witness is owed if a written failure mode needs one.
- **A6. Running the positive caller.**
  - It qualifies.
  - Run it from W's root, and record `pwd` and `python3 --version` with the capture. The working directory decides which `tools` is imported (a namespace package).
  - A refusal's traceback prints absolute paths that name the account (shown in item 5 with scratch paths). Keep the capture private, out of the public pull request.
- **A7. The brief said "six" approved inputs.** `APPROVED_INPUTS` has 3 artifacts and 25 sources, all of which match.
- **A8. The commit message points at two records that are not yet public.**
  - It cites the packet path and `exchange/FOUNDER-RELEASES-…json`. Neither is in the commit nor on main.
  - They resolve only after door 4841's closeout-records landing, so land that first, or say in the landing message where they can be retrieved.
  - The landing message must also add `Landing-Basis:` in the final trailer paragraph (§4.9).
- **A9. Slips of my own, neither of which changed content.**
  - My first two `git status` calls on W ran without `--no-optional-locks`, so git may have refreshed the index's stat cache. HEAD and porcelain were unchanged.
  - One zsh loop used `path` as a variable, which clobbered `PATH`. The commands failed, and the corrected loop is the one reported.

## Could not verify
- **Whether the founder selected Q93's first option.** The only evidence is Codex root's account in the release file ("Accountable root conveyed the founder's actual selections…"), as door 4841 also found.
- **The landing's other doors and duties.** The bypass door, the third vantage and ruling 123's written NO are not this door.
- **The gate.** I did not run the full oracle, CI, the web tests, `test_fictional_register`, `archmap --check` or the database-backed tests on the composed tree; the brief forbids or does not name them. Item 3 is one module, not the gate. As a static note, `ARCHITECTURE_MAP.md` names only the unchanged test file, and `tools/` is outside archmap's `WALK`.
- **The positive call on W.** By the brief, I did not run it. Every input it checks matches, so it can fail now only on an I/O or environment error.
- **Names and paraphrase.** Names in the 10 MB view and the JSONs cannot be checked by machine beyond the words I searched, and neither can paraphrase of held-close material. No vault names appear, and every quoted source is a file in the tree.
- **DataW.** I did not check that DataW still holds the two working-tree rows. The T-local door reports cited in the register entry are not in the tree, and I did not read them.

SAFE
