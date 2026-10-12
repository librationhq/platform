*Saved verbatim by the orchestrating hand from worker 4929's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:38 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR (worker 4929): disclosure review of `fd1c/` and `qg/`

**Who checked.** Worker 4929, a read-only disclosure door. I wrote none of these 28 files and made none of the work they describe.
**When.** Finished 2026-10-11 09:37:32 IST (`date`).
**What I read.** All 28 files, every line: fd1c has 11 files and 1,704 lines, qg has 17 files and 1,927 lines (`wc -l`). Before starting I read door 4920's DOOR-R2 report and THE_HANDOFF §8.
**What I ran.** Four scanners in `<scratchpad>/4929/`, each printing only file:line:CLASS or counts:
- `scan.py` and `count.py`: class counts, run raw and again after simulating the three redactions;
- `pii.py`: copied by `git show main:packages/spine/pii.py`, with main at `a2eed0dfb`;
- `reg.py`: copies the email and phone checks of main's `test_fictional_register` (`EMAIL`/`PHONE`/`ALLOWED_PHONE`/`registered_email`, test :99–101, :904–939).

I also ran `git grep` on main with the walled paths excluded. I fetched nothing, opened no walled path and followed no vault cite.

## Counts (lines carrying the class)

**fd1c totals:**
- 13 lines with the account path.
- 1 scratchpad line.
- 2 attribution addresses.
- 7 lines with container names (`spine-…-pg-N`), plus 9 `SPINE_TEST_WORKER` labels.
- 2 walled names, both naming only (a-ordinary:7 and c-ruling123:7 name `sheets` as excluded from an export). Door 4920 counted 0 here because it used a narrower pattern.
- 0 vault paths.
- 3 emails: 2 attribution addresses, plus `member@example.edu` (d-cure3-recheck:26), which is in the register.
- 10 phone lines, all fictional: 911, 555-0199, 555-0100, +15550142, tel:+15550123.
- 3 session labels:
  - `784211` in the worktree name (M-FD1c-1-report:9);
  - two `Claude-Session` trailers (M-FD1c-1-report:60, M-FD1c-1-cure-report:36).
  - The session UUID inside the scratchpad path at b-bypass:146 is removed by the redaction.
- 0 `/private/tmp` paths outside the scratchpad.
- 0 `~/.codex`.
- 2 port or loopback lines, both labels or class names (M-FD1c-1-report:87 port 10356 of a removed container; c-cure2:98 is a grep list).
- **0 DSNs and 0 credential values.** The only credential-shaped words are `secrets.token_bytes(32)`, `secret=None`, the label `key_id fictional-v2`, and grep pattern lists. No value is present (M-FD1c-1:169, DOOR-FD1c-a:144, c-ruling123:45).

**qg totals:**
- 22 lines with the account path.
- 0 scratchpad lines.
- 3 attribution addresses.
- 9 container lines.
- 3 walled names, naming only (b-bypass:16, e-cure:5, cure-report:33).
- 0 vault paths.
- 3 emails, all attribution.
- 0 phones.
- 5 session labels: four `Claude-Session` trailers, and the worktree name at d-recut:89.
- 4 `/private/tmp` lines, all grep patterns or counts (a:136, disclosure:95, disclosure:143, recut:49).
- 1 `.codex`, naming only (c-ruling123:175).
- 0 ports, 0 DSNs, 0 credential values. Only names appear: `test_session.PW`, `SPINE_SESSION_SECRET`.

My account-path, scratchpad, attribution, container and phone totals match door 4920's figures exactly.

**Account-path lines by file.** All of these are cured by the redaction to `/Users/<account>`:
- **fd1c:**
  - DOOR-FD1c-b:5
  - c-ruling123:7
  - M-FD1c-1-cure:15, :149
  - M-FD1c-1-report:9, :21, :22, :263, :264
  - M-FD1c-2:5, :233
  - M-FD1c-3:5, :129
- **qg:**
  - a:8
  - b:7
  - c:7
  - d:7, :89
  - cure:79, :81
  - design-cure:87
  - order-note:25, :27, :28
  - prose-2:51
  - prose-3:21
  - prose:28, :30, :31
  - recut:7, :101, :102
  - report:10, :238, :239

**pii.py `non_fictional_pii`, before redaction.** It finds 5 lines, all class `email`, and every one is the attribution trailer:
- M-FD1c-1-report:60
- M-FD1c-1-cure:36
- M-QG1r-cure:12
- order-note:8
- prose-round:5

There are 0 phone hits. DIALLING_URI matches only `tel:` mentions.

**After the three redactions.** 0 `non_fictional_pii` hits. The register check finds 0 unregistered emails and 0 non-555-01xx phones in all 28 files. None of the strings `deepankerseth` or `claude-501` is left.

## By eye

- **Real names.**
  - The founder appears once, as a commit author at M-QG1r-recut-report:11. This is allowed.
  - "Dean Rivera" (DOOR-QG1r-design:37) is the fictional seeded operator. It is on main in `db/migrations/0092_the_seat_gets_a_witnessed_name.sql` and 4 other files.
  - "Codex QG-1 Witness Maker" (recut:11) is a tool label.
  - Every other identity is named by its class only (DOOR-QG1r-a:141–143, d-recut:58–60).
- **The founder's voice.** None of his speech is quoted. The quoted ruling text is in-repo and on main:
  - ruling 147's option text "land marked 'DRAFT, not locked'": `RULINGS_2026-09-30.md:176`;
  - ruling 213: `:500`;
  - "with all four teeth as he ruled them": `DESIGN.md:939`;
  - door 4723's words: `evidence/doors/…/DESIGN-DOOR-4723.md:220`.
  - DOOR-QG1r-disclosure:144 relays Q55 R2's *question text*, which a hand wrote. It comes through DOOR-R1:49, which cites C's QUESTIONS packet. It is not his words.
- **Private-body excerpts.** None. DOOR-QG1r-c:29–39 quotes lines of Codex records on the C and Codex branches: MAKER.md:3 and :49, which are not the account-path lines that door 4895 flagged, plus Codex doors' verdict lines. They carry no path, port, value or capture coordinate.
- **Hold-close.** No hold-close content, quoted or paraphrased. The only sources cited are `design/console/DESIGN.md`, the RULINGS files and in-repo doors.
- **Sub-agent text in the hand's voice.** Two cases, see A3.

## Per-file verdicts

**May land as measured** (the redactions change nothing):
- fd1c: DOOR-FD1c-a, c-cure2, c-cure3, d-cure2, d-cure3.
- qg: design, design-recheck, disclosure, e-cure, f-docket.

**May land as labelled copies after the three redactions:**
- fd1c: DOOR-FD1c-b, c-ruling123, M-FD1c-1-report, M-FD1c-1-cure, M-FD1c-2, M-FD1c-3.
- qg: a-ordinary, b-bypass, c-ruling123, d-recut, M-QG1r-report, cure, recut, order-note, design-cure, prose, prose-2, prose-3. For recut and cure, see A3.

No file needs to stay local.

**fd1c.** All 11 may land: 5 as measured and 6 as labelled copies after the redactions. No fd1c file has a DSN, a credential, or the INV-L fixture DSN. What stays local: the scratch drivers and exports the reports name (`<scratchpad>/48xx/…`), and the worktrees and branches behind them.

**qg.** All 17 may land: 5 as measured and 12 as labelled copies. The Codex evidence directories that DOOR-QG1r-disclosure judged stay local, and so do the records cited but absent from main (A6) and the scratch files. The re-cut branch already leaves the evidence directories out (d-recut:13–20).

## BLOCKING

**None.**

## Advisory

- **A1. Commands keep their `/Users/<account>/…` operands after redaction.**
  - Lines: M-FD1c-1-report:263–264, M-FD1c-1-cure:149, M-FD1c-2:233, M-FD1c-3:129, M-QG1r-report:238–239, cure:79, :81, recut:101–102, order-note:25, :27–28, prose:28, :30–31, prose-2:51, prose-3:21, design-cure:87.
  - They do not run as written. This is the class door 4920 passed in its ACT-0 A2.
- **A2. A bare account-name fragment survives redaction at DOOR-QG1r-a:136**, inside a grep pattern list.
  - It is not a path, and the founder's name is allowed at recut:11.
  - Optional cure: replace the fragment with `<account>` in the copy, and declare it in the header as a fourth substitution.
- **A3. Two maker sentences sit above the hand's header.**
  - M-QG1r-recut-report:1 and M-QG1r-cure-report:1 open with the maker's first person ("The re-cut is done…", "I cured `test_sms_help`…").
  - The hand's header comes after them, at :3, and says "unedited below the rule". A reader can take line 1 as the hand's words.
  - Cure: the labelled copy's header should say that line 1 is the maker's opening sentence, extracted out of order.
- **A4. Makers drafted CHECKER_CHANGES entries in the register's voice.**
  - Locations: M-FD1c-2:174–186, M-FD1c-3:96–118, prose-2:38–45, design-cure:54–60.
  - They are labelled "draft… yours to apply". M-FD1c-3:115 states door verdicts in that voice.
  - A reader must not take them as applied entries. This is a records matter, not disclosure.
- **A5. Strict-reading list. All of these pass:**
  - copies of `node_modules` named by worktree label only, with no path (M-QG1r-report:215, DOOR-QG1r-a:82, b:18, e:5);
  - port 10356 on a removed container (M-FD1c-1-report:87);
  - the truncated `<noreply@…>` at DOOR-QG1r-d:56. The substitution does not touch it, but it is not an email.
- **A6. Some cites will not resolve for a public reader:**
  - the Codex records (DOOR-QG1r-c:29–39);
  - DOOR-R1, which is local;
  - the scratch paths;
  - `DOOR-QG1r-disclosure.md` as cited in the re-cut messages, until it lands (d-recut:77).

## Could not verify

- **Whether the bytes are faithful to the sub-agents' hand-back messages.** I had no transcripts.
- **Who wrote the headers.** I took their own claims.
- **The labelled copies.** They do not exist yet. I judged the residue by simulating the substitutions with my own regex, and the hand's `sed` may differ. Re-hash and re-scan each copy after it is made.
- **Whether a push classifier would accept any file.**
- **That the labels (ports, containers) resolve to nothing live.**
- **A slip of my own.** One read-only `git grep` ran behind `cd … &&`. The `cd` took effect, and nothing was written.

SAFE
