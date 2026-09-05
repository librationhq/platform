# BANNER DOOR — the handoff landing (three files into exchange/ + one banner)

Read-only door. Maker ≠ checker: this door wrote none of the texts under examination.
Repo `/Users/deepankerseth/Work/Libration AI Platform`, main, HEAD verified:

    $ git rev-parse HEAD          -> e5291be2f61a598a54c6159fd386bf4ec82fdd12
    $ git branch --show-current   -> main
    $ git status --porcelain      -> (empty)

Under the door: `W/banner-handoff.txt`, `W/land-msg-handoff.txt`.
Landing described: `W/free-tree-window-handoff.sh` (read, not run).

VERDICT (round 1): **BANNER REFUSED** — 5 refuted (F1-F5); 9 lesser.
VERDICT (round 2, after the cures): **BANNER REFUSED** — banner text clean, all five cured; 2 blocking defects remain in the LAND MESSAGE (B2 thirteen members under a headline of twelve; B1 a 130-char line), 1 lesser (B3 stray paren) + 2 lesser document findings (M1, M2). See RE-DOOR at the end of this file.
VERDICT (round 3, FINAL): **BANNER SAFE** — B1, B2, B3, M1 and M2 all cured and re-verified; banner byte-identical to round 2; one non-blocking note (the lost "externally sandboxed" clause). See RE-DOOR round 3 at the end.

---
## 1 · THE AGENTS.md PARAGRAPH

Banner sentence under examination:

> `AGENTS.md` is this repository's Codex-side door, it is sealed against every
> agent's hand, and Codex loads it whole and automatically on every invocation
> (8,042 bytes, under the 32 KiB project-doc cap; there is no CLI flag that
> passes an instructions file, and a file merely named in a prompt is read only
> if the model chooses to open it — so no document we could write at the
> repository root can outrank it).

| clause | ruling | proof |
|---|---|---|
| "this repository's Codex-side door" | VERIFIED | `AGENTS.md:1` — `# AGENTS.md — the Codex-side door to the Libration AI Platform repo`; line 2 "this file is the foreign mind's door" |
| "sealed against every agent's hand" | VERIFIED | LAW 3: "The root canon (README, GROUNDWORK, … CLAUDE.md — **and this file**) is not yours to edit". `AGENTS.md` seals itself by name. |
| "8,042 bytes" | VERIFIED | `wc -c AGENTS.md` → `8042`. Tree is clean at `e5291be`, so this is the committed byte count (`git ls-files -s AGENTS.md` → blob `e2bef04`). CODEX_FACTS C8 independently states "8042 bytes, 139 lines". |
| "under the 32 KiB project-doc cap" | VERIFIED | CODEX_FACTS C6: "combined size capped by **`project_doc_max_bytes`, 32 KiB default**"; key confirmed present in the 0.145.0 binary (`strings … \| grep project_doc`). 8042 < 32768. |
| "loads it whole and automatically on every invocation" | VERIFIED (cited, not re-run) | CODEX_FACTS C8: "8042 < 32768, so **it loads whole, automatically, on every Codex invocation in that repo, with nothing done by us.**" Source cited by C6 is `learn.chatgpt.com/docs/agent-configuration/agents-md`, fetched 2026-09-05. This door did not re-fetch the page; the banner's claim matches the survey exactly. |
| "no CLI flag that passes an instructions file" | VERIFIED | CODEX_FACTS C7: "There is **no CLI flag that passes an instructions file**". Cross-checked against `CODEX_HELP_VERBATIM.txt`: no `--instructions`/`--system-prompt`-style option appears in any subcommand block. |
| "a file merely named in a prompt is read only if the model chooses to open it" | VERIFIED | CODEX_FACTS C7, near-verbatim: "a file named in the prompt is read only if the model chooses to open it, so it does **not** take precedence over AGENTS.md." |
| "no document we could write at the repository root can outrank it" | VERIFIED | CODEX_FACTS C8 closing: "a handoff at the repo root cannot outrank it". Mechanism given in C6: project docs concatenate root-down and "Files closer to your current directory override earlier guidance" — a root-level peer cannot sit deeper than the root `AGENTS.md`. |
| "Its LAWS say a foreign-lineage tool is report-only on canon and writes only under `exchange/`" | VERIFIED | `AGENTS.md` LAW 3: "**Report-only on canon.** … Write ONLY under `exchange/` (create it)." The LAWS header reads "bind every agent in this repo, every session", and the file's own preamble scopes it as "the foreign mind's door". Banner does not put this in quotation marks. |
| "its INITIATE section ends STOP, the founder commands every task manually" | VERIFIED | `AGENTS.md` INITIATE step 4: "**then STOP. The founder commands every task manually. Do not begin work on your own.**" |
| "the mechanism `AGENTS.md` itself names when it says its retired mandate re-arms only on a fresh written founder charter" | VERIFIED | `AGENTS.md`, THE EXCHANGE section: "Neither "handoff" nor any other prior trigger fires it again — **it re-arms only on a fresh written founder charter.**" |

### The D-074 quotations, word for word

`CLAUDE.md:9-16` reads:

> **Which law-role you hold** (the threshold pass found this undefined; defined
> 2026-07-30, D-074): a session working under the founder's direct, in-session
> command is **the accountable hand** — it may edit canon under his word, every
> edit disclosed in a work manifest. Any DELEGATED or spawned agent, any session
> without his live command, and any foreign-lineage tool is **report-only under
> THE LAWS** (`AGENTS.md`): canon is not yours to edit; write under `exchange/`
> and report. When in doubt, you are report-only — stop and ask.

- "a session under his direct in-session command is the accountable hand and may edit canon under his word" — VERIFIED as paraphrase (unquoted); source says "a session working under the founder's direct, in-session command is **the accountable hand** — it may edit canon under his word".
- "any foreign-lineage tool is report-only" — VERIFIED; source: "any foreign-lineage tool is **report-only under THE LAWS**".
- The one italicised span, *when in doubt, you are report-only — stop and ask* — VERIFIED VERBATIM against `CLAUDE.md` ("When in doubt, you are report-only — stop and ask.") modulo the sentence-initial capital, which the banner lowercases to run it into its own sentence. Words, em-dash and order are identical. Not blocking.
- "in the same breath" — VERIFIED: both halves are inside the single D-074 paragraph, `CLAUDE.md:9-16`.

### Did the hand disclaim resolving it?

VERIFIED, twice and explicitly:
- banner: "**THE CONFLICT THE HANDOFF HAD TO RESOLVE, and it is the founder's, not the hand's:**" and "The hand did not resolve it: it put the collision to the founder with three options and their consequences, and **he ruled that the Codex session is the accountable hand by his charter in the boot command**".
- The charter itself (`W/CODEX_BOOT.md`) is written in the founder's first person and carries the grant: "You are THE ACCOUNTABLE HAND of that campaign, under my direct command, as decision D-074 in CLAUDE.md defines that role… It overrides one thing and one thing only in AGENTS.md, which you have already loaded: its LAW 3".
- "The charter grants exactly one thing — the accountable-hand role" — VERIFIED against `CODEX_BOOT.md`: "It overrides one thing and one thing only in AGENTS.md… Every other law in AGENTS.md binds you unchanged". `THE_HANDOFF.md` §0.1 carries the same (checked below).

**§1 VERDICT: every clause verified. No refutation.**

---
## 3 · THE EXAMINATION PARAGRAPH — EVERY NUMBER

### How I counted the two exams

**Definition (run 1):** one answered question = one line matching `^CONFIDENCE:`
in `W/doors/cold-exam-run1.md`. Its class is the first word after the colon.
A bare `grep -c -i CONFIDENCE` returns 23 and is **wrong** — line 389 is prose
("a ranked first and second recommendation with a confidence"), not an answer
marker. Anchoring at line start removes it.

    $ grep -c "^CONFIDENCE:" cold-exam-run1.md          -> 22
    $ grep -c "^CONFIDENCE: certain" cold-exam-run1.md   -> 16
    $ grep -c "^CONFIDENCE: hedged"  cold-exam-run1.md   -> 6

The enumeration corroborates: S1–5, R1–6, C1–5, J1–6 = 22.

**Definition (run 2):** run 2 writes the marker inline and backticked, so the
anchor is the substring `CONFIDENCE:` (a line-start grep returns 0 here — the
two files are not in the same format, and one definition applied to both would
have produced a false zero).

    $ grep -c "CONFIDENCE:" cold-exam-run2.md            -> 27
    $ grep -o "CONFIDENCE: certain" … | wc -l            -> 24
    $ grep -o "CONFIDENCE: hedged"  … | wc -l            -> 3

The enumeration corroborates: run 2's own note names "S1–5, R1–6, C1–5, J1–6,
N1–5" = 27.

### The claims, one at a time

| banner claim | ruling | proof |
|---|---|---|
| first agent "answered 22 of its 22 questions" | VERIFIED | 22 `^CONFIDENCE:` lines; 22 enumerated question ids |
| "16 certain and 6 hedged" | VERIFIED | 16 + 6 = 22, counts above. Run 1's own PART THREE A table lists exactly six hedged rows (S1, S2, S5, R2, R6, C4). |
| **"twice writing NOT ANSWERABLE"** | **REFUTED** | see below |
| "found seven claims wrong" | VERIFIED | run 1 PART THREE B is a numbered list of exactly 7 items |
| the 4 + 1 + 1 + 1 split of those seven | VERIFIED as arithmetic; one label loose (lesser) | see below |
| "41 in the whole ledger, 29 under `## Now`" | VERIFIED | my own count, definition stated below |
| second agent "answered 27 of 27 with 24 certain, 3 hedged" | VERIFIED | counts above; 24 + 3 = 27 |
| "and none unanswerable" | VERIFIED | wrap-safe regex `NOT\s*ANSWERABLE\|UNANSWERABLE\|not answerable` over `cold-exam-run2.md` with all whitespace collapsed → 0 hits |
| "ran the checker and its selftest" | VERIFIED | `cold-exam-run2.md` §9.2b, heading "The checker — both runs" |
| "found five more" | VERIFIED | run 2 PART THREE B = B1…B5, exactly five |
| the worker-id finding, incl. `docker rm -f -v` | VERIFIED | run 2 B1, quoted below |
| "97 is 14 + 2 + 81, not 14 + 11 + 72" | VERIFIED (re-derived independently) | below |
| "a brief path" | VERIFIED | run 2 B2 |
| "a route parameter spelled `{assignment_id}` where the document wrote `{id}`" | VERIFIED | run 2 B5; repo confirms |
| "a sheet inside the wall supersedes a readable file" | VERIFIED | run 2 B3; `sheets/A45_NOTICE_TEMPLATES_v2.md` present by name |
| "the second agent said no", and the `gh`/network reason | VERIFIED | run 2 PART THREE D |

### REFUTED — "twice writing NOT ANSWERABLE"

Wrap-safe search (whitespace collapsed, so a span broken across lines still
matches — §3.8's own law) over `W/doors/cold-exam-run1.md` for
`NOT\s*ANSWERABLE|UNANSWERABLE|not answerable` returns **two** hits, but only
**one** of them is an answer:

1. line 337, inside R2's answer — "**NOT ANSWERABLE** for the affirmative half —
   where a hand may lawfully read a live notice sentence." followed by
   `CONFIDENCE: hedged.`
2. line 862 — the PART THREE **heading** "A. Everything I marked hedged or NOT
   ANSWERABLE, and the one line that fixes it". That is a back-reference to
   hit 1, not a second answer. The table under it holds six rows, all hedged,
   and R2 is the only one whose "why" is the missing affirmative half.

The banner says the agent wrote NOT ANSWERABLE **twice**. It wrote it once as
an answer. The count appears to have been taken from raw string occurrences,
which is the same class of error the banner itself convicts §1.1 of two
sentences earlier ("a count of banners that conflated two definitions").

**Correction (one line):** *"…16 certain and 6 hedged, once writing NOT
ANSWERABLE…"* — or, if the heading is to be counted, say so: "…the string NOT
ANSWERABLE appearing twice, once as an answer and once in its own summary
heading."

**BLOCKS.** A wrong count blocks by the door's own standing rule, and this one
is a count of the examination the banner uses to certify the package.

### The 4 + 1 + 1 + 1 split of run 1's seven

Run 1 PART THREE B, mapped:

| # | run 1's finding | banner bucket |
|---|---|---|
| 1 | §7.2 — eight of twelve "what is where" paths absent (all records-landing payload) | records landing |
| 2 | §5.8 — "I finished both here" false for the records half | records landing |
| 3 | §1.2 — "in flight: Nothing" false | records landing |
| 6 | §9.3 step 3 orders reading `exchange/RULINGS_2026-09-03.md`, absent | records landing |
| 5 | §1.4 item 1 — the F-010(A) brief path does not exist | "a brief that lived only in the Claude-side archive" |
| 4 | §1.1 — "40 ⟢ banners under `## Now`" mislocates its members (40 whole file, 28 under `## Now` at the time) | "a count of banners that conflated two definitions" |
| 7 | §7.1 asserts "This file lives here"; `exchange/THE_HANDOFF.md` did not exist | "a section reference" |

The arithmetic sums (4 + 1 + 1 + 1 = 7) and every finding has a bucket. The
label **"a section reference"** for #7 is loose — #7 is a section's false claim
about the document's *own repository path*, not a mis-numbered cross-reference,
and a reader cannot reconstruct which finding it names. LESSER, does not block:
no count is wrong and no finding is invented.

### The two banner counts, re-derived at `e5291be`

**My definition:** a ⟢ banner = one line of `fix_plan.md` matching `^> \*\*⟢`
(a blockquote line opening `> **⟢`). "Under `## Now`" = strictly between the
line `## Now (top unchecked item = next pass's work)` and the next line
matching `^## ` (which is `## Cost (running — …)`).

    TOTAL banners in whole file: 41
    ## Now spans lines 17 .. 13926
    banners under ## Now: 29
    banners elsewhere:    12

Banner says "41 in the whole ledger, 29 under `## Now`". **VERIFIED**, and it is
the corrected form of the number run 1 caught (40/28 before PR #115 added one).
Independently corroborated twice: `check_handoff.py` rows "⟢ banners under
## Now: 29 (claimed 29)" and "in the whole file: 41 (claimed 41)"; and run 2's
own read-back paragraph, "29 banners under `## Now` and 41 in the file".

### Worker ids 264 / 265 / 266

    $ grep -rn 'SPINE_TEST_WORKER=26[456]' briefs/
    briefs/arc-f010a-dispatch-prompt.md:21:  export SPINE_TEST_WORKER=264
    briefs/door-f010a-prompt.md:5:          export SPINE_TEST_WORKER=265
    $ grep -rn 'SPINE_TEST_WORKER=266' .        -> (no match anywhere in W)
    $ grep -rho 'SPINE_TEST_WORKER=[0-9]*' briefs/ | sort -u
      257, 259, 260, 263, 264, 265

**VERIFIED:** 264 is spent in `W/briefs/arc-f010a-dispatch-prompt.md`, 265 in
`W/briefs/door-f010a-prompt.md`, 266 is free and is the lowest free id above the
highest spent. `check_handoff.py` carries the derivation as a row: "next free
worker id: 266 (claimed 266) — one past the highest SPINE_TEST_WORKER in any
brief under briefs/". Run 2 B1 states the same ids and the same set.

### The corpus split 97 = 14 + 2 + 81

Re-derived by this door, independently, using the campaign's own predicate
`exchange/worst-case-cases-2026-09-03/_tools/gap_table.py::countable`, loading
every `cases` object out of the twelve `wc_*.json` bundles (the twelve files are
bundles, not cases — a per-file count returns 12 and is wrong):

    N (total drafted cases):  97
    needs_his_ruling truthy:  14
    ac14_reference  truthy:    2
    overlap:                   0
    countable:                81      uncountable: 16

97 = 14 + 2 + 81. **VERIFIED.** `_tools/wc_summary.json` independently records
`"total": 97`. (Note: `_tools/gap_table.json` checked in beside it reports
N=179 — it was produced against the *landed* corpus, not this directory; do not
read it as this bundle's table.)

*Corroboration of run 2's own honesty:* my first vocab scan also returned 20
cases, for exactly the reason run 2 disclosed — the loader injects `_file`, and
the filename `wc_A_the_person_in_danger_the_vocabulary_cann.json` contains
"vocabulary". Run 2 caught and reported that error against itself.

### The route parameter

    $ grep -rn 'assignments/{.*}/acknowledge' packages/spine/api/console_api.py
    2805:@router.post("/assignments/{assignment_id}/acknowledge")
    3017:@router.post("/assignments/{assignment_id}/acknowledge-on-behalf")
    $ grep -rn 'assignments/{id}' packages/spine/   -> (no match)

**VERIFIED:** the parameter is `assignment_id`; `{id}` appears nowhere.

### The sheet

    $ git ls-files sheets/ | grep -i A45_NOTICE_TEMPLATES
    sheets/A45_NOTICE_TEMPLATES_v2.md

**VERIFIED by name only.** The file was not opened and its contents were not
read, listed or printed.

---
## 2 · THE TWO LIVE DEFECTS

### (a) `crucible/boot.sh` act 5 and `--reasoning`

Banner: "`crucible/boot.sh`'s act 5 invokes Codex with `--reasoning`, which is
not a flag on any subcommand of the installed CLI — it dies at argument parsing
before any API call, so the file's own worry about a silent fallback is wrong".

    $ grep -n -- "--reasoning" crucible/boot.sh
    764:    --reasoning "$REASONING" \

It sits inside `act_5_exec()` (line 759), in the `exec codex --model "$ENGINE"
--reasoning "$REASONING" --sandbox workspace-write --cd "$ROOT" …` invocation.
**VERIFIED.**

    $ codex exec --reasoning xhigh --help
    error: unexpected argument '--reasoning' found
      tip: a similar argument exists: '--version'
    Usage: codex exec [OPTIONS] [PROMPT]

    $ codex --reasoning xhigh --help          # the form boot.sh actually uses
    error: unexpected argument '--reasoning' found

    $ grep -c -- "--reasoning" W/CODEX_HELP_VERBATIM.txt
    0

**VERIFIED** on all three counts: the flag is rejected on `codex exec` and on
plain `codex` (the form act 5 uses), and it appears nowhere in the 512-line
verbatim help capture covering every subcommand. The error is clap's
argument-parse refusal — it precedes any network call, so nothing is spent and
nothing falls back silently. `boot.sh`'s own comment at 769-773 worries about
exactly the wrong failure: "A wrong flag that **silently falls back** to a
default sandbox or a default reasoning level would be a false green of the
worst kind". The banner's correction of that worry is right.

Only `--help` was run. No Codex session was started.

### (b) `~/.codex/prompts/handoff.md`

Both halves **VERIFIED**:

1. The prompt still holds the retired mandate. `~/.codex/prompts/handoff.md`
   (489 bytes, mtime **Jul 29 09:26**) opens: *"Execute THE STANDING MANDATE —
   THE EXCHANGE from AGENTS.md at the repository root, in full: (1) the
   independent total re-examination, (2) the directed work…"*
2. `AGENTS.md` records that mandate as answered in full — section heading
   "## THE EXCHANGE — ANSWERED IN FULL (the mandate is retired; the record
   keeps)", closing "Neither "handoff" nor any other prior trigger fires it
   again — it re-arms only on a fresh written founder charter."

**"the hand did not overwrite the founder's file and installed its own prompt
under a different name" — VERIFIED.** `handoff.md` is untouched at its Jul 29
mtime; the new prompt is `~/.codex/prompts/campaign.md` (2,503 bytes, mtime
Sep 5 12:40), and `diff` shows it is **byte-identical** to `W/CODEX_BOOT.md`,
which is what `THE_HANDOFF.md` §11 claims ("The same text is installed as a
Codex saved prompt, so `/campaign` re-issues it inside a running session").

**§2 VERDICT: both defects verified in both halves. No refutation.**

---

## 4 · THE FOUNDER'S RULING ON AUTONOMY

### The flags exist and mean what is claimed

From `W/CODEX_HELP_VERBATIM.txt`, present on `codex` and on `codex exec`:

    -s, --sandbox <SANDBOX_MODE>
        Select the sandbox policy to use when executing model-generated shell commands
        [possible values: read-only, workspace-write, danger-full-access]

    -a, --ask-for-approval <APPROVAL_POLICY>
        - never: Never ask for user approval Execution failures are immediately
          returned to the model

**VERIFIED.** `-s danger-full-access` = no filesystem/network boundary;
`-a never` = no approval prompt. Together they are "no sandbox, no approvals".

**One flag-placement check the banner does not make but which would kill the
landing if wrong:** `CODEX_FACTS` B4 records that `-a/--ask-for-approval` is
"**present on `codex` and `codex resume`, ABSENT from `codex exec`**". The §11
boot command uses plain **`codex`**, not `codex exec` — so `-a never` is legal
there. Confirmed against the help capture (the `codex exec` option block carries
`-s` but no `-a`). **The command as written parses.**

### The three texts agree with each other

| text | what it says |
|---|---|
| `THE_HANDOFF.md` §6.3 | "**RULED BY THE FOUNDER, 2026-09-05: full autonomy — no sandbox, no approvals.** His words: *"Full autonomy: no sandbox, no approvals."* The boot command in §11 carries it as `-s danger-full-access -a never`." |
| `THE_HANDOFF.md` §11 | the command, verbatim: `codex --cd "…" -m gpt-5.6-sol -c model_reasoning_effort="xhigh" -s danger-full-access -a never "$(cat "…/exchange/CODEX_BOOT.md")"`, then "`-s danger-full-access -a never` is **the founder's ruling of 2026-09-05**, in his words *"Full autonomy: no sandbox, no approvals."*" |
| `W/CODEX_BOOT.md` (the charter) | "You are running with no sandbox and no approval prompts. That is my ruling of 2026-09-05… It means the campaign's own refusals are the only boundary there is tonight" |
| the banner | "he ruled **full autonomy — no sandbox, no approvals** in those words… The boot command carries his ruling as `-s danger-full-access -a never`, and both the package and the charter say plainly what it makes true: the campaign's own refusals are now the only boundary between this work and his machine." |

**VERIFIED — all four agree**, including the consequence sentence, which §6.3
states as "There is now no boundary between this campaign and the machine
except the campaign's own refusals" and the charter states in the founder's own
voice.

### Does anything overstate what he was shown?

Banner: "having been shown that Codex's own help calls **the equivalent switch**
extremely dangerous and meant for externally sandboxed machines."

The help text belongs to `--dangerously-bypass-approvals-and-sandbox`, not to
`-s danger-full-access -a never`:

    --dangerously-bypass-approvals-and-sandbox
        Skip all confirmation prompts and execute commands without sandboxing.
        EXTREMELY DANGEROUS. Intended solely for running in environments that
        are externally sandboxed

The banner does **not** claim the help describes the flags used; it says "the
equivalent switch", and equivalence holds — "skip all confirmation prompts"
= `-a never`, "without sandboxing" = `-s danger-full-access`. §6.3 makes the
same distinction more explicitly ("the equivalent single switch"). **Not an
overstatement. VERIFIED.**

**COULD NOT VERIFY (on disk):** that he was in fact shown that sentence, and
that "Full autonomy: no sandbox, no approvals" is his verbatim wording. Neither
is recorded in any file in `W` or the repository — a full-text search of the
campaign directory returns the claim only in `THE_HANDOFF.md`, its section
draft, and the banner itself, all written by the hand. This is an in-session
exchange, and §8's own ledger warns about exactly this failure mode: *"I carried
his exact words in a banner for two days as a quotation, and a door found that
no file anywhere held them — they were said in session and never recorded."*
The banner is safer than §6.3 here: it does **not** put quotation marks around
his words, it bolds them and says "in those words". §6.3 and §11 *do* quote him.
See lesser finding L3.

**§4 VERDICT: flags and agreement verified; the founder's verbatim wording and
what he was shown cannot be verified from disk. Not blocking (see L3).**

---
## 5 · THE HAND'S SELF-ACCUSATION — "seventeen questions"

Banner: "both examination briefs said "seventeen questions" while enumerating 22
and then 27".

Neither examination brief exists as a file: `W/briefs/` holds 46 entries and
none is an exam brief; a full-text search of `W` for "seventeen" returns only
the two exam reports, `D1_EVIDENCE`, the corpus memo and three freeze-remainder
records — no brief.

- **Brief 2 — VERIFIED, verbatim.** `cold-exam-run2.md:112-115` quotes it and
  makes the same accusation independently: *"the exam's headline says "the same
  seventeen questions … plus five" — twenty-two — and then enumerates
  **twenty-seven** (S1–5, R1–6, C1–5, J1–6, N1–5). The headline does not sum to
  its enumeration."* The quoted string "seventeen questions" is verbatim inside
  that quotation. The enumeration of 27 is verified by my own count.
- **Brief 1 — COULD NOT VERIFY.** Nothing on disk carries brief 1's text. The
  only corroboration is run 1's own section heading, `cold-exam-run1.md:152`,
  "## PART TWO — THE SEVENTEEN", written while it enumerated and answered 22.
  That is the agent's word for the brief, not the brief's own words, so the
  quoted string "seventeen questions" cannot be confirmed verbatim for brief 1.

**Ruling:** the substance holds — a headline of seventeen against enumerations
of 22 and 27, and it is a self-accusation, not a claim of achievement. The
quotation marks around "seventeen questions" are verifiable for one brief of the
two. **LESSER, does not block** (L4b below). One-line cure if wanted: drop the
quotation marks — "both examination briefs headlined seventeen questions while
enumerating 22 and then 27."

Also verified in passing: "Each was given only the boot command and the file it
names" is consistent with both reports' own preambles — run 1 "Cold agent, no
history with this campaign. Read `THE_HANDOFF.md` whole…"; run 2 "Cold agent, no
history with this campaign. Given the founder's charter of 2026-09-05 and the
pre-landing copy of the boot package…". Both record read-only discipline and
that no sealed path was opened.

---

## 6 · THE PACKAGE'S OWN CLAIMS ABOUT ITSELF

### The checker, both runs (this door's own, at `e5291be`)

    $ python3 "$W/check_handoff.py"
    61 of 63 claims hold; 2 FAILED.                                    (exit 1)

    $ python3 "$W/check_handoff.py" --selftest
    60 of 63 claims hold; 3 FAILED.
    SELFTEST OK — the checker reds on a false claim.                   (exit 0)

**The only two FAILs are:**

    FAIL  §7.1 · the charter's own path        EXISTS  exchange/THE_HANDOFF.md
    FAIL  §11 · the boot command reads this    EXISTS  exchange/CODEX_BOOT.md

**CONFIRMED** — and both are created by this landing. The selftest's third FAIL
is the deliberate falsification (`tracked files: 689 (claimed 690)`), and the
checker reds on it, so the instrument can fail.

*(Note, not a finding: the checker has no row for its own landed path
`exchange/check_handoff.py`. Nothing in either text claims it does.)*

### No placeholder

    $ grep -n '__[A-Z_]*__\|TODO\|TBD\|FIXME\|XXX\|PLACEHOLDER' THE_HANDOFF.md
    (no match)

Same for `banner-handoff.txt`, `land-msg-handoff.txt` and `CODEX_BOOT.md`.
**CONFIRMED.** (§1.3's mention of `crucible/boot.sh`'s literal placeholder tip
`"<40-char sha, written at freeze>"` is a description of the repository's state,
not a blank in the document; the boot is correctly NOT STAMPED and the checker
carries a row asserting exactly that.)

### Every `§n` resolves inside the document

Method: collect every heading id (`## §n ·` and `### n.m[b]`), collect every
`§`-reference in the text, subtract.

    section ids defined: 0, 0.1–0.4, 1, 1.1–1.5 (+1.2b), 2, 2.1–2.4,
      3, 3.1–3.14, 4, 4.1–4.10 (+4.4b, 4.8b), 5, 5.1–5.8, 6, 6.1–6.5,
      7, 7.1–7.3, 8, 9, 9.1–9.5 (+9.2b), 10, 11        (12 top-level sections)
    distinct §-references: 36
    UNRESOLVED: §22  (x2)

**Both occurrences of §22 are disambiguated in the prose, on the same line:**

1. `### 2.1 The sealed set (`3_Engineering.md` §22) — the founder's hand only`
2. "These twelve paths are sealed by the founder in `3_Engineering.md` at its
   §22 executable manifest."

**CONFIRMED:** §22 is the only external reference and it names its document in
both places. Every other `§n` resolves to a heading inside `THE_HANDOFF.md`.
The count of top-level sections is **twelve** (§0…§11), which is what both texts
claim.

---

## 8 · THE WINDOW SCRIPT

`W/free-tree-window-handoff.sh`, read line by line, not run.

| required refusal | present? | line |
|---|---|---|
| refuses unless on `main` | YES | `[ "$(git branch --show-current)" = main ] \|\| { echo "REFUSE: not on main"; exit 1; }` |
| refuses unless HEAD == the sha | YES | `[ "$(git rev-parse --short HEAD)" = "$SHA" ] \|\| …` — and `: "${SHA:?SHA required}"` refuses an unset SHA outright |
| refuses unless the tree is clean | YES | `[ -z "$(git status --porcelain)" ] \|\| { echo "REFUSE: tree dirty"; …}` |
| refuses if a PR is open | YES | `[ "$(gh pr list --state open --json number -q length)" = 0 ] \|\| { echo "REFUSE: a PR is open"; …}` |
| refuses if any of the three targets already exists | YES | loop over the three `exchange/` paths, `[ ! -e "$D/$f" ] \|\| { echo "REFUSE: $f already exists"; …}` |
| refuses on an empty or missing source | YES | loop over the three `$S/` sources, `[ -s "$f" ] \|\| { echo "REFUSE: source missing or empty: $f"; …}` — `-s` catches both cases in one test |
| refuses on a leftover placeholder | YES | `grep -q '__[A-Z_]*__' … && { echo "REFUSE: placeholder left"; exit 1; }` |

**The `set -e` question, tested rather than reasoned.** `grep -q` returns 1 when
nothing matches, and the guard is the *first* command of an `&&` list under
`set -euo pipefail`. I reproduced the exact construct in a throwaway script with
two non-matching files:

    before
    AFTER — script survived the non-matching grep
    EXIT=0

**No premature exit.** (`-e` is ignored for a command in an AND-OR list other
than the last.) The guard is safe.

### The banner insertion

    anchor = "## Now (top unchecked item = next pass's work)\n\n"
    assert s.count(anchor) == 1
    assert "THE FOUNDER'S LETTER ENTERS THE BOOK" in s.split(anchor,1)[1][:400]
    b = textwrap.fill(t, width=78, initial_indent="> ", subsequent_indent="> ",
                      break_long_words=False, break_on_hyphens=False) + "\n\n"
    s.replace(anchor, anchor + b, 1)

Driven against the live `fix_plan.md` at `e5291be`:

- `s.count(anchor)` → **1**. VERIFIED.
- the 400 characters after the anchor begin
  `> **⟢ 2026-09-03 · THE FOUNDER'S LETTER ENTERS THE BOOK; THE INTERVIEW'S…`
  → the assertion holds, and the new banner therefore lands **directly under the
  `## Now` anchor and directly above the LETTER banner**, which is what the
  banner's own closing sentence promises ("The ⟢ FOUNDER'S LETTER banner below
  stands; this supersedes it as the pointer"). VERIFIED.
  *(Note for the record: that banner is dated **2026-09-03**, not 2026-09-05.
  The script keys on the title substring, not the date, so it is unaffected.)*
- I ran the same `textwrap.fill` call on `banner-handoff.txt` in a scratch
  interpreter: **116 lines, maximum width exactly 78, none over.**
  `break_long_words=False` does not overflow on any token in this banner.
  VERIFIED.
- `str.replace(..., 1)` **inserts only** — no existing byte of `fix_plan.md` is
  removed or reordered, so the file is **additions-only by construction**.
  VERIFIED.

**One weakness, non-blocking (L7).** The read-back *prints*
`git diff --numstat fix_plan.md` with the comment "(removed must be 0)" but does
not **assert** it, and the script exits 0 either way. Additions-only is
guaranteed by the `replace` above, so this is belt-not-braces, not a hole.

**Pre-conditions all hold right now:** `main`, `e5291be`, `git status
--porcelain` empty, `gh pr list --state open -q length` → `0`, all three
`exchange/` targets absent (the checker's two FAILs prove two of them; the third
is likewise absent), all three sources non-empty.

---

## 9 · CLAIMS ABOUT RUNS THAT HAVE NOT HAPPENED

This is the failure that cost PR #112, that §3.14 names by name ("Never write a
claim about a run that has not happened"), that §5.3 item 3 confesses ("THE STAMP
WILL PASS THIS STEP"), that §7.1 confesses again ("A banner door caught this very
sentence asserting that landing in the past tense while it was still ahead of
us"), and that **cold exam run 2 caught this very banner committing** — S2:
"I would ask him before landing three files into `exchange/` whose banner asserts
that a second cold agent examined the cured package — **because that banner then
makes a claim about a run (mine) that had not happened when it was written**."

**That instance is now cured by the passage of events, not by editing:** run 2
has happened and is on disk at `W/doors/cold-exam-run2.md` (50,170 bytes), and
every number the banner attributes to it is verified above.

I swept both texts for every future/perfect-tense assertion (`will`, `passes`,
`green`, `gate`, `CI`, `merged`, `landed`, `verified`, `have been`, `clean on`).
**No sentence in either text asserts the result of something not yet done.**
The near-misses, each checked and each sound:

- "ruling 11 requires those flags verified before the pass opens, **they now
  have been**" — the verification exists (`W/CODEX_FACTS.md` §E17), and I
  re-ran two of its commands myself. VERIFIED, past tense earned.
- "the cure belongs to the acts 3–5 arc because the boot is doored and **about
  to be stamped**" — correctly future and conditioned; §1.3 and the checker both
  record the boot as NOT STAMPED.
- "**NEXT, ON HIS WORD:** the stamp (ruling 2)…" — explicitly conditioned on
  him.
- "This landing carries three files into `exchange/`" — true at the moment the
  banner is readable, since banner and files enter in the same commit.
- "**Every one is cured here**" — I verified all five run-2 findings cured in
  the present `W/THE_HANDOFF.md` (§2.4 now reads 266 with its ledger; §1.4 now
  reads `briefs/arc-f010a-dispatch-prompt.md`; §1.4 item 10 now reads
  "97 = 14 + 2 + 81"; §3.11 now reads `{assignment_id}`; §2.2 now names
  `sheets/A45_NOTICE_TEMPLATES_v2.md` as a possible supersession). VERIFIED.

**§9 VERDICT: clean. No claim about an unhappened run in either text.**

---
## 7 · THE LAND MESSAGE

### Mechanics

| requirement | measured | ruling |
|---|---|---|
| subject under 120 characters | **108** — "the campaign's boot package enters the repository: the handoff to a Codex lineage, doored by two cold agents" | PASS |
| blank line after the subject | line 2 is empty | PASS |
| every body line under 120 | longest line in the file is the subject at 108; **no line ≥ 120** | PASS |
| two trailers present | `Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>` and `Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1`, the last two non-empty lines | PASS |
| trailers name Claude Opus 5 | yes — "Claude Opus 5 (1M context)" | PASS |
| no placeholder | `grep '__[A-Z_]*__\|TODO\|TBD\|FIXME\|PLACEHOLDER'` → no match | PASS |
| no curly quotes | 0 | PASS |

### Every quoted span in both texts

**Banner — exactly two, and no others** (2 straight double-quote characters in
8,526 chars; 0 curly quotes):

| span | marks | verbatim? | source |
|---|---|---|---|
| `"seventeen questions"` | double quotes | **PARTIAL** — verbatim inside run 2's own quotation of its brief (`cold-exam-run2.md:112`, "the same seventeen questions … plus five"); **not verifiable for brief 1**, whose text exists nowhere on disk | run 2's quotation of the brief |
| *when in doubt, you are report-only — stop and ask* | italics | **VERBATIM**, modulo the sentence-initial capital lowercased to run into the banner's sentence | `CLAUDE.md:15-16` |

**Two bolded spans that a reader may take for quotations, neither carrying
quotation marks:**

- **he ruled that the Codex session is the accountable hand by his charter in
  the boot command** — a third-person restatement of the ruling `THE_HANDOFF.md`
  §0.1 sets as a blockquote ("**The Codex session is the accountable hand, by my
  charter in the boot command.**"). No quotation marks, so no false quotation.
  ACCEPTABLE.
- **full autonomy — no sandbox, no approvals** *"in those words"* — see L3.

**Land message — none.** 0 double-quote characters, 0 curly quotes, 0 asterisks,
0 backticks; the six apostrophes are all possessives. **Nothing in the land
message is a paraphrase wearing quotation marks.** PASS, and it is the safer
document of the two.

### Every count matched against the banner

| land message | banner | ruling |
|---|---|---|
| "Three files enter exchange/" | three files | MATCH |
| "the boot package in twelve sections" | "twelve sections" | MATCH (12 = §0…§11, verified) |
| "Two live defects are recorded, neither cured here" | "TWO LIVE DEFECTS THE SURVEY FOUND" | MATCH |
| "found seven wrong claims" | "found seven claims wrong" | MATCH (verified: run 1 PART THREE B = 7) |
| **"was examined on seventeen questions"** | "answered 22 of its 22 questions" | **CONTRADICTION — see F3** |
| **"and five hedges"** | "16 certain and 6 hedged" | **CONTRADICTION — see F4** |
| "a second cold agent re-examined the result" | "The second… answered 27 of 27" | MATCH |
| "fix_plan.md one append-at-top banner" | one banner | MATCH (window script inserts exactly one) |

---

# VERDICT

## **BANNER REFUSED**

Five refuted claims. Three are wrong counts about the examination and the gate
record; one is a false universal about the artifact being landed; one repeats,
as fact and un-flagged, the very error the banner discloses two sentences later
as the hand's own. Under this campaign's own standing rule — a wrong count
blocks — each of the five blocks on its own.

Everything else in both texts held, and a great deal of it held exactly: the
whole `AGENTS.md` paragraph clause by clause, both D-074 quotations word for
word, both live defects in both halves, all four autonomy texts in agreement,
the banner counts 41/29, the corpus split 97 = 14 + 2 + 81, the worker ids
264/265/266, the route parameter, the sheet, the checker and its selftest, every
`§n` reference, every window-script refusal, and — the one this campaign fears
most — **no claim about a run that has not happened.**

---

## REFUTED — each blocks

### F1 · Banner: "twice writing NOT ANSWERABLE"

> "**The first** answered 22 of its 22 questions with 16 certain and 6 hedged,
> **twice writing NOT ANSWERABLE**, and found seven claims wrong…"

**Evidence.** Wrap-safe search (whitespace collapsed) of
`W/doors/cold-exam-run1.md` for `NOT\s*ANSWERABLE|UNANSWERABLE|not answerable`
returns two hits, of which **one is an answer** — line 337, inside R2:
"**NOT ANSWERABLE** for the affirmative half — where a hand may lawfully read a
live notice sentence." The other, line 862, is the PART THREE heading
"A. Everything I marked hedged or NOT ANSWERABLE, and the one line that fixes
it" — a back-reference to the first, over a table of six rows, all hedged.

**Correction:** *"…with 16 certain and 6 hedged, once writing NOT ANSWERABLE…"*

**Why it blocks.** A wrong count, taken from raw string occurrences rather than
from answers — the same conflation of two definitions the banner convicts §1.1
of in the very next clause.

### F2 · Banner: "six of thirty-seven runs"

> "…what a killed gate is (a capture with no verdict line — **six of
> thirty-seven runs**, every one a first attempt, every one clean on the retry,
> the cause still unmeasured)…"

**Evidence.** By the population definition the shipped checker itself uses and
labels **§4.4** — "land-capture-*.txt in `captures/`, excluding the named
snapshot" — there are **39**, not 37:

    land-capture-*.txt total: 40 | named snapshot: 1 | held: 39
    held captures WITH a RESULT: line : 33
    held captures with NO RESULT: line:  6
       arc2-ledger · arc3-ledger · arc5-ledger · arc5b ·
       freeze-hardening-2 · manifest-rows-3

The six kills are exactly §4.4's six. The **denominator is stale by two**: the
two newest captures, `land-capture-letter-records.txt` (11:57, RESULT: RED) and
`land-capture-letter-records-2.txt` (12:10, RESULT: GREEN), were written today,
after the figure, and both are gate runs. `THE_HANDOFF.md` §4.4 carries the same
stale figure ("six times in thirty-seven runs"), so **the landing ships a
checker that measures 39 against a section that says 37, on the same row label.**

**Correction (both places, one edit):** banner → *"six of thirty-nine runs"*;
`THE_HANDOFF.md` §4.4 → *"It has happened six times in thirty-nine runs"*.
If the hand means a narrower population than the checker's, it must define it —
"define what you count or report no number" is the charter's own line.

**Why it blocks.** A wrong count, and one the shipped instrument contradicts on
its own output.

### F3 · Land message: "examined on seventeen questions"

> "The package was doored: a cold agent with no history, given only the boot
> command, **was examined on seventeen questions** and found seven wrong claims
> and five hedges"

**Evidence.** The agent answered **22** (22 `^CONFIDENCE:` lines; enumeration
S1–5, R1–6, C1–5, J1–6). Seventeen is the number the *brief* wrongly headlined —
and the banner in the same landing discloses that as the hand's own error:
"both examination briefs said "seventeen questions" while enumerating 22 and
then 27 — the headline that does not sum to its own list, which is the defect
that closed four landings of this campaign."

**Correction:** *"…was examined on twenty-two questions and found seven wrong
claims and six hedged answers"*.

**Why it blocks.** A wrong count; and worse, the commit message — the permanent
record — repeats the error the banner beside it confesses, which is how the
error survives the disclosure.

### F4 · Land message: "and five hedges"

> "…found seven wrong claims and **five hedges**"

**Evidence.** Run 1 hedged **6** of 22 (`grep -c "^CONFIDENCE: hedged"` → 6, and
its own PART THREE A table lists six rows: S1, S2, S5, R2, R6, C4). Run 2 hedged
**3** of 27. Five is neither; it is run 2's count of *findings* (B1–B5), not
anyone's hedges.

**Correction:** *"…and six hedged answers"* (or drop the clause).

**Why it blocks.** A wrong count that also contradicts the banner it lands
beside.

### F5 · Banner: "the checker gained rows for all of it"

> "Every one is cured here, a spent-resources ledger now carries the worker ids
> with the command that re-derives them, and **the checker gained rows for all
> of it**."

**Evidence.** Of run 2's five findings, three gained checker rows and two did
not:

| finding | checker row? |
|---|---|
| B1 worker id | YES — "next free worker id: 266 (claimed 266) — one past the highest SPINE_TEST_WORKER in any brief under briefs/", plus an EXISTS row for `NEXT_FREE.md` |
| B2 brief path | YES — EXISTS rows for `briefs/arc-f010a-dispatch-prompt.md` and `briefs/door-f010a-prompt.md` |
| B4 corpus split | PARTIAL — a row for the **total** ("worst-case cases in the repo: 97"); no row for the 14 + 2 + 81 split |
| B3 the superseded sheet | **NO** — `grep -n "A45\|NOTICE_TEMPLATES" check_handoff.py` → no match |
| B5 the route parameter | **NO** — `grep -n "assignment_id\|console_api" check_handoff.py` → no match |

Both uncovered findings are mechanically checkable (one `git ls-files`, one
`grep` of a decorator), so uncheckability is not the excuse.

**Correction:** *"…and the checker gained rows for the worker id, both brief
paths and the corpus count; the route parameter and the superseded sheet are
cured in the prose only."*

**Why it blocks.** A false universal about the artifact being landed, checkable
in four seconds from the checker's own output. *Stated fairly:* "all of it" has
a charitable antecedent (the spent-resources ledger alone), on which the
sentence is true — but an ambiguity of that size in the permanent record is
itself worth the one-line cure.

---

## LESSER FINDINGS — with my ruling on each

**L1 · Land message: "twelve sections (…)" — the parenthetical is not the
twelve sections.** It lists twelve items, but §0 (READ THIS FIRST) is absent and
§1 appears twice — once as "state driven from the repository" and again as "the
docket in his ruled order". The headline number is correct (12 = §0…§11); the
gloss merely happens to be twelve long. Given §3.3 is in this very package and
four landings died on exactly this shape, cure it: name §0, or write "twelve
sections, carrying:" so the list is not read as the members.
**DOES NOT BLOCK** — the count itself is right.

**L2 · Land message: "Records only: no code".** The landing adds
`exchange/check_handoff.py`, 10,239 bytes of executable Python. No *production*
code is touched (nothing under `packages/`, no test, no sealed path), and the
banner's first sentence describes the checker prominently, so nothing is
concealed — but a reviewer reading the commit message against the diff sees a
`.py` beside the words "no code". Suggest *"no production code, no test, no
sealed path"*. **DOES NOT BLOCK.**

**L3 · The founder's words on autonomy.** The banner writes them bolded and
unquoted — "he ruled **full autonomy — no sandbox, no approvals** in those
words" — which is the safe form. But `THE_HANDOFF.md` §6.3 and §11, landing in
the same commit, put them in quotation marks as *"Full autonomy: no sandbox, no
approvals."* (colon, capital F — the banner's em-dash and lower-case therefore
differ in punctuation from the package's own quoted form), and **no file in `W`
or the repository records them**: a full-text search returns the sentence only
in the handoff, its section draft, and the banner. §5.2 and §8 of this same
package warn about precisely this — "A quotation of the founder that no record
carries is not a quotation; it is my memory wearing quotation marks" — and §8
records that a door once caught the hand doing it. Whether he was shown the
"EXTREMELY DANGEROUS" help sentence is likewise unrecorded.
**DOES NOT BLOCK the banner** (it uses no quotation marks and "the equivalent
switch" is correctly hedged). **Recommended:** either land his words as a
recorded line, or drop the quotation marks in §6.3/§11 and mark them a
paraphrase, exactly as §5.2 already does for the other one.

**L4 · Banner: "one a section reference".** In the 4 + 1 + 1 + 1 split of run
1's seven, this label lands on finding #7 — §7.1's false claim that the document
already lived in the repository. That is a section's wrong claim about a *path*,
not a mis-numbered cross-reference, and a reader cannot reconstruct which
finding is meant. The arithmetic sums and every finding has a bucket.
**DOES NOT BLOCK.**

**L4b · Banner: quotation marks around "seventeen questions".** Verbatim for
brief 2 (via run 2's own quotation of it); brief 1's text exists nowhere, so the
string cannot be confirmed verbatim for both. It is a self-accusation, not a
claim of achievement. Cure by dropping the marks: "both examination briefs
headlined seventeen questions…". **DOES NOT BLOCK.**

**L5 · Land message: "all were cured and a second cold agent re-examined the
result".** Run 1's finding #7 — `exchange/THE_HANDOFF.md` absent — was **not**
cured before run 2: run 2's own checker output shows it still FAILing, and it is
cured only by this landing. Everything within the document's control was cured.
Suggest *"all were cured or are cured by this landing, and a second cold agent
re-examined the result"*. **DOES NOT BLOCK.**

**L6 · Banner: "the boot command's sandbox blocks the network" (present
tense).** True of the command run 2 read (`-s workspace-write`); false of the
command this landing ships (`-s danger-full-access`). It sits inside a clause
reporting the agent's finding, and the founder's ruling follows immediately, so
the reading order protects it. **DOES NOT BLOCK.**

**L7 · Window script: additions-only is displayed, not asserted.** The read-back
prints `git diff --numstat fix_plan.md` with the note "(removed must be 0)" and
exits 0 either way. Additions-only is nevertheless guaranteed by construction —
the python step is a single `str.replace(anchor, anchor + b, 1)`, which inserts
and removes nothing. **DOES NOT BLOCK.**

**L8 · Window script: the placeholder grep covers only the two texts,** not the
three source files being copied into `exchange/`. `THE_HANDOFF.md`,
`CODEX_BOOT.md` and `check_handoff.py` are all placeholder-free (verified
above), so nothing is at risk today. **DOES NOT BLOCK.**

---

## WHAT THIS DOOR DID NOT DO

- Nothing was edited, staged, committed, checked out, pushed or merged. The
  repository is at `e5291be`, `git status --porcelain` empty, exactly as found.
- `scripts/land.sh` and `crucible/boot.sh --freeze` were never run.
- Nothing under `sheets/`, `exchange/founder-lane/`, any `DOSSIER`,
  `crucible/ANSWERS*` or any `.env` was opened. `sheets/A45_NOTICE_TEMPLATES_v2.md`
  was confirmed by **name only**, through `git ls-files`.
- No Codex session was started. Only `--help` was invoked, twice, both refusing
  at argument parsing.
- `W/free-tree-window-handoff.sh` was read, never executed. The `set -e` guard
  was reproduced in a throwaway script under `/tmp`, against throwaway files.
- The only files written by this door are this report and two scratch files
  under `/tmp`.

---

# OPERATIONAL FINDING — THE WINDOW WILL REFUSE RIGHT NOW

**Not a defect in either text. It blocks the landing mechanically, so it is
here.**

At the start of this door run the tree was clean:

    $ git status --porcelain     -> (empty)      [~12:45]

At the end of it, six untracked macOS metadata files exist, **all stamped
12:55**, mid-run:

    ?? .DS_Store               (10,244 B)
    ?? crucible/.DS_Store       (6,148 B)
    ?? evals/.DS_Store          (6,148 B)
    ?? exchange/.DS_Store       (8,196 B)
    ?? packages/.DS_Store       (6,148 B)
    ?? web/.DS_Store            (6,148 B)

**Nothing tracked was modified** — `git status --porcelain | grep -v '^??'` is
empty — and `git check-ignore -v .DS_Store` matches no rule, so they are not
ignored anywhere.

**Consequence.** `free-tree-window-handoff.sh` line 10 is
`[ -z "$(git status --porcelain)" ] || { echo "REFUSE: tree dirty"; exit 1; }`.
**It will refuse.** The landing cannot open its window until these six files are
gone from the working tree.

**On the cause, stated as a claim and not as a fact:** I ran no command that
writes to the repository — only `git` reads, `gh pr list`, `grep`, `sed`, `cat`,
`ls`, `wc`, `python3` file reads, and two `codex --help` invocations that
refused at argument parsing. `.DS_Store` is written by Finder-family APIs, not
by any of those. I cannot prove the negative, so I report the timestamps and
leave the cause open.

**The cure is not the campaign's to choose casually.** `.gitignore` is in the
**sealed set** (`THE_HANDOFF.md` §2.1, and `check_handoff.py:30` carries the
row) — the founder's hand only — so adding `.DS_Store` to it is a fork for him,
not a fix by the hand. Removing the six untracked files from the working tree
takes nothing of his and nothing versioned with it, and restores the clean tree
the window requires. **This door did not remove them: it is read-only and the
tree is not its to touch.**

---
---

# RE-DOOR — round 2, after the cures

Same door, same discipline, nothing taken on the coordinator's word.

## Tree state — CONFIRMED

    $ git status --porcelain     -> (empty)
    $ git rev-parse --short HEAD -> e5291be     $ git branch --show-current -> main
    $ ls .DS_Store crucible/.DS_Store evals/.DS_Store exchange/.DS_Store \
         packages/.DS_Store web/.DS_Store
      ls: .DS_Store: No such file or directory   (× 6)

All six untracked Apple Desktop Services Store binaries are gone; the tree is
clean again at `e5291be` on `main`; `.gitignore` was not touched (it remains in
the sealed set, `check_handoff.py:30`). The window's `REFUSE: tree dirty` guard
will now pass. **CONFIRMED.**

## The five blocking findings — all five CURED

**F1 — CURED.** Banner now reads "16 certain and 6 hedged, **once writing NOT
ANSWERABLE**". Matches my measurement exactly: one NOT ANSWERABLE as an answer
(`cold-exam-run1.md:337`, inside R2, closing `CONFIDENCE: hedged.`).

**F2 — CURED, and the two oracles now agree on one definition.**

- banner: "six of the **thirty-nine** gate captures this campaign still holds"
- `THE_HANDOFF.md` §4.4: "It has happened **six times across the thirty-nine
  gate captures this campaign still holds** — the population `check_handoff.py`
  counts under the label *landing captures held* — always on a landing's FIRST
  attempt…"
- the instrument: `COUNT landing captures held: 39 (claimed 39) — land-capture-*.txt in captures/, excluding the named snapshot`
- this door's own re-measurement: 40 matching files, 1 named snapshot, **39
  held**, of which **6** carry no `RESULT:` line — precisely §4.4's six.

The section now names the instrument's own label, so a reader has one
population, one definition and one number. **VERIFIED.**

**F3 — CURED.** Land message reads "was examined on **twenty-two** questions".

**F4 — CURED, and the added clause checks out.** Land message reads "found seven
wrong claims and **six hedged answers**… a second cold agent re-examined the
result on **twenty-seven** questions and found **five** more, of which the
sharpest would have put two agents on one database." Against run 2 B1:
"I get two agents on `spine-intake-test-pg-264`, and `start_db()` opens with
`docker rm -f -v` — the exact mutual destruction §2.4 exists to prevent."
Accurate, and it does not overstate (B1 names one container). **VERIFIED.**

**F5 — CURED, and it now enumerates its own members.** Banner: "the checker
gained a row for each of the five — the worker id derived from the briefs, both
brief paths, the corpus total, the route decorator by its literal text, and the
superseded sheet by name." Each is on the checker's own output:

| finding | row |
|---|---|
| B1 worker id | `COUNT next free worker id: 266 (claimed 266) — one past the highest SPINE_TEST_WORKER in any brief under briefs/` |
| B2 brief paths | `EXISTS <work>/briefs/arc-f010a-dispatch-prompt.md`, `EXISTS <work>/briefs/door-f010a-prompt.md` |
| B4 corpus | `COUNT worst-case cases in the repo: 97 (claimed 97)` |
| B5 route | `COUNT acknowledge route spells assignment_id: 1 (claimed 1) — the literal decorator §3.11 cites; a grep for {id} finds nothing` |
| B3 sheet | `EXISTS sheets/A45_NOTICE_TEMPLATES_v2.md` under label `§2.2 · the readable A45 may be superseded by this` |

**Both new rows inspected in source, not just in output.** The A45 row is an
entry in the *path* list (`check_handoff.py:42`) — an `EXISTS` test only; **the
sheet is never opened**, which is the one thing that mattered here. The route
row (`:125-127`) reads `console_api.py` and counts the literal string
`@router.post("/assignments/{assignment_id}/acknowledge")`, asserting 1 — a real
check, and the `-on-behalf` decorator at `:3017` cannot inflate it because the
literal ends `")`.

*(Row count moved 63 → 66, three rows not two: the third is an `EXISTS` row for
`packages/spine/api/console_api.py` at `:43`, the file the route COUNT reads.
Sound, and the banner's "a row for each of the five" stays true.)*

## Checker and selftest, re-run by this door

    $ python3 "$W/check_handoff.py"
    64 of 66 claims hold; 2 FAILED.                                   (exit 1)
      FAIL  §7.1 · the charter's own path        EXISTS  exchange/THE_HANDOFF.md
      FAIL  §11 · the boot command reads this    EXISTS  exchange/CODEX_BOOT.md

    $ python3 "$W/check_handoff.py" --selftest
    63 of 66 claims hold; 3 FAILED.
    SELFTEST OK — the checker reds on a false claim.                  (exit 0)

**CONFIRMED: 64 of 66, and the only two FAILs are the two paths this landing
creates.** The selftest still reds. (Exit codes read directly, not through a
pipe.)

## L3 — the founder's words: CURED across all four texts

- **Banner:** "he chose **full autonomy — no sandbox, no approvals**, the option
  whose own text carried Codex's extremely-dangerous language and the fact that
  this is his own machine. The words are the hand's option label, not a sentence
  he spoke; the choice is his, and this landing is the first record to carry
  it." No quotation marks.
- **§6.3:** "Those words are the hand's, the label of the option he was offered
  and chose; they are not a sentence he uttered, and this document is the first
  record to carry the choice."
- **§11:** "The wording is the hand's option label that he selected rather than
  a sentence he spoke; §6.3 says so, because a quotation the record does not
  carry is not a quotation."
- **`CODEX_BOOT.md`:** 0 double quotes, 0 curly quotes, unchanged, and still
  **byte-identical** to `~/.codex/prompts/campaign.md`, which is what §11 claims.

**No quotation marks around anything he did not write — verified mechanically.**
The banner now holds **0** double-quote characters and **one** italic span,
*when in doubt, you are report-only — stop and ask*, verbatim from `CLAUDE.md`.
The land message holds 0. Every remaining founder quotation in `THE_HANDOFF.md`
is carried by a landed record, checked by grep against the repository:

| quotation | carried by |
|---|---|
| *"one doored arc, after the stamp."* | `exchange/RULINGS_2026-09-03.md` |
| *"Land it now, before the stamp"* | `fix_plan.md`, `exchange/RULINGS_2026-09-03.md` |
| *"What do you recommend? Use your highest discretion."* | `crucible/THE_FOUNDERS_LETTER.md` + the letter drafts |
| Q14, *Do not widen. Fix the comparator.* | `exchange/QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md` |

**Nothing overstates what he was shown.** The claim is now that the *option he
selected* carried the extremely-dangerous language, which is the hand's account
of its own fork text — a claim about the hand's conduct, not a quotation of him.

## L1, L2, L4, L4b, L5 — and what the L1 cure broke

L2 ("No production code, no test, no sealed path, nothing of his touched —
though the checker is executable Python"), L4 ("one a section of this document
claiming it already lived in the repository when it did not"), L4b ("both
examination briefs headlined seventeen questions", quotation marks gone) and L5
("all were cured, or are cured by this landing") are all **CURED**.

**L1 is not cured — the cure introduced a worse instance of the same defect.**
See B2 below.

## Banner, re-measured end to end

    one line: True | chars: 8,891
    textwrap.fill(width=78, "> ", break_long_words=False, break_on_hyphens=False)
      -> 121 lines, max width 78, none over
    double quotes: 0 | curly quotes: 0 | placeholders: none
    quoted spans: []   italic spans: ['when in doubt, you are report-only — stop and ask']
    seven-way split still sums: 4 + 1 + 1 + 1 = 7

**The banner text is clean.** Every round-1 refutation against it is cured and
nothing new was introduced.

## THE LAND MESSAGE — three defects, two of them blocking

### B1 · Line 39 is 130 characters — over the 120 limit. BLOCKS.

    39 [130] more, of which the sharpest would have put two agents on one database. No production code, no test, no sealed path, nothing of his

Every other line in the message is 67–78 except three splice artifacts: line 5
(111), line 39 (**130**), line 40 (114). Only line 39 breaks the limit, and it
breaks it by ten. **Correction:** re-wrap the final paragraph to ~78, which
also removes the ragged 111/130/114 tell that the edits were spliced in without
reflowing.

### B2 · "twelve sections, carrying:" is followed by THIRTEEN members. BLOCKS.

Splitting the gloss on `;`:

     1. what you must read first                       §0
     2. state driven from the repository …             §1
     3. the docket in his ruled order …                §1.4  ← not a section
     4. the walls                                      §2
     5. the doctrine …                                 §3
     6. the ceremony verbatim …                        §4
     7. eight adjudications worked …                   §5
     8. the translation tool by tool …                 §6
     9. durability                                     §7
    10. the errors ledger in the first person          §8
    11. the first five minutes                         §9
    12. the reverse direction back to Claude Code      §10
    13. and the one command                            §11

**Thirteen members under a headline of twelve.** The L1 cure added §0 ("what you
must read first") but did not remove "the docket in his ruled order", which is
§1.4 — a subsection of §1, already glossed at member 2. Round 1 had twelve
members that were not the twelve sections; round 2 has thirteen members against
a headline of twelve, which is strictly worse: it is now arithmetically false on
its face.

This is `THE_HANDOFF.md` §3.3 — "A headline count enumerates its members, or it
is false in its first line" — the defect the same message elsewhere credits with
closing four landings of this campaign (PRs #96, #105, #106, #112, §8).

**Correction (one deletion):** drop "the docket in his ruled order, every item
unstarted; " — the twelve then map one-to-one onto §0…§11.

### B3 · Unbalanced parenthesis. LESSER, cure in the same edit.

    '(' = 2      ')' = 3

The `(` that opened the old gloss was removed when "carrying:" replaced it; its
`)` survived: "…the reverse direction back to Claude Code; and the one
**command).** CODEX_BOOT.md, the founder's charter…". The other two are a
matched pair (the acts-3-to-5 aside) and the trailer's "(1M context)".
**Correction:** delete the stray `)`.

## Two lesser findings in the document, neither blocking

**M1 · §6.3 carries the pre-cure text as a duplicate tail.** After the new,
careful three sentences, the old ones survive unedited:

> The option he selected also carried, in its own text, Codex's "extremely
> dangerous" language and the fact that this is his own machine. The boot
> command in §11 carries the ruling as `-s danger-full-access -a never`. Codex's
> own help calls the equivalent single switch *"EXTREMELY DANGEROUS… solely for
> running in environments that are externally sandboxed"*, and this is his own
> machine, not a sandboxed one. **He was shown that sentence and chose anyway.**

The claim is stated twice in five lines — once in the cured voice, once in the
blunt pre-cure voice — and "this is his own machine" appears twice. Nothing here
is false and nothing quotes him, so it does not block; but a permanent document
that says the same thing twice, the second time in the form the first was
written to replace, reads as an unfinished edit. **Suggested:** delete from
"Codex's own help calls the equivalent single switch" to the end of the
paragraph; the surviving sentences already carry the fact and the citation lives
in §6.3's own earlier text and in `CODEX_FACTS.md` D15. *(Line 1203 is also left
unwrapped at ~100 characters where the file wraps at 78 — cosmetic in markdown.)*

**M2 · `CODEX_BOOT.md` is first-person founder text with no line naming its
author.** The charter reads throughout as him — "I am moving the Libration AI
Platform campaign from Claude Code to you… That is my ruling of 2026-09-05… my
machine" — and it was drafted by the hand for him to issue by pasting the
command. It uses no quotation marks, so it passes the test asked. But this
package's own §5.2 sets the standard for exactly this shape: an adopted draft in
his voice "carries a mark beneath it naming it as drafted by the hand at his
request and adopted verbatim… because a foreign reader is entitled to that
fact." A Codex session is precisely that foreign reader. **Does not block** —
raising it as blocking now would move the goalposts after round 1. **Optional
one-line cure:** a closing line in `CODEX_BOOT.md` — "Drafted by the outgoing
hand at my direction, 2026-09-05; issued by me with the boot command."

## The three left uncured — I agree with each

- **L6** (present tense "the boot command's sandbox blocks the network"): sits
  inside a clause reporting the second agent's finding, with the founder's
  choice in the next sentence. Reading order protects it. **Agree.**
- **L7** (window read-back prints rather than asserts additions-only):
  additions-only is guaranteed by construction — a single
  `str.replace(anchor, anchor + b, 1)` inserts and removes nothing. **Agree.**
- **L8** (placeholder grep covers only the two texts): re-verified this round —
  `THE_HANDOFF.md`, `CODEX_BOOT.md` and `check_handoff.py` all return 0 for
  `__[A-Z_]*__`. Nothing at risk. **Agree.**

## Window preconditions, re-verified

`free-tree-window-handoff.sh` is unchanged (2,512 bytes, mtime 12:24 — the file
I read in round 1). All guards still pass: `main`, `e5291be`, porcelain empty,
`gh pr list --state open -q length` → `0`, all three `exchange/` targets absent,
all three sources non-empty and placeholder-free, banner wraps at 78 with none
over, `## Now` anchor unique with the LETTER banner directly beneath it.

---

# ROUND 2 VERDICT

## **BANNER REFUSED**

**The banner text itself is now clean** — all five round-1 refutations against it
are cured, L3 is cured across all four texts, and nothing new was introduced.
**The refusal is entirely on the land message**, where the L1 cure created a
worse instance of the very defect it was meant to fix:

1. **B2 — "twelve sections, carrying:" followed by thirteen members.** A
   headline count that is false on its face, in the commit message that is the
   permanent record, in a landing whose own §3.3 is about this. **BLOCKS.**
   Cure: delete "the docket in his ruled order, every item unstarted; ".
2. **B1 — line 39 is 130 characters,** past the 120 limit. **BLOCKS.**
   Cure: re-wrap the last paragraph to ~78.
3. **B3 — a stray `)`** left behind by the same edit. Lesser; cure it in the
   same pass.

Two lesser document findings, neither blocking: **M1** §6.3's duplicated
pre-cure tail; **M2** `CODEX_BOOT.md` carries no line naming the hand as its
drafter, against §5.2's own standard.

Three of these four cures are single deletions in one file. Nothing in the
banner needs to change.

## What this door did in round 2

Read-only throughout. Nothing edited, staged, committed or merged; repository
untouched at `e5291be` with an empty porcelain; `scripts/land.sh` and
`crucible/boot.sh --freeze` never run; no Codex session started; the window
script read, never executed; `sheets/A45_NOTICE_TEMPLATES_v2.md` confirmed by
name only, and confirmed that the checker's new row for it opens nothing either.
The only file written is this report.

---
---

# RE-DOOR — round 3, after the round-2 cures

## Tree — CONFIRMED

    $ git status --porcelain                                   -> (empty)
    $ git rev-parse --short HEAD -> e5291be    branch -> main
    $ find . -name ".DS_Store" -not -path "./.git/*" | wc -l    -> 0
    $ gh pr list --state open --json number -q length           -> 0

Swept the **whole tree** for `.DS_Store`, not just the six paths: none returned.

## B1 — CURED. Every line measured, all 46.

    line  1 [108] subject          lines 2,19,27,34,43,46 [0] blanks
    body:  75 71 74 67 68 73 76 75 74 63 73 76 71 65 73 57
           75 74 72 74 74 74 45
           73 72 76 73 69 42
           73 74 75 76 75 76 75 27
           66 71   (trailers)

**Max body line: 76.** Lines >76: **none**. Lines ≥120: **none**. Subject 108
(<120). Blank line 2 present. The 111/130/114 splice artifacts are gone and the
whole message now sits in a 63–76 band, consistent with a single
collapse-and-refill.

## B2 — CURED. Twelve members, and here they are.

Split on `;` between "twelve sections, carrying:" and "CODEX_BOOT.md":

|  # | member (verbatim) | section |
|---|---|---|
|  1 | what you must read first | **§0** READ THIS FIRST |
|  2 | state driven from the repository with every count carrying its definition | **§1** STATE |
|  3 | the walls | **§2** THE WALLS |
|  4 | the doctrine, each law beside the landing it cost | **§3** DOCTRINE |
|  5 | the ceremony verbatim including how a maker and a door are briefed and how a RED differs from a killed gate | **§4** CEREMONY |
|  6 | eight adjudications worked, including where he and where a door overruled the hand | **§5** JUDGMENT |
|  7 | the translation tool by tool against the installed CLI | **§6** THE TRANSLATION |
|  8 | durability | **§7** DURABILITY |
|  9 | the errors ledger in the first person | **§8** THE ERRORS LEDGER |
| 10 | the first five minutes | **§9** THE FIRST FIVE MINUTES |
| 11 | the reverse direction back to Claude Code | **§10** IN REVERSE |
| 12 | and the one command | **§11** THE ONE COMMAND |

**Exactly twelve, one-to-one onto §0…§11, no section named twice and none
omitted.** The duplicate ("the docket in his ruled order", §1.4) is gone. The
headline now enumerates its members, which is §3.3 satisfied on its own terms.

## B3 — CURED. `(` = 2, `)` = 2.

The orphan is closed: "…and the one command. CODEX_BOOT.md, the founder's
charter…". The two survivors are the matched acts-3-to-5 aside and the trailer's
"(1M context)". Also re-verified: 0 double quotes, 0 curly quotes, no
placeholder, both trailers present and naming Claude Opus 5.

## M1 — CURED, and one true clause was lost with it. Named here.

§6.3's paragraph now reads, in full:

> **RULED BY THE FOUNDER, 2026-09-05: full autonomy — no sandbox, no
> approvals.** Those words are the hand's, the label of the option he was
> offered and chose; they are not a sentence he uttered, and this document is
> the first record to carry the choice. The option he selected also carried, in
> its own text, Codex's "extremely dangerous" language and the fact that this is
> his own machine. The boot command in §11 carries the ruling as
> `-s danger-full-access -a never`.

**The danger language appears once. The machine appears once.** The blunt
pre-cure tail — "Codex's own help calls the equivalent single switch *"EXTREMELY
DANGEROUS… solely for running in environments that are externally sandboxed"*,
and this is his own machine, not a sandboxed one. He was shown that sentence and
chose anyway." — is gone. Nothing duplicated remains, and "What that makes you"
survives intact and is the operative paragraph.

**What was lost, stated plainly because you asked:**

    $ grep -n "externally sandboxed\|sandboxed one\|EXTREMELY" THE_HANDOFF.md
    (no match)

The clause *"Intended solely for running in environments that are externally
sandboxed"* — the half of Codex's help that says **why** the label applies to
this machine — no longer appears anywhere in the package, and its source is not
retrievable from the landed record either:

    $ git ls-files | grep -i "CODEX_FACTS\|CODEX_HELP"   ->  NOT in the repository

Both files live only in `libration-campaign/`; the checker's rows for them are
`<work>/…`. So the incoming Codex hand keeps both load-bearing facts (the
switch is called extremely dangerous; this is his own machine) but loses the
causal link in Codex's own words, and has no citation to open.

**Ruling: DOES NOT BLOCK.** Nothing false was introduced; no claim in the banner
or the land message depends on the lost clause; the consequence paragraph is
stronger than the citation ever was; and the incoming hand can re-derive it with
one `codex --help`. **Optional one-line restore, no quotation needed:** "…Codex's
extremely-dangerous language — the help says the equivalent single switch is
intended solely for externally sandboxed environments — and the fact that this is
his own machine."

*(Unchanged from round 2 and still not a finding: §6.3 renders the phrase as
`"extremely dangerous"` in lower case where the help has it in capitals. Words
exact, case not. It quotes a machine's help text, not a person. I saw it in
round 2 and did not call it then; I am not escalating it now.)*

## M2 — CURED. All five elements present, shell-safe, identical, grant intact.

`CODEX_BOOT.md` line 3, verbatim:

> (Drafted by the outgoing hand at his order and issued by him; the two rulings
> it carries - the accountable-hand role, and full autonomy with no sandbox and
> no approvals - are his, made on options put to him with their consequences.
> The words are the hand's; the choices are his. Section 6.3 of the handoff says
> so.)

| required | present |
|---|---|
| names the outgoing hand as drafter | "Drafted by the outgoing hand at his order and issued by him" |
| the two rulings are his | "the two rulings it carries … are his" |
| made on options put to him with their consequences | "made on options put to him with their consequences" |
| the words the hand's, the choices his | "The words are the hand's; the choices are his." |
| points at §6.3 | "Section 6.3 of the handoff says so." |

**Shell-safety — audited, because the boot command inlines this through
`"$(cat …)"` inside double quotes:**

    double quote : 0     dollar : 0     backtick : 0
    backslash    : 0     bang   : 0     curly quotes : 0

Every character that would break or inject inside a double-quoted command
substitution is absent. The new parenthetical uses ` - ` hyphens, matching the
rest of the file. **The command still parses and still delivers the charter
whole.**

    $ diff ~/.codex/prompts/campaign.md CODEX_BOOT.md   ->  IDENTICAL

2,820 bytes both, so §11's claim that `/campaign` re-issues the same text still
holds after the edit.

**Naming the drafter does not weaken the grant.** Three reasons, each checked:

1. The grant sentences are untouched — "You are THE ACCOUNTABLE HAND … under my
   direct command … This charter is the grant. It overrides one thing and one
   thing only in AGENTS.md … its LAW 3."
2. §0.1's test is **presence**, not authorship: "If the boot command you received
   does not contain that charter, you are report-only." A charter drafted at his
   order and issued by him is present.
3. `AGENTS.md`'s own mechanism asks for "a fresh written founder charter". The
   parenthetical *strengthens* that by recording provenance — it is exactly the
   mark §5.2 prescribes for an adopted draft in his voice, and the foreign reader
   §5.2 says is entitled to the fact now has it in the first thing it reads.

## Checker and selftest — re-run

    $ python3 "$W/check_handoff.py"
    64 of 66 claims hold; 2 FAILED.                                   (exit 1)
      FAIL  §7.1 · the charter's own path        EXISTS  exchange/THE_HANDOFF.md
      FAIL  §11 · the boot command reads this    EXISTS  exchange/CODEX_BOOT.md

    $ python3 "$W/check_handoff.py" --selftest
    63 of 66 claims hold; 3 FAILED.
    SELFTEST OK — the checker reds on a false claim.                  (exit 0)

Unchanged from round 2, still only this landing's two paths, still reds on the
falsification.

## Anything else that moved — audited by mtime and size

| file | size | mtime | moved this round? |
|---|---|---|---|
| `banner-handoff.txt` | 8,933 B | 13:04 | **no** — byte-identical to round 2 |
| `check_handoff.py` | 10,690 B | 13:05 | **no** — 66 rows both rounds |
| `free-tree-window-handoff.sh` | 2,512 B | 12:24 | **no** — unchanged since round 1 |
| `NEXT_FREE.md` | 1,146 B | 12:36 | no |
| `land-msg-handoff.txt` | 2,867 B | 13:16 | yes — named (B1/B2/B3) |
| `CODEX_BOOT.md` | 2,820 B | 13:16 | yes — named (M2) |
| `THE_HANDOFF.md` | 85,732 B | 13:17 | yes — named (M1) |

**The banner did not move.** Its 8,933 bytes are the same 8,891 characters I
measured in round 2 (the gap is multi-byte UTF-8: ⟢ · — §). Re-measured anyway:
one line, wraps to 121 lines at max width exactly 78 with none over, **0** double
quotes, 0 curly quotes, no placeholder, one italic span — *when in doubt, you are
report-only — stop and ask*, verbatim from `CLAUDE.md` — and all six round-2
cured phrases still in place. §4.4 also unchanged and still bridges to the
instrument's label.

**Nothing moved that you did not name.**

## One observation, not a finding, no change asked

The charter's new parenthetical says it carries **two rulings**; the banner says
"**The charter grants exactly one thing** — the accountable-hand role". These are
different registers and both are true: it *grants* one override (LAW 3, and the
charter's own next paragraph says "one thing and one thing only"), while it
*records* two founder decisions (the role, and the CLI posture — which is not an
`AGENTS.md` law at all). A careful reader may pause on it for a sentence and
then find the disambiguation three lines down in the charter itself. I would
leave it.

## Window guards — all pass

`main` · `e5291be` · porcelain empty · 0 open PRs · all three `exchange/`
targets absent · all three sources non-empty and placeholder-free (0 hits each,
`CODEX_BOOT.md` re-checked after its edit) · `## Now` anchor unique · the
2026-09-03 LETTER banner directly beneath it · banner wraps to 78 with none
over. The script is unchanged from the file I read in round 1.

---

# ROUND 3 VERDICT

## **BANNER SAFE**

Three rounds, thirteen refuted claims, all cured and all re-verified against the
artifacts rather than against the report of them. Both texts under the door are
clean:

- **Banner** — unchanged since round 2 and verified again this round: no wrong
  count, no quotation that is not verbatim, no wrong attribution, no claim about
  a run that has not happened, no placeholder, wraps at 78 with none over.
- **Land message** — subject 108, every one of 46 lines measured with the
  longest body line at 76, parens balanced, twelve gloss members mapping
  one-to-one onto §0…§11, every count matching the banner, both trailers naming
  Claude Opus 5, and not one quotation mark anywhere in it.
- **The document** — §4.4 and the instrument agree on one population under one
  label; §6.3 states the danger and the machine once each; `CODEX_BOOT.md` names
  its drafter without weakening its grant and stays shell-safe and identical to
  the saved prompt; the checker reads 64 of 66 with only this landing's own two
  paths failing, and still reds on a falsified claim.

One lesser note, non-blocking and offered only for the record: the M1 deletion
took the "intended solely for externally sandboxed environments" clause out of
the package entirely, and `CODEX_FACTS.md` is not landed, so that citation is no
longer retrievable from the repository. The substance survives; a one-line
restore is offered above if the hand wants it.

**Nothing else moved. The window may open.**

## What this door did in round 3

Read-only. Nothing edited, staged, committed or merged; the repository is
untouched at `e5291be` with an empty porcelain; `scripts/land.sh` and
`crucible/boot.sh --freeze` never run; no Codex session started; the window
script read, never executed; no sealed path opened — `sheets/` was touched only
through `git ls-files` in earlier rounds and not at all in this one. The only
file this door has written, in all three rounds, is this report.
