<!-- the coordinator's record, not the door's own file -->

*This door returned its report as a message rather than writing a file. What
follows is the coordinator's record of it, written immediately on receipt:
every finding, the verdict `ROUND TRIP HOLDS`, and the door's own errors. Passages in
quotation marks are the door's words; everything else is the coordinator's
summary of them, and any finding the coordinator drove and refuted is marked as
such in place. Subject: the round-trip verification of the session architecture.*

---

# The round-trip verification — what an independent agent found — 2026-09-05

*Verdict: **ROUND TRIP HOLDS**. Most serious finding, in its own words: "`pause`
never clears the `[in_flight]` row, and a stale declaration is then reported as
`AGREE` by both `status` and `verify` — the one piece of state that is stored
rather than measured is the one piece that can lie to the next hand."*

*Its own summary of why it holds anyway: "almost nothing is stored, so almost
nothing can go stale." It cold-read the package and answered all seven exam
questions from it, scoring 10/10 on five, 9/10 on one, 7/10 on the trap.*

## THE INSTRUMENT — nine defects

1. **`pause` never clears `[in_flight]`.** The row is written only when
   `--in-flight` is passed and its status literal is hardcoded `"landing"`. A
   clean pause leaves the previous declaration standing.
2. **A stale declaration reads as `AGREE`, not as stale.** Being on any non-main
   branch is a corroborating signal, so `declared != none` plus any signal gives
   `AGREE`. The check cannot tell "a landing is in flight" from "you are on a
   branch". The verifier fabricated a false in-flight claim and both `status` and
   `verify` affirmatively validated it. Worse: the single dirty path corroborating
   the claim was `session/STATE.toml` itself — **editing the declaration creates
   the dirt that confirms it.**
3. **The in-flight renderer asserts three facts it did not measure.** With `git`
   off the PATH it prints `measured  clean tree, no open PR, on main` under a
   banner reading "every line below was measured just now". The JSON is honest;
   the human renderer is not. One line: the empty-`signals` fallback is
   unguarded, where the same literal elsewhere is guarded by `elif unknowns:`.
   **They fail in the reassuring direction.**
4. **`status` exits 0 with a destroyed state file** where the documented contract
   is exit 2.
5. **`verify` asserts `campaign.repo`, an absolute path to this machine, exists.**
   Repointed elsewhere it reds for a reason unrelated to the repository's health.
   *(Found independently before the verifier ran; see [[ARCH_FINDINGS_MINE]] §2.)*
6. **`resolve_repo` falls back to a hardcoded `DEFAULT_REPO`.** Run from a
   non-git directory it silently measured the real repository and reached real
   GitHub. It does print the path it used. Separately, `--help` states the
   precedence as parent-dir then `$LIBRATION_SESSION_REPO`; the code checks the
   environment first.
7. **Four of six mutations killed nothing.** `status` printing a remembered
   commit **survived** — it printed `commit deadbee` under "measured just now"
   with the suite green. The in-flight reassuring fallback **survived**. Making
   every PIN row report OK **survived**, and with it a corrupted `CARD_SHA256`
   printed `PASS` with `got` and `want` visibly different on the same line.
   Making every SEALED row report OK **survived**, and a **deleted `loop.sh`**
   printed `PASS SEALED loop.sh exists`.
8. **`--selftest` is a tautology.** It overwrites one already-passing row's
   recorded boolean and asserts the boolean is False; the predicate is never
   re-evaluated against a falsified world. It catches a broken reporting
   pipeline and nothing else. Only `FILL` and `MIRROR` have tests that catch a
   broken predicate.
9. **One test is dead on every machine.** The test pinning the folded-in mirror
   check against its sibling searches two paths; the file ships at a third. It
   always skips. Pointed at the real path it passes, so this is a latent hole,
   not live drift.

## THE ROUND TRIP — two gaps

*[Maker's note, added before landing and not by this door: the heading says
two; three findings follow — 10, 11 and 12. A records door caught it. The
door's own words are left exactly as written; only this note is added.]*

10. **`resume` never reads or names `session/HANDOFF_LOG.md`.** `--note`, whose
    help text is "what was done", is written only to a file the resume flow never
    mentions, and `pause`'s own closing paste tells the next hand to run two
    lines that go straight past it. *(Found independently; see
    [[ARCH_FINDINGS_MINE]] §1, which also found START_HERE and 0 of 8 adapters
    name the file.)*
11. **`resume` writes no log entry**, though the log's own format spec mandates
    `<pause|resume>` as a field. Machine-written entries omit the type field the
    hand-written template carries. Pausing twice without resuming is silent.
12. **With `gh` unreachable a clean pause is impossible** — the hand is forced
    into `--in-flight`, which stamps `status = "landing"` and manufactures a
    false in-flight state. Correct refusal, wrong escape hatch.

## THE ADAPTERS AND RULE FILES — ten defects

13. **`.devin/rules/` and `.windsurf/rules/` hold the wrong file entirely.** Both
    are byte-identical to `session/harness/windsurf.md`, where that adapter
    prescribes a seven-line rule opening `trigger: always_on`. **No frontmatter
    means activation is undefined and the rule may never fire.** Neither points at
    `START_HERE.md` in its own voice. The Cursor rule is properly formed.
14. **`cursor.md` names `session/harness/cursor-rules.mdc` as the verbatim source
    of the installed rule. That file does not exist** — the package's own named
    failure mode, quoted in `generic.md`: a rule naming a path that does not exist
    protects nothing and fails silently.
15. **Three section-1 statements are false against the tree that ships them** —
    "the repository has no `.cursor/` directory" and, twice, "the repository has
    neither `.devin/` nor `.windsurf/`", the latter asserted by a file sitting
    inside `.windsurf/rules/`.
16. **`codex.md`'s cron evidence is wrong.** "Zero `cron` strings in the binary"
    is true of the JS shim and false of the native binary, which has seventeen,
    all incidental. The conclusion (no scheduler) is right; the evidence is from
    the wrong file.
17. **`bare-terminal.md` carries no source line at all**, and makes the most
    aggressive negative claim in the package — "a scheduler exists here and
    nowhere else" — converting three siblings' explicit COULD NOT VERIFY into
    proven absence. It also contradicts `claude-code.md`; both are unsourced.
18. **`aider.md`'s trap 4 names the wrong hazard.** Later files take priority, so
    a home-directory config loses; the real hazard is a config in the current
    directory.
19. **Eight hardcoded absolute paths across four adapters**, plus five in
    `THE_HANDOFF.md`. Four adapters use relative paths throughout, which is the
    proof it was avoidable. Boot commands must name an absolute path; the rest
    need not.
20. **No `session/harness/devin.md` and `devin` is absent from `START_HERE.md`'s
    list**, so a Devin operator is routed to the generic adapter while a
    purpose-written one sits under a name they would not look for.
21. **Law (b) is presented as one universal law but stated at four different
    scopes**, and three adapters affirm a human can be asked interactively.
22. **A wording divergence**: `START_HERE.md` says "per-harness charter",
    `codex.md` says "per-session charter".

## THE COUNTS — one serious defect

23. **REFUTED BY THE COORDINATOR — not a defect.** The verifier reported that
    "the package carries two different merged-pull-request numbers": the mirrored
    pair says 102, `THE_HANDOFF.md` says "ninety-eight merged pull-request
    subjects" in two places. Read in context, both handoff passages narrate **an
    act of reading on 2026-09-04** inside the errors ledger — "Reading
    ninety-eight merged pull-request subjects that narrated a loop closing arc by
    arc, I wrote *the loop runs end to end*" — and are not a claim about how many
    exist now. Driven: `gh pr list --state merged --limit 400 --json
    number,mergedAt` gives **98 merged before 2026-09-05** and **0 merged on
    2026-09-04**, so ninety-eight is exactly the number that existed on the day
    the error was made. The two figures are a dated act and a dated measurement,
    both true, and neither needs curing. The verifier's own hedge — "both dated,
    both true once" — was accurate; the framing around it was not, and a hedge
    that does not survive its own headline is the failure this campaign has
    already recorded. **No change.**
24. **The command the pair publishes to reproduce its number does not reproduce
    it.** `gh pr list --state merged` silently defaults to `--limit 30` and
    returns 30. Measured properly it is 102 merged and 16 closed unmerged, which
    two independent oracles agree on. *(Re-derived here before the verifier ran,
    with `--limit 400`; the defect is in the published command, not the number.)*

## WHAT IT COULD NOT CHECK

Seven of eight harnesses are not installed, so every claim about Cursor, Aider,
Copilot, Windsurf and Devin is vendor documentation — which the adapters
themselves declare. Whether a rule file actually loads at boot cannot be verified
without running those tools. The landing ceremony end to end was out of scope.

## ITS OWN ERRORS, IN ITS OWN WORDS

It reported 30 merged pull requests before catching that `gh` had capped it, and
says that catching its own instance is what let it find the same defect in the
package. It nearly reported a verbatim quotation as unsourced because its grep
missed a phrase that wrapped across two lines — "which I had read an hour earlier
and still broke". It misread exit codes twice by reading a pipe's status.
