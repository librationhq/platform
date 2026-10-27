*Saved verbatim from the report of door 6557 on the landing engine; nothing below this line is added or removed.*

#6557 DOOR-ENGINE-banner (round 3): the signing door's reading of the landing engine's dry package at ee8940cd3 against the record

PACKAGE d7645e8577d6c90c

Door 6557, the banner door of round 3 (Opus 5.5, xhigh), stream L, under root 6319. I built none of the engine, none of its cures and none of the reports I read, and I judged no earlier round of it. I read the dry run's eight texts, the manifest copy, the tip's tree, the hand's record and git objects, and the saved reports the brief lists among my admitted sources. I wrote nothing in the hand's checkout or in root's worktree. Tokens used below: `<H>` is the hand's checkout (read through its files and git objects), `<E>` is root's engine-landing worktree (its package directory and manifest copy), `<S>` is my scratch directory, `<W>` is the campaign folder. Clock: started 2026-10-27T13:28:45Z; this report was written from 13:47Z.

The final maker's report this door read: `M-LANDING-ENGINE-engine-r14-6551-report.md` (maker 6551, round 14), 24,894 bytes, sha256 `fcda641d52d76b68ab245a2f7af07d18b3108524b0068eb56a7f8605c0944123`, equal to the brief's pin and to DRY-STAMP's `final_maker` field.

## 0. Subject, pinned and re-measured

- Tip on origin: `git ls-remote origin refs/heads/claude/landing-engine-5143 refs/heads/main` (in `<H>`) printed `ee8940cd3325c34de404a5fb12d2a9a2f0f3b905 refs/heads/claude/landing-engine-5143` and `7d9185acef112b0da5b3123350f9de6e9428066c refs/heads/main`. Both equal the brief's pins and DRY-STAMP's `tip` and `base`.
- The tip is one commit over `e00b5d7ec` (`git log` printed `ee8940cd3 landing engine map: say why no test makes rows H2 and H9 refuse, and name the reports saved since`), and `e00b5d7ec` is one commit over `26d0dc4bf`.
- DRY-STAMP: `shasum -a 256` printed `53f30aec6840c6a59d767faa6bb0d01ea8be7498d2f0ec81d905ffd7dcb72b40`, equal to the brief. Its `package` field is `d7645e8577d6c90c` and its `manifest` field is `089498ef…542bd`.
- The tip's tree in `<E>`: every one of the unit's 17 paths hashed by `git hash-object` equals the tip's blob (`OK` 17 times, `DIFF` 0 times).
- The manifest copy: `diff` against the tip's committed `tools/landing/manifests/landing-engine.toml` printed nothing (`IDENTICAL-BYTES`). The tip's own `manifest.digest` over the copy printed `089498efecbc7d8a13acf2cddb71a1c939fa283d9d6b9c16617ce6c3c66542bd`, equal to the brief, to DRY-STAMP and to both code-lane READMEs. The file's raw sha256 differs (`816e9895…`); that is expected, since the digest is computed over the parsed, typed manifest and not over its bytes.
- The eight texts' sha256 values in DRY-STAMP name the files I read; the package line above is quoted from DRY-STAMP and from root's dry console, never the rest of that console line.

## 1. Every sentence of the texts against its source (mandate 1)

### 1.1 Counts and facts from git

| claim (texts) | my measurement | holds |
|---|---|---|
| 66 commits over `35ce008d8`, none a merge | `git rev-list --count 35ce008d8..ee8940cd3` → `66`; `--merges` → `0` | yes |
| 66 carry a Co-Authored-By naming Claude Opus 5.5 | per-commit trailer read, count of commits whose trailer names it → `66` | yes |
| 17 files, 15 added and 2 modified, +5,721 −1, the per-file list and order | `git diff --numstat --no-renames 35ce008d8 ee8940cd3` (17 rows; sum 5,721 and 1); `--name-status` → `15 A`, `2 M`; the list in the land message is the numstat in descending order | yes |
| the merge base is `35ce008d8`; this landing's base is `7d9185ace` | `git merge-base 7d9185ace ee8940cd3` → `35ce008d87b58d68e6a5d44430c3bb081102fbbe` | yes |
| six landings over the base: MB-1, RULINGS-2, the appeal and three records commits of the Codex hand | `git log --first-parent 35ce008d8..7d9185ace` → six commits: MB-1 (#336), RULINGS-2 (#337), the appeal, and three `codex-records` commits | yes |
| two files both sides changed; the architecture map conflicts; the register follows by its append strategy | in a scratch `--shared --bare` clone, `git merge-tree --write-tree --name-only --no-messages 7d9185ace ee8940cd3` printed a tree then `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md` (exit 1); no unit path under `tools/landing` or the test module changed on main's side (count 0) | yes |
| 15 files at the tip's blob, 0 clean merges, 2 resolved | the 15 added paths do not exist on main's side; the 2 modified paths are the two conflicted files | yes |
| entry 37 next, after 32 (HARDENER-1 #327), 33 (AC-10 #332), 34 (STAGING-1 #334), 35 (MB-1 #336), 36 (#339) | main's register: numbered headings 1 to 31 before the first provisional heading; the first-parent commits that added numbered headings since are `659efeedd` (#327, the commit that adds that first provisional heading), `4de20a160` (#332), `35ce008d8` (#334), `f3ed1644b` (#336), `f97e1c88b` (#339), in that order, so 31 + 5 + 1 = 37 | yes |
| the branch heads its entry "38 (provisional; the landing note numbers it) · 2026-10-25" | the tip's `exchange/CHECKER_CHANGES.md:1170` | yes |
| no migration; 0132 (#339) stays main's last | the unit's diff touches no path under `db/`; main's last migration is `0132_the_appeal_count_has_an_index.sql`, last changed on main by `f97e1c88b` (`(#339)`) | yes |
| ALWAYS anchor 112, ROW LEVEL SECURITY anchor 64, by the tree's own stripper | main's 132 migrations stripped by main's own `packages/spine/tests/sqltext.strip_comments` → `ALWAYS 112`, `RLS 64`; main's test assertion reads 112 | yes |
| 14 files bound by `tools/stranger_sources.json`, none touched | main's contract `files` table has 14 entries; intersection with the unit's 17 paths → 0 | yes |
| no sealed path moved | main's `tools/session.py` SEALED list (12 entries, read by parse) ∩ unit paths → 0 | yes |
| 94 `def test_` in the test module (94 of 94) | a parse of the module counts 94 test methods at class level and 94 test definitions in all; a text grep counts 98 lines, the other 4 being inside fixture strings (lines 90, 167, 168, 596), which the engine's parse rightly excludes | yes |
| the register only appended | the unit's register diff: 8 non-empty added lines, 0 removed, one hunk | yes |
| the architecture map: the test module listed, its directory's count moves by one | the unit's map diff: `166 files` → `167 files` and one added row naming `test_landing_engine.py` | yes |
| the banner's wrapped form | `banner-wrapped.txt` has 115 quoted lines and 1 blank, longest 78 characters, no line opens with a digit; its words equal `banner.txt`'s except the one number at a line start respelled in words (row T13's rule) | yes |

### 1.2 What the engine says of itself, against its code

- The quoted package docstring: the quotation equals, whitespace-normalized, the first body paragraph of `tools/landing/__init__.py`'s docstring (found at offset 77, after the docstring's one-line title). Door 6534's A1 already read it as accurate as a quotation; not re-raised.
- The five commands: `tools/landing/__main__.py:226` admits exactly `check`, `dry`, `run`, `gate`, `records`. Every refusal is one line: `refuse` joins the reason's whitespace (`__init__.py:52-53`) and the driver prints it after `REFUSE: ` (`__main__.py:254`, `:257`).
- Network reads: `git ls-remote` (`checks.py:54`), `gh pr list` (`checks.py:62`), and in the gate `gh pr view` and `gh api …/check-runs` (`gate.py:101`, `:104`), polled each `poll=60` seconds up to `timeout=3600` (`gate.py:127`, `:166-171`). No `git push` or `git commit` call exists in the package; `scripts/land.sh` is run by the gate (`gate.py:156-160`).
- The records command refuses until the code commit is on main: `checks.base_records` refuses unless exactly one code-lane makers directory holding the final maker's file is on main's `HEAD` (`checks.py:399-402`), and `__main__` refuses a part whose earlier part has not landed, or one already on main (`__main__.py:198`, `:200`).
- No fixture reaches an `always-anchor` row in delta mode or a `contract` row in rebind mode: the test module's `always-anchor` rows use the `unmoved` and `literal` modes, its contract test uses `lines`; a search for `delta` and `rebind` in the module finds none.
- The field rule's ceiling is the docstring of `manifest.check_fields` (`manifest.py:222-228`); the texts restate it in the engine's own words.
- What does not change: the unit adds only `tools/landing/**` and its test module, and modifies only the register and the architecture map (the `--name-status` above).

### 1.3 The rulings cited, each read on main at `7d9185ace`

Each cited line opens the heading of the ruling or rule it is cited for:
- ruling 278 (exchange/RULINGS_2026-10-14.md:7), ruling 279 (exchange/RULINGS_2026-10-14.md:9), ruling 286 (exchange/RULINGS_2026-10-14.md:31), ruling 287 (exchange/RULINGS_2026-10-14.md:33) and ruling 290 (exchange/RULINGS_2026-10-14.md:43);
- ruling 123 (exchange/RULINGS_2026-09-30.md:15);
- ruling 13 (exchange/RULINGS_2026-09-12.md:262), whose body sets three conditions for a landing;
- rule 36 (exchange/STANDING_AUTHORITY.md:143) and rule 38 (exchange/STANDING_AUTHORITY.md:158).
Each short statement the texts give is true of the line it cites, in the unit's own words; none quotes a ruling. The Landing-Basis names founder 2026-10-14, ruling 278 and ruling 13 by number and line.

### 1.4 The doors and the records

The hand's record holds 52 files matching the manifest's glob; the manifest names all 52 (12 lane rows, 39 not carried, the final maker), with none unnamed and none missing. With the signing door's report, the unit has 53 reports: the 2 of the code lane and 51 others, of which 12 are carried in the records lane and 39 are held. That is what every text says.

Door reports: 25 in the record plus the signing door's make the texts' 26. The carried ones are 6531 (SAFE), 6532 (SAFE), 6534 (REFUSED) and 6546 (REFUSED), each by its own last line, plus the signing door's, which the run requires to end SAFE: 2 REFUSED and 3 SAFE, as the texts say. Of the 21 held door reports, exactly 13 end `REFUSED` by their last line, and they are the 13 the land message, the banner and the log entry name, in the same order (a script compared the three lists with the record: `13 True` each). The other 8 held door reports end SAFE and are named only in the Not carried list; door 6534's A2 already noted that; not re-raised.

Quoted words: the headings the land message quotes for 6531, 6532, 6534 and 6546 equal line 3 of each carried file with its `#` marker removed. The bold B1 sentences quoted for 6534 and 6546 are those reports' only `**B` lines, and both are carried. No word of any held report appears in any text: the three decision rows whose doors' reports are held (5147 round 2, 5146 round 1, 5146 round 2) print only the door, round, id, disposition and the engine's held-from-the-record sentence.

The Not carried list: the land message's 39 paths and 39 reasons equal the manifest's `not_carried` rows, in order (`39 True` for names, `True` for reasons); the banner's and the log entry's 39 names also equal them (`39 True` each).

Every carried report, measured in the hand's record (bytes by `wc -c`, sha256 by `shasum -a 256`, last line by `tail -n 1`), against the README rows:

| report | lane | bytes | sha256 | last line | README row |
|---|---|---|---|---|---|
| `M-LANDING-ENGINE-engine-r14-6551-report.md` | code (final maker) | 24,894 | `fcda641d52d76b68ab245a2f7af07d18b3108524b0068eb56a7f8605c0944123` | other | equal; "in the report" |
| `DOOR-ENGINE-ordinary-r10-6531.md` | records part 1 | 44,949 | `2fce8128702c04315309b354733620eef9189bb7e8782c1f03b6a4d0f839355e` | SAFE | equal |
| `DOOR-ENGINE-bypass-r10-6532.md` | records part 1 | 54,307 | `f62c8b2ef7f032204662d241879639f3ada46bdb8916379e9501f53ef4abc18d` | SAFE | equal |
| `DOOR-ENGINE-banner-6534.md` | records part 1 | 27,772 | `afb40c9d276fe5cbca2774e70814e80dc78bc27cd35a2c906d0cc3938dcac7c1` | REFUSED | equal |
| `DOOR-ENGINE-banner-r2-6546.md` | records part 1 | 27,465 | `0b918bb4406a1427c3f6898137aa1f1489c8c16d46e27be07b77a7e564bf313a` | REFUSED | equal |
| `M-ENGINE-REVERSAL-5166-round2-preparation.md` | records part 1 | 2,303 | `a4fc42684c2a69f3c8696526f8a2fe9a65b2982f07a6ae40c437ac2fd65657b7` | other | equal; "in the report" |
| `M-ENGINE-REGISTER-5169-preparation.md` | records part 1 | 1,247 | `208d063b9a6314c57314e91da481a6e17769c1870d30551de6e8e5c1313c5a99` | other | equal; "in the report" |
| `M-LANDING-ENGINE-engine-r8-6511-report.md` | records part 1 | 43,756 | `db01992bd84304eda8802856980bf7bf6132290921c750f53c760f03a3d04b75` | other | equal; "in the report" |
| `M-LANDING-ENGINE-engine-r9-6516-report.md` | records part 1 | 46,232 | `0a2533a49a69e541dbcaf55f1c4fb0908ac81fbcc511bc8e17d665ba6823807c` | other | equal; "in the report" |
| `M-LANDING-ENGINE-engine-r10-6519-report.md` | records part 1 | 46,180 | `932430a400a4abbde68038db357b819394fd5b9e7304d0bedffa622cdaf11a82` | other | equal; "in the report" |
| `M-LANDING-ENGINE-engine-r11-6537-report.md` | records part 1 | 20,281 | `7a0da4d9b2814104699daa08c63130af33fcb00c10c3e46e1544dcd40d066fed` | other | equal; "in the report" |
| `M-LANDING-ENGINE-engine-r12-6538-report.md` | records part 1 | 23,436 | `a17d3c52c8f993b821059008d4230d280e5c947d97776b4305c82428d4f475e2` | other | equal; "in the report" |
| `M-LANDING-ENGINE-engine-r13-6539-report.md` | records part 1 | 20,471 | `14f9478e006518104bfd7c4c2d1fc50d7ebd22018099d6af929bd0f0086fc28b` | other | equal; "in the report" |

Each lane row's sha256 in the manifest equals the measured one. The 12 lane files total 358,399 bytes, under the 550,000-byte threshold the texts name for one part. None of the 13 carried files names the account's home directory or the account name (count 0 each), so the texts' sentence that no carried record holds the home path is true. None returns a kind from main's person-data guard (`packages/spine/pii.py` `non_fictional_pii` → `[]` for all 13).

Every held report is named in the Not carried list with its reason; I quote none of its words. The reason classes, measured per file without printing any span:

- The two prechecks held for person data (`DOOR-ENGINE-precheck-r3-6401.md`, `DOOR-ENGINE-precheck-c5c-6419.md`): main's guard returns the kind `phone` for each, as their reasons say.
- `DOOR-ENGINE-bypass-r3-6405.md`: its last line is `REFUSED`; its heading and blocking section are as root's E9(a) and the register describe. Its reason is the re-worded one E9(a) asked for.
- The 32 reasons that say "a private working path": in 31 of the files my search (a home path, the account name, a temporary or scratch directory, a worktree or campaign-folder name) finds 1 to 6 such lines. In `DOOR-ENGINE-ordinary-r4-6455.md` that search finds 0, but the file has 8 lines that refer to the campaign folder by its one-letter shorthand, which the brief counts as a private path. Door 6546's A2 already noted that nine of these reasons rest on weak forms; not re-raised.
- The 23 reasons that say "words the ruling-text screen classes as new" (19 of them also name a private path): under the brief's instrument (6509's screen, `--textfile` on the saved bytes), 22 of the 23 files measure NEW 1 or more. `INV-ENGINE-REVERSAL-5165.md` measures NEW 0 (PRIOR 4); its reason rests on maker 6511's folded variant (NEW B 1). Doors 6534 (A3) and 6546 (A3) measured the same; it goes to root's records-part decision and is not re-raised.

The 39 held reports, each measured in the hand's record (bytes, sha256, last line; the screen's NEW count from 6509's instrument; the kinds main's person-data guard returns, never a value; the number of lines my private-form search matches, and the number holding a reference to the campaign folder by its one-letter shorthand). No word of any of them is quoted here:

| held report | bytes | sha256 | last line | reason's classes | NEW (6509) | guard kinds | private-form lines (my search; shorthand lines) |
|---|---|---|---|---|---|---|---|
| `DOOR-ENGINE-precheck-r3-6401.md` | 14,581 | `74218e92cb289f4ebd434b2881f582f4fd156d3253e2c39d912cbb01bf2473fc` | SAFE | person data (phone) | 0 | phone | 5; 4 |
| `DOOR-ENGINE-precheck-c5c-6419.md` | 22,181 | `881ef2b1cfe243a207792cc6dfc4c7af57d00f0c3e204e3580c3ab80f10ee0ff` | REFUSED | person data (phone) | 1 | phone | 4; 7 |
| `DOOR-ENGINE-bypass-r3-6405.md` | 13,432 | `561fb1587a81debd380e50d6130d056930de71325480a5a2107bf6a2b649949b` | REFUSED | incomplete door | 1 | — | 0; 3 |
| `INV-LANDING-ENGINE-5141.md` | 89,596 | `d06c4e241309f42ae9d09b8fa63e847c7bc217f8b2943c122127e3c84af2a1ec` | other | private path, NEW | 21 | — | 2; 0 |
| `M-LANDING-ENGINE-5143-report.md` | 20,526 | `694b6d079c9cf4beadd1f168cea3b9846957707f9888dd1602017b315bdfb54b` | other | private path, NEW | 2 | — | 2; 0 |
| `M-LANDING-ENGINE-5143-round2-report.md` | 6,339 | `86728e87978e7e8fd81bc437d126f85259e9ae0326beac2e77b59bbeec309d54` | other | private path | 0 | — | 1; 0 |
| `M-LANDING-ENGINE-5143-round3-report.md` | 16,767 | `e4a1cffbc8da984762d4502f771b2e8fabab0827c1e40f07f5a0ee1f6fd87f02` | other | private path | 0 | — | 2; 0 |
| `M-LANDING-ENGINE-5143-round4-report.md` | 19,922 | `59dd6787e10e0c4ec2d84a7d623f5ca45b79529bb7d4bc37014c989820becbba` | other | private path, NEW | 2 | — | 3; 0 |
| `DOOR-ENGINE-code-5146.md` | 26,992 | `a0efa75045d5c062bf7f9c1d5dc9fe1718dd474b70d39c32ee7a0be6c7d5fb3d` | REFUSED | private path, NEW | 5 | email | 1; 0 |
| `DOOR-ENGINE-code-r2-5146.md` | 17,083 | `8c64d539044f17c8e6a7a3d106524fe864f8246b32551be81137300beef829f2` | REFUSED | private path, NEW | 2 | — | 1; 0 |
| `DOOR-ENGINE-code-r3-5146.md` | 17,884 | `de35d7895d263a14a487196c300bb8f416f20ba3c45a42bcd329cd8bab76b523` | REFUSED | private path | 0 | — | 1; 0 |
| `DOOR-ENGINE-package-5147.md` | 20,258 | `770a15cace43c5ea8ca9abc3d88872092bd7dd64a0ef24c9f613dd3c6b3b95f7` | REFUSED | private path, NEW | 5 | — | 1; 0 |
| `DOOR-ENGINE-package-r2-5147.md` | 15,321 | `a75138687393f65324ebd4ec3fe3326186759ecdc338e31c1da27c2563e987d3` | REFUSED | private path, NEW | 4 | — | 1; 0 |
| `DOOR-ENGINE-package-r3-5147.md` | 15,706 | `9c4d13e8599528e0da40e8ef29aa3de30cd0555d58849abdd5baecf3bd66dcdd` | SAFE | private path | 0 | — | 1; 0 |
| `INV-ENGINE-REVERSAL-5165.md` | 6,642 | `f892200f9e826f605b26651bef84ac7648bbff73f5b80ec5684f43457ee8ab26` | other | NEW | 0 | — | 0; 0 |
| `M-ENGINE-REVERSAL-5166-preparation.md` | 4,045 | `c8bb30beaed68cf3009604f391c1a8078c2d96ccb614877e5061e57cd39fb11c` | other | NEW | 1 | — | 0; 0 |
| `REVIEW-ENGINE-REVERSAL-5165-static.md` | 6,111 | `7ae6b38da2d63aaf9f76234fe0e96fa887e0ff3044d1ee52b1919174b04838c2` | other | NEW | 2 | — | 0; 0 |
| `REVIEW-ENGINE-REVERSAL-5168-static.md` | 5,285 | `6231ba9fc5dd637f9ee7c4a8f346da63393189567c400e5a1f43a7e11fbc6d99` | other | NEW | 2 | — | 0; 0 |
| `M-LANDING-ENGINE-5143-round5-report.md` | 25,940 | `488f651a1bf9a309d8bf5b53e31132dfbabda862de59c2e0fbbb9e6bf976672b` | other | private path, NEW | 8 | — | 1; 0 |
| `M-LANDING-ENGINE-cure-6328-report.md` | 25,139 | `07bb3885a8e21625d0dc01c617d5c3df237036cdf2a0a6e8d40d330888f88740` | other | private path | 0 | — | 2; 10 |
| `M-LANDING-ENGINE-cure-r2-6336-report.md` | 27,075 | `8fb2950fd899e367957dc358342a515f02fccd106765b2ba9f3d3e995621c1ab` | other | private path | 0 | — | 3; 7 |
| `M-LANDING-ENGINE-cure-r3-6346-report.md` | 17,989 | `98fdfc60db33c17b092b62d66f3b666ab1ea175b1c3a4c7156de7ef144ade0eb` | other | private path | 0 | — | 2; 6 |
| `M-LANDING-ENGINE-cure-r4-6418-report.md` | 28,595 | `838066c16092cdc382a0c30307eed0bd95268392b9851e30304d99f9b000265b` | other | private path, NEW | 2 | — | 2; 6 |
| `M-LANDING-ENGINE-engine-r4-6439-report.md` | 33,235 | `aafae6b6922882e461129bb263c791723139e12cc9baa3694b221212f7981a9b` | other | private path, NEW | 7 | — | 6; 7 |
| `DOOR-ENGINE-ordinary-6332.md` | 25,366 | `461675457233abe0e762f4cc4fe20e2de422417b3e77f25daa873f082dd272ee` | REFUSED | private path, NEW | 5 | — | 2; 13 |
| `DOOR-ENGINE-bypass-6333.md` | 31,934 | `2f5e3c966cebf306e28e4b22a6260e47a46f4d38d55f2c60cb5c14f60a7b70c2` | REFUSED | private path, NEW | 8 | — | 1; 9 |
| `DOOR-ENGINE-ordinary-r2-6342.md` | 20,546 | `e7d235dacf3362079f983b74f7dacf726674e2e931c1f513f487c6f89d08c640` | REFUSED | private path, NEW | 3 | — | 1; 7 |
| `DOOR-ENGINE-bypass-r2-6343.md` | 26,845 | `0469c40c6e1bf9077adcd4816e264644d50e1b32c06d92edb84506f24d0b7618` | REFUSED | private path | 0 | — | 2; 12 |
| `DOOR-ENGINE-ordinary-r3-6404.md` | 25,191 | `e9ff8e8eeaa3a9c1bc773b284ed9daf245c91b0b98c54759c4a8d06e844be4d2` | SAFE | private path, NEW | 2 | — | 1; 7 |
| `DOOR-ENGINE-ordinary-r4-6455.md` | 36,772 | `1766a9b284644e9f0025e52f2ab4717a7636de4f37beb70a8c2928bb65538bdb` | REFUSED | private path, NEW | 14 | — | 0; 8 |
| `DOOR-ENGINE-bypass-r4-6456.md` | 33,084 | `88f70b2cc8352bd34aaaddc9a72347fa822f17831f7271dd685b7a35dc69325c` | SAFE | private path | 0 | — | 2; 5 |
| `DOOR-ENGINE-precheck-r4-6450.md` | 26,750 | `37f436123a8ef24a48a183446dc5928d089cf8928ec6f64bb0593d7b446e5d4f` | SAFE | private path | 0 | email | 3; 11 |
| `M-LANDING-ENGINE-engine-r5-6470-report.md` | 48,335 | `87fe2635fd24a11925245de51dd422d818d9ff4a3b53b1a81f88be13b611d4dc` | other | private path, NEW | 4 | — | 1; 6 |
| `DOOR-ENGINE-precheck-r5-6476.md` | 44,692 | `cfc7978fb4d1cabbf2e5d028fc0fa1aa2e59e6a9b115166a47c7bc542e7bb445` | REFUSED | private path | 0 | email | 3; 18 |
| `M-LANDING-ENGINE-engine-r6-6481-report.md` | 56,949 | `1564183292e9d7b3d86aeae93d898bbd5a7d1e0697c274158760aa829b264e91` | other | private path, NEW | 1 | — | 2; 22 |
| `M-LANDING-ENGINE-engine-r7-6504-report.md` | 43,349 | `0826475370bc020415f5e51194e703f34c8c8687677cec1c35eeb76514397ac1` | other | private path | 0 | — | 1; 23 |
| `DOOR-ENGINE-precheck-r10-6524.md` | 52,571 | `0025c0229da3d0e55617559fcaeb1ed5d55eacd52bcb4584702262e93a6f5792` | SAFE | private path | 0 | email | 1; 14 |
| `DOOR-ENGINE-disclosure-6533.md` | 20,529 | `6e0dcd22ee41e91fe4db12dd486520b79f9d7212de762677fc8343aa2b9a1db2` | SAFE | private path, NEW | 1 | — | 5; 1 |
| `DOOR-ENGINE-disclosure-r2-6544.md` | 14,432 | `0f9ab46dfaaa0a5ba7c6fb3d8d5af86e56c9fc45f0d29d90327032e52d1dfa2b` | SAFE | private path, NEW | 1 | — | 5; 2 |

## 2. The ruling-241 screen of the texts (mandate 2)

`python3 -I <W>/6509/scripts/r241_6509.py <H> ee8940cd3… --textfile <E>/out/<file> --json …`, once per file (each exit 0). Result lines, verbatim:

- `land-msg.txt` (45 rows): `FAILING HITS: 13 | by class: {'PRIOR': 13} | T1 0 T2 13 | messages 0 | peak RSS bytes 483868672 | seconds 4.0`
- `banner.txt` (1 row): `FAILING HITS: 7 | by class: {'PRIOR': 7} | T1 0 T2 7 | messages 0 | peak RSS bytes 480034816 | seconds 3.7`
- `banner-wrapped.txt` (115 rows): `FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0 | peak RSS bytes 470482944 | seconds 3.7`
- `log-entry.txt` (3 rows): `FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0 | peak RSS bytes 481705984 | seconds 3.7`
- `README-doors.md` (9 rows): `FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0 | peak RSS bytes 480952320 | seconds 3.6`
- `README-makers.md` (9 rows): `FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0 | peak RSS bytes 480542720 | seconds 3.7`
- `README-records-1-doors.md` (11 rows): `FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0 | peak RSS bytes 469352448 | seconds 3.5`
- `README-records-1-makers.md` (15 rows): `FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0 | peak RSS bytes 480755712 | seconds 3.5`

Totals over the eight texts: NEW 0, PRIOR 46, SEALED 0, ATTRIBUTION 0, BASE 0, BRANCH-MESSAGE 0. Private references: a search of the eight texts for a home path, a temporary or scratch directory, a worktree or campaign-folder path, or the account name counts 0 in each. Person data: the only address-shaped string in any text is the Co-Authored-By trailer's no-reply address, in the land message only; no phone-shaped string.

## 3. The hand's typed manifest fields (mandate 3)

- `[unit].title`: true as a summary of ruling 278's engine; door 6534's A5 already noted that the texts also carry typed paragraphs; not re-raised.
- `[basis].statement`: true of `RULINGS_2026-10-14.md:7` (ruling 278 is the landing engine), in the unit's own words.
- `[[basis.cites]]` `what`: each of the six is true of its line (section 1.3).
- `[[decisions]]`: row 1 (5147 round 2 A1, ruling 279's line) is true of that ruling's two-lane direction and names the held-report exception as the record's own, pending the founder (root's E9(b)). Row 2 (5146 round 1 A15, ruling 287's line): its first clause is the ruling's one disclosed substitution; its second clause is the hand's inference, as door 6546's A4 noted; not re-raised. Row 3 (5146 round 2 A1) is true of the code: `facts.register_number` counts one landing per single-parent first-parent commit and refuses a merge commit that adds headings (`facts.py:13-48`), and `merge.register_append` refuses a tip whose addition heads more than one entry number (`merge.py:69-72`).
- `not_carried` `why`: section 1.4.
- `[substance]`: `what_it_is` (the catalogue-map sentence is now true of all 148 rows; section 4), `what_it_does_not_do` and `what_does_not_change` (section 1.2), `checker_moves` (no existing checker is moved: the 2 modified paths are the register and the map), `merge_note` (section 1.1) and `revert` (`tools/landing/manifests/landing-engine.toml:192`, the line the register's Reversal paragraph now cites) all hold.

## 4. The register entry and the catalogue map as the last two cures changed them (mandate 5)

`git diff -U0 26d0dc4bf ee8940cd3 -- exchange/CHECKER_CHANGES.md tools/landing/CATALOGUE_MAP.md` changes register lines 1176 (What it checks), 1182 (Doors) and 1184 (Reversal), and map line 11 (the count line) and rows H2 and H9.

- Register 1176: the map sentence now equals `[substance].what_it_is`'s; it is true of the map (below).
- Register 1182, Doors: the added sentences are true. Precheck 6524's heading names `26d0dc4bf` and its report ends SAFE; 6531 and 6532 judged `26d0dc4bf` and end SAFE; 6534's subject is tip `26d0dc4bf`'s package and it ends REFUSED; 6533's heading names the push from `4ef7625d4` to `26d0dc4bf` and it ends SAFE; 6544's heading names the push of `e00b5d7ec` and it ends SAFE; 6546 judged the package at `e00b5d7ec` and ends REFUSED. Maker 6539's commit (`e00b5d7ec`) moves the final maker from 6519's round-10 report to 6539's round-13 report, adds six lane rows (6519, 6531, 6532, 6534, 6537, 6538), holds 6524 and moves the Reversal cite (the manifest's `revert` line moved from 177 to 186). Maker 6551's commit (`ee8940cd3`) moves the final maker to 6551's round-14 report, adds 6539's and 6546's reports to the lane, holds the two disclosure doors and moves the cite to 192. Door 6546's A5 is cured: the paragraph now gives each verdict for the doors on `26d0dc4bf`.
- Register 1184, Reversal: line 192 of the tip's manifest is the `revert` line.
- Map line 11: my recount over the 148 table rows gives `implemented 116`, `generated away 31`, `dropped 1`; of the 116, 74 name a test or a subTest row and 42 open with the dash, and the 7 E2E-only rows it names are among the 42. Every test name in a witness cell exists in the module (0 missing). Its added sentence (a sabotage that stops either check refusing left the whole module green) is what I measured, below.
- Rows H2 and H9 give a reason after the dash, and each reason is true. H2: `merge.merge` refuses with no tree only when `git merge-tree` fails (`merge.py:246-250`), and rows C12 and C13 check the predecessor first. H9: `merge.migration_rekey` itself removes the old file from the index and the disk (`merge.py:221-222`), and `merged.after`'s staged-set compare (`merged.py`, the `staged != want` test) refuses a left one.

The catalogue-map sentence against all 148 rows: every implemented row either names a test (74) or gives a reason after the dash (42, the shortest a cross-reference such as "as J1"), and each of the 32 generated-away or dropped rows gives its reason in its fourth cell (some by cross-reference to another row's reason, e.g. "as A2"). Door 6546's B1 is cured.

Sabotage, measured in `<S>/sab`, a copy of the tip exported by `git archive` with the walled paths excluded. One check was sabotaged at a time; then the original bytes were written back and the same selection was run again. Script `<S>/sab.py`; each result line verbatim:

- `H8: sabotaged exit 1 [Ran 1 test in 1.359s / FAILED (failures=1)] | restored exit 0 [Ran 1 test in 1.543s / OK] | RED-then-GREEN` (the pinned-output digest refusal in `merge.bespoke` disabled; `test_a_bespoke_resolution_whose_hunks_moved_refuses`)
- `C11: sabotaged exit 1 [Ran 1 test in 1.683s / FAILED (failures=1)] | restored exit 0 [Ran 1 test in 1.507s / OK] | RED-then-GREEN` (the merge-base refusal in `checks.base`; `test_a_wrong_base_refuses`)
- `D5: sabotaged exit 1 [Ran 1 test in 1.433s / FAILED (failures=1)] | restored exit 0 [Ran 1 test in 1.586s / OK] | RED-then-GREEN` (the pushInsteadOf refusal in `checks.origin`; `test_a_pushInsteadOf_rule_refuses`)
- `H25: sabotaged exit 1 [Ran 1 test in 3.029s / FAILED (failures=1)] | restored exit 0 [Ran 1 test in 2.661s / OK] | RED-then-GREEN` (the anchor mismatch refusal in `merged.migrations`; `test_an_anchor_that_is_not_the_measured_count_refuses`)
- `J4: sabotaged exit 1 [Ran 1 test in 3.604s / FAILED (failures=1)] | restored exit 0 [Ran 1 test in 2.921s / OK] | RED-then-GREEN` (the digest-claim refusal in `carry.guard`; row J4 is witnessed "as J3", by `test_the_person_data_guard_refuses_a_receipt_shape_and_a_digest_claim`)
- `E7: sabotaged exit 1 [Ran 1 test in 3.389s / FAILED (failures=1)] | restored exit 0 [Ran 1 test in 2.514s / OK] | RED-then-GREEN` (the seal-intact refusal in `merged.after`; `test_a_seal_that_does_not_print_intact_refuses`)
- `H2-whole-module: sabotaged exit 0 [Ran 94 tests in 101.582s / OK] | restored exit 0 [Ran 94 tests in 102.110s / OK] | NOT RED-then-GREEN` (H2's refusal disabled: no test makes it refuse, as the row now says)
- `H9-staged-set-compare-whole-module: sabotaged exit 0 [Ran 94 tests in 101.911s / OK] | restored exit 0 [Ran 94 tests in 109.783s / OK] | NOT RED-then-GREEN` (the staged-set compare disabled: no test makes it refuse, as rows H9 and I10 say)
- `H9-left-old-file: sabotaged exit 1 [Ran 1 test in 2.950s / FAILED (failures=1) | refusals seen: REFUSE: the staged set is not the branch-side files and the records: extra ['db/migrations/0003_c.sql'], missing []] | restored exit 0 [Ran 1 test in 4.049s / OK] | RED-then-GREEN` (the re-key's removal of the old file disabled: the re-key test turns red at the staged-set compare, as H9's reason says)

The cures' own diff screened under the brief's instrument, `r241_6509.py <H> ee8940cd3… --frm 26d0dc4bf…` (the two commits' messages and their whole diff, 29 added non-empty lines over the register, the map and the manifest): `FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 2 | peak RSS bytes 501186560 | seconds 4.1`. NEW 0.

## 5. Root's rulings E1 to E9

- E1: no README row copies a report's words. Each row's "its line 1 says" cell is `—`, and a verdict word stands only where the last line is exactly SAFE or REFUSED (section 1.4).
- E2: the 12 lane files screen NEW 0 under the brief's instrument (PRIOR 1 to 11 each; the register preparation 0 hits), and they hold no home path, no account name and no guard kind. They do hold home-token worktree paths, as door 6546's A1 noted; that goes to root's records-part decision, and the records part has its own door. Every count follows the holds.
- E3: section 7.
- E4, E5 and E6 are outside this door's texts; the unit still carries `tools/landing/manifests/staging-1.toml` (E6).
- E7: I am not among the excluded doors.
- E8 and E9: the three held decisions render with no word of their reports; the 6405 reason is the re-worded one; decision row 1 says what E9(b) asked; the texts screen NEW 0 with 0 private references.

## 6. The engine's test module, run

- macOS Python 3.14.3, in a full copy of the tip (walled paths excluded), `SPINE_TEST_WORKER=6557 python3 -m unittest packages.spine.tests.test_landing_engine`: `Ran 94 tests in 99.833s` / `OK`.
- macOS Python 3.12.14 (CI's minor version, with `python3` on PATH pointing to it), the same command: `Ran 94 tests in 107.641s` / `OK`.
- Before each heavy step, the oracle check printed `0` and the unittest count printed `0`.

## 7. The screen of this report (mandate 4)

Before finishing I screened this file's final bytes with the brief's instrument, `python3 -I <W>/6509/scripts/r241_6509.py <H> ee8940cd3… --textfile FINAL.md --json …` (exit 0). Its rows line and result line, with the run-dependent memory and seconds fields left off, read:

- `T1 lines 0 messages 0  T2 added non-empty lines 188`
- `FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0`

NEW 0. On the same bytes: a search for a home path, a temporary or scratch directory, a worktree or campaign-folder name, a path into the campaign folder, root's worktree or the hand's checkout by any shorthand, or the account name counts 0 lines; main's person-data guard returns `[]`; the engine's receipt-shape and digest-claim tests (`carry.guard`'s two patterns) match 0 times. This report quotes no ruling text and no word of a held report.

## BLOCKING

**None.**

## Advisory

- **A1. Two refusals of the engine have no tampering witness at all.** With H2's merge-tree refusal disabled, and separately with the staged-set compare in `merged.after` disabled, all 94 tests stay green (section 4). The map says both truthfully, at rows H2, H9 and I10. A fixture that leaves a stray staged path, or whose predecessor merge fails, would witness them. This is for the engine follow-up unit.
- **A2. Four held reports also return a person-data kind that their reasons do not name.** Main's guard returns the kind `email` for `DOOR-ENGINE-code-5146.md`, `DOOR-ENGINE-precheck-r4-6450.md`, `DOOR-ENGINE-precheck-r5-6476.md` and `DOOR-ENGINE-precheck-r10-6524.md`. Their reasons give only the private-path and NEW classes, and no text says they are free of person data, so nothing stated is false. I printed no value and did not establish whether each hit is a real address or an attribution address. This is for root's records-part decision.
- **A3. The register's Doors paragraph calls each single-commit cure "the commits after …".** The range after `26d0dc4bf` up to `e00b5d7ec` is one commit, and so is the range after `e00b5d7ec`. The paragraph is true in substance; this is wording only, for the engine follow-up unit.
- **A4. Items I measured again that earlier doors already raised and root has routed; not re-raised.** 
  - `INV-ENGINE-REVERSAL-5165.md` screens NEW 0 under the brief's instrument, against its reason (6534's A3, 6546's A3; the records-part decision).
  - Five carried records-lane reports hold home-token worktree paths (6546's A1; the records-part decision).
  - The docstring at `tools/landing/__init__.py:18-21` keeps the old map wording (6534's A1, 6546's A6; the follow-up unit).
  - Decision row 2's second clause is the hand's inference (6546's A4; the follow-up unit).
  - The title's wording (6534's A5) and the eight held door reports that end SAFE and are named only in the Not carried list (6534's A2).

## Could not verify

- CI itself: I ran the module on macOS under 3.14.3 and 3.12.14, not on Linux 3.12 in the local image. A local pass does not prove CI.
- The signing door's placeholders (`__SIGNING_NAME__`, its agent, round, heading, bytes and digest) are filled at `run`. The texts' "3 ending SAFE" and the README's SAFE cell depend on this report's last line, which the run re-reads.
- 68 of the 74 named witnesses I did not sabotage; I sampled six (H8, C11, D5, H25, J4 by J3's test, E7) and both dash rows H2 and H9.
- The dry console's code-PR diff size (460,709 bytes) appears in no text, and I did not re-measure it. The run re-measures the size with this report in place.
- The hand's own private-reference pattern was not re-run. My classes for the held reasons come from my own search, described in section 1.4.

SAFE
