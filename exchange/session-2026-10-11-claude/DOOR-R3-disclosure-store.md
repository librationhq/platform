*Saved verbatim by the orchestrating hand from worker 4927's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:37 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR (worker 4927): disclosure review of `exchange/session-2026-10-11-claude/store/`

**Who and when.** I am worker 4927, an independent read-only disclosure door. I wrote none of the 16 files. I finished at 09:36:37 IST on 2026-10-11, read from `date`. The worktree's `git status` matched the session-start snapshot. Everything I wrote is under `scratchpad/4927/`: a copy of main's `pii.py` taken with `git show main:` and a value-free scanner. I opened no walled path, no private capture and no binding file, and I followed no vault cite.

**Method.** I read all 16 files whole, 3,257 lines in all. I applied the brief's three redactions in code and scanned what was left. I also searched main and branch C (`origin/claude/checkpoint-continuation-20260923`, the local remote-tracking ref; I fetched nothing) to see whether certain strings are already public.

## 1. Counts per file

The columns count lines that carry each class, in the raw bytes:
- **acct**: `/Users/deepankerseth`
- **scr**: the full `claude-501…/scratchpad` path
- **attr**: the attribution address
- **cont**: `spine-intake-test-pg-N` or `SPINE_TEST_WORKER`
- **walled**: a walled name
- **sess**: the trailer value `libration-phase-1-784211`
- **tmp**: `/private/tmp` outside the scratchpad
- **cap**: a private capture, binding-port or run-prefix value

| file | acct | scr | attr | cont | walled | sess | tmp | cap | verdict |
|---|---|---|---|---|---|---|---|---|---|
| DOOR-S1-definer-gate | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | may land |
| DOOR-S4-a-ordinary | 0 | 0 | 1 | 3 | 1 | 1 | 1 | 1 | cure :135 |
| DOOR-S4-a-r2-recheck | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | may land |
| DOOR-S4-b-bypass | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | may land |
| DOOR-S4-b-r2-recheck | 0 | 1 | 0 | 2 | 0 | 0 | 0 | 0 | may land |
| DOOR-S4-c-ruling123 | 1 | 1 | 0 | 2 | 0 | 0 | 0 | 0 | may land |
| INV-H-deadline-producer | 2 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | may land |
| M-S1-definer-gate-report | 8 | 0 | 1 | 0 | 0 | 2 | 0 | 0 | may land |
| M-S2-definer-witness-report | 6 | 3 | 3 | 19 | 0 | 3 | 0 | 0 | may land |
| M-S3-composition-report | 2 | 1 | 0 | 6 | 0 | 0 | 2 | 2 | cure :89, :109 |
| M-S4-gate-cures-report | 3 | 1 | 0 | 2 | 0 | 0 | 0 | 0 | may land |
| M-S4b-road-inventory | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | may land |
| M-S4c-gate-green | 3 | 1 | 0 | 5 | 0 | 0 | 0 | 0 | may land |
| M-S4d-cures-3-5-report | 3 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | may land |
| M-S4e-cure-6-report | 1 | 1 | 0 | 2 | 0 | 0 | 0 | 0 | may land |
| M-S5-native56-run-report | 3 | 0 | 0 | 1 | 0 | 0 | 0 | 3 | cure :22–30, :39, :40, :128 |
| **total** | **33** (11 files) | **12** (10) | **6** (4) | **46** | **3** | **6** | **3** | **6** | |

**Classes with no hits in any file:**
- vault path or the four area names;
- email other than the attribution address;
- phone (`pii.PHONE`);
- `toolu_`, `call_` or `local_` ids;
- `~/.codex`;
- `127.0.0.1:` or `localhost:` ports.

**Totals against door 4920.** The acct (33), scr (12), attr (6) and walled (3) totals match door 4920's sizing. My container count, 46, uses the regex defined above, not 4920's.

**What survives the redactions.** After the three redactions, every `/Users/` line reads `/Users/<account>/…`, a home-relative layout that door 4841 found already public. No line contains `deepanker` or `claude-501`. Every session UUID sat inside a scratchpad path, so none is left. The one bare UUID left is a fixture tenant at DOOR-S4-a:74 (a label).

**pii.py (`non_fictional_pii`), line by line:**
- **Raw:** the `email` class hits in 6 lines: DOOR-S4-a:140, DOOR-S4-a-r2:91, M-S1:383, and M-S2:17, :165 and :318. Every hit is the attribution address in a quoted trailer.
- **After the redactions:** `[]` in all 16 files.
- **Other pii.py patterns:** 0 phone hits, 0 `DIALLING_URI` and 0 `FICTIONAL_LOCAL_PHONE`.

**What passes.** These classes pass under the precedent (labels, generic paths, identities):
- `.../scratchpad/NNNN/` without the account (DOOR-S1:9, :258; DOOR-S4-a:7; DOOR-S4-c:10; M-S1:114, :297, :404);
- `Claude-Session: libration-phase-1-784211` (6 lines);
- container and worker labels;
- oids 19261 and 19264;
- port 10351 at M-S2:136, from the public `db_util` formula;
- `/opt/homebrew/...` interpreter paths;
- generic `/tmp` (INV-H:101, :186);
- walled names used only as names (DOOR-S4-a:7, DOOR-S4-a-r2:12, INV-H:188; INV-H:187 says walled strings were printed but carries none of them);
- sha prefixes of private bodies, which are identities, not locators (M-S5:32, :34, :37);
- custody metadata with no locator (M-S5:66–71, :94–97, :106, :124, :129). The 1005 s timing also appears in FOUNDER-BATCH:86, which door 4920 cleared.

## 2. Read by eye
- **Real names:** none. "The founder" appears only as a role (INV-H:21, :138, :144; M-S4:133; DOOR-S4-b-r2:85).
- **Quoted ruling or packet text:**
  - DOOR-S1:19 quotes the Q92 release (`"selected_option": "first"` and a scope phrase).
  - INV-H:138, :142 and :145 quote Q84 packet text.
  - DOOR-S4-b-r2:85 quotes a harness record ("The founder's release of 2026-10-11").
  - These are option or record text, not established as his own words. See A2.
- **Hold-close paraphrase:** none found. The policy discussion quotes `DEFINER-GATE-POLICY-PROPOSAL.r1.md`, whose header (relayed from DOOR-R2:82) reads "Ordinary proposal by delegated investigator". The quotes are at DOOR-S1:19–22 and :197–213, DOOR-S4-a-r2:68, M-S4d:161 and M-S4e:72. Every one is PostgreSQL privilege and definer engineering, traceable to migrations 0129 and 0116. INV-H's scope sentences cite in-repo records only (HANDOFF, C's `exchange/CODEX-*`, CAMPAIGN_CONTRACT, 3_Engineering).
- **Private-body excerpt:** M-S5:22–30 (B3). M-S5:128 also records that the maker read another agent's private `BINDING.json` and `COMMAND.txt`. M-S3:89 and DOOR-S4-a:135 excerpt each agent's own test-written capture (failure type and line). Once the path is redacted, that passes.
- **Hand's voice from a sub-agent:** none detected. The italic headers (for example :1 or :3 of each file) and the interstitials at DOOR-S1:254, M-S1:155 and :302, and M-S2:152 and :283 are in the hand's voice. I cannot establish their author from the bytes.

## 3. What may land, and what stays local
Thirteen files may land as labelled copies once the three mechanical redactions are applied: DOOR-S1, DOOR-S4-a-r2, DOOR-S4-b, DOOR-S4-b-r2, DOOR-S4-c, INV-H, M-S1, M-S2, M-S4, M-S4b, M-S4c, M-S4d and M-S4e.

Three files need the named cures first: M-S3, DOOR-S4-a and M-S5. With those cures, all 16 may land. **Nothing must stay local.** The cures are enough for M-S5. What would otherwise keep it local is :22–30 together with :39, :40 and :128. Nothing else in it is a coordinate.

What stays local regardless:
- the uncured originals;
- the private captures and bindings the reports name;
- the policy file itself (untracked in T, per door 4920's A3).

## BLOCKING

**B1. M-S3 names an observed private capture directory twice, at :89 and :109.** The class is a private capture coordinate (`/private/tmp/store-normal-capture-<value>/`). Door 4920 named :89 only; :109 carries the same value. Cure: redact both to `<private-capture>` and keep the rest of each line.

**B2. DOOR-S4-a:135 names the door's own observed private capture directory** (`/private/tmp/store-normal-capture-<value>`). Same class. Cure: redact it to `<private-capture>`.

**B3. M-S5 carries binding values and a rebuilt private invocation.**
- **:39** gives the maker's own binding port. Cure: `<binding-port>`.
- **:40** gives the maker's run prefix twice, as the value and as the container-name pattern. Cure: `<run-prefix>`.
- **:128** gives the accepted private binding's port, recovered from another agent's private body. Cure: `<binding-port>`; keep the disclosure sentence.
- **:22–30** is a code block that the maker itself calls the accepted private `COMMAND.txt` with "only the paths" changed (:32). Its operands are already placeholders (`W/…`, `<scratch>/4866/…`), and its parts are already public:
  - the Homebrew interpreter path is in 9 files on main and 293 on C;
  - `PIP_CONFIG_FILE=/dev/null` is in 1 file on main and 8 on C;
  - the dispatch literal is in 3 files on C.

  So it is not an invocation with private operands under door 4841's test. But it does reproduce another agent's private body. Cure: collapse it to one line, `<invocation withheld: reconstruction of the accepted private COMMAND.txt, sha256 9d4bbc518b7f…>`.

## Advisory

- **A1. Every cure beyond the three mechanical redactions must be counted in that copy's header.**
  - That applies to `<private-capture>`, `<binding-port>`, `<run-prefix>` and the collapsed block.
  - "Nothing else differs" must be shown the way door 4920 showed it: apply every substitution to the original, drop the header, and run `cmp` with exit 0.
- **A2. The quoted Q92 and Q84 phrases should be kept.** DOOR-S1:19 and INV-H:138, :142, :145 quote packet and release text. In-repo precedent quotes "the words of the option he selected" (CLAUDE.md, rulings 12 and 13). None of them is hold-close.
- **A3. The scratchpad substitution must swallow the hyphenated account form `-Users-<name>-`.** The `/Users/<name>` substitution does not match that form. Check that `grep -c deanker`-style counts of the account name, and of `claude-501`, are 0 in every copy.
- **A4. Two door files need pairing in the landing message.**
  - DOOR-S1 holds REFUSED (:249) and then SAFE (:400).
  - DOOR-S4-a ends REFUSED (:183); its lift is DOOR-S4-a-r2 (:114, SAFE).
  - The landing message should pair them so that REFUSED is not read as the final word.
- **A5. M-S4e:72 is a sub-agent's draft of a CHECKER_CHANGES entry**, marked "Checker that did not build it: pending". No reader should take it for a register entry.
- **A6. The policy cites will not resolve for a public reader**, because the policy file is untracked (door 4920's A3). M-S5:42 points at a literal path in C's HANDOFF without carrying it.
- **A7. Main's person-data guard was not run.** After the attribution redaction, pii.py returns `[]` everywhere, so main's `test_fictional_register` email trigger should not fire. I did not run it over a tree that holds these copies.

## Could not verify

- What the capture names, ports and run prefix resolve to on this machine. I judged them by their form and did not open them.
- Who wrote the hand-voice headers and interstitials.
- Whether the quoted Q92 and Q84 phrases are the founder's own words, and whether the policy text equals his Q92 R2 selection.
- That nothing paraphrases vault material. The wall forbids reading the vault, so I judged by form only: no area name, no vault path, and technical content traceable to in-repo records.
- That C is on the public remote. I inferred it from the local `origin/` ref without a fetch.
- Main's `test_fictional_register` or `test_pii` over a tree holding these copies: not run.

REFUSED
