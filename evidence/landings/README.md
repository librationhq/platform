# `evidence/landings/` — the paperwork each landing carried

## What these files are

Every landing in this campaign writes two pieces of prose before it opens a pull
request, and both are drafted, doored and revised before they are used:

- **`banner-<landing>.txt|.md`** — the single-paragraph banner appended to the top
  of `## Now` in `fix_plan.md`. It is the campaign's ledger entry: what landed,
  what it cost, what the hand got wrong, and what waits on the founder. A banner
  door reads it sentence by sentence and refuses the ones that do not survive
  being driven against the repository.
- **`land-msg-<landing>.txt`** — the commit and pull-request message for that
  landing. First line is the subject; the rest is the body.

They are named for the landing, not the file they end up in, so `banner-arc1.md`
and `land-msg-arc1.txt` are the two halves of the same landing's paperwork — one
stem, two extensions. **Banners are `.txt` or `.md` — nine of each — while every
land-msg is `.txt`**, so the extension is not the rule; the stem is. **Not every landing is two halves:** `arc5b` has one banner and *two*
land-msgs (`land-msg-arc5b.txt` and `land-msg-arc5b-ledger.txt`), which is the
unequal-count exception recorded at the foot of this file. An earlier draft used
`arc5b` as the worked example and named `banner-arc5b.txt`, which does not exist —
the file is `banner-arc5b.md`.

## Why there are two dated directories

`2026-09-03/` holds the paperwork **as drafted at the sitting of 2026-09-03**.
`2026-09-05/` holds the paperwork of the landings made on 2026-09-05 —
including revised versions of two files that also exist in `2026-09-03/` under
the same name.

**Both versions are kept, and neither is renamed.** The difference between them is
the record of what a banner door refused: the 2026-09-05 `banner-letter-records.txt`
is materially longer than its 2026-09-03 predecessor because a door refuted
sentences in the earlier one and it was rewritten. Deleting the earlier draft
would delete the evidence that the correction happened.

## How to read one

1. **Match it to its landing.** The suffix is the landing name; the same suffix
   appears on `../captures/land-capture-<landing>.txt` and often on a report in
   `../doors/`.

2. **To check whether a banner landed, flatten before you grep.** Nine of these
   drafts are stored as one long line and nine are stored already wrapped and
   `> `-prefixed — and every one of the eighteen is hard-wrapped inside
   `fix_plan.md`. A literal substring search therefore fails even when the text
   is present, which is why the recipe below strips the prefix from **both**
   sides:

   ```sh
   # fix_plan.md carries every banner wrapped at 78 columns with a '> ' prefix.
   # STRIP THE PREFIX FIRST. A recipe that only collapses whitespace returns 0
   # for a banner that is present — that false negative has now happened twice
   # on this campaign, and the second time it produced a false claim that was
   # about to land in this very file.
   # STRIP THE PREFIX FROM BOTH SIDES. Nine of the drafts here are themselves
   # stored already wrapped and already '> '-prefixed, so a recipe that strips
   # only the ledger still fails on those nine.
   # Driven over all eighteen: this returns 1 for seventeen and 0 for the one
   # superseded draft.
   strip() { sed 's/^> \{0,1\}//' "$1" | tr -s ' \n\t' ' '; }
   strip fix_plan.md            > /tmp/flat
   strip banner-<landing>.txt   > /tmp/needle
   grep -cFf /tmp/needle /tmp/flat   # 1 = present, 0 = not this text
   ```

   *A third instance of the same error was found in this very section by the
   records door of the pull request that first carried it: the recipe above had
   been reflowed into one paragraph, so neither fence began a line and the shell
   lines ran together. A recipe that does not run is worse than no recipe. Run
   it before you trust it.*

3. **Read the errors paragraph.** Every banner carries one, in the first person,
   unsoftened. It is usually the most informative sentence in the file.

## What a reader may conclude — and may not

**May:** that this is what the hand drafted for that landing.

**May not — without checking — that any given file here is the text that landed.**
These are drafts, and a landing sometimes went through several. Driven wrap-safe on
2026-09-05 against `fix_plan.md` at `b677677`: **17 of the 18 banner drafts here
appear in the ledger in full**, and the eighteenth is a superseded 2026-09-03 draft
whose successor landed. **`fix_plan.md` is the oracle for what landed; this
directory is the oracle for what was drafted.** Do not quote one for the other.

*An earlier version of this paragraph asserted the opposite — that no copy of one
banner matched the ledger and that a third revision existed only in `fix_plan.md`.
That was false, and it was false because the search behind it left the `> ` prefix
in. It is recorded rather than deleted because the recipe above exists to stop the
next reader making the same mistake.*

## Counted here, with the definitions

**42 files.** *Definition: every file under this directory except this README.*

| directory | banners | land-msgs | total |
|---|---|---|---|
| `2026-09-03/` | 15 | 21 | 36 |
| `2026-09-05/` | 3 | 3 | 6 |

**36 + 6 = 42.** The 2026-09-03 counts are unequal because some arcs landed their
code and their ledger records as separate commits sharing one banner.
