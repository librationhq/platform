# DOOR R1: are the Codex closeout records fit to publish?

**Who checked.** An independent, read-only disclosure door. I built none of the twelve files.
**When.** 2026-10-10 20:24:46 UTC / 2026-10-11 01:54:46 IST, read from `date`.
**What I read.** `main` = `a2eed0dfb42a3416b5ef437168285d245d555c81`. The symbols below:
- **T** is the brief's Codex worktree, read only through pinned commit `820f50b88075d94139db9b7fd2cdce3a1eeb57f7`.
- **C** is the brief's continuation worktree. File 12 was read from its working tree, where git shows it as untracked (`??`).
- **M** is the main checkout.
- `n:L` means payload file n (numbered as in the brief), line L.

**What I ran.** No git mutation, no fetch, and no payload script. I ran only:
- byte and hash measurements;
- git object reads;
- a scanner in my scratch directory. It imports main's `packages/spine/pii.py` (copied out with `git show main:`) and prints only file:line:CLASS, never a value.

**Every search excluded the walled paths.** No walled file was opened.

**Bottom line.** All twelve files are publishable as-is: nothing blocks. Ten advisories follow. Advisories A1–A3 list the exact lines a stricter reading of the 2026-10-04 refusal would remove, and what removing them would break.

**1. Bytes and sha256, measured**

How I measured: `git -C "$T" show "${P}:exchange/<name>" | wc -c` and `| shasum -a 256`. For file 12: `wc -c` and `shasum -a 256` on C's working-tree file.

| # | file | bytes | sha256 | against the brief |
|---|---|---|---|---|
| 1 | CODEX-CLAUDE-CLOSEOUT-2026-10-11.md | 28549 | ac70b4da6c38bb3c8529849ca35943eae4d952995c09fd6ad233772824beb714 | bytes MATCH; sha equals the pin at 5:15 |
| 2 | CODEX-CLOSEOUT-INVENTORY-2026-10-11.md | 18759 | f57a8bd82672b49335671f9c2800c9c6a8705bb2b05a42ced232a68cd207d793 | bytes MATCH; equals 1:30 and 7:15 |
| 3 | CODEX-CLOSEOUT-AUTHORITY-2026-10-11.md | 15890 | 8ac31b4be16c79307eabf9b9fe21b33826e7e5e710e7511110954ec399eb1d4d | bytes MATCH; equals 1:30 and 7:16 |
| 4 | FOUNDER-RELEASES-Q92-Q93-Q94-2026-10-11.json | 5090 | 945a60e91ebdec242893131c98f20285d6b5b038b9f99cfcac49e19aaf2a5c20 | MATCH |
| 5 | CODEX-MERGED-BRANCH-CLEANUP-INDEPENDENT-REVIEW-2026-10-11.md | 7806 | b86e3742153336c31cf19f626bf232bf2598f235aa7df1f697c0ba0bb164299d | MATCH |
| 6 | CODEX-MERGED-BRANCH-CLEANUP-2026-10-11.md | 15775 | 50e2159c7ac9f3bb902e0ee4b9eb69cf00f353cb811598cd272951555e766b07 | MATCH |
| 7 | CODEX-CLOSEOUT-INDEPENDENT-REVIEW-2026-10-11.md | 7768 | 15232cfaf03e9dbd4664179ee841b796f47ed017b7089db8aa00674d489f1b77 | measured; the brief gave no expectation |
| 8 | CODEX-CLOSEOUT-REMOTE-REFS-2026-10-11.json | 3364 | 37aa45a6da61fd311707f4f5f117beb408621787a523f42aa8e6a218472da8ab | MATCH |
| 9 | CLAUDE-CODE-STARTUP-2026-10-11.md | 8991 | 5dadfe2f32c8ee0856c352aa5dec0cbbf95a8ad4ca06d8831f492d3e473ca7e8 | MATCH |
| 10 | QUESTIONS-Q93-LED-INTEGRATION-LIFECYCLE-2026-10-10.json | 86669 | 8fc8b0130bed3c220b5b583933fa59b0e46a96745a7b11455a1432d0ebb536ee | MATCH |
| 11 | QUESTIONS-Q94-QG-SUPPLIER-LOCATOR-RECOVERY-2026-10-10.r3.json | 12467 | bef08f11dbdaefb90f120d2fb2c8442584b7a6e5d2367059bb526aed5b00b078 | MATCH |
| 12 | QUESTIONS-Q92-STORE-DEFINER-POLICY-LIFECYCLE-R2-2026-10-10.json | 6588 | 106ecbdce3a3866f843d18fe189b8eddabd8f2c267a1499a6b3857b5ac80e14b | MATCH |

**Cross-pins that also hold:**
- The prefixes the reviews name are exact. File 1's first 23315 bytes hash to `93560da3…` (7:13); its first 25531 bytes hash to `117b44d9…` (7:47); file 9's first 7213 bytes hash to `4e7a48f9…` (7:14). All three MATCH, and each prefix ends on a newline.
- File 4 binds the three packets by bytes and sha (4:34–35, 4:55–56, 4:77–78). Those equal what I measured for files 12, 10 and 11.
- The labels in file 4 match each packet's first option: 4:30 = 12:7; 4:73 = 11:9; 4:50 = Q93's `options[0].label` plus " (Recommended)".
- None of the twelve paths exists on main: `git ls-tree main exchange/<name>` prints nothing for each.

**2. The law I applied, and how I read it**

**The refusal.** The 2026-10-04 refusal is at C `exchange/session-prepared-2026-09-25/investigations/CODEX-CONTINUATION-BACKUP-REFUSAL-2026-10-04.md`:10. It refused a push because the checkpoint "contains absolute /Users and /private/tmp paths and private invocation/resource metadata", which "would disclose sensitive local data not specifically authorized for that destination".

**The founder-answered cure.** C `exchange/QUESTIONS-Q55-PUBLIC-RECORD-BACKUP-R2-2026-10-04.json` turned that refusal into a working test. Its question text says the publishable records "contain no concrete local account paths or raw private inventory", and that "No private raw evidence, D1 invocation draft, secret … is included". It also says "Prior publication is not new disclosure permission."

**What that release actually published.** I measured the commit that release pushed to the public remote, `46686004020c0b38f2a1b730406a0283583206cc` (advertised at 8:23), with `git diff 46686004^ 46686004`, counting added lines:
- 2 lines carry a `/root/<name>` actor label ("Delegated installer /root/…", "Operator `/root/…`");
- 1 key `"tool_chunk": "<6-hex>"` carries a handle;
- 0 lines match `/Users/`, `~/`, `call_<id>`, `sandbox_permissions`, `chunk_id` or `/usr/bin`.

**The test I therefore applied.**
- **A line blocks if it carries** an absolute path that names an account, an observed or recovered private capture or capsule coordinate, an executable invocation with private operands, a credential, person-data, or hold-close content.
- **A line is listed but passes if it carries** a generic operating-system path, a home-relative layout already public on main, a symbolic actor label, or an opaque handle that only means something inside one private session.
- **Where a literal reading of the refusal's words would catch a listed line,** A1–A3 say so, give the redaction set and its cost.

**3. Lines that need disclosure attention, file by file**

*Classes checked in every file:*
- absolute paths: `/Users/`, `/private/`, `/var/folders`, `/tmp/`, `/Library/`, `/home/`, `/usr/`, `/opt/`, `/etc/`;
- tilde paths, hostnames, and account words;
- UUIDs and device or inode numbers;
- tool-call, chunk and handle ids, and `/root` labels;
- secret shapes;
- pii.py's EMAIL, PHONE, DIALLING_URI and FICTIONAL_LOCAL_PHONE patterns;
- hold-close names, and the marks ⌁ and ⚑.

*The only absolute-path tokens in the whole payload are 8:12 `/usr/bin/git` and 11:7 and 11:93 `/private/t…`.* I checked with a regex for any `/`-led path token, excluding `/root` labels. Nothing names an account, and there are no UUIDs and no device or inode numbers.

*Are the `/root/<name>` strings paths or labels? They are actor labels.* Four kinds of evidence:
- (a) `ls -ld /root` on this Darwin host prints "ls: /root: No such file or directory".
- (b) The records use them as actor identities: 1:139 "accountable operator was `/root`"; 10:6–8 `"author"`, `"independent_reviewer"`, `"accountable_root": "/root"`; 11:5 `"author"`; 11:30 `"root_actor": "/root"`.
- (c) The same actors appear without the prefix. "Reviewer: instruction_output_repair_check_oct10" at 5:5 and 7:5 is the actor 1:139 writes as `/root/instruction_output_repair_check_oct10`. "Author: instruction_completion_path_oct10" at 2:3 is likewise named at 1:139.
- (d) Precedent: the released Q55 backup already published this class.

Every other `/root` substring in the payload is prose of the form "independent/root" or "different/root" (for example 1:96, 1:149, 3:45, 4:63, 6:67, 11:7). Those are not labels.

**File 1 (closeout): SAFE.**
- 1:19 "on the original machine" mentions a machine but names none.
- 1:23 is a worktree directory name (`claude-continuation-20260923`) with no path. 1:24 "Managed `ed40` worktree" is a Codex worktree id; the same token appears on main in 23 files. Both are labels.
- 1:25 "root check `d0fb02`" and "`a9e022`", and 1:137 "`308399` result", are handles. Labels.
- 1:98 "pinned installed Darwin CPython 3.9.6 … binary 102,352 / `<sha>`" identifies an interpreter shipped with the operating system. It does not single out this machine. Local resource metadata.
- 1:123 "Old writers <three five-digit process ids>" are local process ids. They only mean something on that host while those processes live. Labels.
- 1:139 carries six `/root…` actor labels.
- 1:147 "final form `call_<32-hex>`, items0/1/2" is a tool-call id. Label (see A4).
- 1:100 names "Original private parent P" as a symbol only, with no value.
- 1:69 "No private vault/transcript recovery" is a restriction, not hold-close content.

**File 2 (inventory): SAFE.**
- 2:7 states its own convention: "Paths prefixed with these symbols retain exact repository-relative references without account or private-capture coordinates."
- 2:76 "actual return a9e022/exit0" and 2:78 "status932218" are handles.
- 2:52 and 2:70 carry abbreviations of public commits (`466860`, `c175`, `d622`, …).
- No paths, hosts, accounts or person-data.

**File 3 (authority): SAFE.**
- No paths and no handles. "root" appears only as prose.
- 3:15 and 3:41 name "P/PDEV/PINO" as symbols, with no values.
- 3:27 names only the error class "(FileNotFoundError)".
- 3:3 says "No runtime, private resources, … vault or transcript inspection occurred", a restriction.

**File 4 (founder releases): SAFE.**
- 4:13, 4:26, 4:46 and 4:69 carry `"tool_call_id": "call_<32-hex>"`. This is a label: it anchors where the founder's answer sits in the private session record (A4).
- 4:8–11 are symbolic roots.
- 4:89 reads "Ordinary local record only; different checker and accountable root review precede any commit." That states a status and a precondition. It does not forbid publication, and the precondition is met: file 5 accepts `945a60e9…` (5:3, 5:13), and T commit `820f50b` carries the file.

**File 5 (cleanup independent review): SAFE.**
- Handles: 5:9, 5:37, 5:39, 5:41, 5:43, 5:49, 5:55.
- 5:29–31 name the deleted local branches `claude/new-session-<6-hex>` and `claude/libration-platform-continuation-<6-hex>`. Labels.
- 5:18 is a disclaimer (A5).
- No paths.

**File 6 (cleanup receipt): SAFE.**
- Handles: 6:57, 6:75, 6:79, 6:81, 6:105, 6:116, 6:122, 6:134–136, 6:142.
- 6:108–109 quote a git config section: "branch.codex/l12-authority-a1-20261003.remote=origin" and ".merge=refs/heads/…". These are repository config keys with no URL, path or credential.
- 6:51 says "No machine or account coordinates or raw private evidence are included."

**File 7 (closeout independent review): SAFE.**
- 7:9 "the existing ed40 checkout" is a label.
- Handles: 7:23, 7:33, 7:35, 7:47.
- 7:19 and 7:27 are disclaimers (A5).
- No paths.

**File 8 (remote-refs receipt): SAFE, see A1.**
- 8:10 `"origin": "https://github.com/…"` is the public repository's own URL. Main's START_HERE.md carries the same clone URL.
- 8:12 `"cmd": "/usr/bin/git …"` is an absolute path to a system binary. It names no account and nothing private.
- 8:13 `"workdir_role": "T"` and 8:17 show that the private workdir operand was replaced by a symbol.
- 8:14 `"sandbox_permissions"`, 8:15 `"max_output_tokens"`, 8:19 `"chunk_id"`, 8:20 `"wall_time_seconds"` and 8:22 `"original_token_count"` are harness invocation and resource metadata. None carries a private operand.
- 8:23 `"output"` is the raw ls-remote return. Its sixteen refs are ones the public remote advertises to anyone.

**File 9 (startup prompt): SAFE, see A2.**
- 9:11 carries two home-relative paths, "`~/Work/.…`" and "`~/.codex/…`". Neither names an account.
- The same layout strings are already published on main. Files on main containing `.libration-platform-worktrees`: 206. Containing `.codex/worktrees`: 94. Containing `~/Work`: 296.
- 9:3 and 9:7 speak in the founder's first person (A2).
- No handles and no person-data.

**File 10 (Q93): SAFE.**
- 10:6, 10:7, 10:8 and 10:1537 are `/root` labels.
- 10:31 "independentba2997" and 10:41 "refusal9a2627" are handles.
- Lines 993–1294 hold the `held_inventory`: 49 rows that name repository paths with their mode and git blob id. 33 rows are under `sheets/`, 4 under `exchange/founder-lane/` and 5 under `exchange/sealed-lane/`. The record says what it holds: `"inventory_kind": "Git tree metadata only; no held blob read or hash"`.
  - I compared all 49 (path, mode, blob) triples with `git ls-tree -r main`: 49 match, 0 mismatch, 0 absent.
  - So this is naming only. It adds nothing beyond main's public tree and contains no content.
- 10:1317 lists the local fixture container names and ports, which are fictional test fixtures. The container names already appear in records on main.
- 10:1313 and 10:1373–1375 give historical toolchain versions, ARM64, and a public image digest. None identifies a machine.
- Scanner "hold-close" hits at 10:1321, 10:1329, 10:1388 and 10:1389 are restriction words ("Private/vault/transcript/secret"), not content.

**File 11 (Q94 r3): SAFE, see A3.**
- 11:7 and 11:93 carry `/private/t…`, the bare system temporary directory. It contains no account, capsule name, inode, or recovered coordinate, and it is the scope term of the exception the founder selected (4:73).
- 11:31–33 name the planned private custody directory and file. The parent is given only as a role.
- 11:94 is a prefix filter. 11:96 excludes "the new locator-output capsule" from the inputs.
- 11:5 and 11:30 are labels. 11:85–86 are handles.
- 11:7 and 11:36 "No remote publication." refer to the discovery's outputs and its later receipt, not to this packet.

**File 12 (Q92 R2): SAFE.**
- 12:38 `"chunk_id"` and 12:27 are handles.
- 12:39–40 are an exit code and a traceback excerpt naming `<stdin>` and a bare relative filename. It is a raw return excerpt with no path, account or private data.
- 12:25 is a commit:path:line span within the repository.
- 12:29 "T proposal/review are presently local-only, not claimed remotely recoverable." describes two other files.

**Person-data, all twelve files.**
- pii.py's EMAIL, PHONE, DIALLING_URI and FICTIONAL_LOCAL_PHONE patterns, taken from main and applied line by line: **0 hits in every file.**
- No attribution address appears. None is needed: the one exempt address is exempt only under `evidence/`, and these files land under `exchange/`.
- Names have no machine check (pii.py: "NOT CHECKED … names"). I read files 1–9, 11 and 12 whole, and every prose string and key of file 10, and found no real person's name.
- The named entities are tools and models (Claude, Codex, Fable, Opus, Astra, Sol) and an unnamed "founder". "Astra" is a model name: main's `evidence/doors/approved-reassess-identity-2026-09-30/DOOR-4645.md` reads "GPT-6 Astra high".

**Hold-close.**
- No passage quotes or paraphrases `2_Internal`, `5_Axis`, `2_Business` or `3_Data_Governance`.
- The scope summaries trace to sources inside the repository: GROUNDWORK §6 (3:7), MERGED_FLOORS_PROPOSAL and CAPABILITY_LEDGER (3:9), and C's settlement records (1:51–55, 3:23–25).
- The marks ⌁ and ⚑ appear in no file.

**Held ancestry and raw private evidence.** All twelve are ordinary records:
- closeout and navigation (1, 9);
- inventory (2);
- authority reconciliation (3);
- settlement release (4);
- cleanup receipt (6);
- reviews (5, 7);
- question packets (10, 11, 12);
- one bounded projection receipt (8).

None is a capture, a private request or return body, a capsule, or an inverse with held coordinates. File 8 is a projection whose private operand was replaced by a symbol; 12:40 is a two-line error excerpt. They travel as files, not as C's ancestry (A6).

**Does any record forbid its own publication?** None. The nearest sentences, quoted:
- 4:89 "Ordinary local record only; …";
- 5:18 "This supports ordinary local preservation, not a universal secret-free or publication release.";
- 7:19 "this is local disclosure suitability, not a universal secret-free or publication ruling.";
- 7:27 "Its bounded post-copy disclosure screen must not be represented as a prior screen or general publication clearance." (about NEXT-BODY);
- 11:7 and 11:36 "No remote publication." (about the discovery's outputs);
- 12:29 (status of other files);
- 3:17 "Local preservation is not publication."

**THE_HANDOFF §2 walls and §4.7 records-door checks on main.**
- No sealed path is touched. These are twelve new `exchange/` files.
- No ⌁ or ⚑ appears.
- `sheets/` and the two lane paths are named in file 10 but never touched.
- Nothing in the file bytes would make §4.7 items 2 or 5 refuse, provided the landed bytes equal the shas in §1.
- Items 1, 3, 4, 6, 7 and 8 depend on a pull request that does not exist yet.

**Verdict per file**

| # | file | verdict |
|---|---|---|
| 1 | CODEX-CLAUDE-CLOSEOUT | SAFE |
| 2 | CODEX-CLOSEOUT-INVENTORY | SAFE |
| 3 | CODEX-CLOSEOUT-AUTHORITY | SAFE |
| 4 | FOUNDER-RELEASES-Q92-Q93-Q94 | SAFE |
| 5 | CODEX-MERGED-BRANCH-CLEANUP-INDEPENDENT-REVIEW | SAFE |
| 6 | CODEX-MERGED-BRANCH-CLEANUP | SAFE |
| 7 | CODEX-CLOSEOUT-INDEPENDENT-REVIEW | SAFE |
| 8 | CODEX-CLOSEOUT-REMOTE-REFS | SAFE (A1 gives the strict-reading redaction set) |
| 9 | CLAUDE-CODE-STARTUP | SAFE (A2 gives the strict-reading redaction set) |
| 10 | QUESTIONS-Q93 | SAFE |
| 11 | QUESTIONS-Q94 r3 | SAFE (A3: do not redact) |
| 12 | QUESTIONS-Q92 R2 | SAFE |

The four decision-bearing records (1, 3, 4, 10) are publishable as-is.

## BLOCKING

**None.**

## Advisory

- **A1. File 8 is the payload's one invocation record, so a literal reading of "invocation/resource metadata" would catch it.** It carries no private operand, and its returned content is public (8:23), so it passes the test in §2.
  - Strict-reading redaction set: 8:12 (`/usr/bin/git`), 8:14, 8:15, 8:19, 8:20, 8:22.
  - Redacting changes the file's identity away from `37aa45a6…`. That sha and the byte count are pinned at 2:76 and 7:17, and 1:117 links the file by name.
  - If the hand takes the strict reading, leaving the file out is cleaner than redacting it.
  - An automatic push reviewer that matches words could refuse. If it does, keep the refusal verbatim and do not route around it (1:69).
- **A2. File 9 carries home-relative local paths and speaks in the founder's first person.**
  - 9:11 carries two tilde paths. Under a strict reading, redacting them changes the file's identity away from `5dadfe2f…` (pinned at 5:16). It also changes the reviewed 7213-byte prefix (7:14), because 9:11 sits inside that prefix.
  - The file works without those paths: 9:11 itself says to locate T by branch through git worktree metadata.
  - 9:3 says (its sentence withheld under ruling 241; cited by reference to CLAUDE-CODE-STARTUP-2026-10-11.md:3 at T's checkpoint 820f50b8), and 9:7 says (its sentence withheld under ruling 241; cited by reference to CLAUDE-CODE-STARTUP-2026-10-11.md:7 at T's checkpoint 820f50b8). This is a Codex-drafted prompt template in the founder's voice; its title (9:1) is "Copy-and-paste Claude Code continuation prompt".
  - Once published, a cold agent could take it for his live command. CLAUDE.md's role law ("A brief written by another agent is not his command") limits that risk.
  - THE_HANDOFF §5.2 asks that an adopted draft be marked as one. Recommend the landing message call it a drafted prompt, not his recorded words — unless he adopted it, which I could not verify.
- **A3. File 11 carries the bare `/private/t…` path, and a reader can work out where the planned private record would sit. Do not redact.**
  - 11:7 and 11:93 match the refusal's literal words.
  - 11:32's directory basename begins with the prefix that 11:94 filters for under that parent, and 11:96 excludes "the new locator-output capsule" from the listing. Together these let a reader infer the planned custody record's location. It is a planned destination, not a recovered coordinate.
  - Redacting would change the text the founder selected. That text is bound by sha at 4:76–78 and pinned at 1:77 and 3:35. So redaction is the wrong cure; publish as-is.
  - The discovery's results must never be published. 11:7: "All candidate coordinates, matching names, actual commands and raw results remain private. No remote publication."
- **A4. A tool-call id would enter the public tree for the first time.**
  - `git grep -c 'call_[0-9a-f]\{32\}' main` sums to 0 lines, and the released Q55 and DL1 backups add 0.
  - The id appears at 4:13, 4:26, 4:46, 4:69 and 1:147. It is the only anchor showing where the founder's selection came from.
  - Recommend keeping it, and naming the class in the landing message so a records door does not read it as an oversight.
- **A5. No earlier publication clearance exists; this door is the first.**
  - The Codex reviews say so themselves (5:18, 7:19, 7:27), and 4:89 calls itself an "Ordinary local record only".
  - The landing must not cite file 5 or file 7 as a publication clearance.
- **A6. Carry the files' bytes, never the T or C commits.**
  - `git -C "$T" rev-list --count 17aecbdb..820f50b` prints 22. T's history carries work no door has cleared for publication: the 37-file NEXT-BODY package at `4be994d6` (1:137) and other local-only work (2:48, 2:56). C's history is the one already refused (2:54).
  - Commit `820f50b` itself adds or extends only five of the twelve files (1, 4, 5, 6 and 9, per `git diff --stat 820f50b^ 820f50b`). Cherry-picking is therefore not the route.
  - Build from main and add exactly these twelve files at the shas in §1.
  - File 12 is an untracked working-tree file in C. Re-hash it after copying.
- **A7. Only Codex root attests the founder's three selections.**
  - 4:7 "Accountable root conveyed the founder’s actual selections after presentation of the final three-item form." 4:5 says the arrival time is unknown.
  - If the landing declares `Landing-Basis: founder …`, §4.7 item 8 needs his own review, comment or dated ruling. I could retrieve none.
- **A8. The public restore point stays partial, as the records themselves say.**
  - Six distinct link targets are not in the payload: one at 1:13, and the rest at 2:30, 2:34 and 2:35 (NEXT-FOUR is linked from both files). All resolve to T-local directories that are absent from main: `git ls-tree main exchange/<dir>/` prints 0 entries for each of the three directories.
  - 1:119 and 2:56 already state that recent T/C work and raw evidence cannot be recovered from the remote.
  - This is not a disclosure issue. It is what a stranger's clone should expect.
- **A9. A mechanical grep of the diff for walled names will hit file 10.**
  - The 49 `held_inventory` rows (10:993–1294) name `sheets/` and the two lane paths, with blob ids.
  - All 49 equal main's public tree metadata. §2.2 permits naming; §4.7 item 5 is about touching.
  - Expect the hit, and cite this measurement when it comes.
- **A10. In two files, superseded "pending" text comes before the text that supersedes it.**
  - 1:73–79 and 9:25 still say Q92–Q94 are unanswered. Appended sections supersede them at 1:147, 1:153 and 9:45.
  - That is append-only by design; this is a style note only.

## Could not verify

- **Whether the founder actually chose the three first options.** The only evidence is Codex root's account (4:7) and the reviewer's join (5:55). The session record behind the call id is private, and I did not read it.
- **What "private invocation/resource metadata" meant in the original refused delta.** I did not open its eight excluded files. My reading rests on the refusal text and on the Q55 R2 packet.
- **Whether an automatic push reviewer would accept files 8, 9 and 11.** A classifier's judgement cannot be read from the bytes. I report only the literal matches.
- **What any handle or call id points to.** They resolve only inside the private session record. I judged them labels from their form and how the records use them.
- **The pull request's own facts.** Its shape, message, declared basis, capture and model line (§4.7 items 1, 3, 4, 6, 7 and 8) cannot be checked until it exists.
- **Names in file 10's repetitive structured rows.** I read every prose string and key of file 10 myself. Its hash, mode and path rows I checked with the scanner and the 49-row tree comparison rather than by eye.
- **Whether file 12's bytes stay as measured until they are copied.** It is an untracked working-tree file, measured on 2026-10-11 at about 01:43 IST.
- **Two slips of my own, neither of which wrote anything.** One read-only grep ran after a `cd` into my scratch payload directory. One `echo ======` failed under zsh.

SAFE

*Frozen-copy note (2026-10-11 16:55 IST, from `date`). This is the labelled copy of door 4841's report made for R-1's third landing; 2 replacements were made, all within line 235, under ruling 241: the two sentences of the drafted startup prompt in the founder's voice that the door quoted from that prompt's lines 3 and 7, which carry the three phrases door 4960's span list names, are each replaced by a citation of the line they come from; every line keeps its number, and the prompt's title on the same line is kept. The original stays local and unedited; the original's sha256 is 774eca94a13c40cb9d8b1c64941559ce31003b4127e6ccfcfbf0714e7149756c (24405 bytes).*
