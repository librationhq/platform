# Finding (mine, held pending the fifth records door): the gate-run count has no moment

**Status when written:** PR #123 open, CI running, records door `acdc9df7ce9e8454f` running.
Held rather than sent — a finding sent before its door returns is a listed past error.

## The sentence, verbatim from `git show d8b991ea:fix_plan.md`, line 141

> The gate has run **six** times for it — one RED on `pii-lint`, four GREEN that
> opened those four, and **one killed by the operating system for low memory**,
> the seventh killed gate in this campaign and the first with a measured cause

## The measurement

Eight captures exist for this landing (`land-capture-evidence*.txt`):

| # | file | outcome |
|---|---|---|
| 1 | land-capture-evidence.txt | RESULT: RED (`pii-lint`) |
| 2 | land-capture-evidence-2.txt | RESULT: GREEN → #119 |
| 3 | land-capture-evidence-3.txt | RESULT: GREEN → #120 |
| 4 | land-capture-evidence-4.txt | RESULT: GREEN → #121 |
| 5 | land-capture-evidence-5.txt | no verdict — killed, low memory |
| 6 | land-capture-evidence-6.txt | RESULT: GREEN → #122 |
| 7 | land-capture-evidence-7.txt | `land: ✗ REFUSED` — remote branch survived its delete |
| 8 | land-capture-evidence-8.txt | RESULT: GREEN → **#123, the commit under review** |

1 RED + 5 GREEN + 1 killed + 1 refused = 8.
The banner's split — 1 + 4 + 1 = 6 — sums, and a split that sums is not a check.

## Why this is a defect and not merely a stale number

1. **The paragraph mixes tenses on itself.** Its sibling sentence counts this
   pull request ("IS THE FIFTH PULL REQUEST") and is stable forever after the
   merge. The gate sentence excludes the run that produced that same pull
   request, and excludes the refusal before it. One self-count includes itself;
   the other does not; nothing says so.
2. **The document has already adjudicated this exact class, twice, within 70
   lines above it.** Line 75: a captures note's denominator "was right when it
   was written and five landings have been captured since" — reproduced as
   written *with the correction stated beside it*. Lines 83–87: a draft said
   "under 80 KB", true when measured and false three cure rounds later; **"the
   clause named the mechanism ... and did not re-run it, which a third records
   door caught."**
3. So the standard this banner sets for itself is: **a figure that moves must be
   re-measured as the last act before gating, and must name its moment.** The
   90,819-byte figure two paragraphs above does exactly that ("re-measured as
   the last act before this landing gated"). The gate count does neither.
   It is strictly weaker than a formulation a records door has already refused.

## The regress, and the only stable cure

Curing "six" to "eight" makes the cure require a ninth run, which falsifies
"eight". No tenseless number is stable. The only stable form is the one the
banner already uses for the navigation bytes: **stamp the count to a named
moment and re-measure as the last act before each gate.**

## Draft cure (re-measure before use; N and the split change on every re-gate)

> The gate has run **eight** times for this landing as of the run that opened
> this pull request — one RED on `pii-lint`; five GREEN, four of which opened
> #119, #120, #121 and #122 and the fifth of which opened the pull request you
> are reading; **one killed by the operating system for low memory**, the
> seventh killed gate in this campaign and the first with a measured cause; and
> one lawful refusal that stopped before staging anything because a remote
> branch from the previous attempt had survived its delete. **A banner cannot
> count the runs that come after it is written, and this figure moves every
> time the gate runs again, so it is re-measured as the last act before each
> gate rather than carried forward** — the same discipline the 90,819 bytes
> above are held to. The eight captures land under `evidence/captures/` with
> the landing that follows; none of this landing's own captures are in this
> commit.

## Checks the cure must pass before it is used
- Re-run the capture enumeration; do not copy the table above forward.
- `1 RED + n GREEN + 1 killed + 1 refused` must equal the file count.
- "the seventh killed gate in this campaign" is a *campaign* population and is
  unaffected by runs 7 and 8 — a refusal is not a kill. Re-verify, do not assume.
- The refusal capture is capture 7 and carries `land: ✗ REFUSED`; a kill carries
  no verdict line at all. Do not merge the two categories.

---

## Appendix, measured while preparing the cure: where the banner actually lives

`grep -rl 'REFUSED FOUR TIMES' ~/Work/libration-campaign` returns **nothing**.

- `build/banner-evidence.txt` (8,321 bytes) is the window's declared source and is
  the **pre-refusal original** — it contains one occurrence of "refus" and none of
  the four rounds of cures.
- The banner that four records doors refused and that now sits in PR #123 exists
  **only inside `fix_plan.md`**, at commit `d8b991ea` and in the closed branches
  behind #119–#122. The working tree matches the commit exactly.

Consequences, stated rather than assumed:

1. A cure is an edit to `fix_plan.md` on the landing branch's content, **not** an
   edit to `build/banner-evidence.txt`. Re-running the window from a clean `main`
   would reinsert the stale original and silently discard four rounds of cures.
2. Git is a durable home, so nothing is at risk — but the window's own comment
   ("inserts the ⟢ banner" from `banner-evidence.txt`) no longer describes what
   produced the landed text. That is a stale claim inside a script, of the same
   class as the stale counts the doors have been refusing.
3. This is why the banner door must read `fix_plan.md`, never the build file —
   the ordering fix already recorded as finding 7 in `ARCH_FINDINGS_MINE.md`.

**Do not "restore onto clean main and re-run the window" for a cure round.**
Carry the branch's `fix_plan.md` forward and edit it.
