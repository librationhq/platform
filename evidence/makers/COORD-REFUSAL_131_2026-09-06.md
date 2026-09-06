# COORD — PR #131 refused: CI RED and a records door's four grounds

Gate GREEN, CI **6 of 9**, records door **DO NOT LAND**. Four grounds, two of
which I had believed cured. The door's full drive is reproduced in
`evidence/doors/` for this round.

| # | ground | status |
|---|---|---|
| ① | CI: the P0 no-skip guard caught `@unittest.skipUnless(HAVE_CAMPAIGN_REPO)` — the **second instance** of the #125 defect | cured; both constants deleted, test uses `_REPO` |
| ② | the banner still said the window re-measures `evidence/doors/README.md` **"whole"** | cured; and the root cause below |
| ③ | `free-tree-window-arch.sh` is in no branch's history, while `evidence/doors/README.md` claims what it refuses to do | cured; the window and `fill-banner-arch.py` now copy themselves into `evidence/briefs/` |
| ④ | a **seventh** counting place, hand-typed: *"the five merge commits and the branch head of #117"* | cured; re-derived |

## ② The root cause, found after the door and worse than the ground

`fill-banner-arch.py` **writes nothing without `--write`.** Its own usage line
says so. I ran it twice without the flag, watched all 19 markers measure
correctly, checked `banner-arch.txt` for leftover placeholders — and reported the
banner regenerated. It had not been: the file was **six and a half hours stale**
(`12:53` against a draft at `19:31`).

**The check I ran was a decoy.** "Placeholders: 0" was true of the stale file, so
it passed while telling me nothing about whether my edit had arrived. *An
assertion whose verification touches no artifact is a decoy, however true it is*
— this file's own §"A split that sums is not a check" says it, and I ran one.

Neither banner cure of that round reached the commit. The door caught one; the
other would have been the next round's ground. The fix is a habit, not a flag:
**compare the artifact's digest across the write.** `banner-arch.txt`
`5ee0ab8f… → 08d4bbbb…` is the evidence that this round's did land.

## ④ Driven independently before curing

```
git log --merges --oneline main | wc -l        -> 0
git rev-list --all --parents | awk 'NF>2' | wc -l -> 0
gh pr view 117 --json state,headRefOid,mergeCommit -> CLOSED, d176d10, null
git log -1 --format=%s b677677                 -> ends "(#118)"
```
Five squash commits (#113, #114, #115, #116, #118) and `d176d10`, **fifth** in
the list, the branch head of #117. The prose said "five merge commits" of a
repository with none, and put #117's sha last, where #118's sits.

## What I also broke and repaired inside this cure

`textwrap.wrap` defaults to `break_on_hyphens=True`, so my rewrap split
`prove-pause-resume.sh` across a line and the flattened banner read
`prove-pause- resume.sh`. Repaired, and every rewrap now passes
`break_on_hyphens=False`. Separately, my wrap-safe reader stripped `^> ` and so
missed a line whose prefix carried leading whitespace — the reader must be
`^[[:space:]]*> ?`. Both were defects in my *verification*, which is the kind
that lets a defect through rather than the kind that shows up as one.
