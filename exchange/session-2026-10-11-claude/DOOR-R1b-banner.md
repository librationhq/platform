# DOOR R1b — the banner door for records landing R-1 (worker 4844)

*Disclosure by the hand: the door returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule. Its re-check, if any, is appended after it; the refusal is recorded first.*

---

# DOOR R1b: the banner door for records landing R-1 (2026-10-11)

**Who checked.** Banner door, worker 4844, Opus 5.5 at xhigh (the register's row; I did not read back a served-model line). I built none of this. I worked read-only: no git mutation, no fetch, no `tools/session.py`, no walled path opened. The only files I wrote are scratch copies under `<scratchpad>/4844/`.
**When.** 2026-10-11 02:04:26 to 02:17:03 IST, which is 2026-10-10 20:47:03 UTC at the close, read from `date`.
**What I checked.** `banner-r1.txt`, `land-msg-r1.txt`, `log-entry-resume.txt` and `log-entry-landing.txt` in `<scratchpad>/r1/`. I checked them sentence by sentence against:
- the T pin `820f50b88075d94139db9b7fd2cdce3a1eeb57f7`;
- the C working-tree file;
- door 4841's report (`exchange/session-2026-10-11-claude/DOOR-R1-closeout-records-disclosure.md`: 24405 bytes, sha256 `774eca94a13c40cb9d8b1c64941559ce31003b4127e6ccfcfbf0714e7149756c`, last line SAFE);
- the register `exchange/digests/cost-ledger-2026-10-11.md`;
- main at `a2eed0dfb42a3416b5ef437168285d245d555c81`.

## What holds (the commands and what they printed)

- **The table: all ten byte counts and all ten sha256 values are correct.**
  - I rebuilt the table with `git -C "$T" show "${P}:exchange/<name>" | wc -c` and `| shasum -a 256` for the nine T files, and `wc -c` and `shasum -a 256` for the C file.
  - `diff` against lines 7–16 of the message printed nothing (`diff exit: 0`).
- **Where the files come from.**
  - `codex/fd1-front-door-20261002` resolves to `820f50b8…`. The Q92 R2 packet is not at that pin.
  - In C, the packet shows as `??`; `ls-files --error-unmatch` errors. C is at `e884b36e9` on `claude/checkpoint-continuation-20260923`.
  - Both left-out files exist at the pin.
- **None of the ten files, and neither left-out file, is on main.** `git ls-tree main exchange/<name>` printed nothing for all twelve names.
- **The `## Now` anchor.** `fix_plan.md` line 17, `## Now (top unchecked item = next pass's work)`, is followed by one blank line and then `> **⟢ 2026-10-04 · THE FIRST AUTHORITY RECORDS JOIN THE SHARED BUILD.**`.
- **The trailers.** `git interpret-trailers --parse < land-msg-r1.txt` exited 0 and printed exactly three, in one unbroken final paragraph:
  - `Landing-Basis: founder 2026-10-11 · his continuation command of this date, …`
  - `Claude-Session: local_a946506c-a00e-4098-95fa-6fb3f4402040`
  - `Co-Authored-By: Claude Fable 5.1 <the attribution address>`. The address is withheld here because this report may be filed under `exchange/`, where §4.9 forbids it. In a commit message it is lawful.
- **The message reader.** `python3 ".../evals/check_landing.py" --message <file>`, run from the main checkout (HEAD `a2eed0dfb…`, `check_landing.py` unmodified), exited 0 and printed the declared basis.
- **What CI's checker would see in the landed texts.**
  - Check 4 (`DIGEST_CLAIM`, a line of the form `^[0-9a-f]{64}  \S+$`): 0 matching lines in any of the ten files, the door report, the register, the banner or either log entry.
  - Check 5: I ran main's `packages/spine/pii.py` `non_fictional_pii` over the same set. Every result was `[]`. The only hit anywhere is `['email']` on line 28 of the message: the attribution trailer, which lives in the commit message and is not a scanned path.
  - Sealed set: no landed path is in main's `SEALED`. `fix_plan.md` and `session/HANDOFF_LOG.md` are `ALWAYS_APPEND_ONLY`, and the window only appends to them.
- **Counts that enumerate their members (§3.3).** Each holds:
  - Ten records: 7 named records + 3 packets.
  - Nine plus one.
  - Two files left out.
  - Three answers.
  - Ten advisories: door 4841's report has 10 lines that begin `- **A`.
  - Four investigators: register rows 4837–4840.
  - Four agent definitions: `door.md`, `investigator.md`, `maker.md`, `witness.md`.
  - Two addenda: closeout lines 145 and 151.
  - Six controls.
- **Door 4841's report, as the message relays it.**
  - SAFE, `**None.**` under BLOCKING, ten advisories.
  - The register's row 4841 gives the worker id and the model (`Opus 5.5 xhigh`).
  - "(the first option of each)": file 4 gives `"selected_option": "first"` three times.
  - The tool-call id is one distinct value, occurring five times: four in file 4 and once in the closeout. The values were not printed.
- **The resume entry's facts.**
  - The worktree's HEAD and its merge-base are both `a2eed0dfb…`; `origin/main` (cached) is `a2eed0dfb…`.
  - The pins match: `CARD_SHA256 = "e6859954…923a"`, and `1_Vision.md` hashes to `512407f882187748aefa…79fd21`.
  - C's last two `##` headings are `SESSION PAUSE — 2026-10-10 18:46:25 UTC` and `Post-closeout settlement and preservation — 2026-10-10 19:31:05 UTC`.
  - "store before sender" is at 3:35 and 1:40.
  - `tools/session.py` `status` does fetch (main's `tools/session.py`, comment at line 2872).
- **The landing entry's two branches.** `claude/led-integration-4842` is at `73280ee0…` and `claude/store-definer-gate-4843` is at `a2eed0dfb…`. Neither has a cached remote-tracking ref.

## BLOCKING

**B1. The register's row range is false about the file that will land.** The message says: "the worker register exchange/digests/cost-ledger-2026-10-11.md (rows 4837 to 4843)". At 02:14:23 IST, `grep -o '^| 4[0-9]\{3\} ' <register>` printed `4837 4838 4839 4840 4841 4842 4843 4844 4845 4846 4847 4848`: 12 rows. Since this door was dispatched, the register has gained my row 4844, the three LED doors 4845–4847 and the FD-1 maker 4848. The window copies the register without pinning it (`free-tree-window-r1.sh` line 39, a bare `cp`). So whatever range exists when the window runs is what lands, and "4843" is already wrong. Corrected sentence: "the worker register exchange/digests/cost-ledger-2026-10-11.md (rows 4837 to 4848)". Re-derive the last number with that `grep` just before the window, and pin the register's sha256 in the window the way line 18 pins the door report, so the bytes counted are the bytes that land.

**B2. Two sentences assert the result of a landing that has not run (§4.8; §8, "THE STAMP WILL PASS THIS STEP").** The banner says "The LED integration lands next, under Q93." The message says "The LED integration lands next under Q93's first option." The LED composition is an unpushed local branch (`claude/led-integration-4842` at `73280ee0…`). Its three doors (register rows 4845, 4846 and 4847) are "in flight", no gate has run, and a second maker (4848, FD-1) is also in flight, so even the order is not settled. Corrected banner sentence: "The LED integration, under Q93, is planned to follow; it has not yet been gated." Corrected message sentence: "The LED integration, under Q93's first option, is planned to follow; it has not yet been gated."

**B3. A finding relayed from door 4841's A6 drops its qualifier (§3.5).** The message says: "the T history carries work no door has cleared and the C history is the one a push reviewer refused on 2026-10-04 (disclosure door A6)". The door's own words (report line 251) are: "T's history carries work no door has cleared for publication: the 37-file NEXT-BODY package at `4be994d6` (1:137) and other local-only work". Without "for publication" the claim is broader than the door's and false of the door's own example. The closeout review, file 7 line 27, records "the different checker's source review" of NEXT-BODY and "Its bounded post-copy disclosure screen". Corrected sentence: "The files travel as bytes, never as those commits: the T history carries work no door has cleared for publication and the C history is the one a push reviewer refused on 2026-10-04 (disclosure door A6)."

**B4. The account of the door's test drops its hedges and its A3 (§3.17; #209 was refused for this kind of error).** The message says: "It applied the 2026-10-04 push refusal's criteria and main's person-data patterns line by line: no absolute account path, no capture coordinate, no credential, no person-data, no hold-close content." The door did not apply the refusal's words. It applied its own reading of them: "The test I therefore applied" (lines 56–59), built from the refusal, the Q55 cure and what Q55 published. Four parts of its report are missing from that sentence:
- **A3, about a file that lands.** Q94 r3, file 11, carries the bare `/private/t…` path, and "11:7 and 11:93 match the refusal's literal words". The door advises "Do not redact … publish as-is".
- **Could-not-verify, item 2:** "What 'private invocation/resource metadata' meant in the original refused delta".
- **Could-not-verify, item 3:** "Whether an automatic push reviewer would accept files 8, 9 and 11". File 11 lands.
- **Could-not-verify, item 6:** "Names in file 10's repetitive structured rows". This qualifies the flat "no person-data".

A reader of the message would conclude that no landed file meets the refusal's criteria. The door says one meets its literal words. Corrected sentence, to replace the quoted one: "It applied its own reading of the 2026-10-04 push refusal, stated in its section 2, and main's person-data patterns line by line, and found no line that blocks: no absolute path that names an account, no observed or recovered private capture or capsule coordinate, no executable invocation with private operands, no credential, no person-data by those patterns, no hold-close content. Its could-not-verify list keeps three hedges this landing carries: what the refusal's words meant in the refused delta; names in the Q93 packet's structured rows, which it checked by scanner and tree comparison rather than by eye; and whether an automatic push reviewer would accept the Q94 r3 packet, whose bare `/private/t…` path matches the refusal's literal words and which it advises publishing unredacted because the founder's selected text is bound by sha (A3)."

## Advisory

- **A1. "Stay out, on the disclosure door's advisories A1 and A2" can be read as the door advising that the two files be left out. It did not.** The phrase appears in the banner, the message and the landing entry.
  - The door judged files 8 and 9 SAFE as-is (its verdict table, lines 213–214).
  - Its A1 says that, under a strict reading, "leaving the file out is cleaner than redacting it".
  - Its A2 gives a strict-reading redaction set and recommends calling the file a drafted prompt. It does not recommend leaving it out.
  - The exclusion is the hand's choice; the register's row 4841 says so plainly ("the hand leaves files 8 and 9 out … on A1 and A2").
  - Suggested wording: "the hand leaves out …, taking the strict reading the door's A1 and A2 describe; the door judged both publishable as-is".
  - The door files only 1 and 9 as "closeout and navigation". File 8 it calls "one bounded projection receipt", so "two navigation files" is the hand's label, not the door's.
- **A2. "A stranger's clone can now read the restore point" drops door 4841's A8 heading, "The public restore point stays partial".**
  - The hand's own resume entry names the restore point as C's last two sections of `exchange/HANDOFF-2026-10-01-usage-limit-stop.md`. Neither is on main (`grep -c 'SESSION PAUSE — 2026-10-10'` on main's copy printed 0; its last section is dated 2026-10-02) and neither is in this landing.
  - The startup prompt that closeout line 133 says to "Use" also stays out.
  - Suggested wording: "can now read the closeout's restore point, which stays partial (disclosure door A8)".
- **A3. Name the clock.** "Paused on 2026-10-10" is right in UTC (18:46:25 UTC), but that is 2026-10-11 00:16 IST, and the banner and the record names use the IST date. Write "paused on 2026-10-10 (UTC)".
- **A4. Nothing in the repository holds the declared basis.**
  - `grep` for the attested sentences in `ARRIVAL-2026-10-11.md` found 0. The founder's command exists only in the session, so a §4.7 item 8 records door will have to write NOT ESTABLISHED.
  - As attested to me, his words approve the three answers and say "Use the release record and complete referenced packets". They do not name publishing these ten records to main. If other words in his command do, cite them.
  - "Names those three answers as settled" leaves out the attested qualifier "within their exact scopes"; carry it.
  - Recording his words is the accountable hand's act, not mine.
- **A5. "The founder's release" (banner) is the Codex root's record of his selections.** File 4's `record_basis` reads "Accountable root conveyed the founder's actual selections…" (door 4841's A7). A more accurate wording: "the Codex root's record of the founder's release".
- **A6. The landing entry's in-flight list will be stale by the time it lands.**
  - The entry names 4842 and 4843 "when this entry was written". That was plausible then: the entry's file time is 02:04 and the M-LED1 report was saved at 02:05:05.
  - The register that lands beside it now shows 4842 done at `73280ee0…`, and six rows "in flight" (4843–4848).
  - Refresh the list at the window, enumerated (§3.3).
- **A7. The resume entry names `exchange/session-2026-10-11-claude/ARRIVAL-2026-10-11.md`, which the window does not land.** The window copies only the DOOR-R1 file from that directory, so main would carry a path that does not exist. Either land the file or say it stays local.
- **A8. Keep the command beside the table (§3.18).** Add one line under the table naming the commands that measured it. Door 4841's report has them at its line 22, and my rebuilt table matched exactly.
- **A9. Two smaller points about the door's account.**
  - Door 4841's own could-not-verify includes "What any handle or call id points to". The message's A4 relay could say the door judged the id "from its form and how the records use it".
  - Door 4841's A9 (a walled-name grep of the diff will hit the Q93 packet's `held_inventory`) goes unmentioned. One sentence would forewarn the records door.
- **A10. Two values I could not cross-check.**
  - "Opus 5.5 at xhigh" for door 4841 comes from the register, which records the requested setting. The door's report carries no served-model line.
  - The `Claude-Session` value has the form `local_<uuid>`. That form has no precedent among the last 60 commits on main: 48 bare UUIDs, 8 `https://claude.ai/code/session_…` URLs, 4 Codex session trailers. CI reads only the key.

## Could not verify

- **The founder's continuation command of 2026-10-11.** The hand attests it contains "The recorded decisions through Q94 are settled within their exact scopes; Q22 is retired." and the Q92 R2/Q93/Q94 r3 approval lines ending "Use the release record and complete referenced packets." I treat that as the hand's attestation, not verified.
  - The same goes for the session title "Libration Phase 1 delivery".
  - I could not tell whether his command directs this records landing.
- **The `Claude-Session` value**, `local_a946506c-…`. My scratchpad path carries a different UUID, so I have nothing to check the value against.
- **Statements in the resume entry I could only take on attestation:** "Clock: 2026-10-11 01:42 IST (from `date`)", "Model `claude-fable-5-1` at effort `max` (session metadata)", and that no fetch was run and `status` was not run.
- **Whether the founder chose the three first options.** This is door 4841's own could-not-verify; I add nothing to it.
- **"Unpushed" for 4842 and 4843** is shown only by cached remote-tracking refs. I ran no fetch.
- **The window script was not doored here.** I read `free-tree-window-r1.sh` only to learn which paths land.
- **Whether the register gains more rows before the window** (see B1).
- **Saving this report:** NOT saved to `exchange/session-2026-10-11-claude/DOOR-R1b-banner.md`. The harness's standing instruction forbids a sub-agent from writing report files, and I have no Write tool. Writing it through a shell redirect would be routing around that guard. The full text is returned here for the root to save verbatim with a disclosure line.

REFUSED


---

*Re-check (round 2), appended by the hand verbatim from the same door's hand-back; the refusal above is recorded first.*

# DOOR R1b, re-check: the banner door for records landing R-1 (2026-10-11)

**Who checked.** Banner door, worker 4844, the same door that refused the first round. I re-read the four files and the window script beside them. I worked read-only: no git mutation, no fetch, no `tools/session.py`, no walled path. Clock: 02:20:21 IST at the start of the re-check, read from `date`.

**Result.** All four of the first round's blocking items are cured. Text added by this round's cures brings two new blocking items: one in the message's `Landing-Basis` trailer, one in the landing log entry. Each is a one-line fix. The banner text itself carries no blocking finding this round.

## What was cured, with the evidence

**B1 (the register's row range): cured.**
- The register's sha256 is now `e5920f5928eaebfb4e38572ffae88e64664517da18134b2dd4a0f7c0ead8ffa7`, equal to the pin. File time: 02:19:46.
- `grep -o '^| 4[0-9]\{3\} '` printed `4837 4838 4839 4840 4841 4842 4843 4844 4845 4846 4847 4848` (12 rows).
- The window's line 39 refuses unless the sha matches, and line 40 refuses unless the rows are exactly that list. Both run before the register is copied (line 41).
- The message reads "rows 4837 to 4848, pinned by sha256 in the window script", and the banner reads "(rows 4837 to 4848)".

**B2 (sentences asserting an ungated landing): cured.**
- Banner: "The LED integration, under Q93, is planned to follow; it has not yet been gated."
- Message line 28 and the landing entry line 6 carry the same sentence, with "Q93's first option".

**B3 (the A6 qualifier): cured.** Line 3 now reads "no door has cleared for publication".

**B4 (the door's test and its hedges): cured.**
- Message line 22 carries my corrected sentence word for word. The only change is that the backticks around `/private/t…` are dropped, which is right for plain text.
- The A9 sentence matches the door's report: lines 143–145 and its A9 say 49 of 49 match `git ls-tree -r main`, naming only.
- The A4 wording "judged a label from its form and how the records use it" matches the door's could-not-verify ("I judged them labels from their form and how the records use them").

**The first round's advisories.**
- A1, A2, A3, A5, A7 and A8 are applied as the coordinator describes. I checked each against the texts.
- "The door judged both publishable as-is" matches the door's verdict table, rows 8 and 9.
- "Stays partial (disclosure door A8)" matches A8's heading.

**Checks re-run.**
- **The table.** `diff` of message lines 7–16 against my rebuilt table: `table diff exit: 0`. The line under the table, "its diff against these lines was empty", is true.
- **The trailers.** `git interpret-trailers --parse` exited 0 and printed exactly three trailers in one final paragraph: Landing-Basis, `Claude-Session: a946506c-a00e-4098-95fa-6fb3f4402040`, and Co-Authored-By (the address is withheld here).
- **The message reader.** `python3 evals/check_landing.py --message`, from the main checkout at HEAD `a2eed0dfb…`, exited 0.
- **Person-data.** Main's `pii.py` found nothing in the banner, either log entry or the register. The one hit is `['email']` on message line 32, the attribution trailer, which is lawful in a commit message.
- **Digest claims.** Check-4-shaped digest-claim lines: 0 in every landed text.

## BLOCKING

**B1. The `Landing-Basis` trailer drops "only authorized" from the founder's sentence it relays (§3.5; §4.7 item 8).**
- The message body quotes his section 8 as: "Back up only authorized, independently disclosure-reviewed payloads to authorized destinations, and verify successful pushes."
- The trailer, which is the declaration a records door verifies and the founder reads, says: "in its section 8, directs backing up independently disclosure-reviewed payloads to authorized destinations".
- With "only" and the first "authorized" gone, a limit reads as a direction. In this campaign, "authorized" is the condition that decides publication: the 2026-10-04 refusal turned on data "not specifically authorized for that destination, despite authorization for ordinary backup", and door 4841's A5 says no earlier publication clearance exists.

Corrected final clause of the trailer, kept on its one line: "… directs use of exchange/FOUNDER-RELEASES-Q92-Q93-Q94-2026-10-11.json (carried by this landing) and, in its section 8, says to back up only authorized, independently disclosure-reviewed payloads to authorized destinations"

**B2. The landing log entry asserts the state of the work at a moment that has not come (§4.8; §1.2).**
- Line 6 reads: "State of the other work when the window opened, enumerated from the register: done, 4842 …; in flight, 4843 …, 4845, 4846 and 4847 (the three LED doors) and 4848 (the FD-1 web half)."
- The window has not opened. The register is now frozen by its pin (file time 02:19:46 IST) and the hand says it will not be edited before the window. So if any of 4843 or 4845–4848 finishes before then, the appended log will say "in flight … when the window opened" about work already done. The three LED doors were dispatched minutes before the pin.
- `session/HANDOFF_LOG.md` is the record a resuming hand reads first, so this matters.

Corrected sentence: "State of the other work as the register pinned for this landing records it (file time 02:19:46 IST, before the window; not updated after the pin): done, 4842 (the LED mechanical composition, local branch `claude/led-integration-4842` at `73280ee0`, unpushed); in flight, 4843 (the STORE definer-gate exception), 4845, 4846 and 4847 (the three LED doors) and 4848 (the FD-1 web half)."

## Advisory

- **A1. "Which is why the hand's attestation is written here in full" (message line 24) overstates the paragraph.** The paragraph paraphrases most of the command and quotes one sentence. "In full" can be read as the command reproduced whole. Suggest "which is why the hand attests it here".
  - On the same line, "a records door … will write NOT ESTABLISHED" predicts a door's act. "Must write" is §4.7 item 8's own word.
- **A2. The quoted section-8 sentence is held by no lawful file.**
  - `git grep -F 'disclosure-reviewed payloads'` found nothing at the T pin or on main (walled paths excluded), and nothing in the session directory or the scratchpad except `land-msg-r1.txt`.
  - The message says plainly that the command exists only in the session. That disclosure is what the errors ledger's quotation entry lacked. It stays the hand's attestation until his words are recorded in the repository, which is the accountable hand's act.
- **A3. The `Claude-Session` value changed shape between rounds.** It was `local_a946506c-…` and is now `a946506c-…`. My first round's A10 asked for no change and noted that CI reads only the key. A session trailer should carry the identifier exactly as the harness reports it, not reshaped to match precedent. I cannot tell which form is the true identifier.
- **A4. The window checks the register pin only after it has already written into the main checkout.**
  - Lines 39–40 run after the ten files and the door report are written (lines 22, 35, 38). A refusal there leaves the main checkout dirty, against the script's own header ("Refuses before any write").
  - Moving lines 39–40 above line 20 would fix this. B1's cure holds either way, because the register itself is copied only after the check.
- **A5. Paths that will not resolve on main.** The register rows 4837–4840 and 4844 name report paths under `exchange/session-2026-10-11-claude/` that this landing does not carry. Only DOOR-R1 lands. The landing entry says the session's reports are kept local, but the register rows do not say so.

## Could not verify

- **The founder's continuation command.** This covers its section-8 sentence, its "section" structure, the session title, and whether it authorizes this records landing. All of it is the hand's attestation and not verified.
- **Which `Claude-Session` form identifies the session.**
- **The resume entry's clock, model and no-fetch statements.** Unchanged from my first report: attestation only.
- **Whether 4843 and 4845–4848 will still be in flight when the window opens.** This is the subject of B2.

**For the orchestrator.** Neither new item is a first-round finding coming back. Both sit in text this round's cures added, the trailer and the landing entry, and the banner text itself is clean. Whether §4.8b's "two refusals of the same banner is a HOLD" applies to a second refusal that falls on the message and the log entry rather than the banner is your reading, not mine.

REFUSED


---

*Round 3, appended by the hand verbatim from the same door's hand-back.*

# DOOR R1b, round 3: the banner door for records landing R-1 (2026-10-11)

**Who checked.** Banner door, worker 4844, the same door as rounds 1 and 2. I re-read the four files, the window script and the register. I worked read-only: no git mutation, no fetch, no `tools/session.py`, no walled path. Clock: 02:32:06 IST, read from `date`.

**Result.** Both round-2 blocking items are cured as written. But the landing entry's state sentence now contradicts the register it cites, because the register was re-pinned after rows 4844–4848 were closed. That is the only blocking item, and it is a fix to the entry's text only. The banner (unchanged since 02:19), the message and the resume entry are clean.

## What is cured, with the evidence

- **Round-2 B1 (the trailer): cured.**
  - The `Landing-Basis` trailer now ends "… and, in its section 8, says to back up only authorized, independently disclosure-reviewed payloads to authorized destinations". That is my corrected clause word for word, and it agrees with the quotation in the body (message line 24).
  - `git interpret-trailers --parse` printed three lines: Landing-Basis, `Claude-Session: local_a946506c-a00e-4098-95fa-6fb3f4402040`, and Co-Authored-By (the address is withheld here). The exit I saw was the exit of the `cut` that trimmed its output; that the three trailers parse is shown by the lines printed and by the next check.
  - `python3 evals/check_landing.py --message`, from the main checkout at HEAD `a2eed0dfb…`, unpiped: `check_landing exit: 0`.
- **Round-2 B2's time claim: cured.** "When the window opened" is gone. The sentence's content is now wrong instead; see B1 below.
- **Round-2 A1 to A5: applied.**
  - A1: line 24 now reads "must write NOT ESTABLISHED" and "which is why the hand attests it here".
  - A3: the `Claude-Session` value is back to the `local_` form.
  - A4: the register checks are at window lines 19–20, before the first write into the main checkout at line 24.
  - A5: the register's line 3 now reads "Report paths under `exchange/session-2026-10-11-claude/` named in rows below are kept local until their own disclosure review; a landing carries only the reports it names in its message."
- **The register's pin.**
  - sha256 is `fcd4046fb494ca8a9e030ca3de0e983ea29d4edd6ea6714060ea90520fb9b115`, equal to window line 19. File time: 02:28:39.
  - Its rows are exactly `4837 … 4848`, 12 of them, matching window line 20.
  - The banner's and message's "rows 4837 to 4848" remain true.
- **Re-run checks.**
  - The table: `table diff exit: 0`.
  - Main's `pii.py`: nothing in the banner, either log entry or the register. The one hit is `['email']` on message line 32, the attribution trailer, which is lawful in a commit message.
  - Check-4-shaped digest-claim lines: 0 in the landing entry and the register.

## BLOCKING

**B1. The landing entry's state sentence contradicts the register it names as its source, in the same commit.**

The entry (line 6) reads: "State of the other work as the register pinned for this landing records it (file time before the window, stated in the window script's pin; not updated after the pin): done, 4842 …; in flight, 4843 (the STORE definer-gate exception), 4845, 4846 and 4847 (the three LED doors) and 4848 (the FD-1 web half)."

The pinned register (`fcd4046f…`) records otherwise:
- `grep -c '| in flight |'` prints `1`: only 4843 is in flight.
- 4845 reads "SAFE, BLOCKING none".
- 4846 reads "NO (SAFE)".
- 4847 reads "SAFE: 19 checks enumerated".
- 4848 reads "built on branch claude/fd1-web-4848 … two inherited reds stand … a cure is dispatched to the same maker".

The parenthetical is also inexact. The window's pin states a sha256, not a file time.

Corrected sentence: "State of the other work as the register pinned for this landing records it (the bytes the window script pins by sha256 `fcd4046f…`, not updated after the pin): done, 4842 (the LED mechanical composition, local branch `claude/led-integration-4842` at `73280ee0`, unpushed), 4845, 4846 and 4847 (the three LED doors: SAFE, NO, SAFE) and 4848 (the FD-1 web half, built on `claude/fd1-web-4848` with two inherited reds standing and a cure dispatched to the same maker); in flight, 4843 (the STORE definer-gate exception)."

The fix changes only `log-entry-landing.txt`. The register and its pin need not move.

## Advisory

- **A1. Derive the in-flight set from the pinned bytes by a command, not by hand (§3.18).** Use `grep '| in flight |' <register>` together with each row's outcome column. Keep the register unchanged from here.
  - Row 4844 lands reading "round 3 pending". That is true at the pin. The round-3 outcome belongs in the landing entry, not in a re-pinned register.
- **A2. For the orchestrator: this round is the third refusal.**
  - Round 1 refused the banner and the message. Rounds 2 and 3 refused text in the message trailer and the landing entry; the banner text itself has been clean since round 2.
  - §4.8b says "Three attempts at one banner means the record is confused about the facts, not about the wording". The fact that keeps moving here is live state written into a frozen record.
  - Whether §4.8b's hold applies is your reading and the founder's, not mine. The entry's own disclosure of the hand's reading (line 4) is accurate to my round-2 words.

## Could not verify

- **The founder's continuation command, including its section-8 sentence.** This is the hand's attestation, as the message itself says.
- **That the `local_` form is what the session metadata reports.**
- **Line 4's "disclosing that reading here and to the founder".** I cannot verify the disclosure to the founder.
- **The harness figures in register row 4844** (tokens, tool uses, wall).

REFUSED
