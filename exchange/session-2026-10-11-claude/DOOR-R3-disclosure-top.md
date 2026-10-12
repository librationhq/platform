*Saved verbatim by the orchestrating hand from worker 4930's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:40 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR (worker 4930): disclosure review of the session's top-level records

**Who checked.** Worker 4930, a read-only disclosure door. I wrote none of these files. I fetched nothing, wrote nothing in the worktree, opened no walled path, and did not run `tools/session.py`.
**When.** Finished 2026-10-11 09:37:57 IST, read from `date`.
**What I read.** I read 19 files whole: 4,320 lines in all. The brief's "15 files, 3,349 lines" is door 4920's 08:05 count, taken before the four `DOOR-R2*` files existed. The brief names `DOOR-R2*.md`, so I reviewed those four too. `POSITIVE-CHECK-SOURCE-CALLER.md` does not exist. For the `.redacted.md` copy I ran a `diff` against the original after the account-path substitution. The only differences are its 2-line header and the original's appended tail. So its content is a subset of what I read.
**Hashes.** I recorded the sha256 of all 19 files in `<scratchpad>/4930/SHAS-measured.txt`. That list itself hashes to `66609c1f…`. DOOR-R1 is `774eca94…` and the copy is `3e12ea7c…`, both as the earlier doors cited.
**What I ran.**
- A value-free scanner in `<scratchpad>/4930/` that imports main's `packages/spine/pii.py` (copied out with `git show main:`).
- `git grep`/`git cat-file` against main, with the walled paths excluded.

**The reading.** I applied door 4841's test (DOOR-R1:56–59) to what remains after the hand's three redactions.

## Main's `non_fictional_pii`, run over each whole file
- **Raw:** `['email']` in DOOR-R2-restore only, at :403 and :411. Both are the attribution address. Every other file returns `[]`.
- **After the three redactions:** `[]` in all 19.
- **Phone:** 0 everywhere.
- **`tel:` (DIALLING_URI) mentions only:** INV-D:105, :119, :187; INV-F:255; restore :47, :93, :274, :315. These are `tel:911` and `tel:555-0199`. Main's register test checks only email and phone numbers, not this scheme.

## Per file
Classes counted are lines carrying each of the following:
- **A:** `/Users/deepankerseth` (cured by redaction)
- **S:** a full `claude-501` scratchpad path (cured)
- **E:** the attribution address (cured)
- **F:** the fixture password value
- **W:** a walled name, as naming only
- **C:** a container or `SPINE_TEST_WORKER` label
- **P:** a 555-01xx number
- **T:** a session id
- **V:** the founder's voice, or founder-answer text, quoted

| file | counts | after the redactions | verdict |
|---|---|---|---|
| ARRIVAL | `~/` layouts 4; V 1 (:29, "High") | nothing to refuse | may land |
| DOOR-R1 | W 3 (:143, :198, :263); V 1 (:235) | nothing | may land |
| DOOR-R1b | T 5 (:31, :115, :162, :190, :222); V 6 (:30, :93, :112, :170, :174, :221) | nothing; T are labels | may land; V flagged |
| DOOR-R2-records-pr324 | founder's name 1 (:19); class names only | nothing | may land |
| DOOR-R2-restore | A 3 (:41, :118, :140); E 2 (:403, :411); F 2 (:167, :294); W 3 | :378 leaves a bare account token (A2) | may land as a labelled copy with :378 cured |
| …restore.redacted | F 2 (:169, :296); W 3 | nothing; already in PR #324, where door 4925 signed SAFE | may land |
| DOOR-R2b | class names only | nothing | may land |
| INV-A | V 6 (:108, :114, :118–122, :189) | nothing | may land; V flagged |
| INV-B | A 1 (:9); C 5 (:192–203); W 1 (:16); generic `/tmp` (:204) | nothing | may land |
| INV-C | A 2 (:9, :243); C 2 (:192, :194); V 2 (:210–211) | nothing | may land; A4 |
| INV-D | `~/` layouts only; `tel:` 3 | nothing | may land |
| INV-E | A 2 (:9, :176); W 1 (:9) | nothing | may land |
| INV-F | A 1 (:9); P 2 (:252, :255) | nothing | may land |
| INV-G | F 1 (:62); V 1 (:16) | nothing | may land |
| INV-I | A 1 (:1); V 1 (:121) | nothing | may land |
| INV-J | C 2 (:97, :127) | nothing | may land |
| INV-K | A 1 (:1) | nothing; :272 elides the password | may land |
| INV-L | A 1 (:1); S 1 (:188); F 2 (:50, :54); C 1 (:21); W 1 (:18) | nothing, provided A2's check holds | may land |
| Q95 JSON | none | nothing | may land |

**Totals across the 19 files:** A 12, S 1, E 2, F 7, T 5, P 2, and W 14 counting the `DOOR-R2*` class-word lines.

**Read by eye.**
- **Names:**
  - No real name appears beyond the founder's, which is at pr324:19.
  - Okafor, Wren, `dean-rivera`, `night-warden-imani` and Meridian Ridge are fiction already on main (30, 7, 114, 1 and 36 files).
- **Hold-close:**
  - Nothing is quoted or paraphrased. No INV file cites the vault at all.
  - Every ruling the INV files quote or paraphrase is on main: rulings 128, 129, 140, 151, 194, 201, 202 and 211 are in main's `RULINGS_2026-09-30.md`; the quoted strings are in main's `SETTLEMENT`, `RULINGS_2026-09-24` and `DECISION-BRIEF`.
- **Private bodies:** I found no private request or return body and no capture coordinate. INV-G:97–98 records only that locations are "intentionally absent".
- **Hand's voice:** I found no sub-agent sentence written as the hand. See A5 for a framing issue.

## BLOCKING

**None.**

## Advisory

- **A1. My recommendation on the fixture password: keep it, as fixture class.**
  - The value appears on 7 lines, not one: INV-L:50 and :54, INV-G:62, restore:167 and :294, copy:169 and :296.
  - It is the password main publishes at `packages/spine/tests/db_util.py:27`, the very file the reports cite.
  - It opened only throwaway loopback containers, and INV-L:24 records that the container is gone.
  - Redacting it would mark a fiction as a secret and break the verbatim saves, for no gain. It would also leave the copy already in PR #324 inconsistent with the rest.
  - If the hand does redact, it must cover all 7 lines. Either way the landing message should name the class.
  - INV-G:66's `fictional-act0-session-secret` is likewise a fictional literal.
- **A2. Account-name residue the three redactions miss.**
  - restore:378 reads "No `<account token>` … string is left". The bare username fragment survives `/Users/…` substitution. Cure: `<account>`.
  - pr324:19 names the founder as commit author. The brief allows it, and every commit on main carries that name.
  - INV-L:188's scratchpad path embeds the account in dashed form (`-Users-<acct>-Work-…`). It is cured only if the scratchpad substitution consumes the whole prefix.
  - Check after redacting: `grep -ci deepanker` should print 0 on every copy except pr324.
- **A3. The founder's voice, flagged for the hand to judge.**
  - **His continuation command, quoted.** It is not on main (`git grep -F 'disclosure-reviewed payloads'` finds 0):
    - DOOR-R1b:93 and :112 (two sentences);
    - DOOR-R1b:170, :174 and :221 (section 8);
    - DOOR-R1b:30 (a trailer fragment);
    - ARRIVAL:29 (one word).
  - **A Codex-drafted prompt in his first person.** CLAUDE-CODE-STARTUP is absent from main. It is quoted at DOOR-R1:235 and INV-A:189. Call it a drafted prompt (DOOR-R1 A2).
  - **Option texts he selected, from answer records absent from main** (ANSWERS-Q69-Q71, Q74-Q83, Q84-Q86 and FOUNDER-RELEASES):
    - INV-A:114 and :118–122;
    - INV-C:210–211;
    - INV-I:121;
    - INV-G:16;
    - root's summary of his request at INV-A:108.
  - Ruling quotes already on main pass: INV-B:212 and :215, INV-K:115, INV-I:124–125.
- **A4. INV-C:31–107 transcribes D1–D7 of the local-only policy proposal verbatim.**
  - Door 4920 judged that file ordinary (its A3), so this is not a disclosure fault.
  - But once INV-C lands, a statement that the policy text "stays local" is no longer true of its substance. The landing should say so.
- **A5. Agent text sits above the hand's frame.**
  - At INV-I:1, INV-K:1 and INV-L:1, the agent's save-status line comes before "Disclosure by the hand … unedited below the rule".
  - Each labelled copy's header should say that line 1 is also the agent's.
- **A6. The restore original duplicates the copy already in PR #324.**
  - Its last line is REFUSED (:433). That verdict comes from scan 3's B1, which scan 4 (:355–364) cured.
  - The landing message should say so (door 4925 A4).
- **A7. Two minor items a word-matching push reviewer might query; both pass.**
  - INV-D:160 names a browser extension seen in the computer-use browser. It carries no locator.
  - The pinned private supplier digest prefixes at INV-G:188 are identities, not locators.
- **A8. These are live files.** pr324 was written at 09:28. My verdict covers only the bytes listed in `SHAS-measured.txt`.

## Could not verify

- How the hand will implement the scratchpad substitution, and so whether it removes INV-L:188's dashed segment (A2).
- That the founder's command contains the sentences DOOR-R1b quotes, and whether he adopted the startup prompt. Both are the hand's attestation only.
- Whether an automatic push reviewer would accept any of these files.
- C's unredacted `RULINGS_2026-09-30.md`. I did not open it. I checked only that every ruling paraphrased from it is present on main.
- What any handle, port or digest resolves to on this machine.

**The landable set.** All 19 files may land under `exchange/`. Each would go as a labelled copy carrying the three redactions plus:
- the restore:378 token cure;
- each header naming the original's sha;
- the A5 note on INV-I, INV-K and INV-L.

The copy already in PR #324 needs nothing more. The hand decides on the A3 quotations before landing, the founder-command lines in DOOR-R1b above all, and on whether to keep the fixture password; I recommend keeping it.

**What stays local.** The originals with account paths, the scratchpad trees (including INV-L's `runs/`), the excluded STATE, FOUNDER-BATCH, REFUSALS and `.worker-ids`, and any A3 line the hand withholds.

SAFE
