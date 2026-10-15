*Saved verbatim by the orchestrating hand from door 5156's round-2 SubagentHandback message (the re-test of the cured Codex handoff prompt, version 2: REFUSED on one blocking finding — the appeals' road had the signing banner read before the text round that changes the package — with eight advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback2.py at 02:11 IST, 2026-10-16. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR-HANDOFF-TEST-r2-5156.md: door 5156, round 2, tests the cured handoff prompt (version 2)

## STATE

- **Clock (IST, from `date`):** opened 02:02:18, closed 02:09:26 on 2026-10-16.
- **What I tested:** `HANDOFF-TO-CODEX-2026-10-16.md` at the session-branch tip `48800d64c` (the tip at open and at close). It is 91 lines and 38,666 bytes, sha256 `61f6834a3467c57c…`. It is byte-identical to H's working file, and H's porcelain was 0 at open and close. I read it whole, twice.
- **The diff against v1:** `<S>/engine/HANDOFF-v1.md` hashes to `f53068f61ad594e0…`, the bytes I refused in round 1. I diffed v1 against v2.
- **Prompt history:**
  - Version 2 first landed at `b09e18166` as 38,409 bytes, sha16 `6572802a289a523d` (STATE:2013 records this).
  - `b886aafdd` changed it to the current bytes, and no STATE entry names the new digest.
- **What else I read at the tip:** CHAPTER-CLOSE (141 lines: §1a, §2a and §9 now filled); STATE:1976–2015; the round-18 maker report (293 lines); the list of the appeals' door reports; the worker register's top rows.
- **On main**, in a fresh clone of GitHub `fafca3cf0` under `<S>/5156/`: `door.py:110–120` and `:660–672`; `statespec_shards.py`'s worker numbering; ruling 64's heading; `evidence/captures/`; `session/HANDOFF_LOG.md`.
- **With `gh`, reads only:** #338's body trailers, masked; #338's review; the open PRs; main's sha; `ls-remote` of every head.
- **What I wrote:** under `<S>/5156/` only, all deleted at 02:09 (`ls`: no such file). I fetched nothing into H.
- **My slips, disclosed:**
  - One loop wrote `$c:exchange/…` in zsh, and the `:e` modifier ate the "e" (four errors, no effect). I re-ran it as `"${c}:"`.
  - One guard call used `cd /tmp &&`, an unnecessary `cd` in a chain on a read-only command.

## B1 RE-READ

Round 1's B1 named four sentences stated as settled while in flight, and no branch tip. All four are cured: each is now true at the tip or recast as a condition the successor measures.

1. **"No sub-agent … is running."** Now reads "at the handoff", is followed by "measure it yourself" (heads by `ls-remote`, the report files present, the tip equal to §10's sha), and points to §2a. §2a is filled. STATE:2014 reads "No agent of this session is running". I am the exception, and I end before §10 is filled.
2. **"Signed by a door."** Now reads "whether a door … signed … is in that record's §9 — if §9 names no signing report, … treat it as unsigned". §9 names `DOOR-CHAPTER-CLOSE-5155.md`, present at the tip, 210 lines, last line `SAFE`.
3. **RUN-1.** Now points to §2a, which says "TERMINATED, no report"; `DOOR-RUN1-5154.md` is absent, consistently. One residue: §5 still calls RUN-1 "a door that ran the ledger's twelve shared witnesses" and points to "its report's name" when there is none (A6).
4. **The round-18 report.** Now present: `appeals/M-APPEALS-4976-round18-report.md`, 293 lines, ending "Branch sha pushed: `dcfb9c51b…`".

**The heads, measured.** `ls-remote` gives:
- appeals `dcfb9c51b`
- em1 `dc0adf8ee`
- engine `4ef7625d4`
- j6 `07cbe0da2`
- reg1 `74ecb4351`
- login1 `3fe1f0ee3`
- ac5 `742552a29` / `ffa1b9009` / `f49fc4b61`
- ac16 `002fd26e9`
- term1 `f9948b286`
- r1 `64b004d74`
- main `fafca3cf0`

Every named head matches the prompt.

**The tip is now pinned by §10, which is a placeholder by design.** As described, §10 is nearly enough to detect drift, but it has one trap built in (A4).

## THE ADVISORIES

How each of round 1's nine advisories was taken, with the prompt's line:

- **r1-1, worker ids: TAKEN** (`:37`). The facts check out:
  - The ledger's maximum is 5156 at the tip, so 5157 is next.
  - `NEXT_FREE` and "266" are stale.
  - `db_util.py` runs `docker rm -f -v` on `spine-intake-test-pg-<id>`.
  - The shards number their workers from 1, and `min(6, cpus-2)` gives 6 on this machine (`statespec_shards.py:30,444`).
- **r1-2, the appeals' road: PARTLY.**
  - Taken: ruling 123's two doors (`:48`, `:54`); "a fresh door may sign if its own report holds those runs".
  - Not right: the order. The banner door comes before the text round (B1).
  - Not right: "THE_HANDOFF §5 holds the worked shape of a ruling-123 read" is false (A2).
- **r1-3, the founder's text: TAKEN, with residue.** Taken: the never-carry mark (`:3`), "not in the repository: he confirms them verbatim" (`:11`), and chapter-close §8's correction. Residue: §8 still describes v1's bytes (A3).
- **r1-4, the successor's branch: TAKEN** (`:85`): cut from `claude/libration-phase-1-784211` at §10's sha, in a worktree of its own that is also the engine's `--hand`. Residue: §10's self-reference (A4) and the `HANDOFF_LOG` copy (A7).
- **r1-5, trailers: PARTLY.** `:21` now prescribes `unattended` when he is absent, and `:41` raises the session/co-author fork. But the inherited pinned message declares `Landing-Basis: founder 2026-10-11 · ruling 252 …` (#338's body, line 72). `:41` recommends landing inherited packages "with its pinned trailers unchanged". The fork as written omits the basis form (A1).
- **r1-6, THE_HANDOFF's superseded passages: TAKEN** (`:87`); the Codex adapter's lack of a scheduler is under the digest (`:70`).
- **r1-7, merge discipline: TAKEN** (`:41`): the could-not-judge test and "re-running the door's job is a paid run". One nit: the body does not open with "THE DOOR COULD NOT JUDGE". #338's review opens `**libration-door — records door, exit 2 → COMMENT**`; the heading `## THE DOOR COULD NOT JUDGE` follows (A8).
- **r1-8, corrections: MOSTLY TAKEN.**
  - Taken: hours 09:00 and 21:00 (`:70`); the ledger-move lines with the owed #336 line (`:70`); `--out` and `--part` (`:43`); rulings 257 and 258 (`:25`); no agents directory (`:37`); "count them" (`:34`); the round-5 report already saved (`:56`); `SELECT body` (`:75`); `uptime` and the capture directories (`:67`); the grep for the last forty (`:32`); §5's refusal as headings verbatim (`:48`).
  - Not taken: chapter-close fork 5 still says `exchange/REFUSALS-2026-10-11.md`; the file is at `exchange/session-2026-10-11-claude/REFUSALS-2026-10-11.md`.
  - Not taken: `:82` still says "(`awk` from the tail)".
- **r1-9, `<S>` urgency and other hands' branches: TAKEN** (`:5`, `:36`). Residue in the fallback (A5).

## THE FIRST HOUR (v2, literally)

1. **The clock:** `Fri Oct 16 02:02:18 IST 2026`.
2. **Clone and `git log --oneline -4`:**
   - `fafca3cf` #337
   - `f3ed1644` #336
   - `35ce008d` #334
   - `4de20a16` #332

   As expected.
3. **The pins:**
   - `CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"`.
   - `1_Vision.md` hashes to `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`.

   No drift.
4. **The branch, the record and STATE's tail:**
   - `git branch --list` prints `+ claude/libration-phase-1-784211`, and `rev-parse` gives `48800d64ca5e…`. §10 is empty, so the equality check cannot be run yet (A4).
   - CHAPTER-CLOSE read whole.
   - STATE's last forty by `:32`'s grep: lines 1976–2015.
5. **`ls <S>/…`:** not run, by the wall. The fallback (`:5`): if the copy is lost, "every unit is re-cut through the engine from its branch on origin and the saved reports". That is workable, because the engine needs nothing from `<S>` to land itself. It omits that the order then flips (the engine first, then new manifests for the appeals and EM-1), and that some evidence lives only in `<S>` (A5).
6. **GitHub:** `gh pr list --state open` prints nothing (0). The API reads main as `fafca3cf05ba1b347f7acb46300c9fe9c4bc96e5`, equal to the clone.
7. **Step 7, tested without acting:**
   - **The branch from §10's sha:** clear.
   - **RESUME in STATE:** clear.
   - **"Append the same to `session/HANDOFF_LOG.md`":** the branch's copy is 1,680 lines against main's 1,651, and the two have diverged. The branch lacks main's #332–#337 entries; main lacks the branch's three pause entries (A7).
   - **The first message:** clear (the trailers fork, `<S>`'s presence, any differing head). It omits the basis-form conflict (A1).
   - **The two ruling-123 doors' briefs — I could write them without guessing, except the pointer:**
     - The rulings: ruling 123 at `RULINGS_2026-09-30.md:15–19` (named in the branch's register note) and ruling 64 at `RULINGS_2026-09-24.md:78` (the note cites "rulings 64, 89, 123 and 235").
     - The bytes: journey 1 at `8af2dbf8…`, the binding in `tools/stranger_sources.json`, and the second door's charge, all in the round-18 register note on `claude/appeals-recut-4976`.
     - The ids: 5157 and 5158, from the ledger.
     - The pointer is the miss: the prompt sends me to THE_HANDOFF §5 for a worked ruling-123 read, and THE_HANDOFF contains no ruling-123 or re-binding read (`grep` for "ruling 123", "re-bind" or "stranger_sources" finds nothing).
     - The real precedents: this unit's own ruling-123 doors, `appeals/DOOR-APPEALS-a-r*-5063.md` (ordinary) and `DOOR-APPEALS-b-r*-5064.md` (the written NO), on the session branch; and `evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-r2-5087.md` and `-b-r2-5088.md` on main.
   - **The banner door's brief:** I could not write it rightly from the prompt. It needs the five texts and the window (in `<S>`), and it is dispatched before the text round that changes those texts (B1).

## NEW FINDINGS

Wrong or new since the cure:

1. **The appeals' road dispatches the signing read before the texts it signs are final (B1).** `:54` orders: the ruling-123 doors, then the banner door "on the whole package at the tip", then "a text round by a maker to name those doors' verdicts", then the dry run. `:85` dispatches all three doors in the first hour.
   - Round 18's own report (`:20`) says "Once those doors sign, a text round is needed to name them. Under rule 38 their reports must also be carried", which means the texts and the window's carry pins change after the 123 doors and before any landing.
   - A banner read placed before that round signs bytes that do not land.
   - The rule that would catch it, "the doored digests are the digests that land", is in chapter-close §5 and not in the prompt's §7.
   - Step 7's simultaneous dispatch also risks three module-running agents against `:67`'s "at most two". The host's load read 42 at 02:00 (STATE:2015, Spotlight indexing the copy).
2. **The worked-shape pointer for ruling 123 is false** (above).
3. **§1 and §4 disagree on the basis form.** `:21` says "never `founder <date>` unless he was present". The inherited appeals message declares `founder 2026-10-11 · ruling 252`, and `:41` recommends landing it unchanged.
4. **§10's self-reference.** The commit that fills §10 cannot contain its own sha, so step 4's "its tip is the sha in §10" fails by construction on a committed file. Each successor would then take the "record moved" branch of `:47`.
5. **The disclosure review the founder's word rests on describes other bytes.** Chapter-close §8 says "85 lines, 29,536 bytes, sha256/16 `f53068f61ad594e0`" and "no scratchpad path". Version 2 is 91 lines and 38,666 bytes (`61f6834a…`) and writes `~/Work/libration-campaign/handoff-2026-10-16/scratchpad/`. STATE:2013's digest for v2 (`6572802a…`) is the pre-`b886aafdd` version.
6. **RUN-1's description.** `:48` says "a door that ran" and points to "its report's name"; §2a says terminated, no report, four modules not run, no readings. The road (`:58`, "LEDGER-1 after RUN-1's readings") never lists finishing RUN-1 as the successor's task. Separately, §2a tells the successor it "may … remove" door 5154's 1.33 GB Docker image, against his constraint "Do not … remove old writers or unknown resources for tidiness".
7. **Small figures and pointers:**
   - "327,717 files" (`:5`) against STATE:2015's 327,723 after the final copy.
   - "383 commits over main" (`:32`) against 391 now (`rev-list --count fafca3cf0..48800d64c`).
   - The banner report name `DOOR-APPEALS-banner-r5-<id>.md` breaks the per-door round convention (5123's r2–r4). The claim that the window admits it is unverifiable (`<S>`).

## CARRIES WHAT IT MUST NOT

- **Mechanical checks:**
  - `packages/spine/pii.py` `non_fictional_pii` over v2 returns `[]`.
  - `grep` for `session_` plus 4 or more alphanumerics, `/Users/`, `/private/`, the account name, the founder's surname or given name, any email shape, `ghp_`, `gho_`, `sk-`, `claude-501` or a host name: none (exit 1; count 0).
  - The paths are all `~/Work/…`, with no account name.
  - The session URL appears only truncated (`claude.ai/code/session_…`).
  - `example.edu` and `555-01xx` appear only in the law.
  - The hold-close folders are named only (as in the public `CLAUDE.md`), with no content. No secret.
- **Ruling 241 — enough, with two gaps:**
  - The never-carry mark is a sentence; no instrument enforces it.
  - Chapter-close §8's session-branch review calls the branch unpushable for the home path only. It should also name this file, because a backup push of the branch would publish his goal text.
- **The founder's-words confirmation — adequate if recorded.** "His paste is his word … he confirms that reading by pasting" derives consent to the grants reading from an act, against his own "Actor-specific grants … do not transfer automatically". Chapter-close §8 says his word is asked before the paste. Record that word, against the final digest, where §10 can name it (A3).

## BLOCKING

**B1. The prompt's road for the appeals has the signing banner read the package before the text round that changes it.** `:54` orders the ruling-123 doors, then "a banner door's round on the whole package at the tip", then "a text round by a maker to name those doors' verdicts (rule 38 …)", then the dry run. Step 7 (`:85`) dispatches the two ruling-123 doors and the banner door together in the first hour.

The round-18 maker's report, which the prompt sends the successor to verify, says the text round, with its carried reports and re-pins, follows the ruling-123 doors' signatures (`M-APPEALS-4976-round18-report.md:18–20`). So the banner door would sign texts and window pins that then change. That leaves two outcomes:
- the landing carries texts no banner door read, which is the failure the banner door exists to prevent; or
- a round is spent.

The rule that would stop it ("the doored digests are the digests that land", chapter-close §5) is absent from the prompt's §7. The simultaneous dispatch can also put three module-running agents on the host, against `:67`.

**The cure:** state the order as follows:
1. Verify round 18.
2. Run the two ruling-123 doors (no more than two agents running modules).
3. Run a maker text round naming their verdicts and re-pinning the carry rows.
4. Run the banner door on the final package, its report naming the digests it signs.
5. Dry run, real run, gate, records door.

Then add the doored-digests rule to §7 and change step 7 to dispatch only the ruling-123 doors.

## Advisory

- **A1. Reconcile the basis form.**
  - `:21`'s "never `founder <date>` unless he was present" against the inherited pinned `Landing-Basis: founder 2026-10-11 · ruling 252 …` (#338's body) and `:41`'s "land … with its pinned trailers unchanged".
  - Put the basis form into the first-message fork beside the session and co-author lines, or state that `founder <date of his ruling>` is the campaign's form for a landing resting on a dated ruling (THE_HANDOFF §4.7 item 8 admits a dated ruling).
- **A2. Replace the "THE_HANDOFF §5" pointer** with the ruling-123 precedents named above: `appeals/DOOR-APPEALS-a-r*-5063.md` and `-b-r*-5064.md`; `evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-r2-5087.md` and `-b-r2-5088.md`. Name ruling 123 at `RULINGS_2026-09-30.md:15` and ruling 64 at `RULINGS_2026-09-24.md:78` in §2.
- **A3. The disclosure review and the digests.**
  - Append to chapter-close §8 a review of the final bytes: 91 lines, 38,666 bytes, `61f6834a…`, the `<S>` path, the truncated session URL.
  - Record the final prompt digest and his word on it in STATE.
  - Have §10 name both.
  - Add this file to §8's reasons the session branch is not pushable (ruling 241).
- **A4. §10 is enough to detect drift only with these additions:**
  - Name the tip as the parent of the commit that fills §10, give that commit's subject, and say that exactly one commit after it, touching only this file (and STATE), is expected.
  - Add the prompt's final sha256.
  - Add the copy's file count at the final copy (STATE:2015's 327,723) and the packages' `SUMS` digests as `<S>`'s fingerprint.
  - Keep main's sha, every unit head and the 5155 report as described.
- **A5. The `<S>` fallback.**
  - Say the order flips if the copy is lost (the engine lands first, then makers write manifests for the appeals and EM-1).
  - Say which evidence lives only in `<S>`: the gate captures of #332–#337 (none is under `evidence/captures/` on main), door 5154's logs, the briefs.
- **A6. RUN-1.**
  - Say it was terminated with no report, and that finishing it is a road item before LEDGER-1 (§2a's four unrun modules and the readings).
  - Strike or condition §2a's "may … remove" of the 1.33 GB image on his word.
- **A7. The `HANDOFF_LOG` append.**
  - Say the entry lands in the branch's diverged copy (1,680 lines against main's 1,651), reaches main only by a records landing, and is never pushed.
  - Say whether a report-only hand may write outside `exchange/` (LAW 3's mechanical proof).
- **A8. Small fixes.**
  - The could-not-judge body contains `## THE DOOR COULD NOT JUDGE` under a first line reading `exit 2 → COMMENT`; it does not open with it.
  - `:82`'s "`awk` from the tail" should become the `:32` grep.
  - Chapter-close fork 5's REFUSALS path needs a correction appended.
  - "327,717" and "383" should become the final figures, or none.
  - Name the banner report by the per-door convention, or say why not.
  - Warn that the host load can stay above 8 while Spotlight indexes the copy (STATE:2015). That setting is his, not the successor's.

## Could not verify

- Anything in `<S>`, by the wall: whether the appeals window's name check admits `DOOR-APPEALS-banner-r5-<id>.md`; the pinned messages' current trailers after round 18 (I read #338's body only); the `SUMS`; whether the copy is complete.
- Whether the founder's goal and constraint text is verbatim. It is not in the repository.
- Whether the two ruling-123 doors run test modules, and so whether step 7 breaches the two-at-once rule.
- The engine's tests and the doors' round 4 at `4ef7625d4`, which nobody has read. I ran no module.
- What §10 will contain. It is a placeholder at this tip.

REFUSED
