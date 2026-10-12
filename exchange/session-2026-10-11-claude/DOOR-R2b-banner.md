*Saved verbatim by the orchestrating hand from worker 4923's SubagentHandback message (round 1; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 08:26 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# BANNER DOOR R-2 (worker 4923): message, banner, log entries, window

Read-only. I fetched nothing and wrote nothing in any worktree; my only scratch file is main's `pii.py` under `…/scratchpad/4923/lib/`. Sources: the texts under `…/scratchpad/r2/` and `r1/log-entry-resume.txt`; the frozen payload; door 4920's report with its three rounds (the "report" lines cited below); `DOOR-R1b-banner.md`; `THE_HANDOFF.md` §3, §4 and §8. I read the coordinator's 08:16 change to message line 15 against the third scan.

**What holds.** All five sha256 values and sizes match the payload and `PAYLOAD-SHAS.txt` (5 of 5). These counts match the report: 169/81 and 30/26 (report:127), 115 (report:230), eight advisories (report:220–238). The relays of A3, A4 and A6 are faithful. STATE and REFUSALS are append-only (their first 56003 and 2105 bytes hash to 7af414e7…/06b6a7f4…, report:8,10). The nine tips match FOUNDER-BATCH:143–151. `check_landing.py --message` (same as main) exited 0, and `interpret-trailers` parsed three trailers. Main's `pii.py` finds nothing in the banner or either log entry, and in the message only `email` at :25 (the attribution trailer, which is in the commit message, not the tree). No text carries `/private/tmp`, `/Users/` or `claude-501`.

## BLOCKING

**B1. The time "frozen at 08:11:12" is false for the fifth file.** Message:3, banner:1 and log:4 all say five records were "frozen at 08:11:12 IST … and measured then". The copy's own header says "Labelled copy made … at 08:14:38 IST". Cure (message): "Four records … frozen at 08:11:12 IST (by `date`) and measured then, and a labelled copy of the disclosure door's report made at 08:14:38 IST (its header) and measured after". Apply the same split to the banner and the log entry.

**B2. "Appended … a closed register row" is false.** Message:15 says this. The door wrote "row 121, which the hand replaced" (report:299). The bytes agree: the frozen register's first 145309 bytes hash to `0decac007f8f3abd`, not the door's 08:05 value `5f0943c2…` (report:11), and the register has 121 lines both then and now. Cure: "the hand appended to two of them (a state note; a correction line) and replaced the register's in-flight row 4920 with its closed row".

**B3. The door's could-not-verify list is dropped (§3.17).** Two hedges appear nowhere in the message, banner or log:
- whether an automatic push reviewer would accept the files (report:243, :298, and the third scan's only could-not-verify item);
- "The ledger's 08:05 bytes for row 121 … I compared lines 1–120 against the working tree, not against my 08:05 hash" (report:299).

R-1's message carried its own door's push-reviewer hedge (r1 msg:22). Cure: "Its could-not-verify list keeps two hedges this landing carries: whether an automatic push reviewer would accept these files, in all three rounds; and the register's 08:05 bytes for the replaced row 121, since it compared lines 1–120 with the working tree, not with its 08:05 hash."

**B4. The banner and the log entry relay the door's verdict without its refusal.** Log:4 reads "Disclosure door 4920 (SAFE, BLOCKING none, eight advisories) … and re-scanned the frozen bytes". That re-scan ended REFUSED, with B1 (report:278, :301). Banner:1 gives "SAFE on the four; BLOCKING none; eight advisories" and describes the cure but not the refusal. The message (:3) does disclose it, so the landing contradicts itself. Cure (log): "Door 4920 read the first four whole (SAFE, BLOCKING none, eight advisories); its re-scan of the frozen bytes cleared the four and refused its own report for three account-path lines (B1); its third scan found the labelled copy SAFE." Carry the same three verdicts into the banner.

**B5. Two classifications are relayed from the register row (ledger:121), not from the door's text.**
- Message:17 says "both home-relative layouts already on main". The door says that only of the account paths *after* the `~` redaction (report:140–149). Scratchpad paths are not home-relative, and the door calls main's 183 `claude-501` files "context, not permission" (report:238).
- Message:15 says "custody metadata without locators it judged labels". The door's ruling for that row is "passes; strict list A2" (report:108). A2 (report:221–224) keeps a strict-reading list.

Cures: "169 lines in 81 files carry an account-naming absolute path, whose home-relative forms after the redaction to `~` are layouts door 4841 found already on main, and 30 lines in 26 files a scratchpad path". And: "container names, worker ids and a removed fixture's loopback port it judged labels; four lines of custody metadata without locators it passed, listing them under a strict reading it recommends keeping (A2)".

**B6. "117 sub-agent reports" is false by the door's definition.** It appears at message:17, banner:1 and log:4. The door says the 117 "includes two hand-authored files: ARRIVAL and the Q95 packet" (report:114). Cure: "the session's 117 other files under its record folder, as door 4920 counted them (sub-agent reports plus two hand-authored files, ARRIVAL and the Q95 packet)".

**B7. "R-1's banner was refused twice" is false.** Message:19 says this. The banner door refused three rounds (R1b:123, :205, :274), and FOUNDER-BATCH:7 says "three times". Only round 1 refused the banner text itself (R1b:263). In addition, "This landing carries no banner door refusal" stops being true once this round is recorded. Cure: "R-1's banner door (worker 4844) refused its texts three times (the banner and message in round 1; the trailer and landing entry in rounds 2 and 3) …", and "This landing's banner door refused once; the cures were re-checked by the same door."

**B8. "The ten build landings … (… and R-1) are doored on local, unpushed tips" is false for one member.** This is at message:21 and banner:1. R-1 is a records landing (message:19 says so). It has no tip: its readiness row reads "window script ready" (FOUNDER-BATCH:144). And its banner is held. Log:6 already lists nine tips and R-1 separately. Cure: "The nine build landings this session prepared (LED-1 to LED-4, FD-1, STORE, ACT-0, QG-1r and FD1c) are doored on local, unpushed tips … none has been gated. R-1 waits under the two-refusal hold (batch item 1)."

**B9. The log's state sentence is false at its own clock.** Log:6 says, at "08:1x", "No sub-agent is in flight". The texts were finished at 08:14 (mtimes), and at that point door 4920's third scan (appended 08:16:36) and this door were both in flight; the brief says so. The 08:09 stop (STATE:238) was followed by the hand's R-2 work. Cure: "The hand recorded an explicit stop at 08:09 IST (state notes); after it, the hand froze this payload and ran door 4920's re-check and third scan and this landing's banner door 4923."

## Advisory

- **A1. The message does not say where the basis can be retrieved.** R-1's message did (r1 msg:24). Add: "That command exists only in the session; a records door cannot retrieve it from the repository and must write NOT ESTABLISHED for that fact, which is why the hand attests it here."
- **A2. The landing order reverses the hand's own record, and the message does not say so.**
  - STATE:238 records "R-2 is ready behind R-1" and the order "R-1 → R-2 → …". Batch item 1 says that while the hold stands, other landings "queue behind it".
  - Add: "This reverses the order the state notes record at 08:09 IST (R-1 → R-2); item 1 still governs R-1."
  - After R-2 lands, R-1's window (r1 window:40, :47) would append the resume entry a second time, and it would refuse at its 2026-10-04 assert only after it has already written. R-1 needs a re-cut.
- **A3. The window:**
  - The fix_plan asserts (lines 32–35) run after the copies (24) and the log appends (26). Move them before line 23.
  - The expected HEAD is passed in by the operator. Write `SHA=a2eed0dfb` into the script.
  - Line 14's placeholder check skips both log entries. Add them.
  - The read-back will print 4 lines, not 7: `status.showUntrackedFiles` is unset (exit 1), the new directory is absent from a2eed0dfb, and git collapses it to one line, as this worktree's own status shows. Use `git status --porcelain -uall`, or expect 4.
  - Line 42 prints `cd … && … &`, the chaining that §3.20/E-3 forbids. Print the commands on separate lines.
- **A4. The method of the third scan is misstated.** Message:15 says "the local original with its header dropped". The door dropped "the copy's two header lines" (third scan :14). Cure: "the copy, its two header lines dropped, matches a `sed` of the local original byte for byte".
- **A5. Two words at message:3.** Change "as the redaction rule" to "as the redaction rule and as a table column heading" (report:278). Change "named this cure" to "named this cure as one of two" (report:280–282).
- **A6. Message:17 blurs the door's sizing.**
  - Only the port at M-S5:128 is recovered. The port and run prefix at M-S5:39–40 are the maker's own (report:162–163).
  - "The rest need an eye" is not the door's finding. The rest of the 58 residue lines pass (report:168–173). What needs an eye-read is the 107 reports it did not read whole (report:195).
  - The door's enumeration covers 13 line numbers against its own "roughly 9" (report:161–164, :209).
- **A7. Log:6:**
  - The list of what waits on the founder leaves out item 4 (Q95, FOUNDER-BATCH:24–30), while the banner says thirteen.
  - Write "08:09 IST (state notes)" for the stop, and a minute read from `date` in place of "08:1x".
  - The tips come from FOUNDER-BATCH:143–151, not from the state notes' last note.
- **A8. The resume entry.** It is true as a record of 01:42: its clock line is there, and register rows 4837–4841 match its dispatches. But it now lands about 6.5 hours later with no note. Add to the landing entry: "The resume entry above was drafted at 01:42 IST for R-1 and is appended here because R-1 is held." Its cites of T resolve only after R-1 lands.
- **A9. The session trailer.** `local_…` has no precedent in main's last 20 bodies (URLs and bare UUIDs), but it matches R-1's final form, and the checker reads the key by its shape. No change.

## Could not verify

- The founder's section 8 words. They exist only in the session.
- The register's 08:05 bytes. I established only that its prefix differs.
- Whether an automatic push reviewer would accept the files.
- The exact minute the log entry was written. Its mtime has minute resolution; B9 rests on the brief and on the 08:16:36 append.
- How `scripts/land.sh` stages a collapsed untracked directory. I did not read it.
- Door 4920's served model.
- I did not run the window.

REFUSED
*Round 2 appended by the orchestrating hand at 08:29 IST, 2026-10-11, from worker 4923's second SubagentHandback message; extracted by scratchpad/handback.py. Disclosure: the text below is the door's own; nothing added or removed.*

# BANNER DOOR R-2 (worker 4923), round 2: re-check of the cured texts and window

I re-read the four texts and the window whole, in their 08:26 versions, and checked them against door 4920's report (three rounds), R1b, the payload and FOUNDER-BATCH. Read-only: I fetched nothing and wrote nothing in any worktree.

**The mechanical checks pass.**
- The payload is unchanged: `shasum -a 256 -c` printed OK for all five files.
- `check_landing.py --message` exited 0, and `interpret-trailers` parsed Landing-Basis, Claude-Session and Co-Authored-By.
- Main's `pii.py` finds nothing in the banner or the log entry. In the message it flags only line 27, the attribution trailer, which lives in the commit message, not the tree.
- None of the texts carries `/private/tmp`, `/Users/`, `claude-501` or a `__X__` placeholder.

## BLOCKING

**None.** Each of the nine round-1 items is cured:
- **B1 (the freeze time): cured.** Message:3, banner:1 and log:4 now say the four were frozen at 08:11:12 and the copy was made at 08:14:38, which matches the copy's header.
- **B2 (the register row): cured.** Message:15 now reads "appended to two … and replaced the register's in-flight row 4920". This agrees with report:299 and the prefix hash.
- **B3 (the dropped hedges): cured.** Both could-not-verify items appear at message:15 in the door's terms.
- **B4 (the omitted refusal): cured.** Message:15, banner:1 and log:4 each give all three rounds, including the re-scan's refusal and B1.
- **B5 (the classifications): cured.** Message:17 now says "whose home-relative forms after the redaction to `~`" and "context, not permission", which matches report:140–149 and :238. Message:15 now says the custody lines were "passed" with a strict-reading list (A2), which matches report:108 and :221–224.
- **B6 (the 117): cured.** All three texts now say "117 other files" and name the two hand-authored ones (report:114).
- **B7 (the R-1 refusals): cured.** Message:19 says three refusals and names the rounds, which matches R1b:123, :205, :274 and :263.
- **B8 (the ten landings): cured.** Message:23 and banner:1 now say nine build landings, with R-1 held separately.
- **B9 (the log's state sentence): cured.** "No sub-agent is in flight" is gone. Log:6 records the 08:09 stop, citing STATE:238, and names the three door runs that came after it.

The advisories are applied:
- A1 is at message:21.
- A2 is at message:19, and banner:1 says "so this lands first".
- A4 matches the third scan, line 14.
- A5 is at message:3.
- A6 is at message:17.
- A7 and A8 are at log:4 and log:6: item 4 is now listed, the time is 08:26 by `date`, and the tips cite FOUNDER-BATCH:143–151.
- A3 is applied in the window:
  - The fix_plan checks now run before any write (lines 22–32). Under `set -e`, a failed assert exits the script there.
  - `SHA=a2eed0dfb` is written in at line 8.
  - Line 14's placeholder check now covers all four texts.
  - Line 52 uses `-uall`, so the read-back really does produce 7 lines: four files under the new folder, the register, fix_plan and the log.
  - Line 53 prints the gate as two separate calls, with no `cd`, `&&` or `&`.

## Advisory

- **A1. "None has been gated" (message:23, banner:1) leaves out gate runs the payload records.** I should have caught this in round 1.
  - STATE:61 reads "STORE gate GREEN on the cures branch at 758fb6b9 (verified from the capture)". STATE:208 reads "gate GREEN at 315a46e23".
  - The sentence is still true of the landing tips. STORE's tip, `830c3c157`, came after cure 6, and no landing gate has run on it.
  - Because it understates rather than overstates, I do not block on it.
  - Cure: "none has been gated at its landing tip (STORE's gate ran GREEN on its earlier commits 758fb6b9 and 315a46e23, state notes)".
- **A2. "Thirteen by its enumeration" (message:17) is a count the hand derived; the door never says thirteen.** Cure: "thirteen line numbers in its enumeration".
- **A3. Two sentences narrate this round before it returned.** Message:19 says "the cures were re-checked by the same door" and log:6 says "re-checked the cures". Neither states a verdict, and both become true when this round returns. No change is needed.
- **A4. Window line 53 runs the gate in the foreground.** §4.3 says the gate takes 9–12 minutes and should be backgrounded and polled. Run line (1) as a background call and poll the capture.

## Could not verify

- The founder's section 8 words, which exist only in the session. The message now says so.
- Whether an automatic push reviewer will accept these files.
- The register's 08:05 bytes for row 121.
- How `scripts/land.sh` stages the files. I did not run the window or read land.sh.

SAFE


---
*Round 3 appended by the orchestrating hand at 10:22 IST, 2026-10-11, from worker 4923's third SubagentHandback message; extracted by scratchpad/handback.py. Disclosure: the text below is the door's own; nothing added or removed.*

# BANNER DOOR R-2 (worker 4923), round 3

**Verdict: REFUSED, on four blocking points.** By the hand's own count (§4.8b) this is the third attempt at one banner, so whether it now holds and goes to the founder is the hand's reading to make.

I read the 10:18 message, the 10:15 banner and log entry, the window, the re-frozen payload, the repository door's review of #324, R1b:263, and door 4920's report through its scan 5 (local original, :437–486). Read-only throughout; I did not open `r2/clone/`.

**What passes:**
- **Payload:** `shasum -c` printed OK for all five files. The first-freeze bytes are an exact prefix of each grown file (`0b41541f…`, `3e74562f…`, `3231433c…`, `db930ef9…`), so all four grew by appending only.
- **The 4844 quotation:** it occurs verbatim in DOOR-R1b-banner.md, at line 263.
- **The STORE gate sentence:** "the database gate (db/apply_harness.py)" is the register's own wording (ledger:29).
- **Trailers:** `check_landing.py --message` exits 0.
- **Person-data:** `pii.py` flags only message:27, the attribution trailer.
- **Paths:** no `/private/tmp`, `/Users/` or placeholder in any text.
- **Scan 5's two advisories:** both are carried, at message:21.

## BLOCKING

**B1. The review of the bytes that actually land is miscounted, and its verdict is not given.**
- What the texts say:
  - Message:15 says "Three rounds" and then describes a fourth: "the door re-scanned the second freeze (its verdict is appended to the local original)".
  - Banner:1 says "three rounds" and gives only those three.
  - Log:4 ends at the third scan.
- What scan 5 says: "All five files may land as frozen", BLOCKING none, A1 and A2. Its could-not-verify list is "Whether #324's commit and its quoted clause are still readable on the remote after the close" and "The scratchpad copy of the door's full review".
- Cure (message): "Four rounds over this payload … its fifth scan, over the second freeze, found all five files may land as frozen (BLOCKING none, two advisories, carried below); it could not verify whether #324's commit and its quoted clause are still readable on the remote after the close." Make the banner and the log entry match.

**B2. The repository door's refusal is told in the hand's words (§4.7(3), the rule ground 3-A applied).**
- Message:19 and log:4 say "the account of door 4844's rounds above was the hand's paraphrase" and "'none has been gated at its landing tip' was false for STORE's database gate".
- The review's own headings are:
  - 3-A: "the account of another door's refusal is not copied from that door's text"
  - 3-B: "'none has been gated at its landing tip' is contradicted by the landed register"
- Cure: quote those two headings and drop the paraphrase.

**B3. The log's state sentence carries a false clock and a stale state.**
- Log:6 says "when this entry was written (08:26 IST, by `date`)". The file was rewritten at 10:15, and its line 4 relays 10:15 events.
- Since 08:26:
  - ACT-0 has been HELD under §4.8b, from 08:49 (STATE:260; the item-1 addendum).
  - Item 14 now waits on the founder (FOUNDER-BATCH:159) but is not listed.
  - Item 10 is listed although the hand resolved it (FOUNDER-BATCH:88).
- The account of the hand's work after the stop leaves out:
  - gate run 1 RED, and the gate GREEN in the clone;
  - #324;
  - door 4925 SAFE;
  - the five R-3 doors and maker 4932;
  - scan 5;
  - this round.
- Cure: restate it at the minute read from `date`, from STATE:244–300: R-1 and ACT-0 held; items 1–9 and 11–14 open; the post-stop events above listed.

**B4. Message:3 misstates how the four grew.**
- It says "the four grew by the records of that refusal and its cures".
- The growth also holds STATE:244–296 (ACT-0's hold, R-2's gate runs, R-3's preparation) and register rows 4921–4933.
- Cure: "the four grew by the session's later notes, rows and corrections, the records of that refusal and its cures among them".

## Advisory

- **A1. Banner:1 says "thirteen open decisions" without a definition.** The batch now has fourteen numbered items. Cure: "thirteen open decisions (items 1–9 and 11–14; item 10 resolved by the hand)".
- **A2. ACT-0's hold is missing.** The banner and message:23 say only R-1 waits under the two-refusal hold. Add "and ACT-0, since 08:49 (batch item 1's addendum)".
- **A3. Two carried records say "no landing has been through `scripts/land.sh` or CI".**
  - They are the batch's 10:15 item-1 correction and STATE:300.
  - That is false of #324 itself: STATE:268 reads "GATED GREEN … pushed, pull request #324 open", and STATE:284 reads "CI on #324 at ten green".
  - STATE:300 also misquotes the message, which correctly says "none" of the nine.
  - The bytes are frozen, so add a sentence to the message, or an appended line later: "the batch's 10:15 correction means none of the wave's prepared landings; #324 itself went through both".
- **A4. The window.**
  - The reviewed script targets the main checkout, where the gate REDs on nested worktrees (STATE:264). The run uses a copy in the clone. Before running it, record a `diff` of that copy against the doored script, expecting line 7 alone to differ.
  - Line 53's capture path would overwrite `land-capture-r2.txt`, which is gate run 1's RED capture (08:51). Name a new file.
- **A5. My error, on the record.** My round-2 advisory supplied the cure "none has been gated at its landing tip (… earlier commits …)" without reading register rows 4862 round 6 and 4874, which record GREEN at the tip. Ground 3-B is partly mine.

## Could not verify

- The clone's copy of the window, and its diff against the doored script.
- Whether #324 is still readable on the remote.
- The founder's section-8 words.
- Whether an automatic push reviewer would accept the files.

REFUSED
