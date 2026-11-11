*Saved verbatim from the report of maker 8075 on RECORDS-PARTS; nothing below this line is added or removed.*

#8075 — MAKER: records-parts-prep, one commit on `claude/records-parts-8036` over HEAD0 353f3f86b: the manifest's `[records]` table only (five lane rows, the final maker), nineteen saves under W/8075/saves, two dries on main 51288eb0f

Worker 8075, maker, stream L, root 6319. Brief sha256 `69b8dcc2c2cd770625cf8fe2dd8597502541f7901233f2266d19d0a4bf74734c`, equal to the pin my caller gave (`shasum -a 256`, my first command, as my caller ordered; the STARTED write was the next). Started 2026-11-10T08:34:02.359674+00:00 (W/8075/STARTED). Mandatory stop 13:34:02Z. I built none of this unit before this round and judged none of it. `<clone>` is my fresh clone `records-prep-8075/clone` under the worktrees folder; `<S>` is `records-prep-8075/s` beside it; `<SP>` is my scratch folder `<session scratchpad>/8075`. Report bodies were read by the engine and my scripts as bytes, digests, headings and last lines; I read the headings and closing sections of 7299, 7156, 7162 and 7160 and the register entry and catalogue rows the unit added.

## Main, the tip, the commit

- **Main at start:** `git ls-remote https://github.com/librationhq/platform.git refs/heads/main refs/heads/claude/records-parts-8036` at 08:34:46Z: `51288eb0f6697747e0b863a98fdacf76293cf41c refs/heads/main`, `353f3f86b302e7629bd38d4475dabb93056418f1 refs/heads/claude/records-parts-8036` (HEAD0). Main at finish: below and in COMPLETION.json (`main_at_finish`).
- **Base:** `git clone` of origin into `<clone>`, `git fetch origin claude/records-parts-8036`, `git checkout -b claude/records-parts-8036 353f3f86b…`; `git rev-parse HEAD` printed `353f3f86b302e7629bd38d4475dabb93056418f1`, porcelain 0.
- **The commit (NEWHEAD):** `9927b2255afbfd22387d5ce84e2ea5cd94317474`, parent `353f3f86b302e7629bd38d4475dabb93056418f1`, tree `39321b1cd4b2bdb32abbbf3ce837c816ede88b46`. One attempt. Message W/8075/msg/1.txt (one plain line, one empty line, the two trailers); `cmp` of it against the commit's own message (`git cat-file commit HEAD`, header stripped): exit 0.
- **Files** (`git diff --numstat 353f3f86b HEAD`: `6	1	tools/landing/manifests/records-parts.toml`; the file at NEWHEAD: 128 lines, 10,426 bytes, sha256 `cfa1f3951c327cc8`; at HEAD0 `3c779b3294853735`). No other path. No `[[merge.file]]` row added (item 4 found none owed).
- **Pushed:** nothing, to origin or any remote. The stand-in bares under `<S>/dry` borrow `<clone>`'s objects through alternates and hold refs set by `update-ref`.
- **Revert (local, before any landing):** `git -C <clone> reset --hard 353f3f86b302e7629bd38d4475dabb93056418f1` on `claude/records-parts-8036` (local branch only; origin's branch is untouched), or remove `<clone>` whole.

## Item 1, the history (by program)

W/8075/scripts/hist_8075.py reads every W/<n>/BRIEF.md holding `RECORDS-PARTS` or `records-parts`, and calls a brief a report on this unit when its heading's subject opens with `engine-records-parts` or `records-parts`. Run over W (evidence/history.txt, exit 0): `HIST briefs naming the unit 33 | on this unit 22`. The columns: role and vantage from the heading; the branch the heading names; "head named" is the first commit id in the heading (for a door or precheck, the head it read; for a maker, the head it stacked on, or for 8036 the main it replayed onto); STARTED; FINAL.md bytes, sha256 16 hex and last line.

| unit | role | vantage | branch named | head named | STARTED (Z) | FINAL bytes | sha256 16 | last line | a finding |
|---|---|---|---|---|---|---|---|---|---|
| 7255 | maker | - | (built claude/records-parts-7255, bd11608fb) | - | 11-09 07:15:09 | 46005 | b3e681d91bc24ddc | Status: COMPLETE | maker |
| 7263 | precheck | precheck | claude/records-parts-7255 | bd11608fb | 11-09 10:14:53 | 35700 | ed77e612843082d4 | SAFE | none blocking |
| 7267 | door | ordinary | claude/records-parts-7255 | bd11608fb | 11-09 11:15:02 | 39018 | 5cfa0b20837963c4 | SAFE | none blocking |
| 7268 | door | bypass | claude/records-parts-7255 | bd11608fb | 11-09 11:15:02 | 45258 | 2b88b03da9cf8a85 | REFUSED | yes (refused) |
| 7272 | maker | - | (built -7272, cde896e94) | bd11608fb | 11-09 12:06:57 | 44713 | 56d3b1e752b77c19 | COMPLETE | maker |
| 7281 | precheck | precheck | claude/records-parts-7272 | cde896e94 | 11-09 13:56:55 | 47195 | 129ebc2f7b775d65 | SAFE | none blocking |
| 7284 | door | ordinary | claude/records-parts-7272 | cde896e94 | 11-09 14:52:04 | 43313 | ffcac0eedeb7865a | REFUSED | yes (refused) |
| 7285 | door | bypass | claude/records-parts-7272 | cde896e94 | 11-09 14:52:02 | 44727 | 3629a4ced2283aae | SAFE | none blocking |
| 7291 | maker | - | (built -7291, 0b5a503f4) | cde896e94 | 11-09 17:21:33 | 49537 | e6e38fb95bcda2ff | COMPLETE | maker |
| 7299 | precheck | precheck | claude/records-parts-7291 | 0b5a503f4 | 11-09 19:08:55 | 33675 | dab5ca2201ab4ff1 | REFUSED | refused as not run (the drain stopped it); its heading says no defect was found in what ran |
| 8015 | precheck | precheck | claude/records-parts-7291 | 0b5a503f4 | 11-09 21:19:23 | 54343 | b0583428e3ee2bd8 | SAFE | none blocking |
| 8028 | door | ordinary | claude/records-parts-7291 | 0b5a503f4 | 11-10 00:45:21 | 66141 | 5278832df7c54e55 | REFUSED | yes (refused) |
| 8029 | door | bypass | claude/records-parts-7291 | 0b5a503f4 | 11-10 00:45:23 | 65459 | 6600b4175a3cc06f | REFUSED | yes (refused) |
| 8036 | maker | - | (built -8036, 7bf0ff83b) | d8cb12a7d | 11-10 02:10:57 | 54803 | 0b25b0bef74cdce9 | COMPLETE | maker |
| 8051 | door | ordinary | claude/records-parts-8036 | 7bf0ff83b | 11-10 05:07:38 | 56487 | ceb7d2b259f12be2 | REFUSED | yes (refused) |
| 8052 | door | bypass | claude/records-parts-8036 | 7bf0ff83b | 11-10 05:07:44 | 64858 | 3eb757cd75b6133f | SAFE | none blocking |
| 8056 | maker | - | claude/records-parts-8036 (built 353f3f86b) | 7bf0ff83b | 11-10 06:29:58 | 16468 | 9c3ed6950e2c4760 | COMPLETE | maker |
| 8066 | door | ordinary | (353f3f86b) | 353f3f86b | 11-10 07:19:12 | 26695 | ccfbabab189ce58c | SAFE | none blocking |
| 8067 | door | bypass | (353f3f86b) | 353f3f86b | 11-10 07:19:09 | 34622 | 3c23ddd1c9a15ae2 | SAFE | none blocking |
| 8062 | door, registered | ordinary | - | 353f3f86b | - | no FINAL.md | - | - | excluded: registered by root, never launched (DECISIONS 12:49 IST) |
| 8063 | door, registered | bypass | - | 353f3f86b | - | no FINAL.md | - | - | excluded: the same |
| 8075 | maker (this report) | - | claude/records-parts-8036 | 353f3f86b | 11-10 08:34:02 | (this file) | - | - | - |

"a finding" is read from the last line only (a refused verdict carries at least one blocking ground); I did not re-judge any report. The branch heads, by `git ls-remote origin 'refs/heads/claude/records-parts-*'`: -7255 `bd11608fb4570153…`, -7272 `cde896e94ea81f40…`, -7291 `0b5a503f43306dc6…`, -8036 `353f3f86b302e762…`; parents by `git log -1 --format=%p`: bd11608fb over 2f2f1ef9f, cde896e94 over bd11608fb, 0b5a503f4 over cde896e94, 7bf0ff83b over 7bcbf9908, 353f3f86b over 7bf0ff83b.

The other eleven briefs that name the unit are not reports on it, by their headings: 7258, 7262, 7269, 7279, 7282, 7283 (ledger-form-finish); 8003, 8011, 8035, 8044 (engine-register-lines); 8069 (an investigator over every unit not in main, no FINAL.md yet). The lead's starting list is right in every member.

**Control** (evidence/history-control.txt, exit 0): the same program over a scratch root holding a planted unit 9999 (a door heading on `engine-records-parts`, a FINAL.md ending SAFE) and a unit 9998 naming the unit only in passing: `HIST briefs naming the unit 2 | on this unit 1`, row `9999 | DOOR | ordinary | True | - | 353f3f86b | - | 20 | 45485bbe6ac5a5c0 | SAFE`, and 9998 `False`.

## Item 2, the saves root copies into REC

Made by W/8075/scripts/mksaves_8075.py (evidence/saves.txt, exit 0) and checked by W/8075/scripts/cmpsaves_8075.py, which writes header line + empty line + W/<writer>/FINAL.md to `<SP>/cmp` and runs `cmp` against each save (evidence/cmpsaves.txt, exit 0: `CMP saves 19 failing 0`, every row `cmp rc 0 | first line unit form True`). "replaces" is byte equality with the save in W/8036/saves or W/8056/saves; "pin" is equality with the lane pin in the manifest at HEAD0.

| save (W/8075/saves/) | bytes | sha256 | replaces | pin |
|---|---|---|---|---|
| M-RECORDS-PARTS-7255-report.md | 46116 | 012634c9be3df2849229ba636d116000cf5bd37fc74f6fb80075ccba07ec04b7 | True | (not_carried) |
| M-RECORDS-PARTS-7272-report.md | 44824 | e4ec940232a693b86297625442c62e04679820b23ce86a9fbe83429ef65127f4 | True | True |
| M-RECORDS-PARTS-7291-report.md | 49648 | c8964fb8d13305effae99e5a58cfc0e72ed1238ea094dc4f059abacfba964650 | True | True |
| M-RECORDS-PARTS-prep-8036-report.md | 54914 | c035ba7548c90440678c4f4742d3885ad779d08bf00ce7ffc10aaff6168bcdd3 | True | True |
| M-RECORDS-PARTS-prep-r2-8056-report.md | 16579 | 3e971141cbbfabf0323e619a1f052ec49eefec6ec585de5db13801c855e9002e | True | (was final maker, at-dry) |
| DOOR-RECORDS-PARTS-precheck-7263.md | 35810 | b774ffd156f25cb0a3f61e6cd4a77d7b7974bd380f7d496ec3012b18f14c4285 | True | True |
| DOOR-RECORDS-PARTS-precheck-r2-7281.md | 47305 | 5d940ee79f2c4fd0d0aefb835c16939b4c1a01018fb84253cc2cbc5bc2fc60d3 | True | True |
| DOOR-RECORDS-PARTS-precheck-r3-7299.md | 33785 | 1db1d705075857825cd858ff82f8ffe338076de21a980cfeec649e2ce8ca3006 | True | True |
| DOOR-RECORDS-PARTS-precheck-r4-8015.md | 54453 | 9147c83483099b3cfa8de2923929f6c31e59b4cafab33bb2bdaa04f154c5784d | True | True |
| DOOR-RECORDS-PARTS-ordinary-7267.md | 39128 | c870ef080041bb9e0fddf41d5e22cae24b855a097afa4e0f1722c1f46b8374e1 | True | True |
| DOOR-RECORDS-PARTS-ordinary-r2-7284.md | 43423 | 61d505c7889d53306c32e42bd4321b7c43ab58482191eaf23c791f69518d91bb | True | True |
| DOOR-RECORDS-PARTS-ordinary-r3-8028.md | 66251 | 5a35854d74c367e3b631df961101bd6cc597525fa35bd574c5c9f5415736da4d | True | True |
| DOOR-RECORDS-PARTS-bypass-7268.md | 45368 | 7905bdcb88622c7d532ec2392f71c42256fc15f40849cc4dfd8da829f2915703 | True | True |
| DOOR-RECORDS-PARTS-bypass-r2-7285.md | 44837 | 3c5d340886ce46eeffe7343cc9d29a48a6ae693e71a1b70930fd661f6e0819df | True | True |
| DOOR-RECORDS-PARTS-bypass-r3-8029.md | 65569 | 6ac0494525fd71c60b1c46c83b70a045e7ff257a6514834dbb5927e15b52192c | True | True |
| DOOR-RECORDS-PARTS-ordinary-r4-8051.md | 56597 | 442677730f020a3c315caf3c1eab064a05f42bd123af20ce71b110def2e2fe45 | new | new row |
| DOOR-RECORDS-PARTS-bypass-r4-8052.md | 64968 | 8cfb2ba7b45c898a7a098ce0b3d8981d596350798284e64492f83b028c61cc5a | new | new row |
| DOOR-RECORDS-PARTS-ordinary-r5-8066.md | 26805 | 74cf269f952d70f1806636cc4cb4f32b48d3fe0f4b66b86c1cfcc1cd0c227b7f | new | new row |
| DOOR-RECORDS-PARTS-bypass-r5-8067.md | 34732 | 13dfb12f3681f0d377be9e8c7588e3ed3ad9c8a23d0514e00957983934bc5106 | new | new row |
| M-RECORDS-PARTS-prep-r3-8075-report.md | COMPLETION.json | COMPLETION.json | new | final maker, at-dry |

Root copies all twenty into REC (the nineteen above now, mine after this file). The fifteen that stood are byte-equal to the saves they replace, so copying either set gives the same bytes.

**Names.** Each new name follows the rule and `carry.door_of` reads it as the lead did: the lane test prints `read as door 8051 4`, `door 8052 4`, `door 8066 5`, `door 8067 5` (the round from `-rN-` in the name, the agent from `-NNNN.md`, since no heading holds `DOOR NNNN`); my save's name gives `maker 8075 3` by the same function (round from `-r3-`). No difference from the lead's reading.

**Control** (evidence/cmpsaves-control.txt, exit 1): a copy of DOOR-RECORDS-PARTS-bypass-7268.md with one byte changed reads `cmp rc 1`, `CMP saves 1 failing 1`.

## Item 3, the manifest's rows

Every row comes from the lane test (W/8075/scripts/lane_8075.py, 8056's lane_8056.py re-pointed: the save's carried form through `carry.report` and `carry.carried_bytes`, the installed screen in `--textfile` mode against `<clone>` and main 51288eb0f, and `carry.guard`), run over all nineteen saves in the stand-in hand with HEAD0's engine (evidence/lane-all.txt; each run's exit 0). Every screen run exit 0, every class `PRIOR` only.

| row | read as | last | screen | NEW | guard | placed | in the manifest |
|---|---|---|---|---|---|---|---|
| M-…-7272-report | maker 7272 None | COMPLETE | FAILING HITS: 11 | 0 | passes | lane | kept |
| M-…-7291-report | maker 7291 None | COMPLETE | FAILING HITS: 13 | 0 | passes | lane | kept |
| precheck-7263 | door 7263 None | SAFE | FAILING HITS: 7 | 0 | passes | lane | kept |
| ordinary-7267 | door 7267 None | SAFE | FAILING HITS: 5 | 0 | passes | lane | kept |
| bypass-7268 | door 7268 None | REFUSED | FAILING HITS: 18 | 0 | passes | lane | kept |
| precheck-r2-7281 | door 7281 2 | SAFE | FAILING HITS: 6 | 0 | passes | lane | kept |
| bypass-r2-7285 | door 7285 2 | SAFE | FAILING HITS: 10 | 0 | passes | lane | kept |
| ordinary-r2-7284 | door 7284 2 | REFUSED | FAILING HITS: 7 | 0 | passes | lane | kept |
| precheck-r3-7299 | door 7299 3 | REFUSED | FAILING HITS: 9 | 0 | passes | lane | kept |
| precheck-r4-8015 | door 8015 4 | SAFE | FAILING HITS: 11 | 0 | passes | lane | kept |
| ordinary-r3-8028 | door 8028 3 | REFUSED | FAILING HITS: 9 | 0 | passes | lane | kept |
| bypass-r3-8029 | door 8029 3 | REFUSED | FAILING HITS: 11 | 0 | passes | lane | kept |
| M-…-prep-8036-report | maker 8036 None | COMPLETE | FAILING HITS: 7 | 0 | passes | lane | kept |
| ordinary-r4-8051 | door 8051 4 | REFUSED | FAILING HITS: 16 | 0 | passes | lane | added, `last = "REFUSED"` |
| bypass-r4-8052 | door 8052 4 | SAFE | FAILING HITS: 14 | 0 | passes | lane | added, `last = "SAFE"` |
| M-…-prep-r2-8056-report | maker 8056 2 | COMPLETE | FAILING HITS: 5 | 0 | passes | lane | added, no `last` |
| bypass-r5-8067 | door 8067 5 | SAFE | FAILING HITS: 12 | 0 | passes | lane | added, `last = "SAFE"` |
| ordinary-r5-8066 | door 8066 5 | SAFE | FAILING HITS: 8 | 0 | passes | lane | added, `last = "SAFE"` |
| M-…-7255-report | maker 7255 None | Status: COMPLETE | FAILING HITS: 17 | 3 | passes | not_carried | kept (`not_carried`, its reason unchanged) |

- The five new rows follow the last existing row (8036) in their writers' STARTED order: 8051 05:07:38Z, 8052 05:07:44Z, 8056 06:29:58Z, 8067 07:19:09Z, 8066 07:19:12Z. No existing row moved or changed (cut proof below).
- `final_maker` = `exchange/session-2026-10-11-claude/M-RECORDS-PARTS-prep-r3-8075-report.md`, sha256 `"at-dry"`.
- The 7255 row stays: the lane test does not place it now (NEW 3).
- `[[decisions]]`: none, and the engine's `check` does not ask for one (item 4). No other field changed.

**Witness** (W/8075/scripts/pins_8075.py over the manifest at NEWHEAD and `<S>/hand`, exit 0, before my save existed): `PINS lane rows 18 not_carried 1 | rows failing pin or last [] | glob matches 19 | named 20 | matched not named [] | named not matched ['…/M-RECORDS-PARTS-prep-r3-8075-report.md']`. The one named and unmatched path is my save, which exists only after this file; the same check with it in the hand is in COMPLETION.json (`pins_and_glob`), where the glob matches 20 and the manifest names 20.

## Item 4, main and the dries

- MB = `git merge-base 353f3f86b 51288eb0f` = `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657`.
- `git diff --name-only MB 51288eb0f` (12 paths, evidence/names-main.txt): evidence/doors/wp0-recut-2026-11-10/DOOR-WP0-RECUT-banner-r2-8055.md, evidence/doors/wp0-recut-2026-11-10/README.md, evidence/makers/wp0-recut-2026-11-10/M-WP0-RECUT-prep-r3-8050-report.md, evidence/makers/wp0-recut-2026-11-10/README.md, exchange/CAPABILITY_LEDGER.md, exchange/CAPABILITY_LEDGER_IDS.txt, exchange/CHECKER_CHANGES.md, fix_plan.md, packages/spine/tests/test_capability_ledger.py, session/HANDOFF_LOG.md, tools/landing/manifests/wp0-recut.toml, tools/stranger_sources.json.
- `git diff --name-only MB 353f3f86b` (7 paths, evidence/names-unit.txt): exchange/CHECKER_CHANGES.md, packages/spine/tests/test_landing_engine.py, tools/landing/CATALOGUE_MAP.md, tools/landing/__main__.py, tools/landing/carry.py, tools/landing/manifests/records-parts.toml, tools/landing/texts.py.
- Intersection (`comm -12`, evidence/names-both.txt): `exchange/CHECKER_CHANGES.md` alone, which has its `register-append` row. Main changed no test module the unit adds tests to (test_landing_engine.py is not in main's list). The lead's measure holds; no row added, no replay.
- **Stand-ins** (W/8075/scripts/dry_setup_8075.sh): (i) main 51288eb0f; (ii) one single-parent `land:` commit over it appending one fictional register entry (the stand-in's commit id changes each setup, since the setup re-makes it). The hand is `<S>/hand`: a byte copy of REC (`diff -rq` against REC: 19 lines, each `Only in` my saves; 0 other differences) plus the saves of W/8075/saves.
- **Interim dries**, over a 5-line interim save of mine in the hand, under NEWHEAD's engine (`<S>/head-engine`, an archive of NEWHEAD's `tools/landing`) and main's (`<S>/main-engine`, of 51288eb0f's), evidence/dries-interim-full.keep.txt:
  - (i) head and main engine: `check exit=0: CHECK: every pre-merge refusal passed for RECORDS-PARTS on main at 51288eb0f; register entry 48 is next; nothing written`; `dry exit=0: PACKAGE ce6e2c77b872c139` under both.
  - (ii) head and main engine: `CHECK: every pre-merge refusal passed for RECORDS-PARTS on main at b324ddea5; register entry 49 is next; nothing written`; `PACKAGE d4a70598976bcb03` under both.
  - Each stand-in clone's porcelain after each dry: 0.
- **The final pair, over this report's real save:** COMPLETION.json (`final_dries`). A file cannot carry the PACKAGE of a dry over its own save.
- **`carry.guard`** over every text of each interim dry and its bridged message (main's tree, `<S>/maintree`): `guard items 14 refusals []` ×4.
- **Banner check** (8056's, re-pointed; evidence/banner-interim.txt, exit 0 ×2): every substance field present (`True` ×5) in all four outs. The copied hand-fed witness reads `hand-typed fields read 21; absent from a text [('banner-wrapped joined', 'what_it_does_not_do')]` on all four, the dash-stripping blind spot 8056 named; the banner check, which strips only the quote prefix, finds the field.

## Item 5, by program (W/8075/scripts/checks_8075.py and others; evidence/checks.txt)

- **Decisions rows:** `DECISIONS rows 0 | DOOR- saves under the globs 14 | rows naming no DOOR- save [] | vacuous: no row`, exit 0. Vacuous at zero rows. Control, a planted row naming maker 8056: `rows naming no DOOR- save [8056]`, exit 1.
- **Unit form in the hand:** `FORM files under the globs 20 | not in the unit form []`, exit 0 (the twentieth was the interim save; the run with my real save is in COMPLETION.json, `form_in_hand`). Control, one planted save with another opening line: `not in the unit form ['DOOR-RECORDS-PARTS-ordinary-r5-8066.md']`, exit 1.
- **No doored executable byte moves:** `BLOBS paths at A 2117 at B 2117 | other paths whose blob differs [] | diff --name-only ['tools/landing/manifests/records-parts.toml']`, exit 0 (HEAD0 against NEWHEAD, every tracked path but the manifest). Control, 7bf0ff83b against NEWHEAD: `other paths whose blob differs ['exchange/CHECKER_CHANGES.md']`, exit 1 (evidence/checks-blobs-control.txt).
- **Hand-text change zero:** 8036's cut proof (via 8056's copy, W/8075/scripts/cutproof_8075.py) over HEAD0..NEWHEAD with `[records]` set apart (evidence/cutproof.txt, exit 0): `RECORDS ROWS replace` (the `final_maker` line), `RECORDS ROWS insert` (the five rows), `tools/landing/manifests/records-parts.toml: WORDS NEW 0`, `TOTAL WORDS NEW 0`. Control: a throwaway clone at NEWHEAD with one word planted in a manifest comment, committed, HEAD0..that commit: `TOTAL WORDS NEW 1`, exit 1 (evidence/cutproof-control.txt).
- **The moved-main sweep.** W/8075/scripts/movedmain_8075.py over every line the unit added (MB..NEWHEAD) and the manifest's cites (evidence/movedmain.txt, exit 0): `MOVEDMAIN added lines 659 | cites 8 | cites whose line moved [] | added lines naming a path main changed 3`. The three: test_landing_engine.py and texts.py name session/HANDOFF_LOG.md (a fixture's assertion and a generated sentence about what a reversal keeps), and the manifest names exchange/CHECKER_CHANGES.md (its merge row). I read each and the register entry and catalogue rows the unit added against main 51288eb0f: #371 changed no file any of them describes (no `tools/landing` code, no CI file, no rulings file), and I found no sentence it made false. Control, one planted cite to a line main wrote (exchange/CAPABILITY_LEDGER.md:85): `cites whose line moved ['PLANTED cites exchange/CAPABILITY_LEDGER.md:85']`, exit 1 (evidence/movedmain-control.txt). Nothing cut; no `.py` finding.
- **The `revert` field** (report only): it reads `a reviewed reversal that restores …, and keeps the register entry with its landing note, this landed manifest, …, and every joint part already landed`. That is a reviewed reversal and not a plain revert of the landing. Main's newest entries add two clauses it does not hold, that every append-only line stays and that a later dated entry points back; the unit's register entry's Revert bullet holds both. Main's wp0-recut.toml and gs1-em2.toml use a shorter form that points to the register entry's revert line and the engine's generated reversal paragraph. Not edited, by the brief.

## Item 6, tests

**The module list, by search at HEAD0** (the test tree is blob-equal at NEWHEAD): W/8075/scripts/modsearch_8075.py (evidence/modsearch-HEAD0.txt, exit 0): `MODSEARCH 353f3f86b modules 164 with any class 12`. My reading of the twelve:
- run: `test_landing_engine` (imports the engine; walks `tools/landing` with `rglob`, manifests included); `test_fictional_register` (lists the whole index with `git ls-files -z` and reads every tracked file, the manifest and the register among them); `test_corpus` (`rglob("*")` over the repository root, reading every file); `test_suite_integrity` (globs the suite's own modules, test_landing_engine.py among them);
- not run: `test_capability_ledger` (lists the index for evidence paths; its ledger cites no path the unit changed: 0 hits at HEAD0 and at main); `test_appeals`, `test_overlay_release` (name the register in a comment only); `test_console_design`, `test_console_lexicon`, `test_journey_2_operator_accepts`, `test_member_surface_floor`, `test_session_tool` (walk `web/`, the console folder or a temporary base, none a path the unit changed).
- `evals/` and `tools/` outside `tools/landing` name none of the unit's paths (`git grep`, 0 files).

Runs through W/8075/scripts/runmods_8075.py (8056's, re-pointed), driver W/8075/scripts/run_all_8075.sh under `nohup`, at NEWHEAD in `<clone>`, `SPINE_TEST_WORKER=8075`, `PYTHONDONTWRITEBYTECODE=1`, the oracle count, GATE-ACTIVE and DRAIN checked before each module and every 10 s during it. Logs: W/8075/runs/tests/.

| python | module | start (Z) | load1 | oracle | wall | Ran | result | porcelain before/after |
|---|---|---|---|---|---|---|---|---|
| `Python 3.14.3` | JointRecordsPart -v | 09:00:17 | 98.40 | 0 | 222 s | `Ran 7 tests in 212.773s` | `OK` | 0/0 |
| `Python 3.14.3` | test_landing_engine | 09:04:00 | 157.27 | 0 | 2103 s | `Ran 134 tests in 2093.187s` | `OK` | 0/0 |
| `Python 3.14.3` | test_fictional_register | 09:39:03 | 260.68 | 0 | 81 s | `Ran 13 tests in 79.586s` | `OK` | 0/0 |
| `Python 3.14.3` | test_corpus | 09:40:24 | 243.46 | 0 | 622 s | `Ran 53 tests in 616.109s` | `OK` | 0/0 |
| `Python 3.14.3` | test_suite_integrity | 09:50:46 | 222.32 | 0 | 311 s | `Ran 6 tests in 307.398s` | `OK` | 0/0 |
| `Python 3.12.14` (W/6406/venv312) | JointRecordsPart -v | 09:55:58 | 224.00 | 0 | 162 s | `Ran 7 tests in 150.312s` | `OK` | 0/0 |
| `Python 3.12.14` | test_landing_engine | 09:58:40 | 261.84 | 0 | 1933 s | `Ran 134 tests in 1927.130s` | `OK` | 0/0 |
| `Python 3.12.14` | test_fictional_register | 10:30:53 | 337.85 | 0 | 81 s | `Ran 13 tests in 79.512s` | `OK` | 0/0 |
| `Python 3.12.14` | test_corpus | 10:32:14 | 320.44 | 0 | 682 s | `Ran 53 tests in 669.611s` | `OK` | 0/0 |
| `Python 3.12.14` | test_suite_integrity, first start | 10:43:36 | 337.55 | 0 | - | stopped at 10:46:06 when GATE-ACTIVE appeared (no result) | - | 0/- |
| `Python 3.12.14` | test_suite_integrity, run again after the wait | 11:24:07 | 21.12 | 0 | 201 s | `Ran 6 tests in 193.192s` | `OK` | 0/0 |

The runner removed none of my containers after any module (`my containers removed []`): none existed. test_corpus's last log line is a residue note the module prints; its result line is `OK`.

## Item 7, screens, counts, scan

The installed screen W/6319/tools/r241_screen.py, sha256 `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf` (`shasum -a 256`, equal to the brief's), run in place through W/8075/scripts/scr_8075.py, cwd W/8075/screen, reference `<clone>` and main 51288eb0f. Every exit status 0; corpus line on each `rulings blobs 18 founder files 23`. I wrote no pin.

| text | verbatim result | NEW |
|---|---|---|
| msg/1.txt, before the commit | `FAILING HITS: 0 \| by class: {} \| T1 0 T2 0 \| messages 0` | 0 |
| NEWHEAD's message, after it | `FAILING HITS: 0 \| by class: {} \| T1 0 T2 0 \| messages 0` | 0 |
| the manifest at NEWHEAD | `FAILING HITS: 3 \| by class: {'PRIOR': 3} \| T1 0 T2 3 \| messages 0` | 0 |
| range `<clone> NEWHEAD --frm 51288eb0f` | `FAILING HITS: 24 \| by class: {'BRANCH-MESSAGE': 1, 'PRIOR': 23} \| T1 1 T2 23 \| messages 7` | 0 |
| interim dries, each engine, (i): texts joined | `FAILING HITS: 23 \| by class: {'PRIOR': 23}` (×2) | 0 |
| interim dries, each engine, (ii): texts joined | `FAILING HITS: 24 \| by class: {'PRIOR': 24}` (×2) | 0 |
| the same: land-msg with the bridge paragraph joined (bridge_a44.py's expression from its line 160, through 8036's bridge_msg copy) | `FAILING HITS: 5 \| by class: {'PRIOR': 5}` (×4) | 0 |
| the same: the bridge paragraph alone | `FAILING HITS: 0 \| by class: {}` (×4) | 0 |
| each save's carried form (item 3) | 18 saves NEW 0; M-…-7255 NEW 3 (held back) | as stated |

The final pair's screens and my save's carried form are in COMPLETION.json.

**Counts** (8056's counts script, re-pointed; evidence/counts.txt, each exit 0):
- `git diff main NEWHEAD` (51288eb0f..9927b2255, as the brief writes main..NEWHEAD): `added lines 672 | beginning with a plus sign after the diff marker 0 | paths 18 | quoted 0` (this two-dot diff also counts, as added, lines main removed);
- MB..NEWHEAD: `added lines 654 | beginning with a plus sign after the diff marker 0 | paths 7 | quoted 0`;
- HEAD0..NEWHEAD: `added lines 6 | beginning with a plus sign after the diff marker 0 | paths 1 | quoted 0`.

**A3 scan:** `python3 -I W/6319/tools/push_scan.py <clone> 51288eb0f 9927b2255 <clone> 51288eb0f` (sha256 `9e80d041a1f4b4c9…`; evidence/a3-scan.txt, exit 0): `push set 51288eb0f..9927b2255: 76 objects {'commit': 7, 'tree': 42, 'blob': 27}; commits 7`; `walled paths: 0`; `hits by class: {'person-data:email': 7}`, one at each of the seven messages. The a3class copy (evidence/a3class.txt, exit 0), for each of the seven: `email hits 1; without its Co-Authored-By lines 0; Co-Authored-By lines 1; every such address in the engine's trailer set True`.

## What I could not establish, or did not do as written

- **The final PACKAGE lines are not in this file.** A dry over this report's real save cannot run before the report's last byte; they stand in COMPLETION.json, as 8036's and 8056's did.
- **The brief's exclusion and the existing 7299 row.** The brief gives no save to units the drain stopped. Precheck 7299 was stopped by the drain, yet its save is one of the fifteen that stood and its lane row exists. The brief also says no existing row moves or changes and every standing save is re-made, so I kept both, and I name the tension here for root.
- **The existing rows' order.** The two maker rows 7272 and 7291 stand first in `lane`, before 7263, 7267 and 7268, which started earlier. So the existing rows are not wholly in STARTED order. I moved none of them, and placed the five new rows after the last one in STARTED order.
- **"a finding"** in item 1 is read from each report's last line, not re-judged.
- The tests ran at NEWHEAD only, not on a merged tree with main. Main changed none of the four modules' own files except through the register and the files test_fictional_register and test_corpus read; their run on main's tree is not established here.

## For root

- One commit, the manifest's `[records]` table alone: five lane rows and the final maker. No executable byte moves; the cut proof reads `TOTAL WORDS NEW 0`.
- Copy the twenty saves of W/8075/saves into REC (nineteen listed above, and mine after this file, whose digest is in COMPLETION.json). The fifteen that stood are byte-equal to the saves already in W/8036/saves and W/8056/saves.
- Both-sides set on 51288eb0f: exchange/CHECKER_CHANGES.md alone, already declared. No replay is owed.
- The commit's author is `Claude Opus 5.5 <noreply@anthropic.com>`, which I set explicitly. The unit's earlier commits carry the host's configured identity, so the authors differ (a slip, below). Whether the A3 scan reads author fields I did not establish; its seven hits are all in messages.
- Left in place for the doors: `<clone>` at NEWHEAD (porcelain 0) and `<S>`. `<S>` holds `standin.git` (bare, `--shared` with `<clone>`, HEAD on main 51288eb0f), `head-engine` and `main-engine`, `maintree` (a detached worktree of `<clone>` at 51288eb0f), `hand`, `dry/` and `bridged/`.
- Member-facing words: none.

## Gate waits and deadline

GATE-ACTIVE and DRAIN were absent at my first read (just after 08:34:46Z), before the driver at 09:00Z, and in the runner's polls until 10:46:06Z, when the marker for root's bare-appeal-end gate appeared during my 3.12 run of test_suite_integrity. The runner stopped that run at its next 10 s poll. I checked the five `-m unittest` processes then running by their working folders, and none was mine; I started nothing while the marker stood. **Wait 1: 2026-11-10T10:46:07Z to 11:24:07Z (the runner's own record), 38 min 0 s.** The marker was gone at 11:23:58Z by my watch. The module was then run again whole (above). Total 38 min 0 s; the mandatory stop moves from 13:34:02Z to 14:12:02Z. The oracle count read 0 before each module.

**Main before the final dries:** `git ls-remote` at 11:27:42Z: `51288eb0f6697747e0b863a98fdacf76293cf41c refs/heads/main`, branch at HEAD0. Main is unmoved, so item 4's name lists stand. The oracle count read 0 before each module. Waits: none; total 0 s. The deadline is not extended.

## Slips, disclosed

1. **`cd /tmp;` at the head of several read-only command chains** (searches and listings with absolute paths), between 08:35Z and 08:55Z. Their writes went only under W/8075 (the script copies, SOURCES.txt); none entered H, another worker's folder or `<clone>`'s tree.
2. **My first copy of the scripts** ran its `8056 → 8075` substitution over the copied lineage comments too, so they named worker 8075 as an earlier copier. I re-made every copy from its source, leaving lines that open `# source:` and the authors' docstring lines as written, before running any script. One continuation line (dry_8075.py:3) I fixed by hand.
3. **The blob control's first run went through a `| cut` pipe**, which printed `rc 0` (cut's status). I re-ran it without the pipe: exit 1, as recorded.
4. **The moved-main control's first form** planted a cite to the old side of a hunk header, a line main had not changed, so it did not bite (exit 0). I changed it to the new side (a line main wrote): exit 1, as recorded.
5. **The commit's author identity**, as said under For root.
6. **Waits in foreground commands:** `sleep` loops inside `until` waits (20 to 30 s), several of which outran the tool's ten-minute limit and moved to the background. Twice I started a second copy of the read-only marker wait while the first still ran, and stopped the extra copies (TaskStop). No test, dry or screen ran twice at once.

COMPLETE
