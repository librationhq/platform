<!-- the coordinator's record, not the door's own file -->

*This door returned its report as a message rather than writing a file. What
follows is the coordinator's record of it, written immediately on receipt:
every finding, the verdict `DO NOT LAND`, and the door's own errors. Passages in
quotation marks are the door's words; everything else is the coordinator's
summary of them, and any finding the coordinator drove and refuted is marked as
such in place. Subject: the door on the mirrored pair and the revised handoff.*

---

# The door on the mirrored pair and the revised handoff — 2026-09-05

*Verdict: **DO NOT LAND**. It reviewed `CLAUDE.md`, `AGENTS.md` and the revised
`exchange/THE_HANDOFF.md`, drove a large body of claims that hold, and returned
eleven that do not. Its own two errors are recorded at the end, in its words.*

## THE HEADLINE — a claim of machine enforcement that no machine makes

The pair says: *"A landing that changes one file and not the other does not go
green."* **Nothing runs that check.** Driven by the coordinator after the door
reported it:

```
grep -rn 'mirror\|CLAUDE.md' scripts/land.sh evals/run_evals.py .github/workflows/ai-code-gates.yml
   -> one comment line about a pin, nothing that runs a mirror check
grep -c 'session.py' scripts/land.sh evals/run_evals.py       -> 0  0
```

`tools/session.py verify` holds the mirror check and **the gate never calls it**.
A landing that edits one half and not the other goes green today. This is the
worst defect the campaign found tonight, because it is the shape the campaign
exists to refuse: a document asserting that an instrument stands behind it when
no instrument does.

**The cure is available and cheap.** The gate and CI both run
`unittest discover -s packages/spine/tests`, so a test file placed there that
reads the repository's own two files and applies `check_mirror` to them *is* run
by both oracles, and the claim becomes true rather than being softened.

## THE REST, ranked as the door ranked them

1. **§7.1 asserts a landing in the past tense that has not landed** — "*now
   includes* the evidence … the captures, the door reports and the briefs *are*
   under `evidence/`" — in the very sentence that warns a banner door once caught
   this same sentence doing this same thing. `evidence/` is on no branch reachable
   from `main`; pull request #119 closed unmerged.
2. **§2.1's "already spent"** is contradicted by §1.4, §3.13, `STATE.toml` and the
   workflow.
3. **§3.14 quotes a mid-report tally as final.** It says "ten refutations across
   seven refusals", which is the sentence the banner door wrote at its first SAFE.
   The door then reopened: `grep -c 'BANNER REFUSED'` is **8**, and the
   refutations reach **⑫**. Eight refusals is four times the campaign's own
   "three attempts means the record is confused" threshold.
4. **An undisclosed edit to LAW 3 under a "byte for byte" claim.** The pair says
   THE LAWS survive byte for byte; one line changed, `this file)` becoming
   `AGENTS.md)`. The change is necessary and the same length, and the file
   discusses the self-reference — but it does not say the law's own bytes moved.
5. **The §22 sealed-set attribution** — twelve paths presented as machine-checked
   where only five executable blocks carry a content hash. The other seven are
   checked for existence only.
6. **§9.2b: "`exchange/check_handoff.py` is deleted in this landing" is now simply
   false** — it is on `main`, because the landing that removes it has not landed.
7. **§1.1: "Four other subcommands sit beside it" — it is five.** `--help` prints
   six: `status, verify, doctor, docket, pause, resume`. The table beneath shows
   four rows only because it merges `pause · resume`.
8. **§4.3: "The captures themselves carry no wall-clock line" — all 43 carry
   one.** `grep -l 'Start at' land-capture-*.txt | wc -l` is 43 of 43. The second
   half of the sentence holds.
9. **§6.4 contradicts the campaign's own landed record.** The handoff says four
   sub-agents were *killed* by a provider limit and that resumption with full
   context is *unverified in every harness*. The landed banner says they were
   *stopped once and resumed by message with their context intact, none
   restarting*. The count holds; the verb and the verification status do not.
10. **The closed-unmerged figure is stale**: 16 in the text, **17** now that #119
    is closed, driven three ways.
11. **The gstack block and `@START_HERE.md` sit outside the harness fence**, both
    being things true of one tool carried in the shared body.

## WHAT IT DROVE AND FOUND SOUND

The §2.1 byte table (eleven asserted sizes, all exact) · both phantom paths
absent · 33 sheets · 4 founder-lane files · 123 migrations, next 0124 · worker id
266 · §3.2's three commits and their verbatim quotation · §3.3's four pull
requests · §3.5's three closed unmerged · **§3.7's "ninety-eight merged subjects,
read 2026-09-04" — exactly 98 as of end of 2026-09-04, correctly dated**, which
independently confirms the coordinator's refutation of the round trip's finding
23 · §3.11's guard and its aliased import · §3.14's `62 of 66` and its `163` ·
§4.2's 78 columns · §4.4's six kills in every cell · §4.5's nine check runs by
name · §5's eight adjudications · §6's eight adapters with five identical
sections · §6's "only two harnesses locally verifiable" · §9.1's two pins ·
§1.3's six books and the literal placeholder · §1.4's eight named rulings ·
§1.5's 4s-versus-6.0s covenant-and-code disagreement.

Four counts could not be oracled at all and are flagged rather than called wrong:
§8's `+107/+87`, §3.16's "six landings lost this way", §3.16's "thirteen rounds"
where the record shows fourteen and is likely understated, and §4.3's "9 to 12
minutes", which holds against all three surviving durations.

## ITS OWN ERRORS, IN ITS OWN WORDS

*"**Item (j).** I wrote '§7 DURABILITY — every path exists. No misses.' I had
tested the working tree and the staged directory, not `main`. Against `main`,
eleven §7.2 targets are absent … I checked the wrong population and reported a
clean result from it."*

*"**The closed-unmerged count.** I first measured 16, could not reproduce it, and
drove it three ways to 17. The seventeenth is #119 — the same landing whose
failure I then missed. Both errors have one root: I read the disk and the branch
instead of asking what `main` actually carries."*
