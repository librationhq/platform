*Saved verbatim from the report of maker 8329 on GATE-PIN-ONLY; nothing below this line is added or removed.*

#8329 — MAKER: GATE-PIN-ONLY, the cure of its declared basis

## Status

COMPLETE. Both rulings admit this unit's weakening as the doors measured it (item 1), so this is not a STOP. One commit on the branch changes the manifest alone. The other four paths are blob-equal to 730d0061c (item 6). Nothing is pushed. Started 2026-11-15T04:02:04Z (W/8329/STARTED, the brief's one-liner).

## Main and the local date

Preconditions (`ev/preconditions.txt`):
    Sun Nov 15 04:02:14 UTC 2026
    Sun Nov 15 09:32:14 IST 2026
    456ae179f1e97f7de9f1ad33caa5163cf534600924a2258666b89041d69a5318  BRIEF.md
    8b04398b357a93e3bead153b730c543d35a0e0cc	refs/heads/claude/db-apply-readiness-8322
    730d0061c542b0d853700ed0eb535c859b2a6451	refs/heads/claude/gate-pin-only-recut-8318
    e9eee22d2a44c7cef8db76889c4289c8a7343968	refs/heads/main
    rc=0
    rc=0
    GATE-ACTIVE absent
    DRAIN absent
    NO-NEW-WORKERS absent
    HOLD-READERS-6319 absent

The open pull requests list printed nothing. The local date of every dry is 2026-11-15.

## Head and commits

Branch `claude/gate-pin-only-recut-8318` in my clone, on top of 730d0061c, not rebased and with no merge of main. The one new commit:
- `be6ed1ae2ae1c113ac7e97e8414a23ca6906d210`: gate-pin-only: the basis states the ruling's own condition, what its door found and the ruling under which the local run is left to CI; the record names the later reports

It was proved first on a scratch commit (`refs/scratch/c5`): scratch tree `accb5db8ec5cf657703c46caf60b944f404aa4e8`, equal to the branch tree. Clone porcelain 0.

## 1. The rulings

The brief's walls forbid this report to copy a ruling's lines (ruling 241), so I cite each passage by file and line on main e9eee22d2 and give its sense in my words.
- Ruling 64 (`exchange/RULINGS_2026-09-24.md:78`, its "Amends or narrows" paragraph at :101-114). An instrument change lands by the hand where four conditions hold. One is ruling 27's floor. Another is a third door, of a vantage different from the first two, whose written charge (:105-106) is to enumerate every check before and after and say whether any weakens or gains a bypass, and whose verdict is one word. The others are a register entry with the revert path, and the founder's after-the-fact digest. It narrows the earlier reservation of any change weakening or replacing a safeguard (:112) the same way. It does not make "no check weakened" a condition.
- Ruling 330 (`exchange/RULINGS_2026-11-10.md:56`, the option at :62, full text `exchange/DIALOG_2026-11-10.md:314-392`). The founder chose CI on the pull request as the gate of record. The local full gate and the bridge are retired, and a short local pre-flight comes before the pull request (:331, :338). The explanation names a risk (:350-352): CI's own files become the one place the gate can be weakened, so a change to them needs a checker's reading, enforced in the repository.
- Root's ruling of 2026-11-12 11:19 IST (W/STREAMS/DECISIONS.md:1515 and :1525), a lead only. It holds that the local leg for a workflow-moving landing is a remnant of root's own safety exception, and that narrowing it by proof under a bypass door, a register entry and a revert path is an instrument change under ruling 64.

What a reader of main may conclude about this unit:
- From ruling 64: the hand may land a change that weakens a check, provided the third-vantage door enumerated the checks and gave its verdict, and the register, the revert path and the digest follow. Door 8227's report (in the lane) says ruling 64(b) YES, with one check weakened by design and none bypassed.
- From ruling 330: the local run this unit gives up for its one class is a run CI's shard jobs make on the pull request's exact head, which is the founder's chosen gate.
- Not concluded: whether the repository enforces a checker's reading of every change to CI's own files (330's risk line). This unit does not claim it, and the basis sentence does not either. I put it to the signing door.

## 2. The sweep

Every added line of the unit (`ev/added-lines.txt`) was searched for weaken, bypass, no check, ruling 64, safeguard, unchanged, "as before", "gives up" and defend:
- `tools/landing/manifests/gate-pin-only.toml:29` (`[basis].statement`) states ruling 64's condition as "found no check weakened". FALSE: the ruling's words differ (item 1), and its door found one check weakened. Cured (item 3).
- `exchange/CHECKER_CHANGES.md:3895` ("What the rule gives up"): TRUE as it stands. It names the weakening.
- `exchange/CHECKER_CHANGES.md:3896` ("What it does not defend against…"): TRUE as it stands.
- `exchange/CHECKER_CHANGES.md:3891` (heading, rulings 64, 278 and 286): it states no condition, so TRUE as it stands. It does not name ruling 330. The basis and the law list now do.
- The manifest's `what_it_does_not_do` ("the poll, the check-run names it reads … read as before"): TRUE. It concerns what the unit leaves unchanged.
- The `[[basis.cites]]` row for ruling 330 (`what`): true but vague. Narrowed to name the founder's choice (item 3).
- The catalogue rows the unit changes and the comments and docstrings it adds to `gate.py` and the test module: none says or implies that no check is weakened, and none states ruling 64.

The CI door's advisories A1, A2, A3 and A5 are not this false condition and are not cured here. A6 (the first signing reading, 8319, neither saved nor named) is record completeness, and item 5 names it.

## 3. The cure

The new `[basis].statement` (manifest line 29) is in For root. `ruling = 64`, its date and its cite are kept. I followed main's precedent for a second founder ruling: every manifest on main names a further ruling by a `[[basis.cites]]` row and in `[unit].rulings` (for example `k1-native-refusal.toml`'s "64 16 241" and `landing-followup-2.toml`), never in `ruling`. The engine's field rule refuses a run of two or more digits in `statement`, so the sentence names ruling 330 by its words, and its number stands in the cite row and the law list. I did not use the engine's `[basis].under` field: no manifest on main uses it, and ruling 330 is not a delegation. The `[[basis.cites]]` row for ruling 330 was already present: line 56, opening `## 330 · `. Its `what` now names the founder's choice. `[unit].rulings` became "64 278 286 330". Every cite row checked against main e9eee22d2 by the engine's own `check` (exit 0, item 8), which tests each line's heading marker and rule 36.

The manifest diff against 730d0061c is 8 lines added and 4 removed (`ev/nothing-else.txt`): `rulings`, `statement`, the ruling-330 cite's `what`, `final_maker`, one lane row and three not-carried rows.

## 4. What the engine prints

On the interim dry (i), main's engine, stand-in of main e9eee22d2 (`ev/engine-prints.txt`, from `dries/interim/interimE-i-main-out/`):
    message bytes (wc -c): 13221
    subject: (rulings 64 278 286 330)
    git interpret-trailers --parse:
    Landing-Basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): the hand may land a change to one of its own instruments when, among the other conditions the ruling sets, a door of a vantage different from the first two, charged to enumerate every check before and after and to say whether any weakens or gains a bypass, has given its one-word verdict, the change is entered in the register of checker changes with its revert path, and the founder sees it afterwards in his digest; for this unit that door found one check weakened by design for one class only, the gate's local run of the spine-statespec leg for a landing whose only change under .github/ is a workflow file whose whole change pin_only admits as declared pins and that moves none of the files that define what the shard jobs or the delegated oracle run, which is left to CI's shard jobs under the unchanged poll, and found no other check weakened and none bypassed; the founder's choice that CI on the pull request is the gate, in place of the local full gate, is the ruling under which that run is left to CI · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door __SIGNING_AGENT__'s report, `__SIGNING_NAME__`, SAFE, in this commit; and the basis declared here
    Claude-Session: https://claude.ai/code/session_01BemyGLTurcBMVsMK6kagpj
    Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
    law list lines naming ruling 330:
    - ruling 330, the founder's choice that CI on the pull request is the gate, under which this unit leaves one local run to CI (exchange/RULINGS_2026-11-10.md:56);
    log entry basis lines:
    6:Its basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): the hand may land a change to one of its own instruments when, among the other conditions the ruling sets, a door of a vantage different from the first two, charged to enumerate every check before and after and to say whether any weakens or gains a bypass, has given its one-word verdict, the change is entered in the register of checker changes with its revert path, and the founder sees it afterwards in his digest; for this unit that door found one check weakened by design for one class only, the gate's local run of the spine-statespec leg for a landing whose only change under .github/ is a workflow file whose whole change pin_only admits as declared pins and that moves none of the files that define what the shard jobs or the delegated oracle run, which is left to CI's shard jobs under the unchanged poll, and found no other check weakened and none bypassed; the founder's choice that CI on the pull request is the gate, in place of the local full gate, is the ruling under which that run is left to CI · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door __SIGNING_AGENT__'s report, `__SIGNING_NAME__`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `__SIGNING_NAME__`, the checker the Landing-Basis rests on; the final maker's, `M-GATE-PIN-ONLY-basis-8329-report.md`, the claim that door read; and a generated README.md in evidence/doors/gate-pin-only-2026-11-15/ and in evidence/makers/gate-pin-only-2026-11-15/. The records lane (ruling 279) carries 6 reports, 4 door and 2 maker or investigator, of the 10 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 6 files (4 door, 2 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 3 carried records had the account's home directory written as `<HOME>` at carry (8 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `INV-GATE-PIN-ONLY-8197.md`, `M-GATE-PIN-ONLY-recut-8318-report.md`, `DOOR-GATE-PIN-ONLY-banner-r2-8325.md` and `DOOR-CI-418-libration-door.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); no carried report ends REFUSED.

The trailer parse lists exactly the three trailers. The law list names ruling 330 with its line.

## 5. The record of the refusal

- (a) I fetched the review myself: `gh api repos/librationhq/platform/pulls/418/reviews` (libration-door[bot], CHANGES_REQUESTED, on 82cca97c5, last line `RECORDS REFUSED`). Its body equals root's copy less one trailing newline (`ev/pr418-review-body.txt`; root's file has one more empty line). Saved as `DOOR-CI-418-libration-door.md` in main's precedent form (`carry.door_of` names it "the CI door"; header as `DOOR-CI-343`). The save equals header plus the fetched body by bytes. It is named by path in `not_carried`, in the form `gs1-em2.toml` uses for `DOOR-CI-367`: the screen classes runs in it as new at the unit's base.
- (b) `DOOR-GATE-PIN-ONLY-banner-r2-8325.md` (REC; equal to header plus W/8325/FINAL.md by bytes): `not_carried` by the lane test. I also saved the first signing reading, `DOOR-GATE-PIN-ONLY-banner-8319.md` (header plus W/8319/FINAL.md): `lane` by the lane test.
- (c) `final_maker` names `M-GATE-PIN-ONLY-basis-8329-report.md` with `sha256 = "at-dry"`. The brief expected `M-GATE-PIN-ONLY-recut-8318-report.md` to move to the lane. The lane test at the unit's base places it under `not_carried` (screen NEW), so it stands there with the precedents' reason. This is a deviation from the brief's expectation, made by the program's verdict.

The lane test (my copy of 8318's, main e9eee22d2's engine, the screen copy with reference 1afecee3e; `ev/lane.txt`):
    M-GATE-PIN-ONLY-recut-8318-report.md | bytes 50178 | sha256 f1013a46ef1e9ed1c183fcfa8fec5dba8dc527264e4facd5cab4d97566fc13da| screen rc 0 ["FAILING HITS: 38 | by class: {'NEW': 3, 'PRIOR': 35} | T1 0 T2 38 | messages 0"] | NEW 3 | guard passes | home 0 | tilde 0 | tmp 0 | placed not_carried
    rc=0
    DOOR-GATE-PIN-ONLY-banner-r2-8325.md | bytes 41321 | sha256 fe4bcf799fba3e35134a5c8309ab91c23f470accaae04cd72cc67e083229c6f3| screen rc 0 ["FAILING HITS: 8 | by class: {'NEW': 1, 'PRIOR': 7} | T1 0 T2 8 | messages 0"] | NEW 1 | guard passes | home 0 | tilde 0 | tmp 0 | placed not_carried
    rc=0
    DOOR-GATE-PIN-ONLY-banner-8319.md | bytes 49714 | sha256 02b39b08df4f1f9b5247a593b727b99ecf7edc507974f550ef0df8b93c577fd8| screen rc 0 ["FAILING HITS: 10 | by class: {'PRIOR': 10} | T1 0 T2 10 | messages 0"] | NEW 0 | guard passes | home 0 | tilde 0 | tmp 0 | placed lane
    rc=0
    DOOR-CI-418-libration-door.md | bytes 16802 | sha256 51adbef87f4c09c9a5c75f0f6e0915b581a5af6f925dbd89d7c6d31373a19fd8| screen rc 0 ["FAILING HITS: 10 | by class: {'NEW': 2, 'PRIOR': 8} | T1 0 T2 10 | messages 0"] | NEW 2 | guard passes | home 0 | tilde 0 | tmp 0 | placed not_carried
    rc=0

W/8329/saves/ holds the saves the manifest names that REC does not hold: `DOOR-CI-418-libration-door.md`, `DOOR-GATE-PIN-ONLY-banner-8319.md` and, after this file's last byte, `M-GATE-PIN-ONLY-basis-8329-report.md`. Every other save the manifest names is in REC, byte-equal to the W/8318/saves copies.

## 6. Nothing else moved

    git diff --stat 730d0061c head:
     tools/landing/manifests/gate-pin-only.toml | 12 ++++++++----
     1 file changed, 8 insertions(+), 4 deletions(-)
    tools/landing/gate.py: 730d0061c c232035836ecdea33cd7a0656ae6c45d26c1b019 | head c232035836ecdea33cd7a0656ae6c45d26c1b019
    packages/spine/tests/test_landing_engine.py: 730d0061c 5cab5f2f8c6034b86e7df6fb2566d7cbda13b66d | head 5cab5f2f8c6034b86e7df6fb2566d7cbda13b66d
    tools/landing/CATALOGUE_MAP.md: 730d0061c 2942cb887b203c9c247a179010161ae5a5bebe59 | head 2942cb887b203c9c247a179010161ae5a5bebe59
    exchange/CHECKER_CHANGES.md: 730d0061c fb1eae9b85367130fe1f8b8d92243c104d8b5b48 | head fb1eae9b85367130fe1f8b8d92243c104d8b5b48
    tools/landing/manifests/gate-pin-only.toml: 730d0061c aaf685bb80b9f7434c674cd1eaf17a446b6bb9d9 | head 63d0e595dcf87fa2fb4593166c7659d4407c84c7

`gate.py` and the engine's test module are blob-equal to 730d0061c, so no code text changed, and the witnesses and the module were not run again (the brief's rule).

## 7. Screens and scans

- The screen in range mode from 730d0061c: `FAILING HITS: 2 | by class: {'PRIOR': 2}`, exit 0.
- The screen in range mode from main e9eee22d2: `FAILING HITS: 11 | by class: {'BRANCH-MESSAGE': 1, 'NEW': 1, 'PRIOR': 9}`, exit 0. The NEW row is `tools/landing/manifests/gate-pin-only.toml:58`, len 13 (`door_tag`, unchanged). The BRANCH-MESSAGE row is message 2, len 28.
- The screen over the manifest (`--textfile`, reference e9eee22d2): `FAILING HITS: 6 | by class: {'NEW': 2, 'PRIOR': 4}`. The NEW rows are line 7 (len 13, `id`) and line 58 (len 13, `door_tag`). The new statement, line 29, gives two PRIOR rows (len 38 and 24).
- The screen over the commit message: `FAILING HITS: 0`.
- push_scan from 730d0061c: walled paths 0; one address, the message's `Co-Authored-By`. From e9eee22d2: walled paths 0; four addresses, one per message, each the trailer.
- wall_paths: 0 of 1 changed paths; 0 of 313 from main. Control-character paths: 0.
- person_terms, range mode: NEW 0 from both. `--file` over the two new saves: NEW 0. Over this file and my save: in COMPLETION.json.

## 8. Two dries

Interim, over an interim save, main's and the head's engines, stand-in origins, stand-in hand = REC byte copy plus my saves:
- (i) Stand-in of main e9eee22d2: `PACKAGE c019e32983e49742`.
    save M-GATE-PIN-ONLY-basis-8329-report.md: 258 bytes
    stand-in i: main e9eee22d2a44c7cef8db76889c4289c8a7343968
    stand-in ii: main ef941412194b4493043ad22a9f937813cb2e6daa
    stand-in ii land commit, push_scan.py: exit 0 | push set e9eee22d2..ef9414121: 4 objects {'commit': 1, 'tree': 2, 'blob': 1}; commits 1 | walled paths: 0 | hits by class: none
    stand-in ii land commit, wall_paths.py: exit 0 | wall paths: 0 of 1 changed paths; control-character paths: 0
    stand-in i engine main check: exit 0 | CHECK: every pre-merge refusal passed for GATE-PIN-ONLY on main at e9eee22d2; register entry 66 is next; nothing written
    stand-in i engine main dry: exit 0 | DRY RUN — nothing written in <clone>. …
      guard i main: rc 0 | <S>/out-i-main guard passed over 10 texts 
      clone i porcelain after: 0
    stand-in i engine head check: exit 0 | CHECK: every pre-merge refusal passed for GATE-PIN-ONLY on main at e9eee22d2; register entry 66 is next; nothing written
    stand-in i engine head dry: exit 0 | DRY RUN — nothing written in <clone>. …
      guard i head: rc 0 | <S>/out-i-head guard passed over 10 texts 
      clone i porcelain after: 0
    END 2026-11-15T04:12:22Z worst 0
- (ii) Stand-in of main with DB-APPLY-READINESS-RACE landed (`scripts/standin_main.py`). This is one single-parent `land:` commit on e9eee22d2: the merge with `claude/db-apply-readiness-8322` at 8b04398b3, its register entry appended and numbered as `register-append` does (`ev/standin-db.txt`). The unit's entry is 67 there: `PACKAGE 534d160a446c8716`.
    save M-GATE-PIN-ONLY-basis-8329-report.md: 258 bytes
    stand-in i: main cb52f75850f414d7a6f11f51d23c6e9070b084c2
    stand-in ii: main 4f8fb72310148dac5c3fb086a34995cdd06c25c5
    stand-in ii land commit, push_scan.py: exit 0 | push set cb52f7585..4f8fb7231: 4 objects {'commit': 1, 'tree': 2, 'blob': 1}; commits 1 | walled paths: 0 | hits by class: none
    stand-in ii land commit, wall_paths.py: exit 0 | wall paths: 0 of 1 changed paths; control-character paths: 0
    stand-in i engine main check: exit 0 | CHECK: every pre-merge refusal passed for GATE-PIN-ONLY on main at cb52f7585; register entry 67 is next; nothing written
    stand-in i engine main dry: exit 0 | DRY RUN — nothing written in <clone>. …
      guard i main: rc 0 | <S>/out-i-main guard passed over 10 texts 
      clone i porcelain after: 0
    stand-in i engine head check: exit 0 | CHECK: every pre-merge refusal passed for GATE-PIN-ONLY on main at cb52f7585; register entry 67 is next; nothing written
    stand-in i engine head dry: exit 0 | DRY RUN — nothing written in <clone>. …
      guard i head: rc 0 | <S>/out-i-head guard passed over 10 texts 
      clone i porcelain after: 0
    END 2026-11-15T04:14:22Z worst 0

The final pair, over this report's save, runs after this file's last byte: W/8329/COMPLETION.json (`final_dries`).

## Not established

- Whether the repository enforces a checker's reading of every change to CI's own files (ruling 330's risk line). This was not measured.
- The CI records door's verdict on the new basis. It reads only the real pull request.
- The register numbers in the final dries are the engine's at that hour.

## Slips

1. One command named `${H}` unbraced before a colon (zsh `:t`), so the first manifest screen read an empty file (0 hits). I re-ran it braced, and the numbers above are from the re-run.

## For root

- Head `be6ed1ae2ae1c113ac7e97e8414a23ca6906d210`: one commit on 730d0061c, the manifest only. The four other paths are blob-equal.
- The new basis sentence, whole:
    statement = "the hand may land a change to one of its own instruments when, among the other conditions the ruling sets, a door of a vantage different from the first two, charged to enumerate every check before and after and to say whether any weakens or gains a bypass, has given its one-word verdict, the change is entered in the register of checker changes with its revert path, and the founder sees it afterwards in his digest; for this unit that door found one check weakened by design for one class only, the gate's local run of the spine-statespec leg for a landing whose only change under .github/ is a workflow file whose whole change pin_only admits as declared pins and that moves none of the files that define what the shard jobs or the delegated oracle run, which is left to CI's shard jobs under the unchanged poll, and found no other check weakened and none bypassed; the founder's choice that CI on the pull request is the gate, in place of the local full gate, is the ruling under which that run is left to CI"
- `[unit].rulings` "64 278 286 330". The ruling-330 cite row is kept at :56, with its `what` sharpened.
- The records: final maker `M-GATE-PIN-ONLY-basis-8329-report.md` (at-dry). Lane: plus `DOOR-GATE-PIN-ONLY-banner-8319.md`. Not carried by the lane test: the 8318 save, 8325's and `DOOR-CI-418-libration-door.md`. The brief expected the 8318 save in the lane; the program placed it not carried.
- Root copies W/8329/saves/ (three files).
- Interim dries exit 0: main e9eee22d2, entry 66, `PACKAGE c019e32983e49742`; with DB-APPLY landed, entry 67, `PACKAGE 534d160a446c8716`. The message is 13,221 bytes, and its trailers parse.
- Ruling 330's risk line (a checker's reading of CI-file changes, enforced) is not claimed. That is for the signing door.
- Scans: walled 0, person terms NEW 0. The screen's NEW rows are the unit id lines only.

COMPLETE
