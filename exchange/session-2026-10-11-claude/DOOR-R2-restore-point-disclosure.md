*Saved verbatim by the orchestrating hand from worker 4920's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 08:08 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR R-2 (worker 4920): disclosure review of this session's restore point

**Who checked.** Worker 4920, an independent, read-only disclosure door. I wrote none of the files under review.
**When.** Finished 2026-10-11 08:05:44 IST, read from `date`.
**What I read.** I read the four subject files whole, in the working tree, where all four are untracked (`??`). Measured at 08:05:
- STATE: 56003 B, sha256 `7af414e77c6c195c…`
- FOUNDER-BATCH: 26725 B, `3e74562f2f761c28…`
- REFUSALS: 2105 B, `06b6a7f47bbd003b…`
- cost-ledger: 145309 B, `5f0943c242324f6f…`

I also read the precedent (DOOR-R1, door 4841) and THE_HANDOFF §8, and ten reports whole (named in item 5). Of the policy file I read only its header.

**What I ran.** Two kinds of check, plus a few one-off counts:
- A scanner in `scratchpad/4920/`. It imports main's `packages/spine/pii.py` (copied out with `git show main:`) and prints only file:line:CLASS, never a value.
- Value-free counting scripts over the 117 files.
- `git grep`/`git log` counts on main, with the walled paths excluded.

I fetched nothing and wrote nothing in any worktree. I opened no walled path.

**The reading I applied** is door 4841's §2 (DOOR-R1:56–59). A line blocks if it carries any of these:
- an account-naming absolute path;
- an observed or recovered private capture or capsule coordinate;
- an executable invocation with private operands;
- a credential;
- person-data;
- hold-close content.

These pass, but are listed: generic OS paths, home-relative layouts already on main, symbolic labels, and opaque single-session handles.

## 1. The four files, line by line

**The account-path class does not appear in these four at all.** `grep -c` per file finds 0 matches in every file for each of:
- `/Users/`
- `claude-501`/`scratchpad/`
- `~/`
- `.codex`
- `Libration Docs`

So the mechanical redaction (`/Users/deepankerseth`→`~`, scratchpad→`<scratchpad>`) changes nothing in any of the four. The hand's expectation (81 of 121 files) is true of the reports, not of these files.

**No line in the four needs refusing.** The lines listed below all pass:

- **STATE**
  - :63, :106, :222: fixture container and `SPINE_TEST_WORKER` labels ("container 4890", "worker 48970", "worker 48620").
  - :36, :146, :186: `tel:` mentions (911 and code tokens; not person-data).
  - :226: `.env*` as a word naming a ceiling.
  - :116: records that the hand pulled the three tracked walled directories into a scratch export, deleted them unopened, and named none of them. This is an honest event record with no content.
  - :59: "the Stage-A cache is pruned from the machine" — custody metadata, with no coordinate.
  - :210: quotes the policy file (item 2).
- **FOUNDER-BATCH**
  - :52: three supplier byte sizes. They already appear in the Q94 r3 packet R-1 cleared: `git grep -c 62379` on T at `820f50b88` finds 1 line in that packet.
  - :86: "under the system temp directory", "directory mtimes 2026-10-09", "the accepted 56/15 private evidence sits in the same temp area", "file times show 1005 s". This is a location class with no path, as accepted by DOOR-R1 A3.
  - :46: `codex exec -m gpt-6-astra` — an invocation with no private operand.
  - :7, :16: labels relative to the scratchpad (`led/land-msg-led.draft.txt`).
  - :3: model and session-title labels.
  - :61, :80: policy quotes (item 2).
- **REFUSALS**
  - :7, :15: the harness's denial text, verbatim, with no operands.
- **cost-ledger**
  - :35: "DSN 127.0.0.1:10366" — the loopback port of a fixture container that has since been removed. It carries no credential: a label.
  - :20, :25, :40, :45: `spine-intake-test-pg-NNNN` labels. 304 files on main carry this class.
  - :36 (row 4866): records that the maker read the accepted private `BINDING.json`/`COMMAND.txt`, and that "its transcript printed that binding's port and run prefix". It also gives file counts and mtimes. No value is carried. See A2.
  - :66: "/tmp, /private/tmp" — generic.
  - :95: `/System/Volumes/Data/private/…` — a generic firmlink spelling, truncated.
  - :117, :120: `.env*` as words.
  - :1: a false SECRET hit ("ta**sk-n**otification").

**Verdict per file.** All four may land as measured. No redaction is needed and no line needs a human eye. The optional strict-reading list is A2.

## 2. Hold-close

- **Scanner and search results:**
  - The four area names: 0 lines.
  - Vault path: 0 lines.
  - "hold-close" appears only as restriction words (ledger:11, :73, :121).
  - A search for business and strategy terms (investor, pricing, customer, strategy, vault, charter, …) found nothing else.
- **Reading whole:** I found no paraphrase of vault content. Every scope sentence traces to in-repo records: SETTLEMENT, SETTLEMENT-REGISTER:1061, RULINGS, migration 0116, design/console.
- **The policy file is an ordinary record, not hold-close.**
  - It sits at T `exchange/store-normal-entry-witnesses-20261008/singleton-classification-candidate-r1/DEFINER-GATE-POLICY-PROPOSAL.r1.md`, 187 lines, 31931 B.
  - Its header, :3, reads: "Ordinary proposal by delegated investigator `/root/store_definer_compatibility_oct10`; root is accountable. … Report-only, inactive T2 preparation".
  - Its status: untracked (`??`) in T, absent from T's HEAD and absent from main.
- **Where it is cited:**
  - batch:61 (a §D6 quote; the T path is repo-relative);
  - batch:80 (a D6 quote with no filename);
  - STATE:210 (a fragment of its :86 row);
  - ledger:86 ("line 86").
- The brief's "item 13" does not cite it (batch:126–136).

## 3. Person-data

- **pii.py** (`non_fictional_pii`, EMAIL, PHONE, DIALLING_URI, FICTIONAL_LOCAL_PHONE) over all four files: 0 email and 0 phone of the non-fictional kinds. The DIALLING_URI hits are `tel:` mentions only.
- **Email addresses:** any-email regex, 0 lines. The ledger's two `@` lines are "@ <sha>". No attribution address appears.
- **Names, read by eye:** none. The founder is never named. The named entities are tools and models: Claude Fable 5.1 (batch:3), Opus 5.5, GPT-6 Astra, Codex.

## 4. Private captures and coordinates, in the four files

| class | lines | ruling |
|---|---|---|
| tool-call ids (`call_<hex>`, `toolu_`) | 0 | — |
| session ids (`784211`, `local_…`, UUIDs) | 0 | — |
| agent ids | 0. Worker ids 4837–4920 are register keys | label |
| container names / test workers | STATE:63, :106, :222; ledger:20, :25, :35, :40, :45 | label |
| worktree names | ledger:93 (`fd1c-python-r2`), :98 (`fd1-web-cure7`); branch names throughout | label |
| Codex worktree path `~/.codex/…` | 0 | — |
| loopback port | ledger:35 | label (fixture removed) |
| private custody metadata, no locator | STATE:59; batch:52, :86; ledger:36 | passes; strict list A2 |

Nothing in the four is a coordinate.

## 5. Sizing the 117 reports

**What the 117 contain.** The 121 folder files, minus STATE, BATCH, REFUSALS and `.worker-ids`. That count includes two hand-authored files: ARRIVAL and the Q95 packet. Totals: 117 files, 18,456 lines.

All counts are lines carrying the class, from `grep`-equivalent regexes:

| sub | files | lines | `/Users/deepankerseth` | scratchpad (`claude-501`) | vault | walled names | containers | attribution email | fictional 555-01xx |
|---|---|---|---|---|---|---|---|---|---|
| (top) | 15 | 3349 | 9 | 1 | 0 | 6 | 6 | 0 | 2 |
| act0 | 7 | 971 | 15 | 3 | 0 | 0 | 12 | 3 | 0 |
| fd1 | 30 | 4393 | 42 | 10 | 0 | 0 | 0 | 9 | 50 |
| fd1c | 11 | 1704 | 13 | 1 | 0 | 0 | 7 | 2 | 10 |
| led | 21 | 2855 | 35 | 3 | 0 | 4 | 0 | 6 | 0 |
| qg | 17 | 1927 | 22 | 0 | 0 | 3 | 9 | 3 | 0 |
| store | 16 | 3257 | 33 | 12 | 0 | 3 | 32 | 6 | 0 |
| **total** | 117 | 18456 | **169 (81 files)** | 30 (26 files) | 0 | 16 | 66 | 29 (25 files) | 62 |

**Classes with no hits in the reports:**
- Real tool-call ids: 0. Four placeholder lines appear in DOOR-R1.
- Non-fictional email or phone: 0.
- Other email domains: 0.

**Session ids.** The values are:
- `local_<uuid>` at DOOR-R1b-banner.md:31, :115, :190, :222;
- a bare session UUID at :162.

All five are labels: main carries 945 `Claude-Session:` trailers (871 URLs, 74 bare UUIDs). This harness session's UUID appears on 30 lines, all inside scratchpad paths.

**Where the account paths point.** Applying `/Users/deepankerseth`→`~` leaves:

| home-relative path | occurrences |
|---|---|
| `~/Work/.libration-platform-worktrees/…` | 123 |
| `~/Work/Libration AI Platform/…` | 67 |
| `~/.codex/worktrees/…` | 7 |
| `~/.claude/…` | 4 |

All four are home-relative layouts that door 4841 found already public on main.

**What is left after both redactions** (regex, value-free): **58 lines in 29 files** still match a residue class:
- `/private/tmp` not in the scratchpad: 19 line-hits
- `.codex/`: 10
- walled names: 12
- custody words: 10
- session trailers: 5
- loopback ports: 2

**Of those 58 lines, my reading:**
- **These need a cure before publication. They are coordinates or recovered private values:**
  - store/M-S3-composition-report.md:89 and store/DOOR-S4-a-ordinary.md:135 name observed private capture directories (`/private/tmp/store-normal-capture-<random>`). Redact them to `<private-capture>`.
  - store/M-S5-native56-run-report.md:128 prints the accepted private binding's port, recovered from another agent's private body.
  - M-S5:39–40 carry the maker's own binding port and run prefix.
  - M-S5:22–29 rebuild the accepted private `COMMAND.txt` invocation, with interpreter and operand paths.

  For M-S5, either redact those values and the operands, or leave the file out.
- **This needs a human decision:** INV-L-beat-on-app-login.md:54 carries a DSN with the fixture login's password. The password is `test`, the same value main's `db_util.py` carries publicly. Keep it as fixture class, or redact it.
- **The rest pass:**
  - walled names, which are naming only (DOOR-R1 A9);
  - generic `/tmp`;
  - `~/.codex` layout;
  - session trailers;
  - the ARRIVAL:16 T row.

**What no regex sees.** I read ten reports whole, 1,633 lines in all:
- store/M-S5-native56-run-report.md and store/INV-H-deadline-producer.md;
- led/M-LED1-composition-report.md and led/DOOR-LED-b-ruling123.md;
- qg/DOOR-QG1r-disclosure.md and qg/M-QG1r-recut-report.md;
- fd1/DOOR-FD1-q-cure7-ruling123.md;
- fd1c/DOOR-FD1c-a-ordinary.md;
- act0/M-ACT0-1-e1e4-baseline-report.md;
- INV-G-act0-retention-qg.md (top level).

That is two each for store, led and qg, and one each for fd1, fd1c, act0 and the top level. What these ten carry that the scanner misses:
- the reconstructed private invocation and recovered port above;
- the founder's real name as a commit author at qg/M-QG1r-recut-report.md:11 (allowed by the brief);
- a Docker container id and a published-port mapping at act0/M-ACT0-1:90 (labels);
- `/root/<name>` actor labels (pass, as in R-1);
- private supplier digest prefixes at INV-G:188 (identities, not locators).

I found no hold-close paraphrase in the ten.

**Estimate for a human eye after mechanical redaction:**
- the 58 residue lines, of which about 9 need a decision;
- plus an eye-read of the 107 unread reports (about 16,800 lines) for names, the founder's voice, private-body excerpts and paraphrase. No regex covers those.

## 6. The smallest landable set for R-2

**What may land.** R-2 can be the four files exactly as measured, with no redaction. The landing should disclose two things:
- that the mechanical redaction was a no-op on all four;
- that door 4841's reading was applied.

**Conditions:**
- Build from main and carry the four files' bytes, not the session branch or its ancestry.
- Close ledger row 4920 (:121, "in flight") before measuring.
- Re-hash at landing against the shas above. Any later append to the live ledger or STATE needs the same scan re-run.

**What stays local:**
- all 117 reports, until a second pass applies the two redactions to labelled copies, cures the roughly 9 lines named in item 5, and eye-reads the rest;
- ARRIVAL and the Q95 packet, which are in that set;
- the scratchpad drafts;
- the uncommitted STORE/T policy text.

## BLOCKING

**None.**

## Advisory

- **A1. The mechanical redaction belongs to the reports, not to R-2.** The four files carry no instance of either class, so nothing in R-2's copies would differ from the files.
- **A2. A strict reading of "private resource metadata" could catch four lines in the four.**
  - They are ledger:36, batch:86, STATE:59 and batch:52.
  - They pass the §2 test: they give no path, port, prefix or locator, and batch:52's sizes are already in the R-1-cleared Q94 r3 packet.
  - Recommend keeping them. Batch:86's "may be at risk" warning is an input to the founder's decision. If the strict reading is taken anyway, remove ledger:36's parenthetical and its "Disclosure:" sentence, and batch:86's second-to-fifth sentences.
- **A3. The policy file's cite will not resolve for a public reader.**
  - The file is untracked in T and absent from main (batch:61, :80; STATE:210).
  - Its header shows it is ordinary, so this is not a disclosure issue.
  - The landing message should say the cited text is local-only.
- **A4. About 115 references in the four files point at report paths that are absent from main.**
  - Measured with a regex: 115 distinct report-path tokens, 0 of them on main (`git cat-file -e`).
  - STATE:30 and ledger:3 already say the reports stay local.
  - Expect the same treatment as DOOR-R1 A8.
- **A5. These are live files.** They are untracked and the ledger is still being appended. My verdict covers the bytes measured at 08:05 IST only.
- **A6. One quotation does not match its verbatim source.** REFUSALS:9 attributes "using head instead of cat" to "the denial's own text", but the verbatim denial at :7 does not contain it. A records door would query this under ruling 142. It is a matter of accuracy, not disclosure.
- **A7. One redacted report would break a pin.**
  - fd1/DOOR-FD1-c-cure2-ordinary.md is pinned by sha (`dbc7d053…`, at STATE:50 and ledger:26) and carries one account-path line.
  - Its redacted copy must be a labelled new record that names the original sha, never an edit of the original.
- **A8. The report pass has a precedent.** Door 4895's B1/B2 show the same class inside replayed Codex files. Main already carries 322 files with the account path and 183 with `claude-501`. That is context, not permission (Q55 R2, as relayed at DOOR-R1:49).

## Could not verify

- Names, the founder's voice and hold-close paraphrase in the 107 reports I did not read whole.
- Whether an automatic push reviewer would accept R-2. A classifier's judgment cannot be read from the bytes.
- Whether the four files change after 08:05 IST.
- The batch's cost line (batch:153, "106 dispatches … 26,137,021 sub-agent tokens"). It is outside this mandate and was not re-derived.
- The policy file beyond its header, and whether it equals what the founder selected under Q92 R2.
- What the port, run prefix and capture names resolve to on this machine. I judged them coordinates from their form and from how the reports use them.

SAFE


---
*Re-check appended by the orchestrating hand at 08:14:38 IST, 2026-10-11, from worker 4920's second SubagentHandback message (the re-scan of the frozen payload); extracted by scratchpad/handback.py. Disclosure: the text below is the door's own; nothing added or removed.*

# Re-check of the frozen R-2 payload (door 4920)

The four session records may land as frozen. My own saved report may not: three of its lines carry the account's home path, so the five-file payload as frozen is REFUSED. I re-scanned all five files and read every appended byte. Clock: 2026-10-11, after 08:11 IST.

**Hashes.** All five files match `PAYLOAD-SHAS.txt` byte for byte.

| file | bytes | sha256 (first 16 hex) |
|---|---|---|
| cost-ledger | 146446 | `0b41541fe60078d9` |
| my report | 15314 | `bb491c895e287e96` |
| FOUNDER-BATCH | 26725 | `3e74562f2f761c28` |
| REFUSALS | 2550 | `3231433c20892e11` |
| STATE | 57463 | `db930ef90fc8c5d7` |

**The four session files: each may land as frozen.**
- **STATE.** Its first 56003 bytes hash to my 08:05 value. The appended section (237 onward) carries no path, port, id or credential.
- **REFUSALS.** Its first 2105 bytes hash to my 08:05 value. The appended correction carries no value.
- **FOUNDER-BATCH.** Unchanged since 08:05.
- **Ledger.** Lines 1–120 are identical to the working tree. Row 4920 at :121 names classes and file shas only, and gives "the public fixture password" without the value.
- **Scanner.** The hits are line for line the 08:05 set: labels, `tel:` mentions, generic `/tmp`, `.env*` as a word, and one false SECRET hit. The appended bytes add no hit.

## BLOCKING

**B1. My saved report (`bb491c89…`) carries the literal account home path at :41, :118 and :140.** I wrote it out as the redaction rule and as a table column heading. It is the only account-naming string in the payload. Under door 4841's test it is an absolute path that names an account, so a records door would refuse those three lines. This is my own slip.

The cure is one of two. I am naming them, not commissioning either.
- Land a labelled copy with the three occurrences replaced by `/Users/<account>`, naming `bb491c89…` as the original, and re-hash it.
- Leave the report out of R-2. Row 4920's filename cite then joins the 115 report cites already absent from main.

The other four files are not affected by either choice.

## Advisory

- **A1. Everything else the scanner flagged in my report passes:**
  - bare `/Users/` at :35 and `claude-501` at :36 and :238 appear only as class names;
  - `~/.codex/…` appears only as a layout already on main;
  - :62 is a loopback port quoted from the ledger;
  - :161 is the prefix `/private/tmp/store-normal-capture-<random>`, a placeholder that locates nothing;
  - :102 names the session-id classes, not values.
- **A2. My report :167 gives the fixture password `test`.** Main's `packages/spine/tests/db_util.py` carries it in 2 lines and it is fictional, so it passes. A literal credential reviewer might still flag it.

## Could not verify

- Whether an automatic push reviewer would accept any of the five files.
- The ledger's 08:05 bytes for row 121, which the hand replaced. I compared lines 1–120 against the working tree, not against my 08:05 hash.

REFUSED


---
*Third scan appended by the orchestrating hand at 08:16:36 IST, 2026-10-11, from worker 4920's third SubagentHandback message (the re-scan of the labelled copy; extracted by scratchpad/handback.py). The copy in the R-2 payload was frozen before this append and does not carry it. Disclosure: the text below is the door's own; nothing added or removed.*

# Re-scan of the labelled copy (door 4920)

The labelled copy may land as frozen, at sha256 `3e12ea7cc27df7ef…` (19,018 bytes). The account's home path is gone from it, and nothing else in it was changed.

**What I checked**
- **Hashes.** All five payload files match the updated `PAYLOAD-SHAS.txt`. The other four are unchanged from the last re-check.
- **The account's home path.** The account name appears 0 times. All 7 lines containing `/Users/` read either `/Users/<account>` (:1, :43, :120, :142, :283) or bare `/Users/` as a class name (:37, :291).
- **Nothing else changed.** Apply the same `sed` to the local original (`a2443ed2fffa4bd3…`, which holds 3 occurrences) and drop the copy's two header lines: the two match byte for byte (`cmp` exit 0, 0 differing lines). So the header's "nothing else differs" is true.
- **Scanner.** Every other hit is a class I already passed: class names, `~/.codex/…` layouts, the quoted loopback port, the `<random>` placeholder, session-id class names, `tel:` mentions, and the fixture password that main already carries. Nothing new appears.
- **Read by eye.** Neither the header (:1) nor the appended re-check (:255 onward) carries a path, port, id or credential value.

## BLOCKING

**None.**

## Advisory

- **A1. The copy ends with the word REFUSED.** That is the earlier re-check's verdict, given before this cure. Its B1 is cured by this very copy. The landing message should say so, so a reader does not take REFUSED as the final word.

## Could not verify

- Whether an automatic push reviewer would accept the copy.

SAFE


---
*Scans 3 and 4 appended by the orchestrating hand at 08:29:07 IST, 2026-10-11, from worker 4920's fourth and fifth SubagentHandback messages (the ACT-0 report copies); the fourth is reproduced from the task transcript. Disclosure: the text below is the door's own; nothing added or removed.*

# Scan 4 (door 4920): the three cured ACT-0 copies

All three copies may land under `exchange/`.

**Faithful copies.** For each copy I applied the three substitutions to the local original, dropped the copy's two header lines, and compared with `cmp`. The exit status was captured directly. All three match.

| copy | sha256 (first 16) | original | `cmp` exit |
|---|---|---|---|
| M-ACT0-2-product | `82b1079729260685` | `f70a2d81…` | 0 |
| M-ACT0-2-cure | `43464b31432c2bda` | `43e7942c…` | 0 |
| M-ACT0-2-prose | `d739f240c68169ea` | `5979615d…` | 0 |

- **What each copy now holds:** each original carried the address once, and each copy now carries 0 email-shaped strings.
- **Headers:** each one names the third substitution.
- **Hashes:** all seven files match `PAYLOAD-SHAS.txt`.
- **Untouched copies:** the other four are unchanged from scan 3.

**Scanner.** None of the three copies hits EMAIL, PII, SECRET, HOSTNAME, SCRATCH, VAULT or WALLED. What remains are the label classes already passed in scan 3.

## BLOCKING
**None.** B1 from scan 3 is cured.

## Advisory
None new.

## Could not verify
- The hand's run of main's `test_fictional_register` and `test_pii` over a tree holding all seven copies (`Ran 31 tests … OK`). I did not re-run it, so that result is the hand's claim, not my measurement.

SAFE


---
*Scan 3 appended by the orchestrating hand at 08:42:52 IST, 2026-10-11 — correcting the note above that said 'Scans 3 and 4 appended': the extractor returns only the last hand-back, so only scan 4 was appended then; this is scan 3's text, recovered from the task transcript (banner door 4924's B3). Disclosure: the text below is the door's own; nothing added or removed.*

# Disclosure scan of the seven ACT-0 labelled copies (door 4920)

Disclosure clears all seven copies. They still cannot land as one set: three of them would turn main's person-data guard red if they land under `exchange/` (B1 below). Clock: 2026-10-11, after 08:22 IST.

**The copies are faithful.** For each of the seven:
- The original's sha matches the sha its header names.
- The header's replacement counts match the originals (18 home-path occurrences and 3 scratchpad prefixes in all).
- Applying the two substitutions to the local original and dropping the copy's two header lines gives a byte-identical file (`cmp` exit 0 for all seven).
- No `deepanker` or `claude-501` string is left.

**Scanner and reading.** I ran the value-free scanner and read all seven whole. Six I read for the first time; I had read M-ACT0-1 before.
- Every `/Users/` hit is `/Users/<account>`.
- The containers are fixture labels (`-4870`, `-4880`, `-4881`, `-4894`, `-1019`, `-732`).
- The rest are labels too: ports, PG process and transaction ids, and truncated fixture UUIDs.
- DOOR-ACT0-c:176 is a generic `cd /private/tmp`.
- I found none of these: a name beyond the register, the founder's voice quoted, a private-body excerpt, hold-close content, a private capture coordinate, or a credential. The two doors' author identity at DOOR-ACT0-a:107 and DOOR-ACT0-c:113 is named only as a class.

**Per file:**

| copy | sha256 (first 16) | verdict |
|---|---|---|
| M-ACT0-1-e1e4-baseline-report.redacted.md | `c4d2d16dd050413f` | may land |
| DOOR-ACT0-a-ordinary.redacted.md | `431748173b62e68f` | may land |
| DOOR-ACT0-b-race-privilege.redacted.md | `bb9af206c69340e7` | may land |
| DOOR-ACT0-c-cure-ordinary.redacted.md | `39ee61b8c1670010` | may land |
| M-ACT0-2-product-report.redacted.md | `4d9cb1876d4873cf` | not under `exchange/` as frozen (B1) |
| M-ACT0-2-cure-report.redacted.md | `86172bc0179a0339` | not under `exchange/` as frozen (B1) |
| M-ACT0-2-prose-report.redacted.md | `31d82ca382e46bff` | not under `exchange/` as frozen (B1) |

## BLOCKING

**B1. Three copies would turn main's person-data guard red if they land under `exchange/`.**

- **Where the address is.** Each copy quotes the commit trailer `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`:
  - M-ACT0-2-product:30
  - M-ACT0-2-cure:28
  - M-ACT0-2-prose:21

  Main's `pii.non_fictional_pii` flags it as email.
- **Why it fails.** The test is `test_fictional_register.py` on main:
  - It scans every tracked file outside `_VENDOR` (:151, :356–400).
  - It exempts this address only under `evidence/`: `_COMMIT_TRAILER = {("evidence/", b"noreply@anthropic.com")}` at :221.
  - Its comment at :205–207 says the same address "at any path outside `evidence/` still fires".
- **Main has never carried it there.** `git grep -l` counts 0 files under `exchange/` with the address, and 76 under `evidence/`.
- **This is not a disclosure fault.** The address is the attribution class, and the brief admits it.
- **Two cures. I am naming them, not commissioning either:**
  - land the copies under `evidence/`, where the exemption holds; or
  - add a third disclosed substitution to these three copies (for example `<attribution address>`), recount it in each header, and re-hash.

## Advisory

- **A1. Disclosure did not refuse any of the seven.** The four that may land are not affected by B1. The redaction left a few things that are labels, not values:
  - ports 10366, 10371 and 10382 on removed containers;
  - the container id at M-ACT0-1:92;
  - PG process ids at DOOR-ACT0-b:39 and :41;
  - truncated fixture UUIDs at DOOR-ACT0-b:41 and :73.
- **A2. The copies keep their maker's and doors' revert commands with `/Users/<account>/…` operands.** Examples: product:142–147, cure:127–132, prose:57. They show where things were but do not run as written. The headers already say this is a labelled copy.

## Could not verify

- I did not run `test_fictional_register` over a tree that holds these copies. B1 rests on reading the test and on `git grep` counts, not on a red run.
- Whether an automatic push reviewer would accept these copies.

REFUSED


---
*Scan 5 appended by the orchestrating hand at 10:18 IST, 2026-10-11, from worker 4920's sixth SubagentHandback message (the re-scan of the second freeze); extracted by scratchpad/handback.py. Disclosure: the text below is the door's own; nothing added or removed.*

# Re-scan of the re-frozen R-2 payload (door 4920, scan 5)

All five files may land as frozen. I scanned all five whole and read every appended byte by eye. Clock: 2026-10-11, after 10:15 IST. I did not open `r2/clone/`.

**Hashes.** All five match `PAYLOAD-SHAS.txt`:

| file | sha256 (first 16) | bytes |
|---|---|---|
| register | `d918ffd2d54ac121` | 164933 |
| FOUNDER-BATCH | `96b0bff69729fd69` | 30764 |
| REFUSALS | `c062fa4febb180a2` | 5898 |
| STATE | `7e6baa46da18098a` | 76621 |
| redacted door copy | `3e12ea7cc27df7ef` | 19018 (unchanged; scan 3 still holds) |

**Scanner.**
- The account name appears 0 times in all four live files.
- Only two hits are new: register :135 and STATE :278. Both are the `/Users/<account>` placeholder.
- No email, PII, SECRET (other than the old false hit), vault or scratchpad-path hit appears in the appended bytes.

**Read by eye.**
- **STATE (08:27–10:15 sections):**
  - It records the wall event but names no walled file or its bytes.
  - The nested-worktree layout it describes carries no account.
  - The PR URL is the public repository's own.
- **REFUSALS, the safety-check section:** it quotes an `rm "$D/$f"` form whose operands are shell variables. No private operand.
- **REFUSALS, the door's closing section:**
  - The served-model identifiers (`claude-haiku-4-5-20251001`, `claude-opus-5`, at :31 and STATE:302) are public product labels. They come from a review the door posted on the public PR.
  - **There are no dollar figures in the frozen bytes.** Searching all four files for `$<digit>`, `USD`, `dollar`, `cost_usd` and `total_cost` finds nothing. Any dollar figures are in the full review saved in the scratchpad, which this payload does not carry.
- **Register rows 4920–4933:**
  - Class names and shas only.
  - Row 4926's "webmail domain" names a class without the value.

## BLOCKING
**None.**

## Advisory
- **A1. The item-14 addendum quotes the founder's words while his item-14 answer is still open.**
  - The batch's 10:12 addendum (in lines 154–167) quotes his section-8 clause verbatim.
  - Item 14 asks whether his words may be published, and R-3 withholds 22 such spans pending his answer.
  - This is not a disclosure class under door 4841's reading: it is not hold-close and not person-data. The addendum also says the clause is already in #324's pushed commit.
  - It is still inconsistent with option B. Either say so in the landing message, or withhold the quote until he answers. His call.
- **A2. Register row 4933 lands "in flight".** That is honest at the freeze time. The message should say so.

## Could not verify
- Whether #324's commit and its quoted clause are still readable on the remote after the close. I fetched nothing.
- The scratchpad copy of the door's full review. I did not open it, and it is not in the payload.

SAFE
