*Saved verbatim by the orchestrating hand from worker 4928's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:39 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR (worker 4928): disclosure review of `exchange/session-2026-10-11-claude/fd1/`

**Who checked.** Worker 4928, a read-only disclosure door. I wrote none of these 30 files.
**When.** Finished 2026-10-11 09:38:12 IST, read from `date`.

**What I read.** I read all 30 files whole (4,393 lines, from `wc -l`). Before that I read DOOR-R2 and THE_HANDOFF §8 with its §8.8 index. To settle provenance I also read cost-ledger rows 4856 (:26), 4878 (:51) and 4905 (:89).

**What I ran.** Two scanners in `scratchpad/4928/`, both value-free (they print file:line:CLASS only):
- `scan.py` imports main's `packages/spine/pii.py`, taken with `git show main:`.
- `residue.py` applies your three redactions in memory and then re-scans.

I also checked that every quoted ruling exists on main (`git show main:… | grep -c`). I wrote nothing in the worktree, fetched nothing, and opened no walled path.

## Classes over all 30 files (before redaction)

- **Account path (`/Users/deepankerseth`):** 42 lines in 23 files. This matches door 4920's sizing.
- **Scratchpad (`claude-501`):** 10 lines in 8 files. These are the only lines that carry the harness session UUID.
- **Attribution address:** 9 lines in 7 files, all inside quoted commit trailers.
- **Fictional `555-01xx`:** 50 lines. These pass. Every 911 is the product's own.
- **No hits at all:**
  - non-fictional email or phone (`pii.non_fictional_pii` gives `email` in 7 files, and every hit is the attribution address);
  - vault path;
  - walled-area names: a grep for the walled names and for hold-close and business terms exited 1;
  - other email domains;
  - loopback ports;
  - DSNs and credentials;
  - tool-call ids;
  - real container names: every CONTAINER hit is the English word.
- **`~/.codex`:** 2 lines, d:59 and q:12, both reached only through the account path.
- **`/private/tmp` outside the scratchpad:** 2 lines, f:217 (`cd /private/tmp`) and j:179 (`cd /tmp`). Both are generic.
- **Labels that pass:**
  - session label `Claude-Session: libration-phase-1-784211` (a:123, f:153, i:129, l:131, and in the trailer lines);
  - worker ids;
  - worktree names;
  - `/opt/homebrew/bin/python3.12` and `/usr/bin/python3`;
  - the fictional URL `elsewhere.example.edu` (e:131–132, M3:132).

**After the three redactions** (`residue.py`):
- 0 lines carry the account name, `claude-501`, any email, any UUID, or an unredacted `/Users/`.
- `non_fictional_pii` returns `[]` for all 30 files.
- The only residue is the two `.codex` layouts, the two generic `/tmp` lines and the fiction URLs.
- The layouts are already public on main: `.libration-platform-worktrees` appears in 206 files there and `.codex/worktrees` in 94 (`git grep`, walled paths excluded).

## Per file

Columns: account-path lines / scratchpad lines / attribution lines / 555 lines.

| file | counts | notes | verdict |
|---|---|---|---|
| DOOR-a | 1/0/1/11 | :123 trailer | labelled copy |
| DOOR-b | 2/1/0/3 | :11 quotes ruling 64(b), which is on main | labelled copy |
| DOOR-c | 1/0/0/1 | written by the door itself (ledger :26); no header; pinned by sha | labelled copy as a new record naming `dbc7d053…` |
| DOOR-d | 3/0/0/4 | :59 `.codex` layout; :77 Codex-door excerpts | labelled copy |
| DOOR-e | 1/1/0/5 | fiction URLs | labelled copy |
| DOOR-f | 0/0/0/0 | :217 generic `/tmp` | labelled copy |
| DOOR-g | 0/0/0/1 | written by the door itself (ledger :51); :3 see A2 | labelled copy, provenance stated |
| DOOR-h | 1/0/0/0 | — | labelled copy |
| DOOR-i | 1/0/0/0 | — | labelled copy |
| DOOR-j | 1/0/0/0 | :179 generic `/tmp` | labelled copy |
| DOOR-k | 1/0/0/2 | — | labelled copy |
| DOOR-l | 1/0/0/1 | — | labelled copy |
| DOOR-m.handback | 2/0/0/0 | the authoritative text | labelled copy |
| DOOR-m | 1/0/0/1 | **:3 is in the hand's voice and the door wrote it**; correction at :66 | needs the named cure (A1) |
| DOOR-n | 1/0/0/0 | — | labelled copy |
| DOOR-o, o-7c | 0/0/0/2, 0/0/0/0 | — | labelled copy |
| DOOR-p | 0/1/0/2 | — | labelled copy |
| DOOR-p-7c | 0/1/0/0 | — | labelled copy |
| DOOR-q | 1/1/0/4 | :12 `.codex` layout | labelled copy |
| DOOR-q-7c | 0/0/0/0 | — | labelled copy |
| M-FD1-report | 8/3/3/9 | :114–115 quote the settlement and ruling 201, both on main | labelled copy |
| M-3 | 2/1/1/0 | — | labelled copy |
| M-4 | 2/1/1/2 | — | labelled copy |
| M-5 | 2/0/1/0 | — | labelled copy |
| M-6 | 3/0/1/1 | :22 an `rm` with an account-path operand | labelled copy |
| M-7 | 2/0/1/1 | — | labelled copy |
| M-7b, 7c, 7d | 2/0/0/0, 2/0/0/0, 1/0/0/0 | — | labelled copy |

**Read by eye.**
- **Names.** No real name appears. The founder is never named. The commit author identity is withheld at c:98 and c:151.
- **The founder's voice.** It is quoted only from records on main, each confirmed with `grep -c` = 1:
  - ruling 64(b), R24 (b:11, d:183, e:16, g:7);
  - ruling 123, R30 (d:15, q:5);
  - ruling 201, R30 (M:115);
  - SETTLEMENT line 98 (M:114).
- **Hold-close.** I found no paraphrase of hold-close content. Every file is about the checker and the web code.
- **Private bodies.** I found no private-body excerpt, port, run prefix or capture directory.

## Landable set

All 30 files can land as labelled copies under the three redactions. Each copy must:
- be built from main;
- carry these bytes, not the session branch or its ancestry;
- name its original's sha in its header.

DOOR-c is pinned by sha, so its copy must be a new record (door 4920's A7).

DOOR-FD1-m-cure6-bypass.md needs a cure (A1). I recommend it stays local: the `.handback.md` beside it is the authoritative text and carries the same findings.

What stays local:
- the originals themselves;
- the scratchpad logs and drivers the files name;
- the records they quote that are absent from main (A3).

## BLOCKING

**None.** After the three redactions, no line carries an account-naming path, a capture coordinate, a credential, person-data or hold-close content.

## Advisory

- **A1. DOOR-FD1-m-cure6-bypass.md:3 is a sentence in the hand's voice that the hand did not write.** It opens "Disclosure by the hand:". Ledger :89 and the file's own correction at :66 say door 4905 wrote this file through bash.
  - The record already carries its correction, appended at :66 and pointing back.
  - Cure, either:
    - leave the file local (preferred); or
    - give its labelled copy a header that says, before line 3, that the door wrote the file and that :3 is corrected at :66.
  - The file's "nothing … written in W" (:7, :62) is true of W, but the door did write this file into the launching worktree. The handback's :5 discloses that.
- **A2. Two more files were written by the doors themselves, not saved by the hand.**
  - **DOOR-FD1-g** (ledger :51, "The door saved its own report"). Its :3 reads "this file is a courtesy copy". That line sits where the hand's headers usually sit, and no hand-saved hand-back exists beside it.
  - **DOOR-FD1-c** (ledger :26). It has no header at all.
  - Neither one claims the hand's voice. Their labelled headers should state who wrote them.
- **A3. Some quoted records will not resolve for a public reader.** Each one is absent from main, measured:
  - WORDS-TO-SEAT, quoted at a:70;
  - the three Codex FD1 records quoted at d:77 and q:13;
  - the FD1 capture names `run-r3/RESULT.json` (a:175) and `run-incumbent-replacement/invocation.json` (M:133).

  They are ordinary records, not hold-close and not private bodies, and they carry no locator.
- **A4. Twelve revert and `rm` lines keep account-path operands, which become `/Users/<account>/…` placeholders after redaction.**
  - The lines: M:18, :145, :249, :381; M3:197; M4:110; M5:112; M6:22, :122; M7:160; M7b:91; M7c:128; M7d:27.
  - They do not run as written. This matches door 4920's ACT-0 A2.
- **A5. In M3, M4, M5 and M6, line 1 is the maker's but sits above the hand's header, which says "unedited below the rule".** The labelled header should cover line 1 as well.
- **A6. The attribution address under `exchange/` turns main's `test_fictional_register` red** (door 4920, scan 3, B1).
  - Redaction 3 cures this: after it, the email count is 0 in all 30 files.
- **A7. My own slip (§8, E-3 class).** One read-only grep chain began `cd /dev/null 2>/dev/null;`. The `cd` failed and the command errored on a zsh glob. It wrote nothing and printed no walled line. I re-ran it without the `cd`.

## Could not verify

- I did not run `test_fictional_register` or `test_pii` over a tree holding the redacted copies. A6 rests on door 4920's reading and on my residue scan, not on a red run.
- No labelled copies exist yet, so I judged redactions applied in memory, not the hand's actual files.
- Whether the fd1 files change after 09:38 IST.
- Whether an automatic push reviewer would accept the copies.
- What the hand-backs said before extraction. I compared only DOOR-m against its own handback, by reading.

SAFE
