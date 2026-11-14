*Saved verbatim from the report of investigator 9014 on F-1; nothing below this line is added or removed.*

# F-1 origin-head inventory correction

The original `f1-origin-heads.tsv` is preserved. Its changed-path filter missed the actual route file, `packages/spine/api/app.py`. This correction adds that exact path to the changed-path union and retains the original page/route-named path and added-test-line flags.

Complete corrected list: `f1-origin-heads-corrected.tsv` (205 matching rows). Supporting full app-path audit: `f1-origin-app-path-audit.tsv` (all 591 non-ancestor heads, including nonmatches).

## Counts

`git for-each-ref --format='%(refname)' refs/remotes/origin` gave 595 non-symbolic `origin/*` refs. `git merge-base --is-ancestor "$ref" refs/remotes/origin/main` left 591 heads that are not ancestors of main. Of those, 205 match at least one filter:

| Page or route-named path | API app path | Added test line | Heads |
|---|---|---|---:|
| yes | yes | yes | 48 |
| yes | yes | no | 3 |
| yes | no | yes | 16 |
| yes | no | no | 8 |
| no | yes | yes | 20 |
| no | yes | no | 77 |
| no | no | yes | 33 |

The original 128 matches remain; the corrected union adds exactly 77 `app.py`-only heads. The 148 `app.py` path matches are potential couplings, not claims that each head changed the callback. Ancestry also counts stale or squash-merged heads; it does not establish open PR status, current work, or product absence. No callback-line classification was attempted.

## Exact read-only selection

For each non-ancestor ref, `base=$(git merge-base "$ref" refs/remotes/origin/main)`; the added path flag is `git diff --quiet "$base" "$ref" -- packages/spine/api/app.py` returning nonzero for a changed route file. The prior path flag came from `git diff --name-only "$base" "$ref" -- ':(glob)**/ReportPage.tsx' ':(glob)**/*deflection-rendered*'` with never-open path exclusions. The prior added-test-line flag came from `git diff --unified=0 --no-ext-diff --no-textconv "$base" "$ref"` on `test*.py` and `*.test.{ts,tsx,js,jsx}` path patterns, with the same exclusions, filtered by `rg -q '^\+[^+].*(deflection-rendered|ReportPage\.tsx)'`.

The corrected TSV stores only ref/head/merge-base and three yes/no flags. No governed repo file was changed and no test or project code was run.
