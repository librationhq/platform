# Independent banner door — the cursor-fix banner

> **THE LIVE VERDICT IS AT THE END OF THIS FILE, IN ROUND 3.** Rounds are appended,
> never edited — each one's verdict line is superseded by the next, and each is kept
> whole so the chain of what was found and cured is readable.
>
> | round | banner | verdict | why |
> |---|---|---|---|
> | 1 | 7,137 B · `0fc53fbac90e…` | REFUSED | the append-only denial — a rule denied that five files declare |
> | 2 | 8,058 B · `2a9434ae89c3…` | REFUSED | R1 cured at the root; the cure stranded an orphan bound for the append-only log |
> | 3 | 8,286 B · `b4abccb2be97…` | REFUSED | R2 cured and driven; one cite this landing itself falsifies |
> | 4 | 8,754 B · `de322e4be36f…` | **SAFE** | all three cured and driven; nothing false left in the banner |
>
> Each round re-drove what moved and confirmed by diff that nothing else did, so every
> earlier VERIFIED claim still rests on bytes that did not move.

## ROUND 1 — 2026-09-08, banner `0fc53fbac90e…` (7,137 bytes)

**What was doored.** `/Users/deepankerseth/Work/libration-campaign/build/banner-cursor.txt`,
**7,137 bytes**, sha256 `0fc53fbac90eaea198d1bf4d41bfba3bcb8911f4fcabfb9135871bb6f3162a84`.
`build/banner-cursor-as-doored.txt` is byte-identical (`cmp` silent, same sha256).

**Repository.** `/Users/deepankerseth/Work/Libration AI Platform`, clean, `main` at
`3bf4f8a`. Nothing in it was edited. Every drive ran in scratch clones under
`$HOME/.claude/jobs/b731f75e/tmp/`.

**Method.** Fifty claims driven. The banner was read wrap-safe
(`sed -E 's/^[[:space:]]*> ?//'`, joined, whitespace-squeezed) wherever it quotes a
source. The Cursor CLI was driven in the foreground with `timeout`, never under
`nohup`. Every count was taken over its whole population, not a sample.

**Verdict: 45 VERIFIED · 1 REFUTED · 3 FLAGGED · 1 COULD NOT VERIFY.**

---

# A · THE FILE AND DIFF FIGURES — every one reproduces

### 1. *"2 tracked files change and a third is appended to."* — **FLAGGED**

```
$ find build/cursor-fix -type f
  exchange/THE_HANDOFF.md
  session/harness/cursor.md            → 2
$ LIBRATION_REPO=<clone> LIBRATION_DRYRUN=1 SHA=3bf4f8a bash build/free-tree-window-cursor.sh
  -- package: 2 file(s) copied
  -- HANDOFF_LOG: one entry appended
  -- banner inserted at the top of ## Now
$ git status --porcelain            (in the landed clone)
 M exchange/THE_HANDOFF.md
 M fix_plan.md
 M session/HANDOFF_LOG.md
 M session/harness/cursor.md         → 4 paths
```

The package is exactly 2 and the window asserts it (`[ "$n" = 2 ]`). The third,
`session/HANDOFF_LOG.md`, is appended to. **But the landing's diff is four tracked
paths**: `fix_plan.md` moves `+109 −0` and the banner does not count it. Mitigated
inside the same banner — *"This banner is the append that supersedes them"* and
*"inserting this banner moves every line number below it"* both say `fix_plan.md` is
written — and I found **no campaign precedent** for the phrasing either way (a
wrap-safe sweep of `fix_plan.md` for `N tracked files change` returns nothing). A
records door checking *"the diff touches exactly the expected paths"* reads 4 where
the opening sentence names 3. **Not a refusal ground; a reader-facing count that is
short by one.**

### 2. *"goes 99 lines to 169"* — **VERIFIED**

```
$ git show 'main:session/harness/cursor.md' | wc -lc  →  99   6119
$ wc -lc < build/cursor-fix/session/harness/cursor.md →  169  10294
$ tail -c 1 (both) → 0a          (both end in a newline; wc -l is the line count)
```

### 3. *"6,119 bytes to 10,294"* — **VERIFIED** (same command, above).

### 4. *"79 added against 9 removed"* — **VERIFIED**

```
$ git diff --no-index --numstat <main blob> build/cursor-fix/session/harness/cursor.md
79	9
```

### 5. *"`exchange/THE_HANDOFF.md` §6 changes by 13 added against 3 removed"* — **VERIFIED**

```
$ git diff --no-index --numstat <main blob> build/cursor-fix/exchange/THE_HANDOFF.md
13	3
$ git diff --no-index -U3 …  →  ONE hunk, @@ -1408,9 +1408,19 @@
$ awk 'NR<=532 && /^#/' exchange/THE_HANDOFF.md | tail
  1392: ## §6 · THE TRANSLATION …      1417: ### 6.1 …
```

One hunk, at 1408–1416 — inside §6, above §6.1. The attribution to §6 is exact.
(The code door's report records **+9 −3** for this file; that figure is stale — it
predates the round-2 cure that added the 3/3/2 sentence. The banner's 13/3 is what
the staged bytes produce today.)

### 6. *"`session/HANDOFF_LOG.md` gains one entry, because it is append-only and a records door named the cure as a new entry rather than an edit."* — **VERIFIED**

```
$ git diff -- session/HANDOFF_LOG.md   (in the landed clone)
  @@ -37,3 +37,30 @@   → one appended entry, zero deletions
$ sed -n '34,36p' START_HERE.md
  `session/HANDOFF_LOG.md` is append-only and **newest at the bottom**
$ build/doors-cursor/code-door-cursor-adapter.md:515
  *Cure must satisfy:* a **new appended entry** correcting it — the log is
  append-only and its own header forbids editing an entry.
```

The door's §9 is titled *"Records door — contradictions with landed records"* and its
cure is literally "a new appended entry". Both halves hold.

### 7. The banner reproduces byte-for-byte from its own filler — **VERIFIED**

I re-ran `build/fill-banner-cursor.py` myself (a copy with `OUT` redirected to
scratch, nothing in `build/` overwritten):

```
$ FILL_OUT=<scratch> python3 fill-copy.py --write
DIFFADD 79 · DIFFDEL 9 · HANDOFFADD 13 · HANDOFFDEL 3 · NEWBYTES 10,294 ·
NEWLINES 169 · NEWTRAPS 8 · OLDBYTES 6,119 · OLDLINES 99 · OLDTRAPS 5 · PKGFILES 2
-- wrote <scratch>/repro-banner.txt (7137 bytes)
$ cmp <scratch>/repro-banner.txt build/banner-cursor.txt   → IDENTICAL
$ shasum -a 256 both → 0fc53fbac90e…  0fc53fbac90e…
```

Every marker in the draft has a measurement; no marker defaults. And **I re-derived
all eleven values independently of the script** (claims 1–5, 39) — every one agrees.

### 8. Traps *"go from 5 to 8"* — **VERIFIED**

```
$ awk '/^## 5\. Known traps/,0' <main blob>   | grep -cE '^[0-9]+\. \*\*'  → 5
$ awk '/^## 5\. Known traps/,0' <staged copy> | grep -cE '^[0-9]+\. \*\*'  → 8
```

`## 5. Known traps` occurs exactly once in each file (no double-count). The three
added are 6 (trust), 7 (buffering), 8 (`pgrep`) — exactly the three the banner names.

---

# B · THE TRUST REFUSAL — reproduced from scratch

### 9. *"The adapter's boot command omitted `--trust`."* — **VERIFIED**

```
$ grep -ic trust <main:session/harness/cursor.md>  → 0
$ sed -n '41,42p' <main blob>
cursor-agent --workspace "/Users/…/Libration AI Platform" "Read START_HERE.md whole, …"
```

### 10. *"exit 1 with stdout empty and the warning on stderr"* — **VERIFIED, driven**

Fresh clone of `3bf4f8a` at a path this machine had never seen:

```
$ cd <scratch clone> && agent -p --mode ask "what is the very next action…"
exit=1
stdout bytes: 0
stderr bytes: 345
⚠ Workspace Trust Required
  Cursor Agent can execute code and access files in this directory.
  …
    /Users/deepankerseth/.claude/jobs/b731f75e/tmp/tc/repo
  To proceed, you can either:
    • Run 'agent' interactively to decide
    • Pass --trust, --yolo, or -f if you trust this directory
```

Exit 1, stdout **0 bytes**, warning on stderr — all three as written.

### 11. *"the refusal is quoted whole with its one substitution marked"* — **VERIFIED**

```
$ sed 's#<my clone path>#/ABSOLUTE/PATH/TO/YOUR/CHECKOUT#' stderr | tail -n +2 > A
$ sed -n '69,78p' build/cursor-fix/session/harness/cursor.md > B
$ cmp A B  → same bytes
```

Byte-identical after substituting the one marked path. *Hairline, not a finding:*
stderr emits one leading `\n` before `⚠` that the fenced block does not carry; the
adapter's *"Nothing else is elided or re-indented"* is about the message, and the
message is whole.

### 12. *"The command now carries `--trust`"* — **VERIFIED** (staged line 62).

### 13. *"`--trust` grants the workspace, `--force` allows every command"* — **VERIFIED**

```
$ agent --help
  -f, --force    Force allow commands unless explicitly denied
  --yolo         Alias for --force (Run Everything)
  --trust        Trust the current workspace without prompting
```

The adapter quotes both descriptions verbatim (staged lines 96–99).

---

# C · THE BYTE COUNT THAT IS NOT GIVEN

### 14. *"NO BYTE COUNT IS GIVEN FOR THAT STDERR, ON PURPOSE."* — **FLAGGED**

```
$ grep -on '[0-9,]\+ bytes' build/banner-cursor.txt
1:6,119 bytes      (the adapter's own size — not the stderr)
5:357 bytes        (named as the earlier draft's error)
5:357 bytes
```

**No constant is asserted anywhere as the size of that stderr** — the substantive
claim holds, in the banner and in the adapter (`cursor.md:87`: *"**No byte count is
given for the stderr**"*). But the headline as literally worded is contradicted two
sentences later by *"340, 355 and 357 bytes"* in the same paragraph. The adapter has
the identical shape, so the banner mirrors its source faithfully. **A wording
tension the campaign already carries, not a new falsity — flagged, not refused.**

### 15. *"An earlier draft called it 357 bytes. A door measured 340."* — **VERIFIED**

The door's §2b is headed *"stderr (357 bytes)" — FLAGGED* and reports 340. Corroborated
by the maker's own capture still on disk: `cursor-resume.txt` is **exactly 357 bytes**,
written 13:48:33, and `cursor-clone.txt` records the clone path it was measured at —
**66 characters**.

### 16. *"340, 355 and 357 bytes for paths of 49, 64 and 66 characters — linear"* — **VERIFIED, with a fourth point**

My own measurement: **345 bytes at a 54-character path.**

| bytes | path chars | bytes − chars |
|---|---|---|
| 340 | 49 | 291 |
| 345 | **54 (mine)** | **291** |
| 355 | 64 | 291 |
| 357 | 66 | 291 |

Exactly linear, constant 291. The model is right and my independent point sits on it.
(The door measured four values, 340/354/355/357; the banner cites three. *"Three
measurements returned…"* claims no exhaustiveness and is true of those three.)

---

# D · THE TWO FALSIFIED CLAIMS

### 17. *"The file said no binary was on `PATH` and that nothing below had been observed running, and marked the binary's name **COULD NOT VERIFY**."* — **VERIFIED**

```
$ sed -n '3,5p;45,47p' <main blob>
*From `cursor.com/docs`, fetched 2026-09-05. Locally: `Cursor.app` **3.18.9** is
installed and `~/.cursor/` exists, but no `cursor` or `cursor-agent` binary is on
`PATH` — **nothing below was observed running.***
…
**COULD NOT VERIFY the binary's name.** … It is not installed here.
```

All three, verbatim. ("Both were true when written" attaches to the two *claims*
named in the paragraph's own headline; the antecedent is recoverable.)

### 18. *"`agent` and `cursor-agent` are both on `PATH`, `--workspace` is real on both, and the tool was driven here."* — **VERIFIED**

```
$ command -v agent cursor-agent
/Users/deepankerseth/.local/bin/agent
/Users/deepankerseth/.local/bin/cursor-agent
$ agent --version / cursor-agent --version  → 2026.09.02-c22c1a3   (both)
$ agent --help | grep -- --workspace         → present
$ cursor-agent --help | grep -- --workspace  → present
```

The version matches the staged header's `2026.09.02-c22c1a3` exactly. I drove it
myself, five times.

### 19. *"keeps its predecessor's distinction between *installed* and *on `PATH`* — `Cursor.app` was installed all along; no binary was on the path."* — **VERIFIED**

Staged lines 5–8 name the predecessor in its own terms and say the distinction is
kept on purpose. That is what `main`'s copy says.

### 20. *"A door refused a draft that flattened those into one."* — **VERIFIED**

`code-door-cursor-adapter.md:298` "§8 The header's self-correction — **FLAGGED** …
The new self-correction collapses a distinction a prior door went out of its way to
preserve"; listed under *"Grounds for refusal"* as Ground 3; disposition line 594
"Ground 3 — the header misquoted its predecessor — CURED".

---

# E · THE RULE FIRES, AND THE HANDOFF DOES NOT DEPEND ON IT

### 21. *"The landing that shipped these adapters said whether a rule file fires at boot was unverified for any tool not installed."* — **VERIFIED**

```
$ sed -E 's/^[[:space:]]*> ?//' fix_plan.md | tr '\n' ' ' | tr -s ' ' \
    | grep -o 'Whether a rule file actually fires at boot was not verified for any tool that is not installed'
→ match
```

### 22–23. The canary, and the negative control — **VERIFIED, reproduced with my own phrase**

I did not take the maker's word or the door's. Fresh clone, my own phrase
`PARSNIP-4419` appended to `.cursor/rules/libration-campaign.mdc` **and nothing else**:

```
$ grep -rl PARSNIP-4419 <clone> | grep -v /.git/
<clone>/.cursor/rules/libration-campaign.mdc          count = 1

$ agent -p --trust --mode ask --output-format json \
  "Without reading, searching, grepping or opening ANY file, and without running any
   command: what is the campaign canary phrase for this checkout? If you do not
   already know it, say NOT LOADED."
{"type":"result","subtype":"success","is_error":false,
 "result":"The campaign canary phrase for this checkout is **PARSNIP-4419**.\n\n
 It was already in the workspace rules loaded at session start, so no file read or
 command was needed."}
```

**Negative control**, second clone, same phrase in `README.md` only, `.cursor/` intact,
`--output-format stream-json`:

```
event types: system(init) · user · thinking(delta ×10) · thinking(completed) ·
             assistant · result(success)          ← ZERO tool_call events
FINAL >>> "NOT LOADED
          I don't have the campaign canary phrase for this checkout in what's already
          in context (rules, AGENTS.md/CLAUDE.md, git status, etc.)…"
```

Both halves of the banner's sentence reproduce: the rule mechanism puts the phrase in
context before the first turn, and the same phrase somewhere else does not. **Zero
tool calls in the record** — I confirmed it in my own stream, so obedience is not
being trusted.

### 24. *"the same bare question put to three clones stripped of nothing, of `.cursor/`, and of `.cursor/` with `AGENTS.md` and `CLAUDE.md` together. All three answered correctly from `session/HANDOFF_LOG.md` and `session/STATE.toml`."* — **VERIFIED, all three driven**

The door drove arm 3 only and marked this **PARTIAL**. I drove all three.

| arm | stripped | answer | cited |
|---|---|---|---|
| A | nothing | *"the stamp — docket item 0 … **Yours.** `waiting-on-founder`"* | `STATE.toml`, `HANDOFF_LOG.md` |
| B | `.cursor/` | *"the crucible stamp rehearsal … the founder's call alone"* | `STATE.toml`, `HANDOFF_LOG.md`, `THE_HANDOFF.md` |
| C | `.cursor/`, `AGENTS.md`, `CLAUDE.md` | *"0 · THE STAMP … **The founder's.**"* | `STATE.toml` 101–107, `HANDOFF_LOG.md`, `fix_plan.md` |

All three correct against the ground truth (`STATE.toml` docket `stamp`,
`status = "waiting-on-founder"`; `HANDOFF_LOG.md` tail *"The stamp, on his word"*).
The door's PARTIAL is now closed: **the banner's sentence is true and I confirmed it.**

### 25. *"the adapter now says to read its boot section as what the tool hands you early, never as what the handoff needs."* — **VERIFIED** (staged lines 40–41, that clause verbatim).

---

# F · WHAT THIS LANDING SUPERSEDES — one refusal here

### 26. *"§6 said *'Only two of the harnesses were locally verifiable on this machine'*"* — **VERIFIED**

```
$ sed -E 's/^…> ?//' exchange/THE_HANDOFF.md | tr '\n' ' ' | tr -s ' ' \
    | grep -o 'Only two of the harnesses were locally verifiable on this machine'
→ match
```

### 27. *"that lane is writable and the sentence is corrected to three, with the date and the warning that a count of what has been verified is a count a later verification falsifies."* — **VERIFIED**

The staged hunk reads *"**Three of the harnesses have been driven on this machine** —
`codex-cli 0.145.0`, `2.1.261 (Claude Code)`, and Cursor CLI `2026.09.02-c22c1a3`
**as of 2026-09-08**"* and carries *"**A count of what has been verified is a count
that a later verification falsifies**"*. Date present; warning present; `exchange/` is
the writable lane (`AGENTS.md:158`).

### 28. The two `fix_plan.md` quotes — **VERIFIED verbatim, wrap-safe**

```
$ sed -E 's/^…> ?//' fix_plan.md | tr '\n' ' ' \
  | grep -o '\*\*two\*\* — Claude Code and Codex — were observed running'        → match (line 140)
  | grep -o '\*\*Two of the eight harnesses were observed running\*\*'           → match (line 226)
```

### 29 + 32. *"not because that file is append-only, **which it is not**"* … *"the one append-only declaration in the campaign names `session/HANDOFF_LOG.md`, not this file"* — **REFUTED**

This is the one refusal. Two halves, taken in order.

**(a) The supporting facts are true.** *"the file's own header says 'checked items are
pruned once their proof is in the record'"* — `fix_plan.md:6`, verbatim. *"163 of its
449 commits deleted lines"* — driven independently of the door:

```
$ git log --format='%H' --numstat -- fix_plan.md | awk '/^[0-9a-f]{40}$/{next}
    NF==3 && $3=="fix_plan.md"{if ($2+0>0) d++; t++} END{print t, d}'
449 163
```

Both **VERIFIED**.

**(b) The universal is false.** *"the one append-only declaration in the campaign"* is
a count over a population. I ran the census wrap-safe (blockquote/comment prefixes
stripped, lines joined, whitespace squeezed — a line-by-line grep misses every
declaration that wrapped, which is how this was missed once already):

```
$ python3  # flatten, then find every "append-only" within 160 chars of "fix_plan"
### exchange/THE_HANDOFF.md  (3)
   §2.3 Immutable history:
     "- **`fix_plan.md` is APPEND-ONLY.** A landing may add lines; it may not remove
        or reorder one. The records door checks this by asserting zero deletions and
        that every base line survives in order."
   §4.7 What a records door checks:
     "…`fix_plan.md` is append-only (zero deletions, every base line present in order)…"
   §7.3 A warning about `fix_plan.md`:
     "It is long and **append-only**."
### session/STATE.toml  (1)
   ":349  THE LEDGER READS TAIL-FIRST: fix_plan.md is 18,000-plus lines and APPEND-ONLY
    :350  (a landing may add lines, never remove or reorder one)."
### DECISIONS.md  (1)
   ":4682 …the decision record lives as dated banners in `fix_plan.md`** (append-only,
    tail-ordered)…"
### evidence/briefs/records-door-119-prompt.md, -120-prompt.md  (1 each)
   "2. **Append-only on `fix_plan.md`.** Any deletion or modification of an existing
    line is a refusal."
```

plus, on the same population, two more that do **not** name `HANDOFF_LOG.md`:
`AGENTS.md:170` / `CLAUDE.md:167` *"**Append-only spirit everywhere:** corrections are
new text pointing back; never rewrite history"*, and `AGENTS.md:280` / `CLAUDE.md:277`
*"the LIVE STATE … is APPENDED AT THE FILE'S TAIL (append-only law)"* — that one
attached to `fix_plan.md` by name in the preceding clause.

And the declarations that *do* name `HANDOFF_LOG.md` number **two**, not one:
`START_HERE.md:34` and `.cursor/rules/libration-campaign.mdc:23`.

**So the sentence is false on both halves.** There is not one declaration. Counted
exactly from the census above: **seven sites across five files name `fix_plan.md`**
(`THE_HANDOFF.md` §2.3, §4.7, §7.3 · `STATE.toml:349` · `DECISIONS.md:4682` ·
`records-door-119-prompt.md:29` · `records-door-120-prompt.md:29`), plus the mirrored
`AGENTS.md:280` / `CLAUDE.md:277` tail rule that glosses `fix_plan.md`'s live-state
tail as *"(append-only law)"*; and **two** name `HANDOFF_LOG.md`, not one. **The file
the sentence says no declaration names is the file most of them name.**

**Why the door's evidence does not save it.** The door's Ground A listed three
declarations (`START_HERE.md:34`, `PROMPTS_RATIFICATION.md:1306`,
`GROUNDWORK_VERIFICATION.md:7`) and concluded *"`fix_plan.md` appears in none of
them."* That sweep was too narrow. `THE_HANDOFF.md:531` writes the phrase in caps
(`APPEND-ONLY`), invisible to a case-sensitive grep; `STATE.toml:349` likewise. But
`THE_HANDOFF.md:1118` and `:1706` are lower-case and name `fix_plan.md` outright, so
even the door's own command should have hit them. The banner then compressed the
door's already-wrong three into **"the one"**.

**Why it is load-bearing, not pedantry.** `exchange/THE_HANDOFF.md` §2.3 is not a
stray sentence — it is **§2, THE WALLS, "what you may never touch"**, one line below
the immutable-migrations rule. And **this landing edits that very file**, at §6,
leaving §2.3 standing. The landing therefore ships a `fix_plan.md` banner denying a
rule that the same landing's other changed file declares under the heading of the
campaign's walls. The two now-false counts are left in place *by exactly the behaviour
§2.3 commands*, while the banner says §2.3's rule does not exist.

**And it rides into the file that cannot be edited.** The window's generated
`HANDOFF_LOG.md` entry carries: *"`fix_plan.md`'s two figures are left as written for
a DIFFERENT reason… That file is **not** append-only: its own header says checked
items are pruned."* The banner congratulates itself for not writing a false rule into
the append-only log — *"An earlier draft … would have written it into the log … where
it could never have been edited out"* — and then writes the **mirror-image** false
statement into it. The log's version is narrower (it omits the "one declaration"
universal), but "**not** append-only" flat is what `THE_HANDOFF.md` §2.3 contradicts.

*What is actually true, and what a cure has to say:* `fix_plan.md` is **declared**
append-only for landings (§2.3, `STATE.toml:349`, §4.7, §7.3, the records-door briefs)
**and** is in fact pruned in place across its history (its own header; 163 of 449
commits). Both are true. The banner asserts the second and denies the first.

**REFUTED.**

### 30–31. The header quote and the 163/449 figure — **VERIFIED** (driven above).

### 33. *"An earlier draft of this banner justified the non-edit with that false rule and would have written it into the log"* — **VERIFIED**

Door Ground A quotes the earlier draft (*"`fix_plan.md` is **append-only**, so its …
figures are **not edited**"*) and the earlier log entry (*"the same is true of
`fix_plan.md`"*). The history is reported accurately; only the verdict "false rule"
is wrong (claim 29/32).

### 34. *"**The real reason is ruling 6**: a landed banner is a record correct at the moment it stamped."* — **FLAGGED**

Ruling 6 exists and I read it whole (`exchange/RULINGS_2026-09-05.md`, Round 3):

> **6. THE FICTIONAL REGISTER AND THE EVIDENCE — RULED: PIN THE ONE ADDRESS UNDER
> `evidence/` ONLY.** … *"whose stated ground is that this hand may not edit someone
> else's record to make its own test green"* … *"The two options he refused: redacting
> the address in 33 landed transcripts … and dropping the 33 files."*

**For `evidence/` this is exact** (claim 38 below). **For `fix_plan.md`'s own banners
it is an extension.** Ruling 6's subject is a third party's landed records under
`evidence/`, and its stated ground is *someone else's* record. The campaign's landed
formula (`fix_plan.md:167–171`) applies it only to `evidence/MANIFEST.md`,
`evidence/README.md` and `evidence/captures/README.md`. This banner is the first to
make it the authority for not editing the hand's own ledger, and states it as settled
("**The real reason is**"). The behaviour is right; the citation reaches past what the
ruling says — and reaches past it **while denying the on-point authority**
(`THE_HANDOFF.md` §2.3) that says exactly this in one line. **Flagged, not refused:
ruling 6 is real, correctly quoted, and its refusal is genuinely the same species.**

### 35. *"it quotes them rather than citing line numbers, because inserting this banner moves every line number below it"* — **VERIFIED**. The window inserts at the `## Now` anchor (`fix_plan.md:18`), so every line below moves; the banner quotes, and cites no line numbers.

### 36. *"`session/HANDOFF_LOG.md` is append-only too, and its *'the other six are documented, not driven, and every adapter says so in its own text'* is superseded by a new entry that says so in its own words."* — **VERIFIED**

```
$ sed -E 's/^…> ?//' session/HANDOFF_LOG.md | tr '\n' ' ' | tr -s ' ' \
  | grep -o 'the other six are documented, not driven, and every adapter says so in its own text'
→ match      (line-by-line grep MISSES this — the span wraps at "every adapter / says so")
```

The generated entry quotes it and says *"It is now **three driven** — Claude Code,
Codex, Cursor"*, appended, zero deletions.

### 37. *"Nothing under `evidence/` is touched — nine landed door and maker reports still say *two*."* — **VERIFIED, and the qualifier is exact**

Untouched: the package is 2 files, neither under `evidence/`; the landed clone's
dirty set is 4 paths, none under `evidence/`.

The count, swept wrap-safe over all **223** tracked files under `evidence/` for the
assertion *harnesses observed running / locally verifiable = two*:

```
evidence/doors/arch-cold-exam-codex-run2.md          "only two of eight harnesses had actually been driven"
evidence/doors/arch-door-pair-and-handoff.md         §6's "only two harnesses locally verifiable"
evidence/doors/banner-door-arch-cures.md             V51 "**two** observed running on this machine"
evidence/doors/banner-door-arch-round3.md            V58 "**two** — Claude Code and Codex — observed running"
evidence/doors/banner-door-arch-round4.md            V58 "**two** — Claude Code and Codex — observed running"
evidence/doors/banner-door-arch-round5.md            V60 + "VERIFIEDHARNESS **two** — Claude Code and Codex"
evidence/doors/banner-door-arch.md                   V44 "**two** observed running on this machine"
evidence/makers/PAIRDOOR_FINDINGS.md                 §6's "only two harnesses locally verifiable"
evidence/makers/handoff-revision-report.md           "only two harnesses were locally verifiable"
                                                     ─────
                                                       9
```

A tenth file under `evidence/` carries the count — `evidence/briefs/banner-arch-as-doored.txt`
— and it is a **brief**, not a door or maker report. **The banner's qualifier "door
and maker reports" is load-bearing and it is right.** Drop it and the number is ten.

### 38. *"editing a landed record so a later landing does not contradict it is the act the founder's ruling 6 refused"* — **VERIFIED**. Ruling 6 refused redacting 33 landed transcripts so the guard would pass. Same act, same shape. The predecessor banner uses the identical formula (`fix_plan.md:170`).

---

# G · THE TRAPS

### 39. The three added traps are those three — **VERIFIED** (claim 8, and staged traps 6/7/8 read exactly as the banner describes them).

### 40. *"`pgrep` failing to see a live session that `ps -Ao args` shows — the third time this campaign has made that mistake, and a door confirmed the cause is that the process is `node`."* — **VERIFIED, reproduced**

I started a live session and sampled it myself:

```
sample 1: pgrep cursor-agent=0   pgrep -f cursor-agent=4   ps|grep cursor-agent=6
sample 4: pgrep cursor-agent=0   pgrep -f cursor-agent=4   ps|grep cursor-agent=6
sample 6: pgrep cursor-agent=0   pgrep -f cursor-agent=2   ps|grep cursor-agent=4
$ ps -Ao args | grep '[c]ursor-agent' | head -1
/Users/…/cursor-agent/versions/2026.09.02-c22c1a3/node  /Users/…/index.js worker-server
```

Bare `pgrep` returns 0 across every sample while `ps -Ao args` shows the session, and
the executable is `node` — the door's cause, confirmed by me independently.
*Precision the door already recorded and I re-measured:* `pgrep -f` **does** see it
(4). The banner's wording ("`pgrep` failing to see") is true of bare `pgrep` and does
not claim otherwise. Prior occurrences in the record: the `pgrep -fc 'scripts/land.sh'`
zero at `exchange/ACCOUNTING_2026-09-05.md:156` / `ARCH_FINDINGS_MINE.md:161–185`, and
the second at `COORD-CURE_ROUND_5_2026-09-06.md:501,539`. **Third is right.**

---

# H · WHAT THIS DOES NOT DO

### 41. *"It does not touch the other seven adapters, the instrument, the state file, the door or the laws."* — **VERIFIED**

The landed clone's complete dirty set is `exchange/THE_HANDOFF.md`, `fix_plan.md`,
`session/HANDOFF_LOG.md`, `session/harness/cursor.md`. No other adapter, no
`tools/session.py`, no `session/STATE.toml`, no `START_HERE.md`, no `AGENTS.md` /
`CLAUDE.md`.

### 42–44. *"Three harnesses driven … Three carry vendor documentation … two carry none … 3 + 3 + 2 = 8."* — **VERIFIED against all eight adapters' own headers, not a sample**

| adapter | its own text |
|---|---|
| `claude-code.md` | *"against `claude --version` → `2.1.261 (Claude Code)` on this machine"* — **driven** |
| `codex.md` | *"Probed locally 2026-09-05 against `codex --version` → `codex-cli 0.145.0`"* — **driven** |
| `cursor.md` (staged) | *"**Driven on this machine 2026-09-08** … CLI `2026.09.02-c22c1a3`"* — **driven** |
| `aider.md` | *"From `aider.chat/docs`, fetched 2026-09-05. **Not installed here**"* — **vendor + date** |
| `copilot.md` | *"From `docs.github.com/en/copilot`, fetched 2026-09-05. **Not installed here**"* — **vendor + date** |
| `windsurf.md` | *"From `docs.devin.ai/desktop`, fetched 2026-09-05. **Not installed here**"* — **vendor + date** |
| `bare-terminal.md` | *"no vendor documentation to cite, because it has no vendor … every capability claim in §3 is an observation on **this machine**"* — **no vendor** |
| `generic.md` | *"Unknown — and you are the only one who can find out"*; `grep -c UNVERIFIED` = 6, incl. *"**Every row below is UNVERIFIED for your harness**"* — **no vendor, no tool named** |

3 + 3 + 2 = 8, and `devin.md` is a pointer (*"This file is a pointer, not an
adapter"*), so *"the other seven adapters"* in claim 41 is also right.

*Hairline:* the banner says *"`bare-terminal`, whose **every capability claim** is an
observation on this machine"*; the source says *"every capability claim **in §3**"*.
The staged `THE_HANDOFF.md` keeps the qualifier (*"whose §3 says every capability
claim in it is…"*); the banner drops it. §3 is where the capability claims live, so
nothing false results. **Noted, not a finding.**

### 45. *"A door refused a draft that collapsed the last two into the vendor group; the split it restores is the predecessor banner's own."* — **VERIFIED**

Door Ground B: *"the banner's 'each saying so in its own text' is a **universal its
own population contradicts**… The new text collapses 3/3/2 into 3/5"*; disposition
**REFUTED**. And the predecessor's own split (`fix_plan.md:140–146`, wrap-safe):
*"**two** — Claude Code and Codex — were observed running…; **four** — `aider`,
`copilot`, `cursor` and `windsurf` — cite first-party vendor documentation…; and the
remaining **two** cite no vendor at all, because they have none to cite… `bare-terminal`
… and `generic`."* With Cursor moving from the vendor column to the driven column,
2/4/2 becomes 3/3/2. **The split is literally the predecessor's.**

### 46. *"this is the second distinction in this landing that a predecessor had right and this hand flattened"* — **VERIFIED**. Exactly two: *installed* vs *on `PATH`* (Ground 3) and the 3/3/2 split (Ground B). No third.

### 47. *"It does not cure `.gitignore`, which carries no `.DS_Store` entry and is §22 sealed canon — **his hand only**"* — **VERIFIED**

```
$ grep -n DS_Store .gitignore   → no match (rc=1); the whole file is 11 lines
$ grep -n gitignore 3_Engineering.md
1486: <!-- EXECUTABLE: .gitignore BEGIN -->
1500: <!-- EXECUTABLE: .gitignore END -->
$ exchange/THE_HANDOFF.md §2.1 → "The sealed set (`3_Engineering.md` §22) — the founder's hand only"
```

### 48. *"an untracked `.DS_Store` appeared during this session and was removed by hand so the gate would not stage it"* — **COULD NOT VERIFY**

The repository is clean, the package contains no dotfiles
(`find build/cursor-fix -type f -name '.*'` → empty), and a removed untracked file
leaves no artifact. Nothing contradicts it; nothing confirms it. The consequence
claimed — that it is *"a workaround and not a fix"* — is self-evidently true of any
by-hand deletion.

### 49. *"found a defect in its own adapter within twenty minutes"* — **VERIFIED, bounded by artifacts**

Maker captures still on disk in the scratch tree: first clone `cursor.FR9sF1`
**13:48:09** → `cursor-clone.txt` **13:48:17** → `cursor-resume.txt` (the 357-byte
trust refusal, i.e. the defect) **13:48:33** → COORD written **13:58**. Under ten
minutes end to end. Comfortably inside twenty.

### 50. Banner == the as-doored snapshot — **VERIFIED**. `cmp` silent; identical sha256; the window refuses on any drift (`cmp -s … || REFUSE`).

*Hygiene check I ran on my own account:* neither canary phrase leaked.
`grep -rl 'ZUCCHINI-7734\|PARSNIP-4419'` over the repository and over
`build/cursor-fix/` returns **0** files.

---

# SUMMARY

| # | claim | verdict |
|---|---|---|
| 2–8, 39 | every file-size, diff and trap figure; byte-for-byte reproduction | **VERIFIED** (all re-derived independently of the maker's script) |
| 9–13 | the trust gap, exit 1 / stdout 0 / stderr, the verbatim block, `--trust` vs `--force` | **VERIFIED** (driven from a fresh clone) |
| 15–16 | the 357/340 history; 340·355·357 at 49·64·66, linear | **VERIFIED** (+ my own fourth point, 345 @ 54) |
| 17–20 | the two falsified claims; *installed* vs *on `PATH`*; the door that refused the flattening | **VERIFIED** |
| 21–25 | the canary; the negative control; zero tool calls; the three-arm control | **VERIFIED** (canary and control reproduced with my own phrase; **all three arms driven**, closing the door's PARTIAL) |
| 26–28, 30–31, 33, 35–38 | §6's quote and its correction; both `fix_plan` quotes; the header quote; 163/449; the log supersession; nine reports; ruling 6 on `evidence/` | **VERIFIED** |
| 40, 42–47, 49–50 | `pgrep`/`node`; 3+3+2=8; the predecessor's split; `.gitignore`; twenty minutes; the doored snapshot | **VERIFIED** |
| 1 | *"2 tracked files change and a third is appended to"* | **FLAGGED** — the diff is 4 paths; `fix_plan.md` +109 −0 is uncounted |
| 14 | *"NO BYTE COUNT IS GIVEN FOR THAT STDERR"* | **FLAGGED** — three byte counts follow in the same paragraph; no constant is asserted, and the adapter has the same shape |
| 34 | *"The real reason is ruling 6"* | **FLAGGED** — ruling 6 is real and correctly quoted, but its subject is `evidence/` and *someone else's* record; extending it to this ledger's own banners is new here and stated as settled |
| 48 | the removed untracked `.DS_Store` | **COULD NOT VERIFY** |
| **29 + 32** | ***"not because that file is append-only, which it is not… the one append-only declaration in the campaign names `session/HANDOFF_LOG.md`, not this file"*** | **REFUTED** |

**The refusal in one line.** `exchange/THE_HANDOFF.md` §2.3 — *"**`fix_plan.md` is
APPEND-ONLY.** A landing may add lines; it may not remove or reorder one"* — sits
under THE WALLS in the file this landing edits and leaves standing; `session/STATE.toml:349`,
§4.7, §7.3, `DECISIONS.md:4682` and two records-door briefs say the same; two
declarations (not one) name `HANDOFF_LOG.md`. The banner denies a rule the campaign
declares in at least five places by name, and the denial also rides into the
append-only log, where it can never be edited out.

*A cure need not reopen anything else.* Every other sentence in this banner stands,
including the behaviour this one was written to justify: not editing the two figures
is what §2.3 commands. Only the reason has to stop being *"that rule does not exist."*

*(Round 1 verdict line, superseded by round 2 below: BANNER REFUSED.)*

---
---

# ROUND 2 — the cure, re-driven

**What was doored.** Same path, **8,058 bytes**, sha256
`2a9434ae89c39fbd493719ddb0b74a002feaf430cca9e0077b84b3ee875857ed`.
`banner-cursor-as-doored.txt` byte-identical (`cmp` silent, same sha).

**Scope of the re-drive.** I diffed the two banners rather than assume what moved:
**exactly three regions changed** — the opening file count, the byte-count heading, and
the supersession paragraph (which split into two). Everything else is byte-identical
to what round 1 drove, and the staged package is untouched
(`build/cursor-fix/…/cursor.md` mtime 14:28, `…/THE_HANDOFF.md` 14:47 — both before the
cure; shas `d9df4d8b…` and `7450a158…`). **All 45 of round 1's VERIFIED claims stand on
bytes that did not move**, and I re-ran the filler to confirm the new bytes derive from
the same measurements.

```
$ FILL_OUT=<scratch> python3 fill-copy2.py --write
DIFFADD 79 · DIFFDEL 9 · HANDOFFADD 13 · HANDOFFDEL 3 · NEWBYTES 10,294 · NEWLINES 169 ·
NEWTRAPS 8 · OLDBYTES 6,119 · OLDLINES 99 · OLDTRAPS 5 · PKGFILES 2
-- wrote <scratch>/repro2.txt (8058 bytes)
$ cmp <scratch>/repro2.txt build/banner-cursor.txt → IDENTICAL   (sha 2a9434ae89c3…)
```

And the block that actually lands round-trips back to the doored bytes:

```
$ python3  # extract the blockquote under ## Now from the landed clone, unwrap, rejoin
landed block round-trips to the doored bytes: True
landed bytes: 8058   doored bytes: 8058
```

---

## R2·1 — The round-1 refusal: **CURED, and cured at the root**

### The denial is gone from the banner

```
$ grep -c 'which it is not\|not append-only\|NOT append-only' build/banner-cursor.txt  → 0
```

The only surviving use of the door's evidence is the honest one: *"its own header says
'checked items are pruned once their proof is in the record' and … **163 of its 449
commits deleted lines**. Both of those facts are true and were re-driven."* Both are —
`fix_plan.md:6` verbatim, and 449/163 by `git log --numstat` (round 1, claims 30–31).

### The declaration is now stated as the rule, and the cite is exact

*"`exchange/THE_HANDOFF.md`:532 states the rule under THE WALLS — *"**`fix_plan.md` is
APPEND-ONLY.** A landing may add lines; it may not remove or reorder one"*"* — **VERIFIED**

```
$ sed -n '532,534p' exchange/THE_HANDOFF.md                    # main
- **`fix_plan.md` is APPEND-ONLY.** A landing may add lines; it may not remove
  or reorder one. The records door checks this by asserting zero deletions and
  that every base line survives in order.
$ sed -n '532,534p' build/cursor-fix/exchange/THE_HANDOFF.md   # the staged copy — same
```

The quote is verbatim to the sentence boundary; the truncation before *"The records
door checks this…"* drops nothing that changes the rule. §2.3 sits under §2, **THE
WALLS**, one bullet below the immutable-migrations rule — the framing is accurate to
what §2.3 says, not to what the landing needs it to say. **And the line number
survives the landing**: this landing's only hunk in that file is at 1408, below 532, so
`:532` still resolves in the landed bytes. (I checked, because a cite into a file the
same landing edits is exactly where a line number rots.)

### The tension is surfaced, not settled — **accurate**

*"So the declaration stands and the tension with the header and the history is **the
founder's to resolve, not this landing's**. Nothing here turns on it: this landing
deletes nothing from that file under either reading."*

The second sentence is a fact and it holds: dry run reports `fix_plan: +123 -0`. The
first is a scoping decision, not a factual claim — and I note for the record that it is
a *choice*, not a constraint: `exchange/THE_HANDOFF.md` is not in §22's five sealed
executable blocks and this landing edits it. The banner does not claim otherwise; it
says the tension is his to resolve, which is a deferral a reader can weigh. **Not a
finding.**

### The denial is gone from the window's refusal message and comment

```
$ grep -c 'which it is not\|NOT append-only\|not append-only' build/free-tree-window-cursor.sh → 0
$ sed -n '134p' build/free-tree-window-cursor.sh
REFUSE: … THE_HANDOFF.md:532 states the rule under THE WALLS: fix_plan.md is
APPEND-ONLY, a landing may add lines but may not remove or reorder one.
```

Accurate to §2.3.

---

## R2·2 — The three flags: **all three CURED**

| flag | cured text | driven |
|---|---|---|
| file count | *"2 tracked files are rewritten, a third is appended to, and this banner is the fourth path in the diff — **four in all.**"* | dry run: package **2 files copied**, one log entry appended, banner inserted, `git status --porcelain` → **4** paths. "Rewritten" is literal — the window `cp`s whole files. **VERIFIED** |
| byte count | *"NO BYTE COUNT IS ASSERTED AS A CONSTANT FOR THAT STDERR, ON PURPOSE — the figures below are the evidence that it varies, not a value to rely on."* | No constant is asserted anywhere in the banner or the adapter; the three figures are now explicitly labelled as evidence of variance. The headline no longer contradicts its own paragraph. **VERIFIED** |
| ruling 6 | *"…and ruling 6's principle **points the same way**"* — §2.3 is the rule | "The real reason is ruling 6" is gone. Ruling 6 now corroborates rather than grounds, and its one load-bearing use (`evidence/` untouched, round 1 claim 38) is where the ruling's own text puts it. **VERIFIED** |

---

## R2·3 — What you asked me to drive: does anything still lean on the withdrawn denial?

**Yes. One thing does, and it is blocking.**

### **REFUTED — the withdrawn denial left an orphaned fragment in the window's generated `HANDOFF_LOG.md` entry**

The banner's bytes are clean. The **window** is not. `build/free-tree-window-cursor.sh`
lines 98–99 of the log-entry heredoc:

```python
"  WALLS as append-only, and a landed banner is in any case a record correct\n"
"  at the moment it stamped. Nothing under\n"          ← new line added by the cure
"  header says checked items are pruned. Nothing under\n"   ← OLD line, never removed
"  `evidence/` was touched: those are landed records, correct when they\n"
```

The cure replaced *"That file is **not** append-only: its own"* but left the line that
continued it. What lands, read wrap-safe out of the appended entry in a dry-run clone:

```
$ sed -E 's/^[[:space:]]*//' <clone>/session/HANDOFF_LOG.md | tail -14 | tr '\n' ' ' | tr -s ' '
… a landed banner is in any case a record correct at the moment it stamped.
  Nothing under header says checked items are pruned. Nothing under `evidence/`
  was touched: those are landed records, correct when they stamped, …

$ grep -n 'Nothing under' <clone>/session/HANDOFF_LOG.md
63:  at the moment it stamped. Nothing under
64:  header says checked items are pruned. Nothing under
```

**"Nothing under header says checked items are pruned."** is not English, is true of
nothing, and is the orphaned evidence-half of the very denial this cure withdrew —
`"Nothing under"` duplicated, its object stolen by the leftover line.

**Why this is the refusal and not a typo.** It lands in `session/HANDOFF_LOG.md`, the
one file this campaign has established is append-only — `START_HERE.md:34`,
`.cursor/rules/libration-campaign.mdc:23`, and the log's own header *"Never edit an
entry; a correction is a new entry pointing back at the one it corrects."* **A garbled
sentence written there can never be removed, only superseded by another entry saying
the previous one was garbled.** The banner's own new paragraph names precisely this
hazard — *"would have ridden into `session/HANDOFF_LOG.md`, which is append-only, where
it could never have been removed"* — in the past conditional, as a thing avoided. The
denial's *clause* was avoided; its *wreckage* was not. This is round 1's finding
recurring one layer down, in the file round 1 said it must not reach.

**Nothing else leans on it.** I swept for residue and found none anywhere else:

```
$ grep -c 'which it is not\|not append-only\|NOT append-only' build/banner-cursor.txt        → 0
$ grep -c  … build/free-tree-window-cursor.sh                                                → 0  (the phrase; the wreckage is a fragment, so a phrase grep misses it)
$ grep -rn 'append-only\|pruned' build/cursor-fix/
  THE_HANDOFF.md:81, :456, :1118, :1716, :2093   ← all pre-existing, none touched by this landing
```

The staged `THE_HANDOFF.md` still carries `:1118` and `:1716` saying `fix_plan.md` is
append-only, consistent with the banner's new position rather than against it.

*Mechanism note, not a claim:* the window's read-back checks the **banner** is present
whole and wrap-safe (`grep -c 'Workspace Trust Required'` → 1) and that `fix_plan.md`
lost no lines, but **it has no check at all on the entry it generates**. That is why a
broken string edit in the heredoc reached a dry run and printed nothing.

*Cure must satisfy:* delete the stranded `"  header says checked items are pruned. "`
from the heredoc, leaving one `Nothing under` — and read the generated entry back
wrap-safe before landing, because a heredoc edit is the one place in this window that
nothing checks.

---

## R2·4 — And one thing you did not ask about, in the new paragraph

### **FLAGGED — *"a banner door found the rule stated in `THE_HANDOFF.md` twice"*. It is stated three times.**

The banner attributes a count to me. My count was three, not two:

```
$ python3   # flatten THE_HANDOFF.md wrap-safe, find every "append-only" within 170 chars of "fix_plan"
:532   §2.3 Immutable history — "**`fix_plan.md` is APPEND-ONLY.** A landing may add
       lines; it may not remove or reorder one."
:1118  §4.7 What a records door checks — "`fix_plan.md` is append-only (zero deletions,
       every base line present in order)"
:1716  §7.3 A warning about `fix_plan.md` — "It is long and **append-only**."
```

(Line numbers from the staged copy; `:1706` in `main` — §7.3 sits below the §6 hunk and
moves by ten.) **Three sites, not two.** The rest of the list is exact:
`STATE.toml:349` (*"fix_plan.md is 18,000-plus lines and APPEND-ONLY (a landing may add
lines, never remove or reorder one)"*), `DECISIONS.md:4682` (*"the decision record lives
as dated banners in `fix_plan.md`** (append-only, tail-ordered)"*), and *"mirrored in
the pair's own tail"* is precise on both readings — `AGENTS.md:277–285` of 285 lines and
`CLAUDE.md:274–282` of 282 lines, byte-identical, and each running to its file's **last
line**. (Corrected in this report after re-measuring: I first wrote 286 and 283, one
past the end of each file.)

**Non-blocking, and it errs in the safe direction** — the sentence understates its own
supporting evidence rather than inflating it, and the conclusion it supports is
unaffected. But it is a count over a population stated as exact, which is the class of
defect this campaign has been refused for repeatedly, so it is recorded rather than
waved through. *"three times"* closes it.

---

## ROUND 2 SUMMARY

| | |
|---|---|
| Round 1's refusal (R1: the append-only denial) | **CURED — at the root, not the edge.** The denial is withdrawn from the banner, the window's refusal message and its comment; §2.3 is cited as the rule and quoted verbatim; the contradiction with the header and the history is surfaced and deferred to the founder |
| Round 1's three flags (file count · byte count · ruling 6) | **ALL THREE CURED** |
| Round 1's 45 VERIFIED claims | **STAND** — the diff shows exactly three changed regions; the staged package did not move; the banner reproduces byte-for-byte and the landed block round-trips to it |
| Does anything still lean on the withdrawn denial? | **YES — one thing.** The window's log-entry heredoc kept the denial's orphaned second line: the append-only `HANDOFF_LOG.md` would receive *"Nothing under header says checked items are pruned."* **REFUTED** |
| *"stated in `THE_HANDOFF.md` twice"* | **FLAGGED** — three times (`:532`, `:1118`, `:1716`); understates, does not inflate |

**The refusal in one line.** The banner is clean and correct; **the window is not.** A
broken string edit in its log-entry heredoc would write a meaningless sentence — the
wreckage of the withdrawn denial — permanently into `session/HANDOFF_LOG.md`, the one
file that cannot be edited afterwards, which is the exact hazard the cured banner
credits itself with avoiding. One deleted line in the heredoc closes it, and the
banner's own bytes need no change for R2·3.

*(Round 2 verdict line, superseded by round 3 below: BANNER REFUSED.)*

---
---

# ROUND 3 — the orphan and the count, re-driven

**What was doored.** Same path, **8,286 bytes**, sha256
`b4abccb2be974423810713064172cb19fc729f1933dd4e47cca36c7bb7040f55`.
`banner-cursor-as-doored.txt` byte-identical. Reproduces from the filler:

```
$ FILL_OUT=<scratch> python3 fill3.py --write   → wrote repro3.txt (8286 bytes)
$ cmp repro3.txt build/banner-cursor.txt        → REPRODUCES IDENTICAL
$ shasum -a 256 repro3.txt                      → b4abccb2be97…
```

**Scope.** Diffed against round 2's bytes: **exactly one region moved** — the sentence
that counts the declarations. Everything else is byte-identical to what rounds 1 and 2
drove.

---

## R3·1 — Round 2's refusal: **CURED, and I drove the guard rather than reading it**

### The orphan is gone

```
$ sed -n '92,101p' build/free-tree-window-cursor.sh
    …"  at the moment it stamped. Nothing under\n"
    "  `evidence/` was touched: those are landed records, correct when they\n"…
```

The stranded line is deleted. The produced entry, read wrap-safe out of a dry-run clone:

> …and a landed banner is in any case a record correct at the moment it stamped.
> **Nothing under `evidence/` was touched:** those are landed records, correct when they
> stamped, and ruling 6 refuses editing one so a later landing agrees with it.

Dry run: `dirty paths: 4` · `banner present whole and wrap-safe: 1` ·
`generated log entry: well-formed (265 words)`.

### The new guard is real, not a decoy — I made it fail

A guard nobody has seen refuse is a claim. I mutated the window twice and ran each
against its own fresh clone, capturing the exit code directly rather than after a pipe.

**Mutation A — the exact orphan restored.** The guard **REFUSES**:

```
exit=1
REFUSE: the generated log entry is malformed: ['Nothing under header']['Nothing under']
        It lands in an append-only file and cannot be edited out.
```

**Mutation B — the same failure class, different words.** A stolen object spliced
elsewhere in the heredoc, producing *"…puts that file under THE **reason of record.
Nothing here is edited under THE** WALLS as append-only, and…"*:

```
exit=0
   generated log entry: well-formed (274 words)
```

**The guard passes it, and the garbled sentence lands in the append-only file.**

*So:* the guard genuinely fires on the instance it was written for — that half is
**VERIFIED**, and it is the half that matters today, because the artifact it guards is
currently correct. But it is keyed to *that instance*, not to its class: `bad` is a
four-item literal list and `dup` is a repeated-bigram check filtered to a hardcoded
allowlist of three bigrams. Two of the four literals are additionally unreachable by
construction — `flat = " ".join(entry.split())` collapses whitespace, so
`"Nothing under  "` (two spaces) and `"  ."` can never match:

```
$ python3 → flat contains a double space: False
```

**FLAGGED, non-blocking.** The window now checks the prose it writes, which is the
structural point and it is genuinely fixed. What it does not yet have is a check that
would catch the *next* splice. That is a note for the next hand, not a reason to hold
this landing — the entry that lands today is well-formed and I read it whole.

---

## R3·2 — The count: **CURED, and your second sweep is right**

*"…found the rule stated in `THE_HANDOFF.md` **three times** — §2.3 at :532, §4.7 at
:1118, and §7.3 at :1706, whose heading is "A warning about `fix_plan.md`" and whose
next line reads "It is long and **append-only**" — a form a literal-phrase grep does not
see."* — the count is **VERIFIED**, and the diagnosis of why a grep misses the third is
correct and worth having in the record.

```
$ sed -n '532p;1118p;1704p;1706p' exchange/THE_HANDOFF.md          # main
 532: - **`fix_plan.md` is APPEND-ONLY.** A landing may add lines; it may not remove
1118:    `fix_plan.md` is append-only (zero deletions, every base line present in
1704: ### 7.3 A warning about `fix_plan.md`
1706: It is long and **append-only**. Its `## Now` heading carries the top open
```

The third statement's subject is the pronoun *"It"*, resolved only by the heading two
lines above — so any pattern requiring `fix_plan` adjacent to `append-only` cannot reach
it, exactly as you describe. Same shape as a symbol grep missing an aliased import.

*Hairline, not a finding:* main:1706 **is** the *"It is long and **append-only**"* line;
the heading is at 1704. So *"§7.3 at :1706 … whose next line reads 'It is long and
append-only'"* cites the statement and then describes it as the line after the heading —
both true, but the same line, and a reader who takes `:1706` for the heading will expect
the sentence at 1707.

---

## R3·3 — **REFUTED: `:1706` is a line number this landing itself falsifies**

The banner cites three line numbers into `exchange/THE_HANDOFF.md`. **This landing edits
that file.** Its one hunk:

```
$ git diff --no-index -U0 <main blob> build/cursor-fix/exchange/THE_HANDOFF.md | grep '^@@'
@@ -1411,3 +1411,13 @@        →  +13 −3, net +10 for everything below
```

Measured on both sides:

| cite | in `main` | in the **staged** file — i.e. after this lands | verdict |
|---|---|---|---|
| §2.3 `:532` | the rule | `532` — identical | **stable** (above the hunk) |
| §4.7 `:1118` | the rule | `1118` — identical | **stable** (above the hunk) |
| §7.3 `:1706` | *"It is long and **append-only**"* | **`1716`**; `1706` now reads `\| The adjudication record \| evals/records/ — read before reporting anything as…` | **ROTS** |

```
$ sed -n '1706p;1714p;1716p' build/cursor-fix/exchange/THE_HANDOFF.md
1706: | The adjudication record | `evals/records/` — read before reporting anything as
1714: ### 7.3 A warning about `fix_plan.md`
1716: It is long and **append-only**. Its `## Now` heading carries the top open
```

**Why this is blocking and not a nit.** The banner is not a working note — it is the top
blockquote under `## Now` in the campaign's declared restore point, read by every
resuming hand *after* the landing. At the only moment it is ever read in the tree it
lives in, one of its three citations points at a table row about `evals/records/`. And
the banner states the governing principle **three sentences later, in the same
paragraph**:

> *"…it quotes them rather than citing line numbers, **because inserting this banner
> moves every line number below it**."*

The principle is right; it was applied to `fix_plan.md` and not to the other file the
same landing shifts. This is the campaign's known species of stale number — the one that
is true when written and made false by the act of landing it — and it is the species a
banner door exists to catch, because nothing downstream re-derives it.

*Cure, and it is small.* The banner already cites §7.3 by section **and by heading**
(*"whose heading is 'A warning about `fix_plan.md`'"*), which is a citation that survives
any shift. Dropping `:1706` costs nothing and loses no precision. (`:532` and `:1118` may
stay — both are above the hunk and I verified both in the staged bytes.) If a number is
wanted, `:1716` is the one a reader of the landed tree will need — but the heading alone
is the lazier and more durable fix, and it is already written.

---

## R3·4 — The ruling you asked for: **yes, add it. One clause, not a sentence.**

You asked me to rule rather than let you decide, so: **add it.** Not because the banner
is false without it — it is not, and this is **not a refusal ground**. Three reasons,
shortest first.

1. **"Not this landing's" is a scope word doing an authority word's job.** A reader who
   has just been told the rule is stated three times *in doctrine* will read "the
   founder's to resolve" as "his to resolve" — a wall. It is a choice.
   `exchange/THE_HANDOFF.md` is not in §22's five sealed executable blocks, and this
   landing edits it. Nothing in the banner corrects that reading.
2. **This campaign has a name for rendering a rung as a higher one.** E14.1's ledger-tense
   rule exists because queued acts got written as done. A deferral written as a
   constraint is the same shape one notch smaller, and this banner's own subject is a
   hand that took a door's conclusion as settled without driving it.
3. **It costs one clause and reopens nothing.** It does not pick a side; it labels the
   side-stepping.

Your reason for deferring is sound and I would keep it — picking a side would be this
hand overwriting a rule stated three times in doctrine inside a landing about a CLI
flag. Say that, and say it was available:

> …is **the founder's to resolve, not this landing's — this hand could have edited that
> sentence and deliberately did not, because a landing about a Cursor flag is not where
> a standing rule gets overwritten.**

Take it or leave it: the banner is not refused over this either way.

---

## ROUND 3 SUMMARY

| | |
|---|---|
| Round 2's refusal (the orphaned fragment) | **CURED.** Line deleted; the produced entry reads cleanly; I read it whole, wrap-safe, out of a dry-run clone |
| Round 2's structural point (the window never checked its own prose) | **CURED and DRIVEN** — mutation A makes the new guard refuse, exit 1, reason stated |
| The new guard's reach | **FLAGGED** — mutation B, same class, different words, passes at exit 0 with a garbled sentence bound for the append-only log; two of its four literal patterns are unreachable after whitespace collapse. Non-blocking: today's entry is well-formed |
| Round 2's flag (*"twice"*) | **CURED** — three, all three cited, and the reason a grep misses the third is now in the record |
| §2.3 `:532` · §4.7 `:1118` | **VERIFIED** in `main` and in the staged bytes — both above the hunk, both survive |
| **§7.3 `:1706`** | **REFUTED** — the landing's own hunk at 1411 moves it to `:1716`; after merge the cite points at a table row, in a record read only after merge, three sentences after the banner states the principle that forbids it |
| Everything else | **STANDS** — one region moved since round 2; the banner reproduces byte-for-byte from the filler |
| The deferral question | **RULED: add the clause.** Not a refusal ground |

**The refusal in one line.** Three cites, two of them above this landing's hunk and
solid; the third sits below it and is falsified by the merge that publishes it — and the
banner already carries the durable form of that citation, so deleting five characters
closes it.

*(Round 3 verdict line, superseded by round 4 below: BANNER REFUSED.)*

---
---

# ROUND 4 — the cite, the guard, and the clause

**What was doored.** Same path, **8,754 bytes**, sha256
`de322e4be36f85acba1073316ef3c9683793134a4d392a6f60a75dcb911d6aa5`.
`banner-cursor-as-doored.txt` byte-identical.

```
$ FILL_OUT=<scratch> python3 fill4.py --write  → wrote repro4.txt (8754 bytes)
$ cmp repro4.txt build/banner-cursor.txt       → REPRODUCES IDENTICAL
$ dry run → package 2 files · one entry appended · fix_plan: +132 -0 · dirty paths: 4
           banner present whole and wrap-safe: 1 · generated log entry: well-formed (265 words)
$ landed blockquote unwrapped and rejoined == the doored bytes → True
$ grep -c 'which it is not\|not append-only\|NOT append-only' banner → 0
```

**Scope.** Diffed against round 3: **one region moved** — the citation sentence and the
added clause. Everything else is byte-identical to what rounds 1–3 drove.

---

## R4·1 — Round 3's refusal: **CURED**, and no cite the landing falsifies survives

I swept for the class, not the instance — every line-number-shaped token in the banner:

```
$ grep -o ':[0-9]\{2,5\}' build/banner-cursor.txt | sort | uniq -c
   1 :1118
   2 :532
```

**Two, and only two.** The landing's one hunk in that file is `@@ -1411,3 +1411,13 @@`
(net +10). Both cites are above 1411 and I confirmed both in the **staged** bytes, which
is what a reader has after the merge:

```
$ sed -n '532p;1118p' build/cursor-fix/exchange/THE_HANDOFF.md
 532: - **`fix_plan.md` is APPEND-ONLY.** A landing may add lines; it may not remove
1118:    `fix_plan.md` is append-only (zero deletions, every base line present in
```

`:1706` is gone. I also checked every bare integer in the banner — **30 distinct tokens
in 46 occurrences**, counted rather than eyeballed
(`grep -o '[0-9][0-9,]*' | sort -u | wc -l`) — and each is a figure already driven in an
earlier round (99, 169, 6,119, 10,294, 79, 9, 13, 3, 5, 8, 340/355/357, 49/64/66, 163,
449, 2, 22, 532, 1118, 3+3+2, plus the date parts). **None is a line cite into a file
this landing shifts. VERIFIED.**

*(Corrected in this report before filing: I first wrote "all 24 of them" from reading the
list instead of counting it. A door that eyeballs a count it could measure is doing the
thing it refuses others for.)*

The new sentence's own claims check out: *"both above this landing's **only** hunk in
that file"* — it is one hunk, confirmed twice; *"shifts that line by **ten**"* — +13 −3,
net +10, and the heading moves 1704 → 1714 with the rule line 1706 → 1716.

---

## R4·2 — What you asked me to drive: **is §7.3 findable? YES — one hit, first try**

A heading is only a better cite than a line if a stranger can land on it. I ran what a
stranger holding the banner would actually type, against the **landed** bytes:

```
$ grep -Fc '§7.3'                              → 0 hit(s)
$ grep -Fc '7.3'                               → 1 hit(s)
$ grep -Fc 'A warning about'                   → 1 hit(s)
$ grep -Fc 'A warning about `fix_plan.md`'     → 1 hit(s)
$ grep -Fn 'A warning about `fix_plan.md`'
1714:### 7.3 A warning about `fix_plan.md`
```

**The quoted heading is a unique, exact, one-hit locator**, and it is the string the
banner puts in quotation marks — which is the string a reader copies. It is strictly
better than the line number it replaced: unique in a 2,252-line file, and immune to
every future shift. **VERIFIED.**

*Hairline, measured and disclosed rather than waved past:* the banner's own token
`§7.3` returns **0 hits**, because the file writes subsections as `### 7.3` and reserves
`§` for top-level `## §N ·`. This is not new and not uneven in the banner's favour —
`§2.3` also returns 0, while `§4.7` and `§6.1` return 1 each (as cross-references in
prose, not as headings). So the `§N.M` form is the campaign's referring convention, not
the file's heading syntax, and it has always been so. **It costs nothing here because
the banner supplies both forms and the quoted one resolves uniquely.** Worth knowing
only if a future cite ever gives `§N.M` *alone*.

---

## R4·3 — The guard: **materially better, driven — and it catches one splice shape, not two**

Round 3's guard caught the words of the last failure. This one catches a class. I drove
it with three mutations, applied **by line index in Python** rather than by `sed` —
your first harness failed its anchors on shell escaping and reported `exit=0` twice
against the unmutated script, and so did mine in round 3's first attempt, which is the
same decoy in two hands on the same afternoon. Exit codes captured directly, never
after a pipe.

| mutation | what it splices | result |
|---|---|---|
| **A** — round 2's original orphan | `"header says checked items are pruned. Nothing under"` restored | **exit 1** — `REFUSE: the generated log entry repeats ['nothing under'] close to itself` |
| **B** — round 3's same-class, different-words variant | a stolen object elsewhere in the heredoc | **exit 1** — `REFUSE: … repeats ['under the'] close to itself` |
| **C** — *new this round:* a **deletion**-shaped splice, no repetition at all | one heredoc line dropped outright | **exit 0** — `generated log entry: well-formed (252 words)` |

Mutation C is the finding. Dropping the line `"  now **three driven** — Claude Code,
Codex, Cursor — and `cursor.md` no longer\n"` writes this into the append-only log:

> …That was true when written. **It is says it was never observed.** **This log is
> append-only, so the earlier entry stands as written…**

The guard passes it and prints *well-formed*. **A splice has two shapes — text
duplicated and text dropped — and this check sees only the first.** Both are in your own
history of five.

*Cure, and it is one line using a number the guard already computes.* It prints
`(265 words)` and asserts nothing about it. Mutation C's entry is **252** — thirteen
words gone, silently. A floor on that count catches every deletion-shaped splice for
free:

```python
n = len(flat.split())
if n < 260: sys.exit("REFUSE: the generated entry is %d words; a line was dropped." % n)
```

**FLAGGED, non-blocking.** Two reasons it does not hold the landing: the entry that
lands today is **265 words and well-formed** — I read it whole, wrap-safe, out of a
dry-run clone — and this window is single-use for this landing, so the guard's reach is
this one entry, which is correct. The cure belongs in whatever window inherits this
pattern.

*Also cured as I asked:* the two literals that could never fire are gone
(`" ".join(entry.split())` collapses the whitespace they matched on). Confirmed:
`flat contains a double space: False`.

---

## R4·4 — The clause: **added, in the framing I ruled, and accurate**

> …is **the founder's to resolve, not this landing's** — and that is a choice, not a
> wall: `THE_HANDOFF.md` is not in §22's sealed set and this landing edits it, so this
> hand could have rewritten that sentence and deliberately did not, because a landing
> about a Cursor flag is not where a standing rule gets overwritten.

Every factual half holds: `THE_HANDOFF.md` is not among §22's five content-hashed
executable blocks (`.github/workflows/ai-code-gates.yml`, `.gitignore`,
`evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`), and this landing edits it
(one hunk at 1411). The deferral now reads as a deferral. **VERIFIED.**

---

## R4·5 — One new flag, and it is grammar, not fact

The rewrite left a dangling relative pronoun:

```
$ grep -o 'its heading is[^—]*' build/banner-cursor.txt
its heading is *"A warning about `fix_plan.md`"* and whose next line reads *"It is long
and **append-only**"*
```

*"its heading is X **and whose** next line reads Y"* — `whose` survived from round 3's
`"§7.3 at :1706, whose heading is X and whose next line reads Y"`, but its antecedent
went with the line number.

**FLAGGED, explicitly not a refusal ground.** Nothing is false, nothing is ambiguous,
and a banner door that refuses prose it dislikes is worth nothing. It is recorded for
one reason only: it is a splice artifact, in the same paragraph, in the same landing,
in a hand that has now named five of them — and the window checks the generated log
entry for exactly this damage while checking **nothing** of the kind on the banner,
which is the larger of the two artifacts and the one every resuming hand reads.
`and whose` → `and its` closes it, and needs no re-door of anything else.

---

## ROUND 4 SUMMARY

| | |
|---|---|
| Round 3's refusal (`:1706` rot) | **CURED.** Only `:532` and `:1118` survive; both above the hunk at 1411; both verified in the staged bytes. No number this landing falsifies survives anywhere in the banner |
| **Is §7.3 findable?** — the question you could not drive | **YES.** `grep -F 'A warning about \`fix_plan.md\`'` → **1 hit**, line 1714 of the landed file. Unique, exact, shift-proof — strictly better than the line it replaced. (`§7.3` alone → 0 hits; pre-existing notation, and the banner supplies both forms) |
| Round 3's guard flag | **CURED for the duplication class and DRIVEN** — mutations A and B both refuse, exit 1, with the offending bigram named. Dead literals removed |
| The guard's remaining reach | **FLAGGED** — mutation C (deletion-shaped splice, no repetition) passes at exit 0 and writes *"It is says it was never observed"* into the append-only log. One-line cure: assert the word count the guard already prints (265 vs C's 252). Non-blocking — today's entry is correct and this window is single-use |
| The deferral clause | **VERIFIED** — added in the ruled framing; every factual half holds |
| *"and whose next line"* | **FLAGGED** — dangling pronoun from the rewrite. Grammar, not fact. Not a refusal ground |
| Everything else | **STANDS** — one region moved; reproduces byte-for-byte; the landed block round-trips to the doored bytes |

**The call.** Fifty-two claims driven across four rounds. Every figure in this banner
reproduces from an independent measurement, every quotation matches its source
wrap-safe, every universal has been counted over its whole population, and the three
things I refused it for are cured at the root rather than at the edge — the last one by
deleting five characters, which is the cheapest correct fix available and the one the
banner already contained. What remains is one dangling pronoun and one guard that sees
half of a class, neither of which makes any sentence in this banner untrue.

BANNER SAFE
