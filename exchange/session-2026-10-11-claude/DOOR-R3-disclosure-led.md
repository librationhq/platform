*Saved verbatim by the orchestrating hand from worker 4926's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:40 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# Disclosure door 4926: `exchange/session-2026-10-11-claude/led/` (21 files)

**Who checked.** Worker 4926, a read-only disclosure door. I wrote none of these files and wrote nothing in any worktree. I fetched nothing and opened no walled path.
**When.** I finished at 2026-10-11 09:38:20 IST (read from `date`). At that moment the 21 files concatenated in name order hashed to sha256 `b4ee0b4f…`. My verdict covers those bytes only.
**What I read.** All 21 files, whole (2,855 lines). Also door 4920's report and THE_HANDOFF §8.
**What I ran.**
- I copied main's `packages/spine/pii.py` into `<scratchpad>/4926/` with `git show main:`.
- Value-free scanners (`scan.py`, `residue.py`, `counts.py`) applied the three redactions and then counted classes per line.
- Two `git grep` counts on main, with the walls excluded.

## Per-file classes and verdicts

These classes are 0 in every file:
- container names (`spine-intake-test-pg-N`, a `SPINE_TEST_WORKER` value). "container" appears only as a word.
- vault path and hold-close area names
- non-attribution emails and phones
- tool-call ids
- loopback ports, URLs and IPs
- private capture, BINDING/COMMAND, run-prefix and capsule values

Worker and door ids (48xx/49xx) appear in 20 of the 21 files. They are labels.

Column meanings: **acct** = `/Users/deepankerseth` lines; **scr** = `claude-501` scratchpad lines; **attr** = no-reply attribution address; **walled** = walled names, naming only; **sess** = session-id lines; **tmp** = generic `/private/tmp` lines; **codex** = `.codex/` lines.

| file | acct | scr | attr | walled | sess | tmp | codex | left after the 3 redactions | verdict |
|---|---|---|---|---|---|---|---|---|---|
| DOOR-LED-a | 1 (:11) | 1 (:20) | 0 | 1 (:140, main's fixture name) | :20 (in the scratchpad path), :27 (trailer) | 0 | 0 | none | labelled copy |
| DOOR-LED-b | 5 (:9,:15,:20,:21,:240) | 0 | 0 | 1 (:12, exclusion list) | 0 | 0 | 2 (:15,:20) | none | labelled copy |
| DOOR-LED-c | 1 (:11) | 0 | 0 | 0 | 0 | 0 | 0 | none | labelled copy |
| DOOR-LED2-a | 1 (:9) | 0 | 1 (:100) | 0 | 0 | 0 | 0 | none | labelled copy |
| DOOR-LED2-b | 1 (:7) | 0 | 0 | 0 | 0 | 0 | 0 | none | labelled copy |
| DOOR-LED2-c | 2 (:7,:108) | 0 | 0 | 1 (:9) | 0 | 0 | 0 | none | labelled copy |
| DOOR-LED3-a | 0 | 0 | 1 (:103) | 1 (:9) | 0 | 1 (:61) | 0 | none; :104 see A4 | labelled copy |
| DOOR-LED3-b | 1 (:7) | 0 | 0 | 0 | 0 | 0 | 0 | none | labelled copy |
| DOOR-LED3-c | 2 (:7,:117) | 0 | 0 | 0 | 0 | 0 | 0 | none | labelled copy |
| DOOR-LED3-d | 0 | 0 | 1 (:108) | 0 | 0 | 0 | 0 | none | labelled copy |
| DOOR-LED3-e | 0 | 0 | 0 | 0 | 0 | 2 (:48,:50) | 0 | none | labelled copy |
| DOOR-LED3-f | 2 (:7,:119) | 0 | 0 | 0 | 0 | 0 | 0 | none | labelled copy |
| DOOR-LED4-a | 0 | 0 | 0 | 0 | 0 | 0 | 0 | none | labelled copy |
| DOOR-LED4-b | 1 (:5) | 0 | 0 | 0 | 0 | 1 (:45, firmlink) | 0 | none | labelled copy |
| DOOR-LED4-c | 1 (:5) | 0 | 0 | 0 | 0 | 0 | 0 | none | labelled copy |
| M-LED1 | 8 (:7,:12,:59,:60,:67,:94,:114,:115) | 1 (:109) | 1 (:91) | 0 | :91, :109 | 0 | 1 (:60) | none | labelled copy |
| M-LED2 | 4 (:9,:13,:131,:135) | 1 (:14) | 1 (:28) | 0 | :14, :28 | 0 | 0 | none | labelled copy |
| M-LED3-cure | 1 (:10) | 0 | 0 | 0 | 0 | 0 | 0 | none | labelled copy |
| M-LED3 | 2 (:10,:124) | 0 | 0 | 0 | :62 (12-hex UUID tail) | 1 (:85) | 0 | **:62** | **needs the named cure (A1)** |
| M-LED4 | 2 (:8,:164) | 0 | 1 (:20) | 0 | :20 | 0 | 0 | none | labelled copy |
| POSITIVE-CHECK | 0 | 0 | 0 | 0 | 0 | 0 | 0 | none | lands as is |

**Totals: 35 account lines, 3 scratchpad lines, 6 attribution lines and 4 walled-name lines.** These match door 4920's `led` row.

**After the redactions, no copy names the account.** The string `deepanker` appears 0 times in any redacted copy. The account name appears only inside the two redacted path forms. The leftover layouts (`Work/.libration-platform-worktrees/…`, `Work/Libration AI Platform/…`, `.codex/worktrees/ed40/…`) are already on main: `git grep` finds `.libration-platform-worktrees` in 206 files and `.codex/worktrees` in 94.

**Main's `pii.non_fictional_pii`, run over each whole file:**
- Before redaction: `['email']` in 6 files, each from exactly the one attribution-trailer line in the table. `[]` in the other 15.
- After the three redactions: `[]` in all 21.
- The phone pattern hits nothing.
- `FICTIONAL_LOCAL_PHONE` hits nothing.
- `DIALLING_URI` hits only DOOR-LED-a, on the scheme words at :126, :130 and :136.

**Read by eye, across all 21 files:**
- **Real names:** none. The founder is never named, and no name appears beyond the tool and agent labels. `/root/<name>` actor labels (DOOR-LED-b:31–64) and "Reviewer D / Codex" or "Maker N" are door 4841's label class.
- **The founder's voice:** none quoted. DOOR-LED-a:17 quotes the option label he selected, which the packet's author wrote. DOOR-LED-a:223 quotes Codex root. DOOR-LED2-a:131's "his act, not yet made" is already on main (`exchange/HANDOFF-2026-10-01-usage-limit-stop.md`, 1 line).
- **Private-body excerpts:** none. No text comes from a capture or a capsule. The bodies are each agent's own hand-back.
- **Hold-close paraphrase:** none. Vault and strategy words appear only as restriction words (DOOR-LED-a:139, :227; DOOR-LED2-a:99; DOOR-LED3-a:96, :102; DOOR-LED3-d:107).
- **The hand's voice:** 20 header lines, all at :1 or :3. Sixteen read "Disclosure by the hand" and four read "Saved verbatim by the orchestrating hand". POSITIVE-CHECK:3 says it was written by the hand. No such line appears inside any agent's body. The error notes in the headers at DOOR-LED3-a:3 and DOOR-LED3-b:3 are written in the hand's voice.

**What may land and what stays local.** All 21 files may land as labelled copies once the three mechanical redactions are applied. M-LED3-report.md also needs the hand redaction at :62 (A1). POSITIVE-CHECK-SOURCE-CALLER.md needs no redaction. No file has to stay local for disclosure reasons. These stay local:
- the unredacted originals (35 account lines, 3 scratchpad lines, 6 attribution addresses);
- the scratch evidence directories the reports name (`<scratchpad>/48xx/`, `49xx/`);
- the off-tree records they cite (the T and C Codex door records, the Q93 packet, the founder-release file and `REGISTER.inverse.r1.diff`), until those records have reviewed landings of their own.

## BLOCKING

**None.**

## Advisory

- **A1. M-LED3-report.md:62 keeps a scratchpad fragment that the mechanical rule cannot reach.**
  - Unittest truncated two paths to `Posix[145 chars]…25bf7602d819/scratchpad/4873/c1-st/tools/stranger…`. They have no `/private/tmp/claude-501` prefix, so the rule does not match them.
  - What survives is the last 12 hex digits of this harness session's UUID plus the scratchpad layout. The account name was in the truncated part.
  - Door 4920 classes session UUIDs as labels, so this does not block.
  - Cure: by hand, redact both occurrences to `<scratchpad>/4873/c1-st/…`, and count it in the copy's header as a fourth substitution.
- **A2. Six files carry the attribution address** (DOOR-LED2-a:100, DOOR-LED3-a:103, DOOR-LED3-d:108, M-LED1:91, M-LED2:28, M-LED4:20).
  - Without the third redaction they would turn main's `test_fictional_register` red under `exchange/`. Its exemption covers `evidence/` only (`test_fictional_register.py:221`).
  - Either apply the redaction, or land them under `evidence/`, which is where ruling 3 puts door and maker reports.
  - DOOR-LED-a:27 already reads `<attribution address>` in the original, yet its header (:3) says "unedited below the rule". I have not established whether the door wrote that placeholder or the hand did. If the hand did, the header is inaccurate. That is an accuracy question, not a disclosure one.
- **A3. Some commands keep `/Users/<account>/…` operands after redaction.**
  - Where: M-LED1:59, :67, :94, :114–115; M-LED2:131; M-LED3:124; M-LED4:164. M-LED4:164 is `reset --hard`, offered as an option and never run.
  - The operands are worktree and repository paths. None is a private capture.
  - Door 4920 made the same ruling on the ACT-0 copies (its A2): they pass, and they do not run as written.
- **A4. DOOR-LED3-a:104 names the email provider of the commit author (`gmail.com`) inside a quoted command.**
  - It is not an address and not a pii.py hit. The door says main's commit metadata already carries that class; I did not re-derive its count.
  - Keep it for that reason, or redact it to `<webmail domain>` as DOOR-LED3-d:109 already does.
- **A5. The reports quote and cite records that are not published.**
  - DOOR-LED-b:26–85 quotes verdict lines from Codex door records in ed40 (T) and in the continuation worktree (C). One of those records is untracked.
  - DOOR-LED-a:16–17, :215 and :223 cite the Q93 packet and the founder-release file. Neither is on main.
  - These are ordinary records, not captures, so this is not a disclosure fault. A public reader cannot resolve them, so the landing message should say so (as DOOR-R1 A8 and door 4920's A3–A4 did).
  - The selection facts at DOOR-LED-a:17, :26 and :223 land even if the release file never does. That is the hand's call.
- **A6. Other records cite these files by name and line.**
  - Examples: DOOR-LED4-c:37–38 cites DOOR-LED3-f:12, :24 and DOOR-LED-b:58–59. DOOR-LED3-c:106 cites M-LED3-report:85. Four doors cite POSITIVE-CHECK:8. The branch HANDOFFs cite DOOR-LED2-b and DOOR-LED3-c by path (DOOR-LED3-a:133, DOOR-LED3-d:141).
  - Header lines or a `.redacted` suffix will shift or break those cites. Each copy's header should state its line offset and the original's sha.
  - My own file:line citations refer to the originals.
- **A7. These pass as generic classes:**
  - `/tmp` and `/private/tmp` spellings (DOOR-LED3-a:61, DOOR-LED3-e:48, :50, M-LED3:85);
  - the firmlink spelling (DOOR-LED4-b:45);
  - `/nonexistent/fictional/…` (DOOR-LED4-a:73);
  - the `tel:`/`SMS:` scheme words, which main's test does not scan for (`test_fictional_register.py:49`);
  - `.env` as a word (DOOR-LED-b:12, DOOR-LED2-c:9);
  - the Claude-Session trailers;
  - root's evidence handles (DOOR-LED-b:212);
  - the host description (DOOR-LED4-a:10).
- **A8. My own slips.**
  - One `git status` call placed `--no-optional-locks` after the subcommand. Git rejected it and printed its usage text without running.
  - My pipes into `sed` and `column` printed evidence, not exit statuses. The URL/IP search's empty output is the evidence; the exit 0 it printed was `sed`'s.

## Could not verify

- Whether each body equals the agent's hand-back exactly, and who wrote each header. I did not compare against transcripts.
- The off-tree records cited in A5, and whether their quoted lines are accurate. I opened none of them.
- `test_fictional_register` over a tree that holds the labelled copies. The copies do not exist yet, so the green result after redaction rests on running `non_fictional_pii` directly.
- Whether an automatic push reviewer would accept the copies.
- Any change to these files after 09:38 IST.

SAFE
