*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 1 time; the original's sha256 is `485371a17a6dc0f4`, as this directory's README records.*

*Saved verbatim from the report of maker 8080 on SUITE-SPEED; nothing below this line is added or removed.*

#8080 — MAKER: suite-speed-prep. One commit over 3ab09bc12 adds the unit's manifest; 31 saves; check and dry pass on main and on a moved stand-in under both engines

Maker 8080, stream L, under root 6319. W is the campaign directory, C my clone `<HOME>/Work/libration-worktrees/suite-speed-prep-8080/clone`, S its stand-ins (`…/suite-speed-prep-8080/s`). STARTED `2026-11-10T09:37:42.967774+00:00`. Every time below is from the system clock (UTC).

## 0. Main, the tip I built on, and the commit

- Main at start: `git ls-remote origin main` printed `51288eb0f6697747e0b863a98fdacf76293cf41c` (09:41:50Z). Before the final dries: `709cbb9e2bb9dc7e0265e23fb9f7d14fc06ebf60` (15:14:53Z). At finish: in COMPLETION.json (`main_at_finish`), read after this file's last byte.
- Tip built on: HEAD0 `3ab09bc1243f13893005a6d679d6fc348e3c5b69`, origin's `claude/suite-speed-7257` by ls-remote; `git rev-parse HEAD` printed it after `git switch -c claude/suite-speed-prep-8080`, porcelain 0.
- Merge base of HEAD0 and main: `fe53f429b7699325e37916e4356c1177d3b46e17` (B). `git rev-list --count` B..HEAD0 `33`, B..main `12` (first-parent `12`).
- NEWHEAD `005e4c2a273d99f15e669b59934eab4fda48ccfb`, parent `3ab09bc1243f13893005a6d679d6fc348e3c5b69`, tree `8f2d91c01253a8a3c4375f63052b6456c6bbe143`, branch `claude/suite-speed-prep-8080` in C. Not pushed.
- Files: one. `git diff --numstat HEAD0 NEWHEAD`: `138 0 tools/landing/manifests/suite-speed.toml`; 138 lines, 9,666 bytes, sha256 `5db1720be81d40e4`, blob `733c657276b3`.
- Message: one line, `Add the landing manifest tools/landing/manifests/suite-speed.toml`, an empty line, the brief's two trailers (W/8080/msg/commit-msg.txt; as committed, msg/commit-msg-after.txt, equal but for the newline `git log` adds).
- Revert command (the commit is unpushed and unlanded): `git -C <C> branch -D claude/suite-speed-prep-8080` drops it; if root pushes it, `git revert 005e4c2a273d99f15e669b59934eab4fda48ccfb` on that branch takes the manifest back. After a landing, the reversal paragraph the engine generates applies, not this line.
- Nothing else is changed: no map edit was needed (`tools/archmap.py --check` rc 0, "byte-equal to regeneration", in C at NEWHEAD and in both dries' merged trees), and no test named by the search refuses without another path.

## 1. The history and the stack check

Built by program from the W folders (`scripts/history_8080.py W --exclude 8080`, evidence/history.txt; a folder is the unit's when its BRIEF.md's first line or its FINAL.md's first three lines name the unit). The program found 35 folders; the brief's starting list is the same 35. Its control (evidence/history-control.txt): over a scratch root with a planted folder 9999 whose heading names the unit and a folder 9998 that names it only in its body, it lists 9999 alone (`UNITS 1`).

| worker | role | vantage | first id in heading | FINAL bytes | FINAL sha256 | last line | STARTED (UTC) | save | placed |
|---|---|---|---|---|---|---|---|---|---|
| 7108 | MAKER | - | - | 19177 | a67f1716f371faf9a4aafcdf2bf4869f5d5322dab71ac33e2850ffe82c367c54 | Status: INCOMPLETE | 2026-11-03T13:43:22 | `M-SUITE-SPEED-7108-report.md` | lane |
| 7140 | MAKER | - | - | 23190 | 7c3681c11f2c973a0cd6f19b09ccc2b854d980ea863b0c8c6eee09f21fa39d55 | Status: INCOMPLETE | 2026-11-03T17:48:27 | `M-SUITE-SPEED-7140-report.md` | not_carried |
| 7152 | MAKER | - | - | 39343 | fa1a1379a49e67c883fdecd91eb9857530aa48b22c2787b95af07ce0f24235a7 | Status: INCOMPLETE | 2026-11-04T03:23:09 | `M-SUITE-SPEED-7152-report.md` | lane |
| 7200 | MAKER | - | - | 29720 | bf7d74b3a92701d42a9782260deea5a00fb5b07acc1bcd473155a8a58217021d | Status: INCOMPLETE | 2026-11-04T18:05:02 | `M-SUITE-SPEED-7200-report.md` | lane |
| 7216 | PRECHECK | precheck | eec0b49d8 | 31809 | 1acc0d0f5ad2a9c0780870df6b385fceddc8b38daecb8e6e4fe5270efcfb00e2 | SAFE | 2026-11-04T23:44:43 | `DOOR-SUITE-SPEED-precheck-7216.md` | lane |
| 7227 | DOOR | ordinary | eec0b49d8 | 60439 | 51f776efb527cbaff8893951fdf3d602789280843812a34e5ae51740771e5e78 | REFUSED | 2026-11-05T01:22:50 | `DOOR-SUITE-SPEED-ordinary-7227.md` | lane |
| 7228 | DOOR | bypass | eec0b49d8 | 62765 | 050633076cd548d2948357780e2a74008e3df519e9de80cd6338f132e3f99eb4 | REFUSED | 2026-11-05T01:22:41 | `DOOR-SUITE-SPEED-bypass-7228.md` | lane |
| 7240 | MAKER | - | - | 32937 | 5cf6a605aff143befc3f7f7f2fd8b5d8483ed11f281ed13b1921d4acbfedc20f | INCOMPLETE | 2026-11-05T05:57:38 | `M-SUITE-SPEED-7240-report.md` | lane |
| 7257 | MAKER | - | - | 15639 | 2ffcba996c3d380d92c0e4d7bf1193ca78df69b2063cbc4108686fb7186c5638 | COMPLETE | 2026-11-09T07:16:37 | `M-SUITE-SPEED-7257-report.md` | lane |
| 7259 | PRECHECK | precheck | 1451016a1 | 28679 | 4fbe1d38e8d4652f4a3387409d02b3d2d2ed045d57f6a542fad26b5e0bf7ec35 | SAFE | 2026-11-09T08:04:44 | `DOOR-SUITE-SPEED-precheck-r2-7259.md` | lane |
| 7260 | DOOR | ordinary | 1451016a1 | 54205 | 11238e22fa78b86f0ad631b406221357bf47a9e9ad7d211a879199e71c50d1cf | SAFE | 2026-11-09T10:01:25 | `DOOR-SUITE-SPEED-ordinary-r2-7260.md` | lane |
| 7261 | DOOR | bypass | 1451016a1 | 33825 | 7527a45453cda0d60be0bf7986902cb27348a938d74c84d01f1cd92f04855598 | REFUSED | 2026-11-09T10:01:24 | `DOOR-SUITE-SPEED-bypass-r2-7261.md` | lane |
| 7270 | MAKER | - | - | 37803 | f426ce918458582d82631798a40cda961883520dae50e1e0a2ff50418a5cbf02 | COMPLETE | 2026-11-09T11:35:48 | `M-SUITE-SPEED-7270-report.md` | lane |
| 7274 | PRECHECK | precheck | 384b33cbb | 36119 | 28ca952d55688b22f22099688701466e032cbb113f25b003cbdd9b7b05caa8c1 | SAFE | 2026-11-09T12:16:49 | `DOOR-SUITE-SPEED-precheck-r3-7274.md` | lane |
| 7276 | DOOR | ordinary | 384b33cbb | 39586 | 26577ca4dc04a34c6dd8df9a67d1729bf4b467d1fb0df8f2895d9fcb38482b87 | SAFE | 2026-11-09T13:13:49 | `DOOR-SUITE-SPEED-ordinary-r3-7276.md` | lane |
| 7277 | DOOR | bypass | 384b33cbb | 46526 | d9ababf09ca9b2d1734887d45695991edbe42c4227845b03a5705dc491540fb8 | REFUSED | 2026-11-09T13:13:48 | `DOOR-SUITE-SPEED-bypass-r3-7277.md` | lane |
| 7287 | MAKER | - | - | 53364 | 7a5f274d978e2ec9df14519b5b0ce61f174d720808593d3176d4719d810a045c | COMPLETE | 2026-11-09T16:05:39 | `M-SUITE-SPEED-7287-report.md` | lane |
| 7288 | PRECHECK | precheck | 6f4ff1e03 | 42761 | 36e7ad956e998b928e3157dbce2ba21a079397f6677be6422dc07de2e6ca4abc | SAFE | 2026-11-09T16:50:19 | `DOOR-SUITE-SPEED-precheck-r4-7288.md` | lane |
| 7293 | DOOR | ordinary | 6f4ff1e03 | 40449 | 004c7f16200248a4ffa376334295a29d068bf1d2698c539d8ca95f14a6656926 | REFUSED | 2026-11-09T17:30:37 | `DOOR-SUITE-SPEED-ordinary-r4-7293.md` | lane |
| 7294 | DOOR | bypass | 6f4ff1e03 | 47372 | 1418eda4c1a87380c38e6b57b9aac1435e60b81289425e9a9265fa6ca7fee584 | SAFE | 2026-11-09T17:30:37 | `DOOR-SUITE-SPEED-bypass-r4-7294.md` | lane |
| 7297 | MAKER | - | - | 57170 | d8145cd66c89fdc878364c1481e3cb177b98b0147c3cd85920d5f56b1ad9c62d | COMPLETE | 2026-11-09T18:23:57 | `M-SUITE-SPEED-7297-report.md` | lane |
| 8001 | PRECHECK | precheck | 6dfe8f84d | 38361 | 5ed7907b0b58d64b397bcb001ec7b14ec52390acfba8d2ee068d9d2073a252e3 | SAFE | 2026-11-09T19:10:08 | `DOOR-SUITE-SPEED-precheck-r5-8001.md` | lane |
| 8012 | DOOR | ordinary | 6dfe8f84d | 69473 | 8fe739e206bc2802d6c6f883fdfe6b336c4abab114ada7af1b24cb8962b8bce3 | REFUSED | 2026-11-09T21:03:04 | `DOOR-SUITE-SPEED-ordinary-r5-8012.md` | lane |
| 8013 | DOOR | bypass | 6dfe8f84d | 61784 | 2cafef66af301a770bf460c380b8a73bd030a924314e0b1d288cddecc9c16714 | SAFE | 2026-11-09T21:03:04 | `DOOR-SUITE-SPEED-bypass-r5-8013.md` | not_carried |
| 8022 | MAKER | - | 6dfe8f84d | 59400 | 57ffc838364bdbaf7870c7e834476475e9e57c694d9b7c1c38a83f97dcfdc4a5 | COMPLETE | 2026-11-09T23:08:00 | `M-SUITE-SPEED-8022-report.md` | lane |
| 8034 | PRECHECK | precheck | 5666e814b | 63183 | 44e1dbe3987f762fc76ea9e41f32e6cfb8088bee02b63c64ea24e1f31a8f4ad3 | REFUSED | 2026-11-10T01:41:45 | none | - |
| 8039 | MAKER | - | 5666e814b | - | no FINAL.md | - | - | none | - |
| 8040 | MAKER | - | 5666e814b | 35850 | 33ff891cbcccdb9553e559bfc01590917854f1621bf20a58df3e167cbf41260b | COMPLETE | 2026-11-10T02:34:58 | `M-SUITE-SPEED-8040-report.md` | not_carried |
| 8047 | DOOR | ordinary | bb7313dfc | 60098 | 4c62cd1ea59c9b1d6c9b1d41282b7fc79d12a05edafcb1a144cabca79b35a0d0 | REFUSED | 2026-11-10T04:13:29 | `DOOR-SUITE-SPEED-ordinary-r6-8047.md` | lane |
| 8048 | DOOR | bypass | bb7313dfc | 74205 | b78ae0dc61ff8c06bc0a448b4fa241803583c5ea8c28b9fe3155394a060585fb | REFUSED | 2026-11-10T04:13:33 | `DOOR-SUITE-SPEED-bypass-r6-8048.md` | lane |
| 8057 | MAKER | - | bb7313dfc | 19301 | cf63c5df42a21f6e0914d38a69b770c198bea677ef0f91c7871ead437588572c | COMPLETE | 2026-11-10T06:35:58 | `M-SUITE-SPEED-8057-report.md` | lane |
| 8060 | DOOR | ordinary | 3ab09bc12 | - | no FINAL.md | - | - | none | - |
| 8061 | DOOR | bypass | 3ab09bc12 | - | no FINAL.md | - | - | none | - |
| 8064 | DOOR | ordinary | 3ab09bc12 | 25571 | 67689955a35317c7fc92d01e3fe1d205ec38a2ad60a8cebb3a5eac2b30a9827d | SAFE | 2026-11-10T07:19:09 | `DOOR-SUITE-SPEED-ordinary-r7-8064.md` | lane |
| 8065 | DOOR | bypass | 3ab09bc12 | 24319 | b125097347ccd28842b765f093cc3c52404ff4a09da426357a37008e732dd932 | SAFE | 2026-11-10T07:19:10 | `DOOR-SUITE-SPEED-bypass-r7-8065.md` | lane |

"First id in heading" is the first commit id of nine or more hex characters the brief's heading names: for a door or precheck, the head it read; for a maker, the head it was stacked on where the heading names one. The heads the makers left, by the latest of HEAD0's 33 commits their FINAL.md names: 7108 `db44b5ad3`, 7140 `f5c8cf050`, 7152 `7de8a0060`, 7200 `eec0b49d8` (origin's claude/suite-speed-7200), 7240 `cab8e7a25` (origin's claude/suite-speed-7240; its FINAL names it five times), 7257 `1451016a1`, 7270 `384b33cbb`, 7287 `6f4ff1e03`, 7297 `6dfe8f84d`, 8022 `5666e814b`, 8040 `bb7313dfc`, 8057 `3ab09bc12`.

Reports with no save, and why:
- **8034** (precheck at 5666e814b, REFUSED; FINAL.md 63,183 bytes, sha256 `44e1dbe3987f762f`): it is the unit's texts precheck (DECISIONS 2026-11-10 04:25 IST calls the check after that round "a texts precheck (A51.3)", and 8034's brief heading names "the texts-only check in its A51.3 form"); root's ruling at DECISIONS 2026-11-10 02:53 IST keeps a texts precheck's report in W and DECISIONS and out of REC. The landed ledger-form manifest's lane likewise holds no texts precheck. Its own findings were cut by maker 8040. If root reads 8034 as an ordinary precheck, one call of `scripts/mksaves_8080.py` with its row added writes its save, and the manifest needs one more row.
- **8039**: registered, never launched (DECISIONS 2026-11-10 08:04 IST); no FINAL.md.
- **8060, 8061**: registered, never launched (DECISIONS 2026-11-10 12:49 IST names 8060 to 8063; 8062 and 8063 are the records unit's); no FINAL.md.
- No folder of the unit records a worker that died or was stopped by the drain; every one of the 31 saved reports ends in a status line (table).
- Q-013.md and Q-013-SUBSTITUTE-1.md are fd1-recut's, not this unit's (their headings; `grep -c -i 'suite.speed'` 0 in each). Q-014 and its substitute's reasoning are DECISIONS records (section 2, 2026-11-09 16:55 IST), not W/<n> reports; no save.

Branches the unit lived on (`git ls-remote origin | grep -i -E 'suite|speed'`): claude/suite-speed-7200 `eec0b49d8`, claude/suite-speed-7240 `cab8e7a25`, claude/suite-speed-7257 `3ab09bc12`; no other.

The stack check (`scripts/stack_8080.py C B HEAD0 main` after fetching all 585 heads into refs/remotes/origin; evidence/stack.txt): `COMMITS 33`; on main: none (`merge-base --is-ancestor` false for all 33); `git branch -r --contains`: commits 1-18 only on the unit's three branches, commit 19 only on 7240's and 7257's, commits 20-33 only on 7257's. No other unlanded head on origin holds any of them, so there is no stack under the unit.

## 2. The saves (root copies these 31 into REC; the 32nd, mine, is in COMPLETION.json)

Made by program (`scripts/mksaves_8080.py`, from W/8036's), each the header line, one empty line and the writer's FINAL.md bytes. Names by the model manifests' rule and `carry.door_of`: the engine reads each save as the kind, agent and round the name gives (the lane test's "read as" column, evidence/lane-all.txt, matched the name for all 31). A precheck is saved as a door, as the models do.

Witness (`scripts/savecheck_8080.py W/8080/saves`, evidence/savecheck.txt): for every save, `cmp -s` against a scratch file of header + empty line + W/<n>/FINAL.md; result line `SAVES 31 FAIL 0`. Control (`--plant DOOR-SUITE-SPEED-bypass-r7-8065.md`, one byte changed in a scratch copy): `cmp DIFFERS`, `SAVES 1 FAIL 1 (control)`.

| save | bytes | sha256 | cmp | first line the unit form |
|---|---|---|---|---|
| `DOOR-SUITE-SPEED-bypass-7228.md` | 62873 | `4b7dd74c7e9e0dd39007bd4e023ec6e0862acde64976bd7f27dc09f510787d14` | equal | True |
| `DOOR-SUITE-SPEED-bypass-r2-7261.md` | 33933 | `b4a3d96265d17163fa7cff816c95edd3cedcad41bca9762d2023433d625bff22` | equal | True |
| `DOOR-SUITE-SPEED-bypass-r3-7277.md` | 46634 | `bd931b062fb56758870673af437fe9963d6beeb0a8d162f4ebc28930042f23ba` | equal | True |
| `DOOR-SUITE-SPEED-bypass-r4-7294.md` | 47480 | `ee67b8a7aed302fd1ecdbeb354d2b9b5cb90624edcfc988f8de27db7b93405b9` | equal | True |
| `DOOR-SUITE-SPEED-bypass-r5-8013.md` | 61892 | `6fbb4d865f623e4932fdc46e321ba7c976e74f50283191f73307559bceaa0c13` | equal | True |
| `DOOR-SUITE-SPEED-bypass-r6-8048.md` | 74313 | `d7cf75f0652a8ad0875ecc7ee9d414ee8344d853d34e02637a05ef041b677c05` | equal | True |
| `DOOR-SUITE-SPEED-bypass-r7-8065.md` | 24427 | `79d09fcc61604781e79b193a9b3f11bf4ac85c4cc69e2f6490b6f56a83906d54` | equal | True |
| `DOOR-SUITE-SPEED-ordinary-7227.md` | 60547 | `fe88ef766c98c61913841655605ce90d30ed68faead152f4221df316e7c5055a` | equal | True |
| `DOOR-SUITE-SPEED-ordinary-r2-7260.md` | 54313 | `86e4818072dec5bc744a40e8483e356860bd9c79763cc15677a7809f957112d0` | equal | True |
| `DOOR-SUITE-SPEED-ordinary-r3-7276.md` | 39694 | `d63e8aa966131150c36a7ed043b58f1213b5ebdc16a40c13800b6d5882b0a5f4` | equal | True |
| `DOOR-SUITE-SPEED-ordinary-r4-7293.md` | 40557 | `c717300d2626aa4aab1c2260c5aac6609137e784645a2baa2d140fe5704c2ec7` | equal | True |
| `DOOR-SUITE-SPEED-ordinary-r5-8012.md` | 69581 | `6dd2afb7ace014af1cf713391b1c3e1f64a0937c61196cbdf6c8ea8d15f13b10` | equal | True |
| `DOOR-SUITE-SPEED-ordinary-r6-8047.md` | 60206 | `c0cb421f4699043fe57e5682e1fd814cdb49ce89e033b1fc24cb6803db366d3e` | equal | True |
| `DOOR-SUITE-SPEED-ordinary-r7-8064.md` | 25679 | `b66267c6984479736a2c9e955fe235c7b2c67510d19905a75eb959c6e0ac1687` | equal | True |
| `DOOR-SUITE-SPEED-precheck-7216.md` | 31917 | `042aab25c643960271469646d2e6d900c0d5dfb1de9fb840c81cb44819d0e2ea` | equal | True |
| `DOOR-SUITE-SPEED-precheck-r2-7259.md` | 28787 | `a4a946212bc7ea7c3d571ccf38d505703d4cfbf7b4930f8b87d00489ee902b8e` | equal | True |
| `DOOR-SUITE-SPEED-precheck-r3-7274.md` | 36227 | `508d24d7903adc1c001071cc8649b3b6fede96f5575cc80a4ddcf6cdb77f8798` | equal | True |
| `DOOR-SUITE-SPEED-precheck-r4-7288.md` | 42869 | `5b6853b10e745822aa25d3282d75f54db8da5ff434deb5f93e5aade9bfc9e47e` | equal | True |
| `DOOR-SUITE-SPEED-precheck-r5-8001.md` | 38469 | `5c024ab01583b1a5fab17fdc0fd886e290fbbb9aff44622053591dd9f43dea14` | equal | True |
| `M-SUITE-SPEED-7108-report.md` | 19286 | `0a87fbf83e2e6330c630a84b6d5260ac191defd947181e65d1d86178af7ea861` | equal | True |
| `M-SUITE-SPEED-7140-report.md` | 23299 | `bc37488c56d12bd5039a249a8802aebae3cdc74e35717255480fa4175ff3d630` | equal | True |
| `M-SUITE-SPEED-7152-report.md` | 39452 | `1897f3b8273ceecbac9c5fbd1c9b179a706cfc04d5d8fecf66200e7d58ef6d1e` | equal | True |
| `M-SUITE-SPEED-7200-report.md` | 29829 | `082986b0964a7a0459ebd58ddb79980b6f7248b39d0c303dd4a1ebe3ab762512` | equal | True |
| `M-SUITE-SPEED-7240-report.md` | 33046 | `2105e77c7b83f004c246c98a22e630f6e38ae77d0e7e0cc0ec8f3c3d8a040274` | equal | True |
| `M-SUITE-SPEED-7257-report.md` | 15748 | `685974480e1a04b8635346763e5e7971b2610d54b344ae1ecd01768754e97784` | equal | True |
| `M-SUITE-SPEED-7270-report.md` | 37912 | `beeec855bc3744a3d92fe112cb15ca2bc28e21d03b67a8063ebb4fc276fa0616` | equal | True |
| `M-SUITE-SPEED-7287-report.md` | 53473 | `5d1aae1cc5068f20b9c58d95036e960a9f7752f016624e62c74488056980147c` | equal | True |
| `M-SUITE-SPEED-7297-report.md` | 57279 | `bf1adb69c557d25db0929b699abf29e4d29d47f4c822682364fed0ee7ccf1742` | equal | True |
| `M-SUITE-SPEED-8022-report.md` | 59509 | `7cc8d5c6b7a605e588172995054764e1503086976a35d5086900397b0680f24a` | equal | True |
| `M-SUITE-SPEED-8040-report.md` | 35959 | `2afe8cbd8a026535e636e46af0497844245ee6eef45f3a1c2a16dfbca9e8c7d1` | equal | True |
| `M-SUITE-SPEED-8057-report.md` | 19410 | `d61081a46e03b8ec40e254d88aa88978b759822e4567b81c2218a51c3515e666` | equal | True |

## 3. The manifest

Generated by `scripts/manifest_8080.py C` (the fixed text and the rows made by program from the saves and the lane test), committed as written.

- `[unit]`: id `SUITE-SPEED`; title the register heading's subject (reg:3147); branch `claude/suite-speed-prep-8080`; `tip = "self"`; base `fe53f429b…` (the engine refuses a base that is not the merge base of main and the tip, checks.py:171-176); rulings `64 89 123 235 286`: the heading's three, 235 for the maker's digest and entry, 286 for the entry's number; each has a cite whose line on main heads it (rule 36, checks.py:267-278).
- `[basis]`: founder, ruling 64, date 2026-09-24, cite `exchange/RULINGS_2026-09-24.md:78`; statement byte-equal to main's ledger-form.toml's; session and co-author as the trailers give them.
- `[[basis.cites]]` (evidence/cites-main.txt lists every landed row per ruling line): 78 `instrument changes` and 989 `instrument changes, with their bypass door`, byte-equal to em-1-j6.toml's; 5 and 31 byte-equal to wp0-recut.toml's. **15 (ruling 123) is a cut, not a copy:** every landed row for that line names another unit's file (journey one's digest, the ledger test's, a replay's, page pins) or says the contract is untouched, so a byte copy would be false here; I took the shortest true cut, `the stranger-source contract`, of staging-1.toml's row (landing-engine.toml holds the same row).
- `[substance]`: `what_it_is`, `what_it_does_not_do`, `checker_moves` (required: the cites name 64 and 89) and `revert`; `what_does_not_change` and `merge_note` absent. Each sentence and its source, all lines of the register at HEAD0: what_it_is three sentences of reg:3152 (the Before sentence, the After sentence, the later-start sentence); what_it_does_not_do two of reg:3160 and two of reg:3152; checker_moves reg:3153, reg:3154 (its first clause; the cleanup clause cut by words rule 3), reg:3155 (two sentences), reg:3156, reg:3157 (the digest's parenthesis cut: a typed sha refuses); revert the first sentence of reg:3176 with "After landing," and "reconciled against then-current main," cut (the field rule bans "main"). The stop_db sentence of reg:3152 and the Why bullet are not carried: one is about teardown, the other holds a count.
- `[records]`: door tag `SUITE-SPEED`, glob `exchange/session-2026-10-11-claude/*-SUITE-SPEED-*`; 28 lane rows (18 doors with `last`, 10 makers without), in their writers' STARTED order; 3 not_carried rows; `final_maker` my save at `"at-dry"`; no `signing_door` (named before `run`); no `[[decisions]]`.
- `[[merge.file]]`: the register by register-append, the map by regenerate-map, the contract by `contract` mode `lines`, each `clean_ok = true` (item 4).
- Header comments: four sentences, three cut from records-parts.toml's comments at 353f3f86b (the tip, the final maker at-dry, the glob's bound) and one from main's ledger-form.toml (the save's opening line).

Rows and their lane-test lines (`scripts/lane_8080.py`, W/8056's lane test with the screen folder moved: `carry.report` and `carry.carried_bytes` of main's engine, the installed screen in `--textfile` mode against main, `carry.guard` over main's tree; evidence/lane-all.txt):

| row | save | lane-test line |
|---|---|---|
| lane 1 | `M-SUITE-SPEED-7108-report.md` | read as maker 7108 None; last Status: INCOMPLETE; screen rc 0, FAILING HITS: 7 | by class: {'PRIOR': 7}; NEW 0; guard passes; placed lane |
| lane 2 | `M-SUITE-SPEED-7152-report.md` | read as maker 7152 None; last Status: INCOMPLETE; screen rc 0, FAILING HITS: 26 | by class: {'PRIOR': 26}; NEW 0; guard passes; placed lane |
| lane 3 | `M-SUITE-SPEED-7200-report.md` | read as maker 7200 None; last Status: INCOMPLETE; screen rc 0, FAILING HITS: 16 | by class: {'PRIOR': 16}; NEW 0; guard passes; placed lane |
| lane 4 | `DOOR-SUITE-SPEED-precheck-7216.md` last SAFE | read as door 7216 None; last SAFE; screen rc 0, FAILING HITS: 11 | by class: {'PRIOR': 11}; NEW 0; guard passes; placed lane |
| lane 5 | `DOOR-SUITE-SPEED-bypass-7228.md` last REFUSED | read as door 7228 None; last REFUSED; screen rc 0, FAILING HITS: 22 | by class: {'PRIOR': 22}; NEW 0; guard passes; placed lane |
| lane 6 | `DOOR-SUITE-SPEED-ordinary-7227.md` last REFUSED | read as door 7227 None; last REFUSED; screen rc 0, FAILING HITS: 16 | by class: {'PRIOR': 16}; NEW 0; guard passes; placed lane |
| lane 7 | `M-SUITE-SPEED-7240-report.md` | read as maker 7240 None; last INCOMPLETE; screen rc 0, FAILING HITS: 11 | by class: {'PRIOR': 11}; NEW 0; guard passes; placed lane |
| lane 8 | `M-SUITE-SPEED-7257-report.md` | read as maker 7257 None; last COMPLETE; screen rc 0, FAILING HITS: 11 | by class: {'PRIOR': 11}; NEW 0; guard passes; placed lane |
| lane 9 | `DOOR-SUITE-SPEED-precheck-r2-7259.md` last SAFE | read as door 7259 2; last SAFE; screen rc 0, FAILING HITS: 12 | by class: {'PRIOR': 12}; NEW 0; guard passes; placed lane |
| lane 10 | `DOOR-SUITE-SPEED-bypass-r2-7261.md` last REFUSED | read as door 7261 2; last REFUSED; screen rc 0, FAILING HITS: 12 | by class: {'PRIOR': 12}; NEW 0; guard passes; placed lane |
| lane 11 | `DOOR-SUITE-SPEED-ordinary-r2-7260.md` last SAFE | read as door 7260 2; last SAFE; screen rc 0, FAILING HITS: 23 | by class: {'PRIOR': 23}; NEW 0; guard passes; placed lane |
| lane 12 | `M-SUITE-SPEED-7270-report.md` | read as maker 7270 None; last COMPLETE; screen rc 0, FAILING HITS: 18 | by class: {'PRIOR': 18}; NEW 0; guard passes; placed lane |
| lane 13 | `DOOR-SUITE-SPEED-precheck-r3-7274.md` last SAFE | read as door 7274 3; last SAFE; screen rc 0, FAILING HITS: 17 | by class: {'PRIOR': 17}; NEW 0; guard passes; placed lane |
| lane 14 | `DOOR-SUITE-SPEED-bypass-r3-7277.md` last REFUSED | read as door 7277 3; last REFUSED; screen rc 0, FAILING HITS: 21 | by class: {'PRIOR': 21}; NEW 0; guard passes; placed lane |
| lane 15 | `DOOR-SUITE-SPEED-ordinary-r3-7276.md` last SAFE | read as door 7276 3; last SAFE; screen rc 0, FAILING HITS: 18 | by class: {'PRIOR': 18}; NEW 0; guard passes; placed lane |
| lane 16 | `M-SUITE-SPEED-7287-report.md` | read as maker 7287 None; last COMPLETE; screen rc 0, FAILING HITS: 17 | by class: {'PRIOR': 17}; NEW 0; guard passes; placed lane |
| lane 17 | `DOOR-SUITE-SPEED-precheck-r4-7288.md` last SAFE | read as door 7288 4; last SAFE; screen rc 0, FAILING HITS: 19 | by class: {'PRIOR': 19}; NEW 0; guard passes; placed lane |
| lane 18 | `DOOR-SUITE-SPEED-bypass-r4-7294.md` last SAFE | read as door 7294 4; last SAFE; screen rc 0, FAILING HITS: 16 | by class: {'PRIOR': 16}; NEW 0; guard passes; placed lane |
| lane 19 | `DOOR-SUITE-SPEED-ordinary-r4-7293.md` last REFUSED | read as door 7293 4; last REFUSED; screen rc 0, FAILING HITS: 16 | by class: {'PRIOR': 16}; NEW 0; guard passes; placed lane |
| lane 20 | `M-SUITE-SPEED-7297-report.md` | read as maker 7297 None; last COMPLETE; screen rc 0, FAILING HITS: 29 | by class: {'PRIOR': 29}; NEW 0; guard passes; placed lane |
| lane 21 | `DOOR-SUITE-SPEED-precheck-r5-8001.md` last SAFE | read as door 8001 5; last SAFE; screen rc 0, FAILING HITS: 19 | by class: {'PRIOR': 19}; NEW 0; guard passes; placed lane |
| lane 22 | `DOOR-SUITE-SPEED-ordinary-r5-8012.md` last REFUSED | read as door 8012 5; last REFUSED; screen rc 0, FAILING HITS: 29 | by class: {'PRIOR': 29}; NEW 0; guard passes; placed lane |
| lane 23 | `M-SUITE-SPEED-8022-report.md` | read as maker 8022 None; last COMPLETE; screen rc 0, FAILING HITS: 27 | by class: {'PRIOR': 27}; NEW 0; guard passes; placed lane |
| lane 24 | `DOOR-SUITE-SPEED-ordinary-r6-8047.md` last REFUSED | read as door 8047 6; last REFUSED; screen rc 0, FAILING HITS: 30 | by class: {'PRIOR': 30}; NEW 0; guard passes; placed lane |
| lane 25 | `DOOR-SUITE-SPEED-bypass-r6-8048.md` last REFUSED | read as door 8048 6; last REFUSED; screen rc 0, FAILING HITS: 34 | by class: {'PRIOR': 34}; NEW 0; guard passes; placed lane |
| lane 26 | `M-SUITE-SPEED-8057-report.md` | read as maker 8057 None; last COMPLETE; screen rc 0, FAILING HITS: 7 | by class: {'PRIOR': 7}; NEW 0; guard passes; placed lane |
| lane 27 | `DOOR-SUITE-SPEED-ordinary-r7-8064.md` last SAFE | read as door 8064 7; last SAFE; screen rc 0, FAILING HITS: 19 | by class: {'PRIOR': 19}; NEW 0; guard passes; placed lane |
| lane 28 | `DOOR-SUITE-SPEED-bypass-r7-8065.md` last SAFE | read as door 8065 7; last SAFE; screen rc 0, FAILING HITS: 14 | by class: {'PRIOR': 14}; NEW 0; guard passes; placed lane |
| not_carried 1 | `M-SUITE-SPEED-7140-report.md` | read as maker 7140 None; last Status: INCOMPLETE; screen rc 0, FAILING HITS: 17 | by class: {'NEW': 2, 'PRIOR': 15}; NEW 2; guard passes; placed not_carried |
| not_carried 2 | `DOOR-SUITE-SPEED-bypass-r5-8013.md` | read as door 8013 5; last SAFE; screen rc 0, FAILING HITS: 30 | by class: {'PRIOR': 30}; NEW 0; guard REFUSED ['phone']; placed not_carried |
| not_carried 3 | `M-SUITE-SPEED-8040-report.md` | read as maker 8040 None; last COMPLETE; screen rc 0, FAILING HITS: 19 | by class: {'PRIOR': 19}; NEW 0; guard REFUSED ['phone']; placed not_carried |

The not_carried reasons: 7140's is byte-equal to a landed row ("read against this unit's base … two runs … so the hand keeps it back"), made true by screening its carried form at B as well: `FAILING HITS: 17 | by class: {'NEW': 2, 'PRIOR': 15}` (screen/base/lane-7140-at-B.txt). 8013's and 8040's are a cut of a landed row on the guard's phone class (its closing clause about the founder cut).

Witnesses:
- Glob uniqueness (`scripts/globs_8080.py`, evidence/globs.txt): `(a) landed manifests 17; names 32; matches []` (every landed glob on main against the 32 names) and `(b) REC names 1700; matched by exchange/session-2026-10-11-claude/*-SUITE-SPEED-*: []` (REC read at about 09:51Z). Control: a planted `DOOR-LEDGER-FORM-planted-9999.md` is matched by ledger-form.toml's glob.
- Glob coverage and pins (`scripts/pins_8080.py` over the stand-in hand): `GLOB matches 32 | named 32 | unnamed [] | named but absent []`; `PINS lane rows 28 | door rows 18 | mismatches [] | final maker sha256 'at-dry'`.
- Cut proof (`scripts/cut_8080.py C NEWHEAD`, evidence/cutproof.txt): `CUTPROOF sentences 28 FAIL 0` (each hand sentence's words an ordered subsequence of one sentence of its named source, or byte-equal where it is a copy). Controls: one planted word in the basis statement (`--plant 5`) reads `FAIL 1`; one planted word in a what_it_is sentence (`--plant 11`) reads `FAIL 1`.
- `check` on both stand-ins: item 4.

## 4. Main, the two name lists, and the dries

- `git diff --name-only B main`: 120 paths (evidence in the console of 09:41Z); `git diff --name-only B HEAD0`: 8 paths. Intersection: `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`, `tools/stranger_sources.json`, the lead's three. Main changed none of the four test modules the unit adds or changes, so NOTES' replay note does not apply. `git merge-tree --write-tree --name-only main HEAD0` conflicts on the map and the register only; the contract merges clean (main moved two keys, test_capability_ledger.py and test_journey_1_member_reports.py; the unit moved db_util.py; none by both).
- Main re-measured before the final dries (15:14:53Z, evidence/main-before-final.txt): **`709cbb9e2bb9dc7e0265e23fb9f7d14fc06ebf60`**, two landings over 51288eb0f (bare-appeal-end and the T3 trail). Re-measured on it: the merge base with NEWHEAD is still B; the intersection of the two name lists is the same three paths; `merge-tree` conflicts on the map and the register only; main changed none of the four test modules; main's `tools/landing` outside manifests/ and `packages/spine/pii.py` are byte-equal to 51288eb0f's (`git diff --quiet`), so main's engine archive is unchanged; the glob check against its 19 manifests: `matches []`, REC `matched … []` (evidence/globs-final.txt); the moved-main sweep's checks give the same answers (evidence/sweep-newmain.txt). I re-pointed the stand-ins (dry_setup's M and the driver's MB, S/maintree and standin.git's main) to it and took a fresh byte copy of REC (1,701 names, `diff -rq` equal) for the final dries, whose lines are in COMPLETION.json. The interim dries above, the merged-tree rows and the merged-tree checks of section 5 were made on 51288eb0f.
- Stand-ins (`scripts/dry_setup_8080.sh`, from W/8036's): bare origins borrowing C's object store; (i) main 51288eb0f; (ii) main plus one single-parent `land:` commit appending one fictional entry to the register (its only path). The hand: a byte copy of REC (`diff -rq` equal at 09:51Z, 1,699 entries) plus the 31 saves, and for the interim dries a four-line interim save of mine.
- Engines: archives of main's `tools/landing` (S/main-engine) and NEWHEAD's (S/head-engine, which is B's).
- Interim dries at NEWHEAD (evidence/dries-interim-full.txt): `check` exit 0 on all four: `CHECK: every pre-merge refusal passed for SUITE-SPEED on main at 51288eb0f; register entry 48 is next; nothing written` (i, both engines) and `… on main at ebe67f9e5; register entry 49 is next …` (ii, both). `dry` exit 0 on all four. PACKAGE lines: main's engine (i) `PACKAGE 3118544bc4867553`, (ii) `PACKAGE 130ed5bcc994a150`; B's engine (i) `PACKAGE 91df265834defffc`, (ii) `PACKAGE f02607513d810a49`.
- **The two engines do not print the same PACKAGE.** No manifest field makes the difference: the texts differ only in lines main's engine generates and B's does not. Main's `tools/landing/texts.py:287` returns the sentence "No carried report is a save with withheld spans." into land-msg.txt (line 65) and log-entry.txt (line 6), and main's carry.py writes two more README columns (spans withheld; the writer's report's sha256) and a reworded legend in every README; both came with main's commit b6fc1b0a2 (the engine reads a save that marks withheld spans), which B lacks. Every other text is word-equal between the engines. I edited no engine byte. The final pair's PACKAGE lines are in COMPLETION.json.
- Merged trees: the dries under main's engine were run through `scripts/keep_8080.py`, which wraps `shutil.rmtree` so the engine's temporary merged tree is moved aside instead of removed; no engine byte is touched, and the DRY-STAMP.json of a dry with the wrapper equals one without it (`cmp`, dry (i)). Each merged tree stages 13 paths: the eight unit paths and the manifest, the code lane's two reports and two READMEs.
- The hand-fed witness (W/8036's handfed copy): `hand-typed fields read 23; absent from a text []` for every dry of both engines. The banner check (W/8056's): every substance field present in every dry's banner-wrapped text.
- `carry.guard` (main's, over S/maintree) over every dry text and the landing message with the bridge paragraph joined (W/8036's bridge_msg copy, which is bridge_a44.py's lines 163-176 with placeholders; bridge_a44.py sha256 `27b94fe59ce5eeda`): `guard items 16 refusals []` for each of the four dries.

## 5. By program, each with a control

- Decisions rows (`scripts/checks_8080.py decisions`): `DECISIONS rows 0 | door saves 19 | rows naming no DOOR- save [] | PASS` (vacuous at zero rows). Control, a planted row naming maker 8057: `rows naming no DOOR- save [8057] | FAIL`.
- Unit form (`checks_8080.py unitform` over the stand-in hand): `UNITFORM saves 32 | not in the unit form [] | PASS` (the 31 and the interim save). Control, one planted save with another opening line: `not in the unit form ['DOOR-SUITE-SPEED-planted-9999.md'] | FAIL`.
- No executable byte moves (`checks_8080.py blobs C HEAD0 NEWHEAD`): `BLOBS paths HEAD0 2045 NEWHEAD 2046 | code-and-test paths at HEAD0 591, blob moved [] | paths whose blob differs ['tools/landing/manifests/suite-speed.toml'] | diff --name-only ['tools/landing/manifests/suite-speed.toml'] | PASS`.
- `packages/spine/tests/db_util.py` sha256: at HEAD0 `b6bc31ee0a25ed3c2fd9f0f6b6b46cb77141879fbb812f730bdda1ae075622fd`, at NEWHEAD the same, in dry (i)'s and dry (ii)'s merged trees the same (each `equals the signed digest`).
- The contract (`checks_8080.py contract`): at NEWHEAD and in both merged trees, `files bound 14 | mismatches 0 [] | db_util value is the signed digest True | key sets equal HEAD0's True`. Control, a scratch copy of NEWHEAD's bound files with one byte appended to db_util.py: `mismatches 1 ['packages/spine/tests/db_util.py']`.
- The moved-main sweep. Every path the entry cites at reg:3153-3159 and reg:3175 has the same blob at B and at main (`git rev-parse B:<p>` against `main:<p>` for statespec_shards.py, 3_Engineering.md, test_gate_shards.py, test_console_escalations.py, test_tenancy_guard.py, test_verification.py, test_damper.py, THE_HANDOFF.md, db_util.py and the three changed test modules; test_db_template.py is on neither). The migration count reg:3159 gives reads 133 `.sql` files under db/migrations at B and at main, and main changed no path under db/. The grep claims of reg:3163, reg:3167, reg:3168 and reg:3172, re-read over test_*.py at B and at main: the same line counts on both for `pg_stat_` (13), `pg_current_xact_id(` (3), `template` (282), `ALTER DATABASE` (2), the four seeded tables (315), and none on either for a connection limit, a server-file read, `pending_restart`/`pg_reload_conf` or `pg_parameter_acl`; main's three new test modules add none. The digest bullet names no fact of main. The `.py` comments the unit added cite only their own files and `evals/statespec_shards.py`, unchanged since B; their two grep sentences (no migration sets a database ACL, no test module touches the server's filesystem) rest on the same unchanged sets. The map's added line counts files at HEAD0; main added three test modules, and the merge regenerates the map (`archmap --check` rc 0 in both merged trees). I found no sentence the landings since B made false. This is a sweep of the classes named, not a proof over every sentence.
- The revert paragraph: the generated `Reversal:` line in each dry's land-msg.txt reads "Open a reviewed reversal PR for SUITE-SPEED, … Scope, in the hand's words: one reviewed reversal pull request takes back the code: … Preserve the historical register entry 48 and its landing note … Append a dated reversal account pointing back …", the form of main's newest entries (CHECKER_CHANGES.md:3284 and :3329 on main).

## 6. Tests and the time

Module list by search at NEWHEAD (`scripts/modsearch_8080.py C NEWHEAD`; 162 test modules): 129 name db_util (they import it), 2 the manifests folder (test_door_verdict in a comment only; test_landing_engine), 3 the register (test_appeals and test_overlay_release in comments only; test_landing_engine), 2 the map (test_archmap, test_landing_engine), 2 the contract (test_landing_engine, test_stranger), 7 a changed module's name (test_db_template, and six others in comments only), 21 read a whole tree (`ls-files`, `ls-tree`, `rglob`, `os.walk`). Of the 21, five read web sources only (test_console_design, test_console_freeze, test_console_lexicon, test_journey_2_operator_accepts, test_readability_floor) and three use git listings inside their own fixtures (test_check_landing, test_crucible_boot, test_door_verdict); the rest read `.py` sources or the index, located to their methods by `scripts/scanners_8080.py`. Rows: the brief's nine; test_landing_engine and test_tenancy_guard whole; and the scanning tests of ten more modules by selector. The 129 db_util importers are the statespec suite itself; I ran none of them beyond these rows (A58.2 puts a full suite in CI).

Every row: SPINE_TEST_WORKER=8080, `PYTHONDONTWRITEBYTECODE=1`, one `python3 -m unittest` process per row, serially, through `scripts/runmods_8080.py` (W/8036's runner: the oracle count and the marker read before each row and every 10 s during it; my two container names removed with `docker rm -f -v` after each row). Runner labels: r314/r314b on Python 3.14.3 at NEWHEAD; r312, r312b, r312c and timeN on the 3.12 venv (W/6406/venv312, 3.12.14) at NEWHEAD; merged312 on the 3.12 venv over dry (i)'s merged tree (its HEAD main 51288eb0f with the merge staged). Load is a record. Captures under W/8080/runs/.

| runner | python | row | tree | start | load at start | load min/median/max | wall s | Ran line | result | |
|---|---|---|---|---|---|---|---|---|---|---|
| r314 | Python 3.14.3 | `test_db_template` | | 10:46:04 | | | | stopped by the runner | | |
| r314 | Python 3.14.3 | `test_db_template` | `005e4c2a273d` | 11:24:04 | 21.12 | - | 1422 | `Ran 16 tests in 1411.609s` | `OK` | exit 0 |
| r314 | Python 3.14.3 | `test_stranger` | `005e4c2a273d` | 11:54:57 | 86.69 | - | 51 | `Ran 34 tests in 44.814s` | `OK` | exit 0 |
| r314 | Python 3.14.3 | `test_suite_integrity` | `005e4c2a273d` | 11:55:48 | 120.66 | - | 964 | `Ran 6 tests in 955.347s` | `OK` | exit 0 |
| r314 | Python 3.14.3 | `test_migration_release` | `005e4c2a273d` | 12:11:52 | 199.87 | - | 572 | `Ran 18 tests in 563.365s` | `OK` | exit 0 |
| r314 | Python 3.14.3 | `test_process_export` | `005e4c2a273d` | 12:21:26 | 202.62 | - | 382 | `Ran 1 test in 371.545s` | `OK` | exit 0 |
| r314 | Python 3.14.3 | `test_fictional_register` | `005e4c2a273d` | 12:27:49 | 187.86 | - | 182 | `Ran 13 tests in 170.840s` | `OK` | exit 0 |
| r314 | Python 3.14.3 | `test_pii` | `005e4c2a273d` | 12:30:51 | 224.42 | - | 301 | `Ran 18 tests in 290.619s` | `OK` | exit 0 |
| r314 | Python 3.14.3 | `test_archmap` | `005e4c2a273d` | 12:35:53 | 287.28 | - | 91 | `Ran 13 tests in 79.657s` | `OK` | exit 0 |
| r314 | Python 3.14.3 | `test_capability_ledger` | `005e4c2a273d` | 12:37:25 | 308.68 | - | 32 | `Ran 3 tests in 11.196s` | `OK` | exit 0 |
| r314b | Python 3.14.3 | `test_landing_engine` | `005e4c2a273d` | 14:43:23 | 65.25 | 30.83/44.40/65.25 | 711 | `Ran 117 tests in 701.500s` | `OK` | exit 0 |
| r314b | Python 3.14.3 | `test_tenancy_guard` | `005e4c2a273d` | 14:55:15 | 40.62 | 40.62/46.19/53.07 | 101 | `Ran 11 tests in 90.780s` | `OK` | exit 0 |
| r314b | Python 3.14.3 | `test_console.ConsoleReadPathTest.test_the_EXISTENCE_SCOPING_debt_has_a_tripwire` | `005e4c2a273d` | 14:56:56 | 49.37 | 49.37/55.37/62.26 | 131 | `Ran 1 test in 126.966s` | `OK` | exit 0 |
| r314b | Python 3.14.3 | `test_corpus.TheLiveSeamRefusesHonestly` | `005e4c2a273d` | 14:59:08 | 61.49 | 61.33/61.49/61.49 | 11 | `Ran 4 tests in 2.560s` | `OK` | exit 0 |
| r314b | Python 3.14.3 | `test_human_act_actor.HumanActActor.test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED` | `005e4c2a273d` | 14:59:19 | 61.33 | 57.45/62.62/72.54 | 111 | `Ran 1 test in 104.488s` | `OK` | exit 0 |
| r314b | Python 3.14.3 | `test_intake_interstitial.Interstitial.test_EVERY_production_breaker_construction_uses_THE_ONE_KEY` | `005e4c2a273d` | 15:01:09 | 72.54 | 65.08/71.03/76.50 | 103 | `Ran 1 test in 93.559s` | `OK` | exit 0 |
| r314b | Python 3.14.3 | `test_notice_templates.OnlyReader` | `005e4c2a273d` | 15:02:55 | 81.50 | 81.50/94.39/117.04 | 23 | `Ran 2 tests in 0.817s` | `OK` | exit 0 |
| r314b | Python 3.14.3 | `test_pipeline.PipelineTest.test_NO_SEND_PATH_MAY_CONSUME_the_drafted_question` | `005e4c2a273d` | 15:03:18 | 117.04 | 117.04/189.73/202.74 | 232 | `Ran 1 test in 215.173s` | `OK` | exit 0 |
| r314b | Python 3.14.3 | `test_pipeline.DegradedLandingTest.test_every_production_caller_carries_a_breaker_the_surface_reads` | `005e4c2a273d` | 15:07:10 | 193.11 | 159.51/174.92/193.11 | 181 | `Ran 1 test in 172.303s` | `OK` | exit 0 |
| r314b | Python 3.14.3 | `test_reason_visible.ConsoleGateIsShared` | `005e4c2a273d` | 15:10:11 | 185.22 | 185.22/186.74/186.74 | 11 | `Ran 4 tests in 2.513s` | `OK` | exit 0 |
| r314b | Python 3.14.3 | `test_reason_visible.NoGateMayGoBackToStrip` | `005e4c2a273d` | 15:10:23 | 186.74 | 186.74/188.76/188.76 | 11 | `Ran 1 test in 4.577s` | `OK` | exit 0 |
| r314b | Python 3.14.3 | `test_workorder.WorkOrderTest.test_the_SHIELD_is_DERIVED_from_the_dataclass_not_ENUMERATED` | `005e4c2a273d` | 15:10:35 | 188.78 | 139.92/165.62/188.78 | 161 | `Ran 1 test in 149.140s` | `OK` | exit 0 |
| r314b | Python 3.14.3 | `test_session_tool.TestNothingDependsOnThisMachine` | `005e4c2a273d` | 15:13:16 | 139.92 | 136.98/139.92/139.92 | 11 | `Ran 2 tests in 0.483s` | `OK` | exit 0 |
| r312 | Python 3.12.14 | `test_db_template` | `005e4c2a273d` | 13:16:47 | 165.24 | 112.89/136.51/165.24 | 1302 | `Ran 16 tests in 1296.007s` | `OK` | exit 0 |
| r312 | Python 3.12.14 | `test_stranger` | `005e4c2a273d` | 13:38:29 | 152.28 | 149.30/152.28/152.86 | 31 | `Ran 34 tests in 27.996s` | `OK` | exit 0 |
| r312 | Python 3.12.14 | `test_suite_integrity` | | 13:41:41 | | | | stopped by the runner | | |
| r312 | Python 3.12.14 | `test_suite_integrity` | `005e4c2a273d` | 14:17:41 | 15.62 | 14.22/27.59/48.07 | 130 | `Ran 6 tests in 126.380s` | `OK` | exit 0 |
| r312b | Python 3.12.14 | `test_landing_engine` | `005e4c2a273d` | 14:19:57 | 49.59 | 45.78/55.52/65.42 | 651 | `Ran 117 tests in 640.668s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_fictional_register` | `005e4c2a273d` | 14:30:52 | 46.70 | 46.36/48.05/51.10 | 50 | `Ran 13 tests in 45.911s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_pii` | `005e4c2a273d` | 14:31:43 | 51.10 | 50.10/51.15/53.77 | 71 | `Ran 18 tests in 61.244s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_archmap` | `005e4c2a273d` | 14:32:54 | 51.10 | 49.32/49.41/51.10 | 21 | `Ran 13 tests in 16.128s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_capability_ledger` | `005e4c2a273d` | 14:33:14 | 49.32 | 48.22/49.32/49.32 | 10 | `Ran 3 tests in 1.947s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_tenancy_guard` | `005e4c2a273d` | 14:33:25 | 48.22 | 47.81/53.44/54.62 | 71 | `Ran 11 tests in 59.520s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_console.ConsoleReadPathTest.test_the_EXISTENCE_SCOPING_debt_has_a_tripwire` | `005e4c2a273d` | 14:34:36 | 53.44 | 53.44/58.04/59.22 | 71 | `Ran 1 test in 64.766s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_corpus.TheLiveSeamRefusesHonestly` | `005e4c2a273d` | 14:35:46 | 58.04 | 57.23/58.04/58.04 | 10 | `Ran 4 tests in 1.699s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_human_act_actor.HumanActActor.test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED` | `005e4c2a273d` | 14:35:57 | 57.23 | 56.29/57.55/59.69 | 81 | `Ran 1 test in 68.777s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_intake_interstitial.Interstitial.test_EVERY_production_breaker_construction_uses_THE_ONE_KEY` | `005e4c2a273d` | 14:37:18 | 59.69 | 58.29/59.88/71.98 | 91 | `Ran 1 test in 82.573s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_notice_templates.OnlyReader` | `005e4c2a273d` | 14:38:49 | 71.98 | 71.98/72.64/72.64 | 11 | `Ran 2 tests in 0.075s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_pipeline.PipelineTest.test_NO_SEND_PATH_MAY_CONSUME_the_drafted_question` | `005e4c2a273d` | 14:38:59 | 73.06 | 70.91/73.25/74.69 | 91 | `Ran 1 test in 80.220s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_pipeline.DegradedLandingTest.test_every_production_caller_carries_a_breaker_the_surface_reads` | `005e4c2a273d` | 14:40:30 | 74.65 | 66.40/72.32/74.65 | 81 | `Ran 1 test in 69.574s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_reason_visible.ConsoleGateIsShared` | `005e4c2a273d` | 14:41:51 | 66.40 | 62.80/66.40/66.40 | 10 | `Ran 4 tests in 0.501s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_reason_visible.NoGateMayGoBackToStrip` | `005e4c2a273d` | 14:42:01 | 62.80 | 60.64/62.80/62.80 | 11 | `Ran 1 test in 0.925s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_workorder.WorkOrderTest.test_the_SHIELD_is_DERIVED_from_the_dataclass_not_ENUMERATED` | `005e4c2a273d` | 14:42:12 | 60.64 | 60.64/64.09/65.22 | 61 | `Ran 1 test in 57.750s` | `OK` | exit 0 |
| r312c | Python 3.12.14 | `test_session_tool.TestNothingDependsOnThisMachine` | `005e4c2a273d` | 14:43:13 | 64.30 | 64.30/65.25/65.25 | 10 | `Ran 2 tests in 0.257s` | `OK` | exit 0 |
| timeN | Python 3.12.14 | `test_migration_release` | `005e4c2a273d` | 12:52:07 | 287.16 | 287.16/303.02/338.85 | 372 | `Ran 18 tests in 365.752s` | `OK` | exit 0 |
| timeN | Python 3.12.14 | `test_process_export` | `005e4c2a273d` | 13:13:55 | 100.28 | 100.28/123.14/165.09 | 171 | `Ran 1 test in 160.069s` | `OK` | exit 0 |
| merged312 | Python 3.12.14 | `test_stranger` | `51288eb0f669` | 12:38:04 | 289.78 | 289.69/296.32/300.23 | 62 | `Ran 34 tests in 58.188s` | `OK` | exit 0 |
| merged312 | Python 3.12.14 | `test_fictional_register` | `51288eb0f669` | 12:39:06 | 302.05 | 302.05/309.50/321.81 | 131 | `Ran 13 tests in 120.725s` | `OK` | exit 0 |
| merged312 | Python 3.12.14 | `test_pii` | `51288eb0f669` | 12:41:18 | 321.81 | 318.26/333.75/340.09 | 201 | `Ran 18 tests in 189.307s` | `OK` | exit 0 |
| merged312 | Python 3.12.14 | `test_archmap` | `51288eb0f669` | 12:44:39 | 323.70 | 321.12/324.29/331.72 | 41 | `Ran 13 tests in 38.429s` | `OK` | exit 0 |
| merged312 | Python 3.12.14 | `test_capability_ledger` | `51288eb0f669` | 12:45:21 | 331.58 | 331.58/333.04/337.45 | 22 | `Ran 3 tests in 4.437s` | `OK` | exit 0 |

All 49 finished rows read `OK` with exit 0: 22 at NEWHEAD on 3.14, 22 at NEWHEAD on 3.12 (the timing pair's two NEWHEAD rows among them), 5 on the merged tree. Two rows were stopped by the runner when GATE-ACTIVE appeared and then ran whole after it (the table's "stopped" lines). A third, 3.12's `test_fictional_register` begun at 14:19:52Z, was killed four seconds in by my own sequencer and ran whole in r312c. Every finished row's capture: `porcelain after 0` in its tree (the merged tree's 15 is its staged merge, the same before and after).

The time. The whole statespec suite before and after was not measured: that is a full suite, which A58.2 runs only in CI, so none ran here. On record, each at the loads its report gives:
- Maker 7108, W/7108/FINAL.md:63-64, on 3.12: shard 2's 27 modules at main 2716.7 s (load 80.20 at start) and at the head 980.0 s (load 188.51); the report calls it one pair under uncontrolled load.
- The shard 2 pair the brief gives to maker 7200 stands in maker 7152's report, W/7152/FINAL.md:173-174: main `fe53f429b` 5604.7 s (load start / min / median / max 236.55 / 62.08 / 174.12 / 277.69, `FAILED (errors=1)`), head 1114.7 s (164.48 / 152.62 / 192.70 / 266.78, `OK`); :178 says the loads overlap and it is not a controlled measure. 7200 cites it (W/7200/FINAL.md:110).
- Maker 7200, W/7200/FINAL.md:107-110: shard 5's twelve shared modules, 6,703 s at B (load 251.77 / 404.96 / 549.53) and 2,902 s at the head (252.40 / 333.21 / 465.48), a partial measure, neither leg whole (:11, :101-102).

My pair (b), on the 3.12 venv, worker 8080, back to back, B's tree (a detached worktree at `fe53f429b`) then NEWHEAD's, per module; wall time is the runner's clock around the whole `python3 -m unittest` process, load is `os.getloadavg()[0]` sampled every 10 s (a record, not a gate):

| module | tree | start (UTC) | load at start | load min / median / max | wall s | `Ran` line | result |
|---|---|---|---|---|---|---|---|
| `test_migration_release` | B | 12:45:43 | 337.45 | 286.69 / 298.44 / 345.70 | 382 | `Ran 18 tests in 377.961s` | `OK` |
| `test_migration_release` | NEWHEAD | 12:52:07 | 287.16 | 287.16 / 303.02 / 338.85 | 372 | `Ran 18 tests in 365.752s` | `OK` |
| `test_process_export` | B | 13:11:23 | 60.91 | 60.91 / 88.05 / 100.28 | 151 | `Ran 1 test in 146.845s` | `OK` |
| `test_process_export` | NEWHEAD | 13:13:55 | 100.28 | 100.28 / 123.14 / 165.09 | 171 | `Ran 1 test in 160.069s` | `OK` |

Between the two migration rows and the process-export rows the B leg of test_process_export waited on an oracle count of 1 from 12:58:19 to 13:10:23 (13 polls); no row ran during it. Read with their loads: neither module is faster at NEWHEAD here. Both start one class's database each (test_migration_release on its own container; test_process_export's one test after `remove_container()`), so the template's reuse across classes, which is what the unit changes, has little to act on in them; the loads differ between the legs of each pair, and the process-export pair ran at loads two to three times lower than the migration pair. This pair says nothing about the statespec suite's time.

## 7. Screens and scans

Installed screen W/6319/tools/r241_screen.py, sha256 `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf` (the brief's), run from W/8080/screen through `scripts/scr_8080.py`; every run below exit 0, NEW 0:
- the manifest before the commit and at NEWHEAD: `FAILING HITS: 3 | by class: {'PRIOR': 3}`; the commit message before and after: `FAILING HITS: 0 | by class: {}`;
- range `C NEWHEAD --frm main`: `FAILING HITS: 18 | by class: {'PRIOR': 18} | T1 0 T2 18 | messages 34`;
- each interim dry's texts joined: `FAILING HITS: 35 | by class: {'PRIOR': 35}`; each bridged landing message: `FAILING HITS: 8 | by class: {'PRIOR': 8}`; each bridge paragraph alone: `FAILING HITS: 0` (12 runs, four dries); the final dries' screens are in COMPLETION.json;
- every save's carried form: NEW 0 for 30 of 31; 7140's NEW 2 (held).
- Counts over main..NEWHEAD (W/8056's counts script, a tree diff of main against NEWHEAD): `added lines 1261 | beginning with a plus sign after the diff marker 0 | paths 120 | quoted 0`.
- A3 scan, `python3 -I W/6319/tools/push_scan.py C main NEWHEAD C main` (sha256 `9e80d041a1f4b4c9`; evidence/a3-scan.txt): `217 objects {'commit': 34, 'tree': 117, 'blob': 66}; commits 34`, `walled paths: 0`, `hits by class: {'person-data:email': 34}`. Classed by W/8036's a3class copy: each of the 34 messages has one hit, none once its Co-Authored-By line is removed, and that address is in the engine's trailer set (34 of 34). All 34 commits, mine with them, carry the same author identity, which the scan does not read.

## What the brief asked that I did not do, or did otherwise

- The ruling-123 cite's `what` is a cut of a landed row, not a byte copy (section 3): every landed row for that line is false for this unit.
- No whole statespec suite and no shard ran, before or after (A58.2); the 129 db_util importers did not run here.
- The final PACKAGE lines and my save's lane test are in COMPLETION.json, since a file cannot carry the PACKAGE of a dry over its own save.
- The rows ran in another order than the brief's list, for the clock (two gate windows of 38 and 36 minutes, loads to 350): the selectors and `test_landing_engine` last; every listed row finished on both interpreters (section 6).
- The five merged-tree rows read the merged tree of an interim dry, whose code lane held my four-line interim save; the final dry's tree differs from it in that one report and its README's lines.

## What I could not establish

- Whether CI's shards fit their caps with this unit: unmeasured here.
- Whether the timing pair's equal walls would hold at equal loads: the loads were not equal.
- That my save's carried form, read by the CI records door, passes it: only the engine's checks and the lane test ran here.

## For root

- Copy the 31 saves of W/8080/saves/ and, after this report, `M-SUITE-SPEED-prep-8080-report.md` into REC; the glob then matches 32 and the manifest names 32.
- The two engines print different PACKAGE lines for the same stand-in, by generated lines alone (section 4). The landing runs main's engine.
- 8034 has no save by root's 02:53 IST ruling on texts prechecks; if root reads it otherwise, it is one save and one row (section 1).
- Precheck 7216's save names one working folder in the leading-tilde form, which earlier manifests held back by a hand rule; the lane test does not test it, and I placed it by the lane test (lane). 7140, held on the screen, has one such line too. Root may hold 7216 with that precedent's reason; it is one row moved.
- REC grew from 1,699 names to 1,702 while I worked; none matches the glob. The final dries use a fresh copy.
- Member-facing words: none.

## Gate waits

- GATE-ACTIVE (bare-appeal-end's gate) appeared while 3.14's `test_db_template` ran: the runner stopped that row at 10:46:04Z (after 25 minutes; its partial capture is not a result), I removed my container (`docker rm -f -v spine-intake-test-pg-8080`, 10:46:28Z) and started nothing until the marker was gone; the runner recorded `gate wait 2026-11-10T10:46:04Z to 2026-11-10T11:24:04Z`. Its wait: 38 min 0 s.
- GATE-ACTIVE appeared again while 3.12's `test_suite_integrity` ran: the runner stopped that row at 13:41:41Z and recorded `gate wait 2026-11-10T13:41:41Z to 2026-11-10T14:17:41Z`; the row ran again whole after it. I had no monitor armed for that window and did not remove my container by hand; whether `spine-intake-test-pg-8080` stood through it is not established (slip 10).
- Total gate wait 74 min 0 s (38 + 36); my mandatory stop moves from 14:37:42Z to 15:51:42Z.
- Not a gate wait and not credited to the clock: the runners waited on an oracle count of 1 with no marker set, 11:47:46Z-11:53:56Z (7 polls) and 12:58:19Z-13:10:23Z (13 polls).

## Slips, disclosed

1. **A `cd` in a command chain, several times** before 10:00Z: `cd <W> && …` and `cd <C> && git …` (reads, the history search and the clone's own setup); and once at about 10:28Z, `cd /private/tmp` before a read-only `archmap --check` loop whose processes set their own cwd. None wrote outside W/8080, C or S; none entered H or another worker's folder. After that, absolute paths and `git -C` only.
2. **`tee`** carried four captures (history, stack, mksaves, an early lane run); each result is its printed line.
3. **The brief's GATE and oracle reads were made by the runner** for each test row; my own manual reads before the dries were two (oracle count 0, marker absent at 10:20Z).
4. **The first manifest draft was dried before the commit** on a throwaway branch `try-8080` in a worktree of C (commit `9f6622627`, never pushed, never on my branch); its PACKAGE lines were interim and are not reported as final.
5. **Temporary files of two controls** (savecheck, the contract control) went to the system's temporary folder through `tempfile.mkdtemp` and were removed by the same program, not to the session scratchpad.
6. **One screen run (7140 at B) ran with my shell's cwd** (the session's working folder) instead of W/8080/screen; it wrote its JSON under W/8080/screen and no other file (the folder's only `fails.pkl` is dated 2026-11-04, untouched).
7. **The 3.14 runner** is the copy of `runmods_8080.py` before I added load sampling; its rows record load at start only.
8. **A `pkill` line written, never run.** My second sequencer's first copy held `pkill -P` to stop the 3.14 runner's child; I saw it 17 seconds after launch, stopped that sequencer (its loop had not reached the line: the runner was still on an earlier row) and relaunched it with `ps` and `kill` by parent pid. I also used `pgrep -f` once, to read the runner's pid, and checked it with `ps -p` before relying on it.
9. **Sequencer stops.** I stopped my first sequencer before its first row; the 3.14 runner when it reached the engine's module (12:38:01Z; those 13 rows ran later as r314b); and the 3.12 runner after the integrity module (14:19:56Z), which cut the next module short four seconds in; the rest ran later as r312b and r312c.
10. **My container during the second gate window**: the runner killed the test process at 13:41:41Z, but nothing removed the container until the next row's end; I did not check it in that window. From 14:2xZ a monitor removes my two container names whenever the marker is present.
11. **`tee`** once more, on the final glob check; its result is its printed line.

COMPLETE
