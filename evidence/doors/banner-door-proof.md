# BANNER DOOR — the proof's evidence (L4b), round 1

**Door:** banner door, first on this banner.
**Model:** Claude Fable 5.1 (`claude-opus-5[1m]`), effort: max. Ponytail full, prose-only.
**Ran:** 2026-09-10, from a clone at
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/banner-door-proof-clone`
(`git clone` of `/Users/deepankerseth/Work/Libration AI Platform`, `main` =
`a1b6a4f123800d431878ca8f75b4e59534514196` = `a1b6a4f`), with the 59 files of
`build/proof/pkg/` copied over it. The working checkout was never written.
**Worker id:** `SPINE_TEST_WORKER=733` (the dispatch's value; the brief's text
says 743 — I took the dispatch's, and record the divergence here so nobody
reads a collision into it).

## The objects, as I read them

| object | sha256 | bytes | words |
|---|---|---|---|
| `build/banner-proof.txt` | `1358458a08e5b1373041ebd943d666ff4bbf1a20a520c5fb8e04ea61aacc7321` | 7,532 | 1,216 |
| `build/land-msg-proof.txt` | `9bb5ba0a310ab613f4aa137812b2da952533af7d54b2130fcf991bd9d9bfcfbb` | 5,498 | 846 |

Both match the digests the coordinator read.

Method: `build/fill-banner-proof.py` was run WITHOUT `--write` to enumerate the
44 markers and the command behind each. **Not one of its printed values is
carried into this report as evidence.** Every number below was re-derived by me
from the clone, from `main`, or from the live GitHub API, and only then compared
with the banner. Where my first measurement disagreed with the banner I re-ran
the measurement before writing anything down; two of my own greps were wrong and
are recorded as such.

---

## Charge 1 — every number, re-derived

Population: I enumerated, I did not sample. The staged set is the 59 untracked
paths `git status --porcelain -uall` reports in the clone after the package is
copied over `main`.

### 1.1 File counts

| claim (banner ¶1) | my measurement | verdict |
|---|---|---|
| "37 files are added under `evidence/captures/`" | 37 | OK |
| "34 gate captures and 3 replay records" | 34 `land-capture-*.txt`, 3 `replay-*.txt`, 0 other | OK |
| "19 under a new `evidence/identity/`" | 19 | OK |
| "9 proof records, 9 harness records under `harness/`, and a README" | 9 + 9 + 1 = 19 | OK |
| "3 door reports under `evidence/doors/`" | 3 | OK |
| the three names `banner-door-manifest.md`, `code-door-manifest.md`, `records-door-144.md` | exactly those three | OK |
| "a **new** `evidence/identity/`" | `git ls-tree -r --name-only main \| grep -c '^evidence/identity/'` = **0** | OK — the prefix does not exist on `main` |
| "**63 paths in all**" | 59 staged + `fix_plan.md` + `session/HANDOFF_LOG.md` + `evidence/doors/README.md` + `evidence/captures/README.md` = 63 | OK |
| "Nothing tracked is overwritten." | 0 of the 59 staged paths appear in `git ls-tree -r --name-only main`; all 59 report as `??`, none as `M` | OK |

### 1.2 Bytes

| claim | my measurement | verdict |
|---|---|---|
| "**2,310,273 bytes staged**" (¶1) | sum of `stat -f%z` over the 59 staged paths = **2,310,273** | OK |
| "1,993,882 bytes of test-runner output" (¶2) | sum over the 37 paths under `evidence/captures/` = **1,993,882** | OK |

Note on nomenclature, not on arithmetic: ¶1 separates "34 gate captures and 3
replay records"; ¶2 then calls all 37 "this pull request's 37 captures". The
1,993,882 is the sum over all 37. The 34 gate captures alone are 1,905,636
bytes. See ADVISORY 1.

### 1.3 The cap and the prefixes, read from `main`'s own file

`git show main:tools/door.py`:

- line 131: `MAX_DIFF_BYTES = 800_000` — the banner's "refuses a diff over
  800,000 bytes". OK.
- line 138: `MANIFEST_PREFIXES = ("evidence/captures/",)` — the banner's
  ``MANIFEST every changed path under `("evidence/captures/",)` ``. OK, string
  for string.

### 1.4 The capture verdict split and the pull requests named

Restricted to the 34 staged gate captures (my first pass measured the clone's
whole `evidence/captures/` directory, which by then held `main`'s 45 as well,
and returned 59/8/12 — wrong, and recorded here as a wrong measurement of mine):

| claim (¶13) | my measurement | verdict |
|---|---|---|
| "23 GREEN" | 23 files contain `== RESULT: GREEN` | OK |
| "7 RED" | 7 contain `RESULT: RED` | OK |
| "4 with no `RESULT:` line" | 4 contain no `RESULT:` at all | OK |
| the split is a partition | 23 + 7 + 4 = 34; GREEN∩RED = ∅ | OK |
| "naming 23 distinct pull requests" | 23: 119, 120, 121, 123–136, 138, 140, 141, 142, 143, 144 | OK |

My own count first read 24. That was my grep, not the banner: `grep -o
'pull/[0-9]*'` matches `pull/` with **zero** digits, and 23 of the staged
captures carry the literal template string `pull/n`. The fill's `pull/(\d+)` is
the correct pattern. 23 stands.

### 1.5 The `land-capture-*` counts, before and after

| claim (¶13) | my measurement | verdict |
|---|---|---|
| "45 before it" | `git ls-tree -r --name-only main \| grep -c '^evidence/captures/land-capture-.*\.txt$'` = **45** | OK |
| "79 `land-capture-*` files after this landing" | 45 + 34 = **79** | OK |

### 1.6 Files under `evidence/` on `main`

| claim (¶13) | my measurement | verdict |
|---|---|---|
| "`evidence/` holds 243 files on `main` before this landing" | `git ls-tree -r --name-only main \| grep -c '^evidence/'` = **243** | OK |

### 1.7 The live GitHub facts

Read by me from the API, not from the fill:

| claim | my measurement | verdict |
|---|---|---|
| "has required 1 approving review" (¶5) | `.required_pull_request_reviews.required_approving_review_count` = **1** | OK |
| "`dismiss_stale_reviews` true" | **true** | OK |
| "the status check `success-condition (the oracle)` kept" | `.required_status_checks.checks[]` = one entry, context `success-condition (the oracle)`, `app_id` 15368 — the same context as the saved before-object | OK |
| "since 2026-09-10T07:30:08Z" | the newest staged `protection-before-<utc>.json` is stamped `20260910T073008Z`; the live rule exists and no earlier attempt succeeded (§3 below) | OK |
| "configured with 3 Actions secrets" (¶5) | `.total_count` = **3** (`CLAUDE_CODE_OAUTH_TOKEN`, `DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY` — names only, no value read or printed) | OK |
| "the App has posted 3 review(s) across this repository's last thirty pull requests" (¶7) | my own GraphQL over the last 30 PRs (#115–#144): **3** reviews, all by `libration-door` (Bot) | OK |
| "2 of them a verdict rather than a COMMENT" | **2** `APPROVED` (#143 06:49:28Z, #144 09:44:12Z), **1** `COMMENTED` (#143 06:00:56Z) | OK |
| "the earliest on #143" | lowest-numbered PR carrying an App review = **#143** | OK |
| "for this pull request that variable reads fable" (¶11) | live repository variable `DOOR_MODEL` = **`fable`** (beside `DOOR_EFFORT=xhigh`, `DOOR_HARD_TIMEOUT=2800`) | OK |
| "its job is one of the ten check runs §4.6 requires" (¶3) | §4.6 condition 2 reads "**ten check runs, every one `completed|success`**"; the check-runs API on #144's head reads `total_count=10`, and one of the ten is named **`the door (libration-door)`** | OK |

---

## Charge 2 — "LISTED BY THE DOOR, NOT READ."

### 2.1 The mechanism, read from `main`'s `tools/door.py`

Three claims, each read from the file rather than from the banner:

1. **A manifested path is excluded from the inlined diff.** `build_brief` builds
   the diff as
   `git(root, "diff", diff_range, "--", ".", *(":(exclude)%s" % pre for pre in MANIFEST_PREFIXES))`.
   The exclusion is a pathspec on the diff itself, so it is unconditional: no
   path under `evidence/captures/` can contribute a byte. The banner's "such a
   path is never inlined" holds **by construction**, which is the strongest form
   a universal can have. OK.
2. **It is carried as one manifest line.** `manifest.append("%s\t%s\t%s bytes\tsha256 %s" % (status, path, git(root,"cat-file","-s","%s:%s"%(head,path)).strip(), hashlib.sha256(blob_bytes(root, head, path)).hexdigest()))`
   — status, path, the bytes of the blob at head, the sha256 of those bytes.
   The banner's "status, path, the bytes of the blob at head, and the sha256 of
   those bytes" matches the format string field for field. OK. (A deletion takes
   the `deleted` branch with no size or digest; this landing deletes nothing.)
3. **The cap is on the inlined diff alone.** `size = len(diff.encode())` is taken
   after the exclusion, and `if size > MAX_DIFF_BYTES: raise CouldNotJudge`. The
   file's own comment says it: "THE CAP IS ON THE INLINED DIFF ALONE. Every
   manifested path's bytes are excluded here". OK.

### 2.2 This landing's own inlined diff, computed

I did not estimate this. I built the landing in my clone on a branch off `main`,
copied the 59 package files in, then simulated the four window-written files:

- `fix_plan.md` — the banner wrapped by the *same* code the window uses
  (`textwrap.wrap(..., 76, break_on_hyphens=False, break_long_words=False)`, each
  line `"> "`-prefixed, paragraphs joined by `"\n>\n"`): **7,754 bytes inserted**,
  at the single `## Now` anchor, which I confirmed occurs exactly once.
- `session/HANDOFF_LOG.md` — an appended entry of **4,038 bytes**, which is
  larger than the PY2 heredoc's own entry (that template renders to ≈2.6 KB), so
  the bound is conservative.
- `evidence/doors/README.md` and `evidence/captures/README.md` — **worst case**:
  each replaced by wholly different content of the same length, so every line
  counts twice in the diff. A real re-derivation changes far less.

Measured on that commit:

| quantity | bytes |
|---|---|
| the diff with **no** exclusion (what the door would read without the manifest change) | **2,411,616** |
| the **inlined** diff, `git diff main...HEAD -- . ':(exclude)evidence/captures/'` | **363,739** |
| `MAX_DIFF_BYTES` | 800,000 |
| **headroom** | **436,261** — the inlined diff is at **45.5%** of the cap |

**The banner's central claim holds.** This landing is judgeable: 363,739 < 800,000
even on the worst-case reading of the two READMEs. And the counterfactual the
banner asserts is measured too — "Without that change this landing's diff could
not have been judged": 2,411,616 bytes is **3.01×** the cap, so the door would
have raised `CouldNotJudge`, exited 2, posted a COMMENT, and under the flipped
protection a COMMENT is not an approval and the landing could not merge. OK.

Largest single inlined contributors, for the record: `banner-door-manifest.md`
(65,117), `claude-code-github.md` (47,510), `code-door-manifest.md` (47,337),
`records-door-144.md` (45,562), `codex-github.md` (33,645). The three carried
door reports alone are 157,996 bytes of the 363,739 — 43% of the inlined diff.

### 2.3 One thing the banner does not say — ADVISORY 1

`evidence/captures/README.md` is itself under the manifested prefix, so the
window's re-derivation of it is **also** manifested. My simulation counts
`git diff --name-status main...HEAD -- 'evidence/captures/'` = **38 paths**, not
37. The banner says:

> "So this pull request's 37 captures, 1,993,882 bytes of test-runner output,
> reached the judge as names, a count and digests to check against this banner,
> the README and the commit message, and never as bytes."

That sentence is **true** — the 37 capture files do reach the judge that way.
But the door's own brief will head the block `MANIFESTED EVIDENCE (38 path(s))`
and instruct its judge to check "their names, **count** and digests against the
banner, the README and the commit message". A records door doing exactly as told
compares 38 against the banner's 37 and must then work out for itself that the
38th is the README. **ADVISORY, not blocking:** no claim is false, and the cure
is one clause — "37 captures (the README beside them makes 38 manifested paths)".

---

## Charge 3 — the flip's two attempts

I read all three staged JSON files myself.

| claim (¶5) | my measurement | verdict |
|---|---|---|
| "The first, at 2026-09-10T07:14:38Z, was refused by GitHub with HTTP 422" | the refused body is staged under that stamp; the 422 itself is attested by `build/identity/flip-protection.sh`'s comment and by the staged README, **not** by a saved response object — see the note below | OK, with its ground named |
| "its body restated the required status checks in 2 forms" | `protection-put-refused-20260910T071438Z.json` → `required_status_checks` carries **both** `contexts` and `checks`: **2 forms** | OK |
| "the deprecated `contexts` list beside the `checks` list that carries the `app_id` pin" | `contexts: ['success-condition (the oracle)']`; `checks: [{'context': 'success-condition (the oracle)', 'app_id': 15368}]` — the `app_id` pin is on `checks`, exactly as stated | OK |
| "all 2 saved before-objects — byte-identical" | `cmp` reports identical; both 1,025 bytes | OK |
| "sha256 7fb0a2e1919aedcc8c487b100d7b3f80292f59c92aa158f25c6da35c685a26ca" | I computed both: `7fb0a2e1919aedcc8c487b100d7b3f80292f59c92aa158f25c6da35c685a26ca` for each — **the banner's digest, character for character** | OK |
| "`required_pull_request_reviews` none in each" | the key is **absent** from both objects (not present-and-null) — "none" is right | OK |
| "the status check `success-condition (the oracle)` kept from the object saved before the flip" | that context is in the before-object and in the live protection | OK |

**On what "changed nothing" rests, as the brief asks.** The banner says:

> "…byte-identical, sha256 7fb0a2e1…, `required_pull_request_reviews` none in
> each, which is the evidence that the refused attempt changed nothing on `main`
> **between the two**."

I think the banner scopes this **correctly**, and I want that on the record
because it is the sentence most easily overclaimed. The two objects are two
*reads* of the live protection, 15 minutes 30 seconds apart. Their identity
establishes that the protection was the same at 07:30:08Z as at 07:14:38Z. It
does **not**, on its own, establish that the refused PUT was a no-op at the
instant it ran — a change applied and reverted inside that window would leave
the same evidence. The banner does not claim that: the clause "between the two"
is exactly the scope the evidence supports. There is a second, independent
ground the banner does not use — a 422 is a schema rejection, so nothing was
applied — but that is a general fact about the API, not a measurement from these
files, and the banner is stronger for resting on the files it staged.

One limit worth stating plainly: the saved object is `gh api …/protection`
output, which is not a complete mirror of every protection surface (the refused
body carries a top-level `restrictions` key the read-back object does not).
"Changed nothing on `main`" should be read as "changed nothing in the protection
object GitHub returns", which is what the flip touched.

---

## Charge 4 — "this is the second"

| claim (¶5) | my measurement | verdict |
|---|---|---|
| exactly one landing merged under the flip before this one | merged PRs with `merged_at > 2026-09-10T07:30:08Z`: **exactly one, #144** (merged 2026-09-10T10:11:04Z) | OK |
| it was the capture-manifest landing | #144 = "door: gate captures are listed, not read — the door manifests `evidence/captures/` by status, path, bytes and sha256…"; `main` = `a1b6a4f` is that merge | OK |
| "was first met by the landing before this one" | #144 is the commit `main` points at; it is the landing immediately before this one | OK |
| RUNBOOK step 10 says what the exercise had to be | `build/identity/RUNBOOK.md`: "**10. One landing end to end.** The next real landing must pass the door in CI and merge on its review before phase 4 (ruling 5) may land." | OK |

Note for precision, not a finding: RUNBOOK step 10 says "before **phase 4 (ruling 5)** may land"; the banner glosses it as "required before **ruling 5 may be amended**". The campaign's own next landing is *"Ruling 5 amended by substitution"* (the window's log entry and the banner's own closing line), so the gloss names the same event. Not a softening.

Also confirming the shape of the sequence: #143 merged at 07:12:28Z — **before** the flip, and before even the first refused PUT at 07:14:38Z. Its App APPROVE at 06:49:28Z was informational, which is what RUNBOOK step 8 designed it to be. So the count of landings merged *under* the flip is 1, and this is the 2nd.

---

## Charge 5 — Q1 and Q2

I read all five `proof-run-<utc>.txt` and the marker in full.

The population: three short records (76, 143 and 143 bytes) that stop at the
pre-flight, and two full runs (2,276 and 2,440 bytes).

| claim | my measurement | verdict |
|---|---|---|
| "the three refusals are the three short records here" (¶9) | exactly 3 records are pre-flight refusals: `211351Z` (the script's own `ANTHROPIC_API_KEY` line), `211410Z` and `211508Z` (both "REFUSE: … private-key is not readable") | OK |
| Q1 was answered on the throwaway (¶7) | `225355Z`: "reviewDecision=APPROVED mergeStateStatus=CLEAN", "merge of B: MERGED" | OK |
| "An earlier run had answered Q1 **no** while the App held `contents: read`" (¶9) | `213121Z`: "NOT PROVED: B reviewDecision='REVIEW_REQUIRED' merged='no'". The **`contents: read`** half is **not in that record** — its pre-flight prints `installation: all · delete_repo: present` with no `contents` field; only the 5th run prints `contents: write`. The attribution rests on rulings item 9 | OK, ground displaced — see ADVISORY 6 |
| "the rollback was exercised there before it was trusted here" | both full runs carry `== 7 · the rollback …` with "after: none" and "status checks, enforce_admins and linear history untouched" | OK |
| "the throwaway was deleted" | both full runs end "throwaway librationhq/door-identity-proof deleted" | OK |
| "The marker records the run as proved 2026-09-09T22:55:27Z" | marker line 1: `proved 2026-09-09T22:55:27Z` | OK |
| "2026-09-09 by UTC, 2026-09-10 by the clock the campaign's records keep" | 22:55:27Z on 2026-09-09 is 04:25 IST on 2026-09-10; the banner states both rather than choosing | OK |

### 5.1 The overreach — where it actually is, and whether the banner repeats it

The brief (and the maker's caveat 7) locate the overreach in "the marker's own
final line". **It is not there.** I read the marker whole; its six lines are the
`proved` stamp, the repo/PR line, the Q1 line, `Q2 DEFERRED to platform: …`, the
door-files provenance, and a final line that reads `record /Users/…/proof-run-20260909T225355Z.txt`.
Nothing in the marker asserts more than its run measured.

The overreaching sentence is in **`proof-run-20260909T225355Z.txt`**, in its
`== 8 · the measurement ==` block:

> "PROOF: the App's approving review satisfies required_approving_review_count=1
> **and the landed door posts as the App**."

That second clause was not measured on the throwaway. The same file's `== 4 ==`
reads "Q2 DEFERRED — no model key in this shell", and its `== 5 ==` says PR B's
"branch carries no door workflow, so the only review it can receive is
proof.yml's APPROVE" — so what posted was `proof.yml`, not the landed `door.yml`.
It is a canned success string in a transcript, and a transcript is not edited
after the fact; the staged README says so in its own closing line.

**Does the banner repeat it? No — it avoids it.** The banner's account of the
throwaway is:

> "On a private throwaway carrying the door exactly as on `main`, an APPROVE
> posted with the App's own token and no judgement read back `APPROVED`, the
> pull request merged on that review alone, the rollback was exercised there
> before it was trusted here, and the throwaway was deleted."

"an APPROVE posted with the App's own token and no judgement" — never "the
landed door posts as the App". And the banner routes Q2 elsewhere explicitly:
"It was answered on `platform` instead", which my own measurement confirms (the
App's earliest review is on #143, the harness landing's own pull request). The
banner is clean here. The land message is clean in the same way.

### 5.2 ADVISORY 2 — "deferred in every record staged here" is wider than the records

> "**Q2** … is deferred in every record staged here, because the proving shell
> held no harness credential and must not take one."

Enumerated over the population: **3** records carry a Q2 state and all 3 read
DEFERRED (`213121Z` §4, `225355Z` §4, the marker line 4); **3** records — the
pre-flight refusals — carry no Q2 line at all; and **1** of the 3 that say
DEFERRED closes with the sentence quoted in §5.1, which asserts Q2's own
proposition. So "every record" is true of no reading exactly: it is too wide for
the three refusals and it is contradicted, in one canned line, by the record that
proved Q1.

Not blocking, for three reasons I want stated rather than assumed: nothing false
is concluded from it in the banner; the staged README already bounds it correctly
("That the landed door judges and posts as the App was shown on `platform`
itself, by the harness landing's own pull request (#143), not by any run recorded
here"); and the banner's operative claim — Q2 was answered on `platform`, not
here — is what I measured to be true. **Cure:** "in every run that reached it".

The scripts door reached the same finding independently (its A3) and the same
correction to caveat 7 (its A2). Two doors, separate measurements, same result.

---

## Charge 6 — the harness records and their hedges

Each hedge checked against the staged file it comes from, quoted.

### 6.1 Revoking a `setup-token` token

Banner: "no fetched page documents revoking a `setup-token` token, so rotation is
'mint again and let the old one expire'".

Source — `harness/research/claude-code-github.md`:

> "**COULD NOT VERIFY from Anthropic docs.** Neither
> https://code.claude.com/docs/en/authentication nor …/cli-reference nor
> …/github-actions names a command or page for revoking a `setup-token` token."

**Carried, not softened.** The banner states the antecedent as the record states
it ("no fetched page documents…"), and does not upgrade it to "it cannot be
revoked" — which is the exact upgrade `build/identity/RUNBOOK.md` warns against
("that is COULD NOT VERIFY, not 'it cannot be revoked'"). OK.

### 6.2 A judge without tools and two of §4.7's six checks

Banner: "a judge without tools cannot establish two of §4.7's six checks, which
is recorded as an open item and not as a passing check."

Source — `harness/research/live-judgement.md`, item 3:

> "**A judge without tools cannot establish every §4.7 check.** The report marks
> checks 2 (doored bytes by `cmp`) and 6 (the capture) NOT ESTABLISHED / NOT
> AVAILABLE and still ends `RECORDS SAFE` on 'blocking grounds: none' … Giving the
> CI door read-only tools on the checkout is a later landing with a changed brief;
> recorded as an open item."

**The hedge is carried.** "two of §4.7's six checks" = checks 2 and 6 ✔;
"recorded as an open item" is the record's own phrase ✔; "not as a passing check"
matches NOT ESTABLISHED / NOT AVAILABLE ✔. See ADVISORY 3 for what it drops.

### 6.3 The served-model fact

Banner ¶11, driven clause by clause against
`harness/research/probe-best-after-ci.md`:

| banner clause | the record's own sentence | verdict |
|---|---|---|
| "its model alias `best` served **Opus 5, not Fable**" | "the harness's own meta line … reads: `model served: claude-haiku-4-5-…, claude-opus-5`"; "Fable did not serve"; "the judgement was Opus 5" | OK |
| "while the same alias on the founder's own login served Fable 5.1 two minutes later" | "at 06:51:27Z (two minutes later) … answered `PONG` with `modelUsage` = `claude-fable-5-1`" | OK |
| "reads the entitlement explanation as the more likely one" | "the setup-token path resolving `best` without Fable (an entitlement reading) is the more likely one" | OK |
| "says in its own words that whether a setup token can reach Fable at all is NOT VERIFIED" | "NOT VERIFIED: whether a setup token can reach Fable at all — no fetched page answers it, and this run cannot distinguish 'the token lacks Fable' from 'Fable was briefly unavailable to that request'" | OK — **verbatim**, and the competing reading ("Fable's weekly share spent") is named in the record and marked "the less likely" |
| "the experiment that settles it is one door run with `DOOR_MODEL` set to `fable`" | "The experiment that settles it: one door run with the repository variable `DOOR_MODEL=fable`" | OK |
| "and for this pull request that variable reads fable" | live: `DOOR_MODEL` = `fable` (my own API read) | OK |
| "Under ruling 7 the alias stayed inside the rule either way — the most capable model that path could reach" | "Under ruling 7 the door's first verdict was still by the most capable model the alias could reach on that path, at the second-highest effort — within the rule's letter" | OK (the banner drops "at the second-highest effort"; ruling 7 as the RUNBOOK states it permits "the highest **or second-highest**" effort, so nothing is softened) |
| "the harness's own meta line in the review made the substitution visible" | "the meta line made the substitution visible, which is what the design promised" | OK — verbatim |

**No hedge is softened anywhere in ¶11.** This is the paragraph I expected to
refuse on and it is the most careful one in the banner.

### 6.4 The marked redaction, diffed

`diff -u build/harness/research/probe-best-after-ci.md` against the landed copy:
**two hunks, both additive/marked** — the added note block declaring the
redaction, and the one review id changing from its whole form to `51636·04680`.
Nothing else differs, which is what the note itself claims ("nothing else
differs"). OK. The run id on the same line (an 11-digit number) is left whole and
the guard does not read it as a telephone number — confirmed by running the guard
(§8.3).

### 6.5 ADVISORY 3 — 6.2 drops the sharper half of its own record

The record's sentence continues past where the banner stops: the report "**still
ends `RECORDS SAFE` on 'blocking grounds: none'**" with those two checks
unestablished. That is the operationally consequential half — it says a SAFE
verdict has *already* been returned by a door that could not run two of its six
checks — and a reader of the banner learns only that a limit is "recorded as an
open item". The banner's sentence is true; it is the same sentence the staged
README uses, so the package is at least self-consistent. **ADVISORY:** name the
consequence, e.g. "…recorded as an open item and not as a passing check, though a
SAFE verdict has already been returned with both unestablished."

### 6.6 ADVISORY 4 — 6.1 leaves a competing lead in the same record unnamed

The same research report carries two things the banner's rotation sentence does
not: the errors page's own wording that an OAuth token can be invalidated if you
"logged out on claude.ai", which the record flags as an operational risk in its
own note ("the founder logging out of claude.ai may kill the CI token"); and a
search-digest workaround at the claude.ai settings page, which the record labels
"UNVERIFIED (search digest only)". Neither falsifies the banner — no *fetched
Anthropic doc page* documents revoking a `setup-token` token, which is what the
banner says — but "rotation is mint again and let the old one expire" reads as
settled when the record beside it names a live way the CI token could die.
**ADVISORY**, low: a banner cannot carry every lead, and this one belongs to the
RUNBOOK more than to a landing banner.

---

## Charge 7 — the README under `evidence/identity/`

**The brief's form of this charge could not be run, and the coordinator corrected
it mid-door.** The brief says the README "is a full copy of the previous staged
README plus additions. Diff them: no existing sentence may have been removed or
altered." The previous staged copy no longer exists on disk: the maker staged the
new one as `build/proof/pkg-next/evidence/identity/README.md` and then merged
`pkg-next` into `pkg`, overwriting it (MAKER-REPORT §5 step 1: "nothing collides
except `evidence/identity/README.md`"). `pkg-next` is gone. The campaign
directory is not a git repository, so there is no history to recover it from. **A
byte diff between the two is NOT ESTABLISHED and I did not fabricate one.**

The coordinator then supplied the answer the diff would have given: three
inherited sentences **were** altered, on the scripts door's round-1 demand
(D1–D3), and I was directed to judge them on truth rather than on alteration.
That is the right instruction — an inherited sentence that is false should be
cured, and "no sentence may be altered" would have frozen two false counts into
the tree. I drove all three.

| the cured sentence | what it rests on | verdict |
|---|---|---|
| "the scripts door refused the first two versions and cleared the later ones **across twelve rounds**, the twelfth on the flip's cure" (was "eleven") | `build/identity/doors/scripts-door-phase2.md` carries round 1 at line 1 plus headers `# ROUND 2` … `# ROUND 12` — **12 rounds**. The file says so itself: "carries **eleven** … This is **ROUND 12**". Round 12's own subject line: "One delta, declared: `build/identity/flip-protection.sh`, the `required_status_checks` hunk … after the founder's run took an HTTP 422 from the live PUT" — i.e. **the flip's cure** | **TRUE**, both halves |
| "`flip-protection.sh` refuses without it, and refuses on **four live facts** besides" (was "five") | `flip-protection.sh`'s own header enumerates five refusal grounds: (1) the three secrets exist; (2) an installation of the App on the organisation; (3) `door.yml` on `main`; (4) at least one App review on a recent PR; **(5) `proof-passed.marker`**. The marker is the "it"; the live facts **besides** it are 4. "Five" double-counted the marker | **TRUE**; "five" was the error |
| the closing section rewritten to "The proof shows the App's approving review satisfies the rule — on the day it ran, on that throwaway. That the landed door judges and posts as the App was shown on `platform` itself, by the harness landing's own pull request (#143), not by any run recorded here." | Q2 was deferred in every run that reached it (§5); the App's earliest review is on **#143** (my own GraphQL); no staged run posted as the landed door | **TRUE**, and it is the cure for the §5.1 overreach |

### 7.1 Every other README sentence, against the file it describes

I checked each claim the README makes about a staged file:

| README sentence | measurement | verdict |
|---|---|---|
| the two research reports "each ending `RESEARCH COMPLETE`" | last line of `claude-code-github.md` and of `codex-github.md`: `RESEARCH COMPLETE` | OK |
| `api-cost.md` "ending `MEASUREMENT COMPLETE`" | last line: `MEASUREMENT COMPLETE` | OK |
| "the report's last line is `RECORDS SAFE`" | last line of `live-judgement-report-142.md`: `RECORDS SAFE` | OK |
| "a notional API cost of $5.23 that the subscription did not bill" | `live-judgement.md`: "notional API cost as the harness reports it (`total_cost_usd`): $5.23 — NOT billed to the subscription" | OK |
| `probe-landed-argv.md` — "the harness answered from `claude-fable-5-1`" | that string occurs in the file | OK |
| DESIGN.md "records four other routes it does not take here — a Codex second opinion …, Codex in CI on OpenAI's account-auth path, a separate Claude seat, and the official Action" | all four present in `DESIGN.md` | OK |
| "Of the seat it says 'the strongest independence money can buy here'" | present — **but only on a wrap-safe read**: the phrase spans a line break, and my first line-by-line `grep` returned **0** and would have produced a false refusal. Joined and re-matched: "**D. A separate Claude seat for the door (Team plan) — the strongest independence money can buy here.**" | OK — my grep was wrong, not the README |
| "It also says plainly what 'independent' does not mean here: not independent of the founder's account or budget" | DESIGN.md, wrap-safe: "What it does not mean: independent of the founder's account or budget — the door spends his subscription, and Anthropic sees one person." | OK |
| "the marked redaction on `probe-best-after-ci.md` is stated in the README too" | stated at README lines 145–149, and it matches the diff in §6.4 | OK |
| the three JSON claims (07:14:38Z / 422 / 07:30:08Z / byte-identical / sha / neither carries a reviews rule) | all re-measured in charge 3 | OK |
| "The body that GitHub *accepted* is not in this directory" | the staged set carries 2 before-objects + 1 refused body; no accepted body | OK |
| the closing "Absolute paths and the founder's home directory appear in the record; they were deliberately not rewritten." | true of the staged records, and declared rather than hidden | OK |

The structural claim also holds: the two inserted sections sit **before** "What a
reader may conclude, and may not", so that section still closes the file.

### 7.2 ADVISORY 5 — the maker's own digest for this file is stale

MAKER-REPORT.md line 87 records the README as
`2f7fcee79307ab1ee4e75b4b7613d26a254858a10facce4c4502ee12afac0fd1`, **11,234
bytes**. The staged file today is
`b29a2f9ba021fbf9f3417e1aac7ea9da715356bb3ac0fc398ff1b1f4622ee68d`, **11,392
bytes**. The cause is benign and known: the three D1–D3 cures landed after the
maker wrote its report. But the consequence matters for whoever verifies next —
**the MAKER-REPORT's sha table can no longer be used to check the staged bytes
for this file**, and it does not say it is superseded. **ADVISORY:** re-run the
digest table, or mark the README row as cured-after.

### 7.3 ADVISORY 6 — one README attribution rests on a ruling, not on the file beside it

"The fourth record is the run that answered Q1 **no** with `contents: read`" —
the fourth record's pre-flight prints no `contents` field at all. The claim is
corroborated by rulings item 9, not by the file the sentence cites. The banner
inherits the same shape ("An earlier run had answered Q1 **no** while the App
held `contents: read`"). Not false — the ruling states it plainly — but the
ground is one file to the left of where the sentence points. (The scripts door
found this too, its A4.)

---

## Charge 8 — every universal, the strip rule, the two retired strings

### 8.1 The universals, enumerated

A universal is a count over the whole population, so I counted each population.

| universal | population counted | verdict |
|---|---|---|
| "Nothing tracked is overwritten." (¶1) | all 59 staged paths: **0** appear in `git ls-tree -r --name-only main`; all 59 report `??`, none `M`. The four tracked files the window writes are named in the same sentence-run and again in ¶17 | OK |
| "such a path is never inlined" (¶3) | by construction — a `:(exclude)` pathspec on the diff itself, no conditional | OK |
| "never as bytes" (¶3) | same | OK |
| "and no other" — merge only on the App's review (¶5) | see ADVISORY 7 | TRUE, ground short |
| "deferred in every record staged here" (¶7) | 3 state it, 3 silent, 1 contradicted in a canned line — ADVISORY 2 | wider than the records |
| "the three refusals are the three short records here" (¶9) | exactly 3 of 5 runs are pre-flight refusals; sizes 76/143/143 vs 2,276/2,440 | OK |
| "They carry what they could not verify, and this banner does not resolve it for them" (¶11) | all three named hedges verified carried, none resolved (§6) | OK |
| "each written by its door to the path it was dispatched with" (¶15) | all 3 staged door reports are **byte-identical** (`cmp`) to `build/manifest/doors/`'s copies | OK |
| "No tracked file is edited except the four the window writes." (¶17) | all 59 staged paths are under `evidence/`; **0** outside it | OK |
| "No sealed path, no `infra/`, no `sheets/`, no ruling." (¶17) | **0** staged paths under any of those; I opened none of the never-open set | OK |
| "9 files land under `evidence/identity/harness/`" + its list (¶11) | count is right, the list beneath is short — ADVISORY 8 | count OK, split short |

### 8.2 The strip rule

No sentence about drafts, no door's refusal narrated as process, no sentence
about the coordinator's conduct. Counted over both objects: `draft` **0/0**,
`coordinator` **0/0**, `round` **0/0**, `cure` **0/0**, `advisory` **0/0**. The
six `refus*` occurrences in the banner are all substantive, not process: the
door's byte cap ("refuses a diff over 800,000 bytes"), **GitHub's** 422, the
refused body's filename, the refused attempt, the **founder's** refusal of an API
key, and the three pre-flight refusals that are staged records. None narrates a
door's verdict on this landing. The one sentence naming doors at all — "each
written by its door to the path it was dispatched with" — is the campaign's
established provenance line. OK.

### 8.3 The two retired strings, and the guards

I read the two strings out of `packages/spine/tests/test_corpus.py`'s `stale`
tuple programmatically and never printed them. Counts by `str.count`, summed over
both strings:

| population | hits |
|---|---|
| `build/banner-proof.txt` | **0** |
| `build/land-msg-proof.txt` | **0** |
| the 59 staged files | **0** |
| this report | **0** |

Guards run on the clone **with the package applied**, `SPINE_TEST_WORKER=733`, no
DB suites (`unittest`, since no pytest is installed on this machine):

| suite | result |
|---|---|
| `packages.spine.tests.test_fictional_register` | **12 tests, OK** |
| `packages.spine.tests.test_pii` | **14 tests, OK** |
| `test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE` | **OK** |

The fictional-register pass covers the dotted review id, the whole 11-digit run
id beside it, and the commit-trailer address the `_COMMIT_TRAILER` pin exempts
under `evidence/` — the pin's own driver test
(`test_the_COMMIT_TRAILER_pin_is_ONE_ADDRESS_IN_ONE_TREE`) passed with the
package in place.

### 8.4 ADVISORY 7 — "GitHub's rule, not the hand's convention" is two facts short

> "This pull request could merge only on the review of the GitHub App
> `libration-door`, configured with 3 Actions secrets, and no other — **GitHub's
> rule, not the hand's convention**."

The claim is **true as measured**, but not for the reason a reader checking the
protection object would find. I looked for a field that names the App and there
is none: `required_pull_request_reviews` carries only
`{dismiss_stale_reviews, require_code_owner_reviews: false, require_last_push_approval: false, required_approving_review_count: 1}`,
with no `bypass_pull_request_allowances`, no `dismissal_restrictions`, no push
`restrictions`, and the repository has no CODEOWNERS file. GitHub's rule requires
*an* approving review, not *the App's*.

What closes the gap is two further facts I had to measure:

1. `librationhq/platform` has exactly **one** collaborator with push access, and
   `librationhq` exactly **one** member — the founder.
2. Every recent pull request (#139–#144) is **authored by that same account**, and
   GitHub does not permit a pull request's author to approve it.

Sole human, and he is always the author ⇒ no human approval is possible ⇒ the
App's review is the only one that can satisfy `required_approving_review_count: 1`.
So it *is* GitHub's rule — but GitHub's rule **plus an organisation of one**, and
neither of those two facts appears in the banner, the land message, or any of the
59 staged files. A records door in CI, which sees the diff and the live
protection and nothing else, cannot close it. **ADVISORY:** attribute it as
"GitHub's rule over an organisation of one", or state the two facts.

### 8.5 ADVISORY 8 — the harness sentence names eight things for nine files

> "**9 files** land under `evidence/identity/harness/`: the design the ruling
> produced, the design note of the landing before this one, two research reports
> whose quotes each carry their URL, the cost measurement, the live judgement of a
> real brief on the founder's own machine, and two probes."

1 + 1 + 2 + 1 + 1 + 2 = **8**. The count of 9 is correct (I listed the directory);
the enumeration reads as 9 only if "the live judgement" is taken to cover both
`live-judgement.md` and `live-judgement-report-142.md`. That reading is available
— the staged README groups them as a pair ("#142's real brief … **and the report
that run produced**") — but the banner does not make it, and the campaign's own
standard is that a headline count must enumerate the N beneath it. **ADVISORY:**
"…one live judgement of a real brief on the founder's own machine and the report
it produced, and two probes." The scripts door reached this independently (its
A6, against the log entry's `%d` form of the same sentence).

### 8.6 Three smaller advisories

**ADVISORY 9 — "the 43 files the migration moved" (¶13).** The migration's
directory held **51** files — the README and 50 others, of which 43 are
`land-capture-*.txt`. The README's counts *are* over the 43, which is the
operative claim and is true; but the migration moved 50 files, not 43. Cure:
"its counts over the migration's 43 captures".

**ADVISORY 10 — 37 files called "captures" in ¶2, "34 gate captures and 3 replay
records" in ¶1.** The 1,993,882 is the sum over all 37, and I confirmed the three
replay records genuinely are test-runner output (pytest progress dots, the
`fastapi.testclient` deprecation warning, a `ResourceWarning`), so "test-runner
output" is right for all 37. Only the noun drifts between paragraphs. The 34 gate
captures alone are 1,905,636 bytes.

**ADVISORY 11 — a stale forward-reference on `main`, not in the banner.** `main`'s
`tools/door.py` comment above `MANIFEST_PREFIXES` says "the proof's evidence
landing carries 1,888,315 bytes of them in 35 files". This landing carries
**1,993,882 bytes in 37**. The comment is on `main` and this landing does not
touch `tools/door.py`, so it is not a banner defect — but it is a landed comment
about *this* landing that is now wrong by 2 files and 105,567 bytes, and it will
sit in the tree contradicting the banner. Worth a line in a later landing.

**ADVISORY 12 — two door reports on this landing quote different totals.** The
scripts door's §5a records "2,277,132 bytes" staged and "`evidence/` at 240"; I
re-derive **2,310,273** and **243**. The `evidence/` half is explained: that door
ran its dry run with `REPO` redirected to a checkout at `d859d82` (#143), where
`evidence/` holds exactly 240 — one landing behind the `a1b6a4f` this landing
will branch from. The 33,141-byte difference in the package total I could **not**
explain (it is not the door-report trio, which differs by 104,780, nor the two
late-added captures, which sum to 105,567): **NOT ESTABLISHED**. My figure is a
direct `stat` sum over the 59 files as they stand today and matches the banner
exactly, so the banner is not in doubt; but the two door reports should not be
read side by side without this note.

---

## Banner against land message

Mechanically compared, both directions: the two objects carry **31 distinct
numeric tokens** and the sets are **identical** — nothing appears in one that
does not appear in the other. The load-bearing strings agree too: the before-
object sha256, `2026-09-10T07:30:08Z`, `2026-09-10T07:14:38Z`,
`2026-09-09T22:55:27Z`, `success-condition (the oracle)`,
`protection-put-refused-20260910T071438Z.json`, `#143`. **They do not contradict
each other**, and neither contradicts anything I measured in the tree, the
package or the live API.

The message's trailers are the campaign's convention and match this session.

---

## The accounting

**103 claims driven, enumerated — not sampled.** The split, so the count has one:

| charge | claims |
|---|---|
| 1 — every number (counts 9, bytes 2, cap/prefixes 2, verdict split 5, before/after 2, `evidence/` 1, live GitHub 10) | **31** |
| 2 — the manifest mechanism (3) and this landing's computed inlined diff (2) | **5** |
| 3 — the flip's two attempts, the three JSON files | **7** |
| 4 — "this is the second" | **4** |
| 5 — Q1, Q2, the five runs and the marker | **9** |
| 6 — the three hedges (1 + 1 + 8) and the marked redaction (1) | **11** |
| 7 — the three cured sentences (3), the README against its files (12), the structural claim (1) | **16** |
| 8 — the universals (11), the strip rule (1), the retired strings and guards (7) | **19** |
| banner against land message | **1** |
| **total** | **103** |

**Refusals: 0.** Not one number in the banner failed re-derivation, and the
central claim — that this landing reaches the door under the cap because the
captures are listed rather than read — is not merely stated but measured, with a
436,261-byte margin on a worst-case reading.

**Advisories: 12.** None blocking; all cheap to cure, and four of them are
about the record around the banner rather than the banner itself.

| # | where | in one line |
|---|---|---|
| 1 | ¶2 | the manifest will carry **38** lines, not 37 — `evidence/captures/README.md` is manifested too |
| 2 | ¶7 | "deferred in every record staged here" is wider than the records (3 state it, 3 silent, 1 canned line contradicts) |
| 3 | ¶11 | the §4.7 hedge drops its sharper half — a SAFE verdict was already returned with both checks unestablished |
| 4 | ¶11 | the rotation hedge leaves the same record's "logged out on claude.ai" lead unnamed |
| 5 | MAKER-REPORT | its sha/bytes for the identity README are stale (cured after it was written) |
| 6 | ¶9 / README | the `contents: read` attribution rests on rulings item 9, not on the file cited beside it |
| 7 | ¶5 | "GitHub's rule, not the hand's convention" needs two more measured facts (sole collaborator; no self-approval) |
| 8 | ¶11 | the harness sentence names **eight** things for **nine** files |
| 9 | ¶13 | "the 43 files the migration moved" — the migration moved 50; the 43 is the capture subset its counts are over |
| 10 | ¶1 vs ¶2 | "34 gate captures and 3 replay records" then "37 captures" — the noun drifts, the bytes are right |
| 11 | `main` | `tools/door.py`'s comment about *this* landing says 35 files / 1,888,315 bytes; it is 37 / 1,993,882 |
| 12 | doors | the scripts door's §5a quotes 2,277,132 bytes and `evidence/` at 240 (its dry run read `main` at #143); the byte gap is NOT ESTABLISHED |

**Three measurements of my own were wrong before they were right**, and I record
them because a door that hides its misses is not a door: I counted the verdict
split over the clone's whole `evidence/captures/` directory (which held `main`'s
45 as well) and got 59/8/12; I counted distinct pull requests with
`grep -o 'pull/[0-9]*'`, which matches a zero-digit `pull/` and returned 24 for
23; and I searched `DESIGN.md` line by line for a quote that had wrapped, got
**0**, and was one step from refusing a true sentence. Each was re-measured
before anything was written down.

**Charge 7 could not be run in the form the brief set it** — the previous staged
README was overwritten by the `pkg-next` merge and the campaign directory has no
history. The coordinator's mid-door correction replaced it with a truth test on
the three altered sentences, and all three are true. Recorded as NOT ESTABLISHED
rather than passed.

**What I did not touch.** The working checkout was never written; all work was in
the clone. I opened no path in the never-open set. No secret, token, key or
person-data value appears in this report — the three Actions secret **names** are
reported because the banner counts them and the count is a claim. No
`__pycache__` was left under `build/`.

**The scripts door's round 2 landed while I worked** (`build/proof/doors/scripts-door-proof.md`,
last line `SCRIPTS SAFE`, twelve advisories, none blocking). I read it after
finishing my own measurements. Three of its findings and three of mine are the
same findings reached separately — its A2 (the caveat-7 locator), A3 (the Q2
universal) and A6 (eight things for nine files) are my §5.1, ADVISORY 2 and
ADVISORY 8. Convergence from two independent measurements is worth more than
either alone.

The banner is accurate, its universals hold or are honestly bounded, its hedges
are carried in the source's own words, it does not repeat the one overreach in
its own evidence, and the landing it describes is judgeable under the cap it
claims. Twelve advisories, none blocking.

BANNER SAFE
