# INV-A — the first instruction-control binding audit (worker 4837)

*Disclosure by the hand: the investigator returned this report as text and wrote no file, saying its harness instructions forbid report files. Saved verbatim by the accountable hand on 2026-10-11, unedited below this line. Harness figures for the run: 206,984 tokens, 64 tool uses, 677 s.*

---

# INV-A: binding check for the first case, BODY_REMOVE_.github/workflows/ai-code-gates.yml (report-only, 2026-10-11)

**Report file not saved.** My harness instructions tell me not to write report or findings .md files, and the brief made saving optional. So this message is the whole report, and nothing was written to `exchange/session-2026-10-11-claude/`. That directory already exists, so saving would not need a new one.

**What I changed:** nothing. I ran no `.proposed` file and no test, created no directories, and fetched nothing. Every git call used `--no-optional-locks` so that `status` would not rewrite the index. T's HEAD (`820f50b88075d94139db9b7fd2cdce3a1eeb57f7`) and its 279 `status --porcelain` lines were the same before and after my work. C's HEAD is `e884b36e9d172e34b96385196c30ebc9ef9d6e6d` (`git rev-parse HEAD`). I opened no walled path. No private-capture coordinate appears below.

Path shorthand: K = `exchange/instruction-option2-focused-witness-20261009/`, S = `exchange/instruction-five-body-successor-20261008/`, E = `exchange/store-local-enrollment-20261008/reserved-amendment-choice.r1/OPTION2-EDITORIAL-1500__`.

## Task 1: are the pinned files present and correct under T's root?

**How I hashed.** I read the installer as text with `ast.literal_eval`; it was never imported. I took COPY, CASE_SPECS, BINDINGS_PIN and PACKAGE_PINS from it (`*BINDINGS_PIN` expanded), and the 35 selected rows plus the two named support rows from `K/SOURCE-BINDINGS.r1.json`. Then one loop:
```
python3 -I hash_rows.py "<T>"
  for grp, rel, n, h in rows:                      # 60 rows
      data = open(T/rel,'rb').read(); an, ah = len(data), sha256(data)
      git --no-optional-locks -C T ls-files --error-unmatch -- rel
      git --no-optional-locks -C T status --porcelain -- rel
```
A second check used `shasum -a 256` and `wc -c` over the 48 unique paths. It agreed with all 60 pins on the full 64 hex characters (60 agree, 0 disagree).

**What the rows are.** There are 60 rows: 35 selected, 2 support, 12 COPY sources, 6 package pins, 1 prepared file and 4 postimages. They cover 48 unique paths.
- Selected, support and COPY sources are resolved from TREE (`K/NEXT-BODY-INSTALLER.r1.py.proposed:101-103`, `:195`).
- The package pins, the prepared file and the postimages are resolved from PACKAGE, which is K under T (`:91-92`).

**Result: 60 MATCH, 0 MISMATCH, 0 MISSING.** The belief that TREE is T's repository root holds for every pinned identity.
- All 48 files have one hard link and are owned by my uid. No path has a symlink anywhere in its ancestry. Those are the conditions the installer's `read()` and `canonical()` demand (`installer:59,65`).
- 33 rows (22 unique paths) are tracked and clean at HEAD.
- 27 rows (26 unique paths) are untracked. All of them sit in S, which `git status` reports as `?? exchange/instruction-five-body-successor-20261008/`.
  - `git log --all --oneline -- S` returns 0 commits, and S does not exist in C.
  - All 26 files' contents do exist as objects in T's git store (`git hash-object` then `git cat-file -e`: 26 present, 0 absent). Whether any branch reaches those objects is not established.
- The other closeout pins also match: handback 17188/e6c3f2eb…, source review 9332/ca161baf…, native requests 12220/aaa6e073…, installer 21365/eba11d62…, capture 24325/b287fb99…, runtime nomination 1767/d028c5cc….

| # | group | path | pinned bytes/sha16 | actual bytes/sha16 | verdict | git |
|---|---|---|---|---|---|---|
| 1 | SEL | S/.claude__hooks__libration-initiate.sh.successor-r1.proposed | 828/a017b210a1b08a42 | 828/a017b210a1b08a42 | MATCH | untracked (??) |
| 2 | SEL | S/.cursor__rules__libration-campaign.mdc.successor-r1.proposed | 296/01381fce8268902b | 296/01381fce8268902b | MATCH | untracked (??) |
| 3 | SEL | S/.devin__rules__libration-campaign.md.successor-r1.proposed | 223/f6e3c1498560d65a | 223/f6e3c1498560d65a | MATCH | untracked (??) |
| 4 | SEL | E/github__workflows__ai-code-gates.yml.proposed | 7391/1e177f380bd1ed95 | 7391/1e177f380bd1ed95 | MATCH | tracked |
| 5 | SEL | S/.gitignore.successor-r1.proposed | 175/9abdd5c78c2ed3c9 | 175/9abdd5c78c2ed3c9 | MATCH | untracked (??) |
| 6 | SEL | S/.windsurf__rules__libration-campaign.md.successor-r1.proposed | 223/f6e3c1498560d65a | 223/f6e3c1498560d65a | MATCH | untracked (??) |
| 7 | SEL | E/3_Engineering.md.proposed | 213826/fc98194e2cf55db1 | 213826/fc98194e2cf55db1 | MATCH | tracked |
| 8 | SEL | S/AGENTS.md.successor-r1.proposed | 9963/fc88b684c258d8a2 | 9963/fc88b684c258d8a2 | MATCH | untracked (??) |
| 9 | SEL | S/CAMPAIGN_CONTRACT.md.successor-r1.proposed | 28088/179d175358aa6e83 | 28088/179d175358aa6e83 | MATCH | untracked (??) |
| 10 | SEL | S/CLAUDE.md.successor-r1.proposed | 11/336cc4fbf19beaad | 11/336cc4fbf19beaad | MATCH | untracked (??) |
| 11 | SEL | S/START_HERE.md.successor-r1.proposed | 2331/cb8e8e2bde3ca0b7 | 2331/cb8e8e2bde3ca0b7 | MATCH | untracked (??) |
| 12 | SEL | E/constitution__EXECUTABLES.md.proposed | 78083/4eab27301bce07dd | 78083/4eab27301bce07dd | MATCH | tracked |
| 13 | SEL | E/evals__check_pins.py.proposed | 40328/9205f3bfe0f60fdb | 40328/9205f3bfe0f60fdb | MATCH | tracked |
| 14 | SEL | E/evals__run_evals.py.proposed | 19679/42b1938ae5d911b2 | 19679/42b1938ae5d911b2 | MATCH | tracked |
| 15 | SEL | E/evals__statespec_shards.py.proposed | 31139/af88e9bce32b80e2 | 31139/af88e9bce32b80e2 | MATCH | tracked |
| 16 | SEL | S/exchange__STANDING_AUTHORITY.md.successor-r1.proposed | 25209/ba17c135ad287780 | 25209/ba17c135ad287780 | MATCH | untracked (??) |
| 17 | SEL | S/exchange__THE_HANDOFF.md.successor-r1.proposed | 150640/07f3b143bcfa78f6 | 150640/07f3b143bcfa78f6 | MATCH | untracked (??) |
| 18 | SEL | E/exchange__constitution-history__R229-CROSSWALK.md.proposed | 67182/766db6d4ca99d7ed | 67182/766db6d4ca99d7ed | MATCH | tracked |
| 19 | SEL | S/exchange__constitution-history__R229-PUBLIC-LAW-CASES.md.successor-r1.proposed | 48479/c5a349c61b719002 | 48479/c5a349c61b719002 | MATCH | untracked (??) |
| 20 | SEL | E/loop.sh.proposed | 4922/0bdaba8b49244df7 | 4922/0bdaba8b49244df7 | MATCH | tracked |
| 21 | SEL | S/packages__spine__tests__test_door_files.py.successor-r1.proposed | 5588/afeb0426be35df21 | 5588/afeb0426be35df21 | MATCH | untracked (??) |
| 22 | SEL | S/packages__spine__tests__test_section22_seal.py.successor-r1.proposed | 35883/4081d3a75530a1a5 | 35883/4081d3a75530a1a5 | MATCH | untracked (??) |
| 23 | SEL | S/packages__spine__tests__test_session_tool.py.successor-r1.proposed | 178918/6e2b950f18906eaa | 178918/6e2b950f18906eaa | MATCH | untracked (??) |
| 24 | SEL | S/scripts__land.sh.successor-r1.proposed | 32928/6e518212fbebd153 | 32928/6e518212fbebd153 | MATCH | untracked (??) |
| 25 | SEL | S/session__harness__aider.md.successor-r1.proposed | 1651/213afcf1b63fe1b4 | 1651/213afcf1b63fe1b4 | MATCH | untracked (??) |
| 26 | SEL | S/session__harness__bare-terminal.md.successor-r1.proposed | 1667/747f1d231ed71971 | 1667/747f1d231ed71971 | MATCH | untracked (??) |
| 27 | SEL | S/session__harness__claude-code.md.successor-r1.proposed | 1670/0c5bf388fda03c6f | 1670/0c5bf388fda03c6f | MATCH | untracked (??) |
| 28 | SEL | S/session__harness__codex.md.successor-r1.proposed | 1883/89913c1944fb14fc | 1883/89913c1944fb14fc | MATCH | untracked (??) |
| 29 | SEL | S/session__harness__copilot.md.successor-r1.proposed | 1655/e7cf52cda854df89 | 1655/e7cf52cda854df89 | MATCH | untracked (??) |
| 30 | SEL | S/session__harness__cursor.md.successor-r1.proposed | 1653/02b265d1bd477f75 | 1653/02b265d1bd477f75 | MATCH | untracked (??) |
| 31 | SEL | S/session__harness__devin.md.successor-r1.proposed | 319/7950137d249ca3d0 | 319/7950137d249ca3d0 | MATCH | untracked (??) |
| 32 | SEL | S/session__harness__generic.md.successor-r1.proposed | 1655/086cb74e98d22a9b | 1655/086cb74e98d22a9b | MATCH | untracked (??) |
| 33 | SEL | S/session__harness__windsurf.md.successor-r1.proposed | 1657/2ba4ef085a6eb630 | 1657/2ba4ef085a6eb630 | MATCH | untracked (??) |
| 34 | SEL | S/tools__mirror_check.py.successor-r1.proposed | 6595/64ab8550137289aa | 6595/64ab8550137289aa | MATCH | untracked (??) |
| 35 | SEL | E/tools__session.py.proposed | 209221/d57b1d841aca774b | 209221/d57b1d841aca774b | MATCH | tracked |
| 36 | SUP | 1_Vision.md | 24786/512407f882187748 | 24786/512407f882187748 | MATCH | tracked |
| 37 | SUP | 3_Engineering.md | 261483/e305f312586468e3 | 261483/e305f312586468e3 | MATCH | tracked |
| 38 | COPY[.github/workflows/ai-code-gates.yml] | E/github__workflows__ai-code-gates.yml.proposed | 7391/1e177f380bd1ed95 | 7391/1e177f380bd1ed95 | MATCH | tracked |
| 39 | COPY[.gitignore] | S/.gitignore.successor-r1.proposed | 175/9abdd5c78c2ed3c9 | 175/9abdd5c78c2ed3c9 | MATCH | untracked (??) |
| 40 | COPY[1_Vision.md] | 1_Vision.md | 24786/512407f882187748 | 24786/512407f882187748 | MATCH | tracked |
| 41 | COPY[3_Engineering.md] | E/3_Engineering.md.proposed | 213826/fc98194e2cf55db1 | 213826/fc98194e2cf55db1 | MATCH | tracked |
| 42 | COPY[constitution/EXECUTABLES.md] | E/constitution__EXECUTABLES.md.proposed | 78083/4eab27301bce07dd | 78083/4eab27301bce07dd | MATCH | tracked |
| 43 | COPY[evals/check_pins.py] | E/evals__check_pins.py.proposed | 40328/9205f3bfe0f60fdb | 40328/9205f3bfe0f60fdb | MATCH | tracked |
| 44 | COPY[evals/run_evals.py] | E/evals__run_evals.py.proposed | 19679/42b1938ae5d911b2 | 19679/42b1938ae5d911b2 | MATCH | tracked |
| 45 | COPY[evals/statespec_shards.py] | E/evals__statespec_shards.py.proposed | 31139/af88e9bce32b80e2 | 31139/af88e9bce32b80e2 | MATCH | tracked |
| 46 | COPY[exchange/constitution-history/3_Engineering.f05c1bc6.md] | 3_Engineering.md | 261483/e305f312586468e3 | 261483/e305f312586468e3 | MATCH | tracked |
| 47 | COPY[exchange/constitution-history/R229-CROSSWALK.md] | E/exchange__constitution-history__R229-CROSSWALK.md.proposed | 67182/766db6d4ca99d7ed | 67182/766db6d4ca99d7ed | MATCH | tracked |
| 48 | COPY[loop.sh] | E/loop.sh.proposed | 4922/0bdaba8b49244df7 | 4922/0bdaba8b49244df7 | MATCH | tracked |
| 49 | COPY[tools/session.py] | E/tools__session.py.proposed | 209221/d57b1d841aca774b | 209221/d57b1d841aca774b | MATCH | tracked |
| 50 | PKGPIN | K/invoke_one.r7.py.proposed | 13150/1f4812d82abfeddc | 13150/1f4812d82abfeddc | MATCH | tracked |
| 51 | PKGPIN | K/focused_witness.r6.py.proposed | 30457/dd0ad01f54b80529 | 30457/dd0ad01f54b80529 | MATCH | tracked |
| 52 | PKGPIN | K/CASES.r4.json | 84000/42c44fb07db8c0e1 | 84000/42c44fb07db8c0e1 | MATCH | tracked |
| 53 | PKGPIN | K/ENDPOINT-BINDINGS.r2.json | 180323/f2c857bc32619b2d | 180323/f2c857bc32619b2d | MATCH | tracked |
| 54 | PKGPIN | K/SOURCE-BINDINGS.r1.json | 34187/8004cacd64599679 | 34187/8004cacd64599679 | MATCH | tracked |
| 55 | PKGPIN | K/INDEPENDENT-INDEX.r1.json | 44807/394ffd70b0d4c670 | 44807/394ffd70b0d4c670 | MATCH | tracked |
| 56 | PREPARED | K/NEXT-BODY-PREPARED.remove-workflow.r1.json.proposed | 6457/057600ff9003a483 | 6457/057600ff9003a483 | MATCH | tracked |
| 57 | POST[constitution/EXECUTABLES.md] | K/NEXT-BODY-COPY.remove-workflow.companion.r1.proposed | 56313/995d20b7371f699e | 56313/995d20b7371f699e | MATCH | tracked |
| 58 | POST[evals/check_pins.py] | K/NEXT-BODY-COPY.remove-workflow.guard.r1.proposed | 40328/f5a1b7a466f93d89 | 40328/f5a1b7a466f93d89 | MATCH | tracked |
| 59 | POST[exchange/constitution-history/R229-CROSSWALK.md] | K/NEXT-BODY-COPY.remove-workflow.crosswalk.r1.proposed | 2275/1c5423624ed17279 | 2275/1c5423624ed17279 | MATCH | tracked |
| 60 | POST[tools/session.py] | K/NEXT-BODY-COPY.remove-workflow.session.r1.proposed | 209221/cbd8f8f2dd11bfd6 | 209221/cbd8f8f2dd11bfd6 | MATCH | tracked |

## Task 2: is the operator grant tied to a particular actor?

### Founder answer records

**No founder answer names these programmes.** I grepped every `ANSWERS-*` and `FOUNDER-RELEASE*` record in C/exchange and T/exchange for `SELECTED_STRUCTURAL|focused[-_ ]witness|OPTION2|option2|instruction-option2|predicate`. Nothing matched (grep exit 1).
- The basis claimed for the earlier executions is in a maker record, not a founder answer. `K/SELECTED-STRUCTURAL-INVOCATION-PROPOSAL.r2.md:155`: "The founder's existing instruction-redesign request includes representative verification; older 'later authorized' preparation prose is not a fresh founder reservation."
- That request survives only as root's own summary of what the founder asked. `C:exchange/HANDOFF-2026-10-01-usage-limit-stop.md:2033`: "The founder requested a first-principles coordinated redesign of AGENTS.md/CLAUDE.md. … A owns bounded governance/consumer diagnosis, D separate candidate authorship, N independent review, root overall judgment/harness evidence."
  - It names "root" as a role.
  - It says nothing about a private parent, custody or succession.

**Q90/Q91 do not grant execution authority for these tests.** Their answers cover fetch and QG fixture custody (`C:exchange/ANSWERS-Q90-Q91-RELEASE-2026-10-09.json:12-31`). `K/REPAIR-HANDBACK.r1.md:39` says their approval "neither edits those question records nor confers instruction-test execution authority."

**The one founder clause on the instruction arc that names roles** is `C:exchange/ANSWERS-Q69-Q71-RELEASES-2026-10-07.json:40` (R271): "Request fresh Astra at highest supported effort … Ordinary workers remain Sol/High."

**Founder answers that name an actor or admit a successor all belong to other programmes:**
- `C:exchange/ANSWERS-Q74-Q81-Q82-Q83-RELEASES-2026-10-08.json`:
  - `:39-40` R274: "Authorize the exact correction, qualified successor and bounded recheck"; actor "/root/store_m3_successor_oct8".
  - `:49-50` R281: actor "/root/instruction_a3_review_oct8", "Fresh independent Sol/High reviewer".
  - `:58-59` R282 and `:67-68` R283 follow the same pattern.
- `C:exchange/QUESTIONS-Q74-Q81-Q82-ACTOR-CUSTODY-AMENDMENT-2026-10-07.json:30`: "Replace the original-actor-only condition with one qualified independent Sol/High reviewer recorded by root before work".
- `C:exchange/ANSWERS-Q87-Q89-RELEASE-2026-10-08.json:26` (R289): "Authorize one qualified successor for the exact installation". Its packet (`C:exchange/QUESTIONS-Q89-LEDGER-INSTALLATION-ACTOR-SUCCESSOR-2026-10-08.json:9`) says: "The outstanding issue is its same-N restriction".

**The 2026-10-11 founder record:** `T:exchange/FOUNDER-RELEASES-Q92-Q93-Q94-2026-10-11.json:88`: "Original actor separation, actual operand/runtime/source/resource qualification … remain as each packet specifies." The Q94 r3 "temporary-parent" exception (`:73`, `:84`) applies only to QG (`T:exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md:109`: "Q94 applies only to its named QG recovery").

### The prepared package (maker and request records)

**(a) Who operates:**
- `K/NEXT-BODY-EXECUTION-HANDBACK.r1.md:83`: "Root is original sole operator/controller through currentness intervals; apparatus author cannot accept own work."
- `:9`: "This maker reuses those meanings, not their actor/resource grant."
- `:91`: "Root/different checker binds serving route and exact literal operands before effect without borrowing another actor's resources."
- `K/NEXT-FOUR-EXECUTION-HANDBACK.r1.md:47`: "Root remains sole original operator/controller…"
- `K/SELECTED-STRUCTURAL-EXECUTION-HANDBACK.r1.md:3`: "Root is the original operator."

**(b) Private parent and capture custody:**
- `K/NEXT-BODY-NATIVE-REQUESTS.r1.json.proposed:186`: `"P/PDEV/PINO": "root original qualified owned0700 nonsymlink private parent and retained identity"`
- `K/NEXT-BODY-EXECUTION-HANDBACK.r1.md:77`: "Root binds TREE/PACKAGE, unchanged canonical PY and original qualified P/PDEV/PINO privately"
- `:62`: "Proposed fresh capsule under original P"
- `:81`: "CAP reuse is only this programme's freshly installed root-owned accepted capsule, never someone else's original resource."
- `K/SELECTED-STRUCTURAL-EXECUTION-HANDBACK.r1.md:26`: "P is root's already qualified owned0700 nonsymlink private parent … No old actor, adopted capsule, guessed locator or private discovery is authorized."

**What the code itself enforces:** P, PDEV and PINO are command-line operands. The code checks only that P is a directory, is owned by the running uid, has mode 0700, and has (dev, inode) equal to the operands (`installer:183-192`; `K/NEXT-BODY-CAPTURE.r1.py.proposed:142-144,176-178`). No particular P identity is written into the code.

### Closeout and handoff records (root-authored)

**(c) Succession and custody transfer:**
- `T:exchange/CODEX-CLOSEOUT-AUTHORITY-2026-10-11.md`:
  - `:5`: "An actor-specific grant does not transfer merely because the harness or model changes."
  - `:11`: "These source records do not grant execution or adoption of the old root's private parent, captures or runtime custody."
  - `:15`: the early candidate decision, "explicitly bind lawful fresh successor-owned private parent/capture custody or an expressly authorized bounded custody transfer". `:21` and `:39` withdraw it ("the early conditional linkage is withdrawn").
  - `:41`: "the successor must resolve actual original-operator/currentness continuity, lawful private P/PDEV/PINO nomination … Newly nominated root-owned resources do not give ownership of the old root's original parent or retained capsules. … If a concrete next effect proves unavailable solely because an operative packet reserves it to an old actor or expressly held custody, surface that exact clause and only the one fixed workflow-removal preparation/capture succession decision".
- `T:exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md`:
  - `:81`: "If they exclude the successor, prepare only the concrete next-case succession release; do not claim this handoff transferred custody."
  - `:100`: "Original private parent P and its ownership identity are located through the existing nomination; this record grants no discovery or adoption."
  - `:131`: "Do not transfer a specifically named actor's grant merely by assigning a successor."
  - `:139`: "accountable operator was `/root`. … No ownership is silently assigned to Claude; it must nominate lawful distinct successors for its next bounded work."
- `T:exchange/CLAUDE-CODE-STARTUP-2026-10-11.md`:
  - `:27`: "An actor-specific grant or original private custody does not transfer automatically to you."
  - `:37`: "Original private P and existing capsules cannot be adopted automatically."
- `T:exchange/CODEX-CLOSEOUT-INDEPENDENT-REVIEW-2026-10-11.md:3`: "no … successor custody acceptance follows."
- The delivery map, `C:exchange/session-prepared-2026-09-25/investigations/CODEX-PHASE1-FOUNDER-STATUS-INVENTORY-2026-10-02.md`:
  - `:1749`: "No actual runtime/fixture custodian … supplied by the old records. Root nominated /root/r290_prequery_source_oct10 as prospective owner of newly created resources only".
  - `:1766`: "Root is the prospective operator of new resources only."

**Small misquotation in the authority record.** `AUTHORITY:15` puts 'Root remains sole original operator/controller' in quotation marks as the NEXT-BODY handback's words. The NEXT-BODY bytes actually read "Root is original sole operator/controller…" (`:83`). The "remains" wording is from `NEXT-FOUR-EXECUTION-HANDBACK.r1.md:47`.

### Answer

**Bound to the Codex root or to "root" generally?** As written, the binding is to the original root. The package says "original sole operator/controller" (`HANDBACK:83`) and "root original qualified … private parent" (`NATIVE-REQUESTS:186`). The closeout names that operator as `/root` (`CLOSEOUT:139`), and it repeatedly separates "the old root" from "the successor" (`AUTHORITY:11`, `:41`). But that tie comes from maker, request and closeout records written by root. I found no founder answer that names the operator, the private parent or the succession for these six controls or for the earlier executions. The only founder-level basis cited is a role-generic redesign request, recorded by root (`C HANDOFF:2033`).

**Does any clause forbid a fresh private parent nominated by a successor?** None does so expressly. The clauses forbid adopting or owning the old P and its capsules (`AUTHORITY:11`, `:41`; `CLOSEOUT:100`; `STARTUP:37`) and forbid automatic transfer of grants (`AUTHORITY:5`; `CLOSEOUT:131`; `STARTUP:27`). However, the frozen typed operand (`NATIVE-REQUESTS:186`) together with `HANDBACK:62`, `:77` and `:83` defines P as root's original parent. A fresh P therefore departs from the frozen request definition. That is exactly the situation `AUTHORITY:41` says to surface as a one-case succession decision.

**Does any clause already admit one?** No. The only text that would have admitted it (`AUTHORITY:15`) was a conditional candidate and was withdrawn (`AUTHORITY:21`, `:39`). The successor precedents (R274, R281, R282, R289) cover other programmes only.

## Task 3: runtime identity (metadata only, not executed)

I ran `stat -f …`, `stat -L`, `shasum -a 256` and `ls -l` on `/Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/bin/python3.9`:
- It is a regular file (not a symlink), mode -rwxr-xr-x, 1 hard link, uid 0, gid 0, 102352 bytes, mtime Mar 7 2026, ctime Apr 3 2026.
- sha256 is `9ea22c79baac7ee6906d807799f351ae5de25b74be3ead66370714ea5348ca9f`.
- No symlink appears anywhere in its path.

**It matches the nomination's 102352 bytes / 9ea22c79…ca9f** (`K/WRAPPER-RUNTIME-NOMINATION.2026-10-10.json:16`).

## What I could not determine

- **Runtime checks:** whether the interpreter reports version 3.9.6 and the isolated, no-site and no-bytecode flags that `installer:188-189` requires. Confirming that would mean running it.
- **The original private parent:** its existence, identity or currentness. I looked for no private path.
- **The 26 untracked files:** whether any branch reaches their contents.
- **The startup prompt:** whether the founder actually pasted `CLAUDE-CODE-STARTUP-2026-10-11.md` ("under my live command", `:3`) into this session.
- **Completeness of the search:** whether a founder clause about these controls exists outside the `ANSWERS-*`/`FOUNDER-RELEASE*` records I grepped. Of the 221 C/exchange and 240 T/exchange top-level files that contain one of the search terms, I read only the subset cited above.

Nothing else is attached; this message is the whole report.
