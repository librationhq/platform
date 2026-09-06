# BANNER DOOR — the evidence landing (read-only, maker ≠ checker)

Door opened 2026-09-05. Repo `/Users/deepankerseth/Work/Libration AI Platform`,
`git rev-parse HEAD` = `b677677aee8512c658a3d8ad9d72a66093ab351d`, branch `main`,
`git status --porcelain` empty (clean). Nothing in this door was written by me.

Under the door: `build/banner-evidence.txt` (4388 bytes),
`build/land-msg-evidence.txt` (1853 bytes), landing performed by
`build/free-tree-window-evidence.sh` (read, not run). Maker's account:
`build/evidence-report.md` (63847 bytes) — checked, not trusted.

STATUS: in progress (findings written as found).

## 0. The texts moved under me mid-door — pinned

At 17:01:53 the coordinator rewrote both doored texts while I was measuring. I
re-read them and doored the current bytes, pinned by hash:

    banner-evidence.txt        sha256 57f09f82aab3fa6244358d1e432c36172f5353b50a78cea3c1bd93bf394a1c6b  4513 B
    land-msg-evidence.txt      sha256 8f35565d3f0689ddbd313d0a54123252e2188c8487ef339a5884d295393c55ea  1898 B
    free-tree-window-evidence.sh sha256 3332bdf11f93be150ae207f26e3aa6661bfd2c3931b6f2f78f4d8150446237ff 2744 B

Everything below is against those bytes. If they move again the door is void.

## 1. HEADLINE — "163 files under `evidence/`, 156 of them moved and 7 written to navigate them"

CONFIRMED, and the coordinator's cure is confirmed independently, not accepted.

    $ find "$B/evidence" -type f | wc -l                      -> 163
    $ awk -F'\t' '{print $3}' evidence/manifest.tsv | wc -l   -> 156   (unique: 156)
    $ comm -23 <on-disk sorted> <manifest paths sorted>       -> exactly 7:
        README.md  MANIFEST.md  manifest.tsv
        briefs/README.md  captures/README.md  doors/README.md  landings/README.md
    $ comm -13 ... (manifest rows with no file on disk)       -> 0

So the three populations are: 163 = every file that lands; 156 = rows in
`manifest.tsv`, i.e. the files *moved in* from `W/`; 7 = files this migration
*authored* (5 READMEs + the two manifests), which are not in the manifest
because a manifest does not hash itself. The window script's `[ "$N" = 163 ]`
and the banner's 163 are now the same population. The parts sum.

The 7 are exactly the 7 the coordinator named. No substitution.

## 7. THE COST FIGURES — re-measured, every one

    total over all 163            find -type f -exec stat -f %z + | awk sum -> 3250769   MATCHES banner
    over the 156 manifest paths   (measured on disk, not from the column)  -> 3176619   MATCHES banner
    manifest SIZE COLUMN sum      awk -F'\t' '{s+=$2}'                     -> 3176619   column agrees with disk
    over the 7 navigation files                                            ->   74150
    3176619 + 74150 = 3250769                                              SPLIT SUMS
    largest file                  sort -rn -> 79292  doors/banner-door-handoff.md   MATCHES banner
    fix_plan.md on disk / in HEAD  stat / git cat-file -s HEAD:fix_plan.md -> 1285736 both   MATCHES banner
    tracked now                   git ls-files | wc -l                     -> 692      MATCHES banner
    692 + 163 = 855                                                        MATCHES banner ("692 to 855, which is 692 + 163")

The byte figures are attributed to the RIGHT populations: 3,250,769 is stated
of the 163 and is the 163's total; 3,176,619 is stated of the 156 and is the
156's total. The old "692 + 156 = 848" was the wrong population (it added the
moved-only count to tracked while landing 163 files); 855 is right.

LESSER, non-blocking — "the whole tree gzips to 0.70 MB" is order-dependent and
the unit is MiB, not MB:

    cat (find order) | gzip -9   -> 737850 B = 0.7036 MiB = 0.738 MB
    cat (sorted)     | gzip -9   -> 725543 B = 0.6919 MiB = 0.726 MB
    tar cf - . | gzip -9         -> 786587 B = 0.7501 MiB
    maker's own report states      737147 B = 0.7029 MiB
The maker's 737,147 reproduces to within 703 bytes (concatenation order). "0.70"
is honest as MiB of the concatenated tree; it is not 0.70 MB decimal, and a
different concatenation order rounds to 0.69. Soft figure, correctly sourced,
does not block.

## 3. `handoff-sections/` — RUN, not read. CONFIRMED. The strongest claim holds.

    $ cd W/handoff-sections && cat $(ls -1 | sort) | shasum -a 256
      6a7d5f49220b76d628df2934b54895540c915f230e4910debe3414bba002f6c2  -
    $ shasum -a 256 "…/Libration AI Platform/exchange/THE_HANDOFF.md"
      6a7d5f49220b76d628df2934b54895540c915f230e4910debe3414bba002f6c2
    $ cat $(ls -1|sort) > /tmp/c && cmp /tmp/c exchange/THE_HANDOFF.md   -> identical, exit 0
    sizes: 13 sections sum to 87830; target is 87830.

13 sections, plain `cat` in sorted filename order (00-readfirst … 11-thecommand),
no separator, no trailing newline added. Byte for byte, same sha256. The claim
that the pieces are exactly redundant is TRUE and the drop is safe.

## 5. THE COUNTING RULE AND THE CAPTURE ARITHMETIC — driven

    $ ls captures/land-capture-*.txt | wc -l                     -> 43 files
    $ grep -l 'RESULT: GREEN' land-capture-*.txt | wc -l         -> 35
    $ grep -l 'RESULT: RED'   land-capture-*.txt | wc -l         ->  1  (land-capture-letter-records.txt)
    $ for f in …; do grep -q 'RESULT:' "$f" || echo "$f"; done   ->  7 with no verdict:
        land-capture-arc2-ledger.txt            (409 lines)
        land-capture-arc3-ledger.txt            (411)
        land-capture-arc5-ledger.txt            (411)
        land-capture-arc5b.txt                  (410)
        land-capture-freeze-hardening-2.txt     (411)
        land-capture-manifest-rows-3.txt        (410)
        land-capture-freeze-remainder.TRUNCATED-SNAPSHOT.txt (411)

35 + 1 + 7 = 43. The six kills are EXACTLY the six `README-captures.md` has always
named — I compared the seven no-verdict files against its table row by row and the
six named (arc2-ledger, arc3-ledger, arc5-ledger, arc5b, freeze-hardening-2,
manifest-rows-3) are six of the seven; the seventh is the TRUNCATED-SNAPSHOT.
CONFIRMED: 6 kills, unchanged, and the seventh is the named snapshot.
Real runs = 35 + 1 + 6 = 42; 42 + 1 snapshot = 43 files. The maker's report §4.5
derives this identically and is correct.

FINDING (see §12 below): the banner's sentence "There are 42 real captures; 7 carry
no verdict" mixes those two populations — only 6 of the 42 real captures carry no
verdict; the 7 is out of 43 files.

## 2 (part). The misfiled door report and the stray window scripts — named

`door-manifest-rows-report.md` is byte-identical in all three places:
`W/briefs/`, `W/doors/`, and the landing `evidence/doors/` —
sha256 `a6500a64aaecdf02404a9b0e92544b81c40af8ac32e21a47dd349ec263b27330`.
"identical to the copy that lands" CONFIRMED.

`evidence/briefs/` holds 46 files but `W/briefs/` holds 45. Reconciled:
45 − 1 (the misfiled door report, which does not land) + 2 (`free-tree-window-handoff.sh`
and `free-tree-window-handoff-cure.sh`, which live at `W/` top level, not in
`W/briefs/`) = 46. So 46 land under `briefs/`, and the banner's "45" is the count
of the SOURCE directory, not of what lands.

## 2. THE DISPOSITION COUNTS — re-derived by hashing, not by name

Source population built as the maker defines it (everything under `W/` except
`build/` and `.DS_Store`), **excluding my own door report** which I wrote into
`W/doors/` during this door and which would otherwise make it 217:

    $ find W -type f -not -path 'W/build/*' -not -name .DS_Store … | wc -l   -> 216   MATCHES
    $ bytes over those                                                       -> 4407587  matches maker
    $ by dir: records-2026-09-03 68 · captures 50 · briefs 45 · top level 26 · doors 14 · handoff-sections 13  = 216

ALREADY IN THE REPO — re-derived by hashing every one of the 216 and every one of
the 692 tracked with `shasum -a 256`, then joining on the hash (never on the name):

    $ join -t'\t' -1 1 -2 1 <(src hashes) <(repo hashes) | wc -l   -> 44 rows
    $ distinct SOURCE files matched                               -> 44
    **44 is RIGHT.**

THE RENAME CLAIM — CONFIRMED, but there are THREE, not one. Comparing basenames
across the 44 joined pairs, three matched by hash while the names differ:

    program-2026-09-02.md   ->  exchange/PROGRAM_2026-09-02.md
    rulings-2026-09-02.md   ->  exchange/RULINGS_2026-09-02.md
    rulings-2026-09-03.md   ->  exchange/RULINGS_2026-09-03.md

The banner says "a file that had been renamed on its way in was caught" — an
existential claim, so it is TRUE, and the maker's report §named `program-2026-09-02.md`.
Three were caught, not one. Understatement, not error. Does not block.

DISPOSITION SUM: 156 MOVE + 44 ALREADY + 15 SUPERSEDED + 1 DUPLICATE = 216. It sums.
44 + 15 + 1 = 60 = the "60 files do not land" of the land message. CONFIRMED.
The 15 superseded = 13 `handoff-sections/` + 1 letter draft + 1 window script (maker
§2.2); the 13 are proved redundant in §3 above.
The 1 misfiled door report = `door-manifest-rows-report.md`, byte-identical in
`W/briefs/`, `W/doors/` and the landed `evidence/doors/` (sha256 `a6500a64…b27330`). CONFIRMED.

## 4. THE SWEEP — re-run with my own patterns, counting OCCURRENCES not lines

The banner's numbers are over the **172 candidates** (216 − 44 already-tracked),
which is the population its own sentence names ("every candidate file was searched").
I built that population myself and swept it, and separately swept the 163 that land.

`sk-` — CONFIRMED, and the split is exactly right:

    over the 172 candidates: 29 occurrences in 9 files
      9  --ask-for-approval      (banner: 9)
      5  disk-full-read-access   (banner: 5)
      2  task-completion         (banner: 2)
     13  bare pattern, all in door reports (banner: 13)
                                 9+5+2+13 = 29   EXACT
    the 13: banner-door-letter-records 5 · records-door-115 3 · records-door-116 3
            · records-door-117 1 · records-door-118 1     — all door reports. CONFIRMED.

E-MAIL — CONFIRMED: 34 occurrences over the 172 candidates, in 32 files, and every
single one is the literal `noreply@anthropic.com`. No human address, no `@gmail`,
no `@libration`. Verified by regex `[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}`
over raw bytes, with a frequency table — the table has exactly one row.

THE TWO IP ADDRESSES — CONFIRMED exactly as described:

    captures/ci-watch-116.txt line 91, ONE line, the only one in the file:
    Post "https://api.github.com/graphql": read tcp 192.168.1.34:59073->20.207.73.85:443: read: connection reset by peer

`192.168.1.34` is RFC-1918; `20.207.73.85` is the address `api.github.com` resolved
to, named by the URL on the same line. The ONLY files in the whole landed tree
containing any dotted quad are that capture and `MANIFEST.md` (which discloses the
same pair). "a single error line of one capture, disclosed and not redacted" holds.

CREDENTIAL SHAPES — nothing found. Over the landed 163:
0 `-----BEGIN … PRIVATE KEY`, 0 `github_pat_`, 0 `gho_/ghs_/ghu_`, 0 `sk_live/sk_test`,
0 `AIza`, 0 JWT (`eyJ…`), 0 `ANTHROPIC_API_KEY`. Every hit on `ghp_` (5), `AKIA` (5),
`xox` (3), `PGPASSWORD`/`GITHUB_TOKEN`/`GH_TOKEN`/`AWS_SECRET`/`DATABASE_URL`/`Bearer `
(1 each) is a door report or `MANIFEST.md` NAMING the pattern it swept for — I read
every one in context. The single `password=` is `doors/records-door-118.md` quoting a
pattern. **"Zero credentials" CONFIRMED.**

TELEPHONE — the only phone-shaped runs in the landed tree are two occurrences of
`555-0199` in `briefs/arc-d03-dispatch-prompt.md`, both inside the product's own
safety line, both marked "(demo)". That is inside the fictional `555-01xx` register
the banner names, so the banner is correct. (The maker's report table claims
"any telephone number | 0 | 0 | 0 … `555-01xx` or otherwise" — that row is wrong,
but the BANNER does not repeat it. Maker error, not banner error.)

### REFUTED — the vault sentence

> "the two files that mention the vault cite paths only, which is the wall."

    $ grep -rli vault evidence/ | wc -l            -> 43 files (landed tree)
    $ grep -rli vault over the 172 candidates      -> 46 files, 86 occurrences
    $ grep -rhoi -E '.{0,20}vault.{0,20}' | sort | uniq -c
        72  "…amendment 1 / vault f17bd89) — NOT REMOVED"   (the gate's own waiver line,
                                                             replicated across the captures)
         …  BOOT_PROMPT.txt states the law; banner-rulings.md, three briefs, MANIFEST.md

43 landed files mention the vault, not two. The maker's report §3.2 makes the same
error in the same words ("Two files reference the vault") and the banner repeats it
as fact — which is exactly what this door is for.

Worse for the sentence: the two files the maker actually meant are `CODEX_FACTS.md`
and `handoff-sections/02-walls.md`, and **`handoff-sections/` does not land**. So in
the landed tree exactly ONE file cites a vault path.

The SUBSTANCE survives: I read the 86 occurrences by class and none quotes or
paraphrases vault content — 72 are a commit sha in a waiver line, the rest state the
law or cite a path. "nothing withheld / no hold-close content" stands. It is the
COUNT that is false.

CORRECTION: "43 landed files mention the vault — 72 of the 86 occurrences are the
gate's own `vault f17bd89` waiver line — and the one file that cites vault paths,
`CODEX_FACTS.md`, cites paths only, which is the wall."

LESSER (non-blocking) — the sweep numbers are of the candidates, and `MANIFEST.md`,
written afterwards, reproduces the sweep table verbatim. A reader grepping the LANDED
tree therefore finds 34 `sk-` (not 29) and 36 e-mails (not 34), the extra 6 and 2
being the manifest quoting the banner's own split. The banner's wording ("every
candidate file was searched") is accurate; the drift is worth knowing.

## 6. THE STALE-DENOMINATOR DISCLOSURE — both halves CONFIRMED, verbatim proved by hash

    $ shasum -a 256 W/captures/README-captures.md  evidence/captures/README-captures.md
      1479712c362cf422044fd1d6e20da807bb10faab91f1f3ca4432813db67ebeca   (both)
    $ cmp -> identical.  The landed note IS the source note, unedited.
    $ grep -n 'thirty-seven' evidence/captures/README-captures.md -> line 8. Half one CONFIRMED.

Half two: the NEW `captures/README.md` states beside it — *"That denominator was
correct when it was written and there are **42** real runs as of 2026-09-05; five
landings have been captured since. **The six named kills are unchanged and still
correct.**"* Both halves present. CONFIRMED.

And the block that README reproduces is byte-identical to the source's tail:

    new README tail  sha256 4c20df38f5e376a9c11beeeda1a33037c9c3bb5e26e97f34cfc85a8508a264ea  2070 B
    README-captures tail sha256 4c20df38f5e376a9c11beeeda1a33037c9c3bb5e26e97f34cfc85a8508a264ea  2070 B

matching the hash the maker's report §4.4 claims. "reproduced as written" CONFIRMED.

## 8. THE MAKER'S FOUR SELF-ACCUSATIONS

**(1) Clobbered three files.** NOT INDEPENDENTLY VERIFIABLE — it describes a transient
state of a build directory that has since been rebuilt. Nothing on disk can confirm or
refute it. It is a self-report, believable and consistent with the dated-subdirectory
layout that now exists, but the banner states it as fact and no artifact proves it.
Lesser; a confession against interest, so it does not block.

**(2) The wrap-safe false negative.** CONFIRMED, and it is worse than stated — the maker
made the same class of error TWICE. See (3).

**(4) The `grep -c` counts.** CONFIRMED exactly. I re-drove every row of the sweep table
over the 172 candidates counting files, lines and occurrences separately:

    sk-       files  9  lines 26  occurrences 29     (maker: 9 / 26 / 29)
    secret    files 10  lines 14  occurrences 15     (maker: 10 / 14 / 15)
    e-mail    files 32  lines 34  occurrences 34     (maker: 32 / 34 / 34)
    token     files 59  lines 71  occurrences 74     (maker: 59 / 71 / 74)
    password  files 48  lines 48  occurrences 48     (maker: 48 / 48 / 48)

Every row reproduces. The confession is accurate and the corrected table is right.

### (3) REFUTED — and this is the banner's worst sentence

> "that corrected search then showed that **neither copy of one banner on disk is what
> actually landed** — the landed text is a third revision that exists only inside
> `fix_plan.md`, now stated in the landings README under what a reader may not conclude"

FALSE. There are exactly two distinct contents of `banner-letter-records.txt` on disk:

    2c957458d6076054f0012c98f2717c8bb031fa3bcd749782c40a438d14bffd77  5466 B
        W/records-2026-09-03/…  ->  evidence/landings/2026-09-03/banner-letter-records.txt
    7a2a4f131fc39d8abfcb774a6b9c9209224e6f0373053c85dc13e9a0e29c24c6  7848 B
        W/banner-letter-records.txt (root)  ->  evidence/landings/2026-09-05/banner-letter-records.txt

The SECOND one is what landed, in full. Driven wrap-safe — strip the `> ` blockquote
prefix, collapse whitespace, then match:

    normalised root copy: 7816 chars.  Found in normalised fix_plan.md at index 15321.
    occurrences: exactly 1.
    text immediately BEFORE the match:  "…The ⟢ FOUNDER'S LETTER banner below stands;
                                         this supersedes it as the pointer."
    text immediately AFTER  the match:  "**⟢ 2026-09-03 · THE FREEZE REMAINDER CLOSED…"

The match runs boundary to boundary. Nothing in `fix_plan.md`'s banner is missing from
the disk copy and nothing is extra. **There is no third revision.**

And all three phrases the maker cites as the evidence are present in BOTH:

    "its preamble re-tensed to record his word"     fix_plan: True   09-05 copy: True
    "WHY THIS LANDS TWO DAYS AFTER ITS SITTING"     fix_plan: True   09-05 copy: True
    "the thirteen judgments no case tests"          fix_plan: True   09-05 copy: True

I then checked all 18 landed banner drafts the same way. **17 of 18 match `fix_plan.md`
in full.** The only one that does not is `2026-09-03/banner-letter-records.txt` — the
superseded earlier draft, which is exactly what one expects.

**THE CAUSE — a second wrap-safe false negative, in the "corrected" search.** The recipe
the maker used, and which it PRINTS in `landings/README.md` step 2 for the next reader:

    tr -s ' \n\t' ' ' < fix_plan.md > /tmp/flat
    tr -s ' \n\t' ' ' < banner-<landing>.txt | xargs -0 -I{} grep -cF {} /tmp/flat

collapses whitespace but never strips the `> ` blockquote prefix that the window script
itself writes on every line (`textwrap.fill(..., initial_indent="> ", subsequent_indent="> ")`).
I ran the maker's exact recipe and then the same test with the prefix stripped:

    maker's recipe as printed                    -> 0     (the false negative it acted on)
    same, with sed 's/^[[:space:]]*>[ ]\{0,1\}//' -> 1     (the banner IS there)

So the maker corrected a wrap-safe error with a search that had the same defect, got a
second false negative, and the banner reports that false negative as a discovery.

**THIS ALSO LANDS AS A FILE.** `evidence/landings/README.md` states it under "may not
conclude" as a verified fact — *"Verified 2026-09-05 against `fix_plan.md` at `b677677`:
**neither** copy of `banner-letter-records.txt` matches the banner that is actually in
the ledger. The landed text is a third revision that exists only in `fix_plan.md`."*
That is false, it enters the repository permanently, and it instructs every future
reader not to trust a directory that is in fact trustworthy. The broken recipe lands
with it.

CORRECTION: "the corrected search was still not wrap-safe — it collapsed whitespace but
left the `> ` blockquote prefix — so it gave a second false negative; driven properly,
the 2026-09-05 `banner-letter-records.txt` is exactly what landed, and 17 of the 18
landed banner drafts match `fix_plan.md` in full."

## 9. THE LAND MESSAGE

Mechanics, all pass:

    subject (line 1) length                 111   < 120  OK
    longest body line                        77   < 120  OK
    placeholder scan  grep '__[A-Z_]*__'   none          OK
    trailers, lines 32-33:
        Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>
        Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1

Both trailers are present and the attribution names **Claude Opus 5 (1M context)**,
matching the required form exactly. CONFIRMED.

COUNTS vs the banner — every number in the land message appears in the banner and
agrees: 163 · 156 · 7 · 42 · 14 · 45 · 44 · 216 · 692 · 15 · 1 · 13. The one figure
the land message states that the banner does not is "60 files do not land", which is
44 + 15 + 1 and which I verified sums. No disagreement.

QUOTED SPANS — every one, and where from:

| text | span | verbatim? | source |
|---|---|---|---|
| banner | `"thirty-seven real runs"` | YES | `captures/README-captures.md` line 8, contiguous on one line, no wrap to cross |
| land msg | *(none — no double-quoted span)* | — | — |

Backticked literals in the banner, each checked to resolve: `evidence/`,
`~/Work/libration-campaign`, `MANIFEST.md`, `manifest.tsv`, `exchange/THE_HANDOFF.md`,
`handoff-sections/`, `fix_plan.md`, `555-01xx`, `sk-`, `--ask-for-approval`,
`disk-full-read-access`, `noreply@anthropic.com`, `grep -c`. All present and correct.

THE "TEN PATHS" — CONFIRMED. `exchange/check_handoff.py` `WORK_MUST_EXIST` holds
exactly ten entries. I resolved each against the staged tree: nine exist under
`evidence/`; the tenth, `free-tree-window-letter-records.sh`, lands at
`evidence/briefs/…` rather than the root. `MANIFEST.md` §"What the checker needs"
states exactly that ("Nine of the ten paths resolve unchanged"), gives the two-line
cure, and says the change is the coordinator's to make. Honest and accurate.

## 10. THE WINDOW SCRIPT — every guard, and the read-back line

All guards present and correct:

    on main                    [ "$(git branch --show-current)" = main ]
    at the sha                 [ "$(git rev-parse --short HEAD)" = "$SHA" ]
    tree clean                 [ -z "$(git status --porcelain)" ]
    no open PR                 gh pr list --state open --json number -q length = 0
    no placeholder             grep -q '__[A-Z_]*__' … && REFUSE
    evidence/ not tracked      [ -z "$(git ls-files 'evidence/*')" ]   (currently 0 — verified)
    per-path collision         loop over every staged path, [ -e "$D/$f" ]  — covers all 163
    staged count               [ "$N" = 163 ]   — matches the tree and the cured banner
    single anchor              assert s.count(anchor) == 1   — verified: exactly 1 at line 17
    CHECKER banner below it    assert "…CHECKER PINNED TO A COMMIT" in first 400 chars after
                               — verified present, it is the very next block
    additions-only             s.replace(anchor, anchor + b, 1) is pure insertion

Two guards I tested rather than read:

**The placeholder guard does not misfire under `set -e`.** `grep -q PAT f && { exit 1; }`
with PAT absent: I ran the exact construct under `set -euo pipefail` and the script
survived (`AFTER — script survived`, exit 0). A failing left operand of `&&` is exempt
from errexit. No false refusal.

**The additions-only rewrite is safe.** The Python reads and rewrites `fix_plan.md` in
text mode, which would silently normalise line endings. I checked: `fix_plan.md` has
0 `\r` bytes and ends with a newline, so the round-trip changes nothing but the insert.

**THE MANIFEST-VERIFICATION LINE WORKS — it does NOT silently report zero.** I ran the
script's exact sub-expression read-only against the staged tree:

    $ cd evidence && shasum -c <(awk -F'\t' '{print $1"  "$3}' manifest.tsv) 2>/dev/null | grep -c ': OK'
      156
    $ same with -a 256 explicit  ->  156

`shasum -c` infers SHA-256 from the 64-hex digest length, so omitting `-a 256` is
harmless; the awk field order (`$1` sha, `$3` path) matches the file; the paths are
relative to `evidence/`, which is where the `cd` puts it; and `grep -c ': OK'` matches
shasum's output form. It will print **156**, and 156 is the right expectation because
the manifest covers the 156 moved files, not the 7 navigation files.

LESSER — the neighbouring read-back field IS misleading. `new files: $(git status
--porcelain | grep -c '^??')` will print **1**, not 163: git collapses a wholly
untracked directory to a single `?? evidence/` row. I reproduced this in a scratch
repo with a nested untracked tree — output was one line. Not a safety defect (the
count is asserted separately before the copy), but the operator reading "new files: 1"
after staging 163 files may think the copy failed.

## 11. CLAIMS ABOUT SOMETHING NOT YET DONE

Only one in the banner, and it is mild:

> "**THE COST, measured:** … tracked files 692 to 855, which is 692 + 163"

855 cannot have been measured — the landing has not run. 692 is measured (verified),
163 is measured (verified), the arithmetic is right, and the window script's collision
guard plus its `[ "$N" = 163 ]` assert make the outcome determinate. It is a projection
presented under the word "measured". LESSER.

"**NEXT:** the harness-agnostic architecture … lands on top of these paths" and the land
message's "lands next" are plainly future-tense. Not findings.

LESSER, but it lands as a file: `evidence/README.md` says of `check_handoff.py` —
*"That line is the whole reason for this migration and the coordinator repoints it as
part of the landing."* The window script does not touch `check_handoff.py`, so this
landing does not repoint it. `MANIFEST.md` gets it right in the same commit ("This is
a change to a tracked file and is the coordinator's to make, not this manifest's").
Two landed files disagree, and one asserts a result of something this landing does not do.

---

# VERDICT: **BANNER REFUSED**

Two sentences are refuted. Both are in the banner and both would enter `fix_plan.md`
permanently. Everything else in the banner — and it is a great deal — drove true,
including the strongest claim in it.

## REFUTED ① — the vault sentence

> "the two files that mention the vault cite paths only, which is the wall."

EVIDENCE: `grep -rli vault` over the landed tree returns **43 files** (86 occurrences
over the 172 candidates, 46 files). 72 of the 86 are the gate's own waiver line
`(founder, 2026-08-19, amendment 1 / vault f17bd89)` replicated across the captures.
The two files the maker meant are `CODEX_FACTS.md` and `handoff-sections/02-walls.md`,
and **`handoff-sections/` does not land** — so exactly ONE landed file cites vault paths.

CORRECTION: "43 landed files mention the vault — 72 of the 86 occurrences are the
gate's own `vault f17bd89` waiver line — and the one file that cites vault paths,
`CODEX_FACTS.md`, cites paths only, which is the wall."

(The safety conclusion is unharmed: I read all 86 by class and none quotes or
paraphrases vault content. It is the count that is false.)

## REFUTED ② — the third-revision sentence

> "that corrected search then showed that **neither copy of one banner on disk is what
> actually landed** — the landed text is a third revision that exists only inside
> `fix_plan.md`, now stated in the landings README under what a reader may not conclude"

EVIDENCE: driven against `fix_plan.md` wrap-safe (strip `> `, collapse whitespace).
The 2026-09-05 copy — sha256 `7a2a4f131fc39d8abfcb774a6b9c9209224e6f0373053c85dc13e9a0e29c24c6` —
appears in `fix_plan.md` **in full, exactly once, boundary to boundary**: the previous
banner's closing sentence sits immediately before it and the next banner's opening
immediately after. All three phrases the maker cites as proof are present in BOTH.
Of the 18 landed banner drafts, **17 match `fix_plan.md` in full**; the only one that
does not is the superseded 2026-09-03 draft, exactly as expected. There is no third
revision.

CAUSE: a SECOND wrap-safe false negative. The recipe the maker used — and prints in
`evidence/landings/README.md` step 2 for future readers — collapses whitespace but
never strips the `> ` blockquote prefix the window script itself writes. I ran it:
the maker's recipe returns **0**; the same test with the prefix stripped returns **1**.

CORRECTION: "the corrected search was still not wrap-safe — it collapsed whitespace but
left the `> ` blockquote prefix — so it gave a second false negative; driven properly,
the 2026-09-05 `banner-letter-records.txt` is exactly what landed, and 17 of the 18
landed banner drafts match `fix_plan.md` in full."

ALSO BLOCKS THE FILE: `evidence/landings/README.md` states the same falsehood as a
verified fact and ships the broken recipe. Both must be corrected before the landing.

---

# LESSER FINDINGS — with my ruling on each

| # | finding | blocks? |
|---|---|---|
| L1 | **WHAT LANDS is a category list, not a split of 156.** Each clause is individually CORRECT — I drove all of them: 42 real captures (35 GREEN + 1 RED + 6 kills); 14 door reports; 45 = 11 maker briefs + 16 door briefs + 13 window `.sh` + 5 window `.py`; 42 landings files; 1 ledger; 2 manifests. But they do not sum to 156, and 11 landed files are named by no clause: 6 `ci-*` logs, `drive_d02_claims.py`, `BOOT_PROMPT.txt`, `CODEX_FACTS.md`, `CODEX_HELP_VERBATIM.txt`, and the snapshot capture. The headline now gives 163 = 156 + 7 and `evidence/README.md` gives the per-directory split, so nothing is hidden. | **No** — every count is true |
| L2 | "There are 42 real captures; **7 carry no verdict**" — the 7 is over the **43 capture files**; only **6** of the 42 real captures lack a verdict. Same population conflation the headline was just cured for. The sentence names the seventh as a snapshot, so no reader is misled about any fact. One word fixes it ("of the 43 capture files, 7 carry no verdict"). | **No**, narrowly |
| L3 | "the whole tree gzips to **0.70 MB**" — that is **MiB**, and it is concatenation-order dependent: find-order `gzip -9` = 737,850 B (0.7036 MiB, matching the maker's 737,147); sorted order = 725,543 B (0.6919 MiB, rounds to 0.69). Honest, soft, correctly sourced. | No |
| L4 | "**THE COST, measured:** … tracked files 692 to 855" — 855 is a projection, not a measurement; the landing has not run. Inputs verified (692, 163) and the window's count assert makes it determinate. | No |
| L5 | The sweep numbers are of the **172 candidates**. `MANIFEST.md`, written after, reproduces the sweep table, so a reader grepping the **landed** tree finds 34 `sk-` (not 29) and 36 e-mails (not 34) — the extra 6 and 2 being the manifest quoting the banner's own split. The banner's wording ("every candidate file was searched") is accurate. | No |
| L6 | "a file that had been renamed on its way in was caught" — **three** were: `program-2026-09-02.md`, `rulings-2026-09-02.md`, `rulings-2026-09-03.md`. Understatement, not error. | No |
| L7 | The window read-back's `new files: $(git status --porcelain \| grep -c '^??')` will print **1**, not 163 — git collapses a wholly untracked directory. Reproduced in a scratch repo. Cosmetic; the count is asserted separately before the copy. | No |
| L8 | `evidence/README.md` says the coordinator "repoints [`check_handoff.py`] **as part of the landing**". The window script does not touch it. `MANIFEST.md` gets it right in the same commit. Two landed files disagree. | No — but fix the sentence |
| L9 | The **maker's report** table row "any telephone number \| 0 \| 0 \| 0" is wrong — `briefs/arc-d03-dispatch-prompt.md` carries two `555-0199`, both inside the product's safety line, both marked "(demo)", both inside the fictional register the banner names. **The banner does not repeat this error.** Maker defect only. | No |
| L10 | Self-accusation ① (clobbered three files) describes a transient state of a rebuilt directory and **cannot be independently verified** from anything on disk. Confession against interest; consistent with the dated-subdirectory layout that now exists. | No |
| L11 | The doored texts were rewritten at **17:01:53**, mid-door, to cure the 156/163 headline. I re-read and pinned them by hash and drove the cure independently rather than accepting it — the cure is CORRECT in all three parts (163 = 156 + 7 with exactly the 7 named; 3,250,769 over the 163 and 3,176,619 over the 156, both attributed to the right population; 692 + 163 = 855). Hashes were unchanged at the close of the door. | No |

---

# WHAT DROVE TRUE — the confirmed record

- **Headline** 163 = 156 manifest rows + 7 authored navigation files; the 7 named exactly; 0 manifest rows without a file; 0 files missing from the manifest.
- **`handoff-sections/`** — RUN. `cat` of the 13 in sorted order reproduces `exchange/THE_HANDOFF.md` byte for byte, sha256 `6a7d5f49…f6c2`, 87,830 B, `cmp` clean. The banner's strongest claim is TRUE.
- **44 already-in-repo** re-derived by sha256 join over 216 × 692, never by name. 44 is right. 216 files / 4,407,587 B and 692 tracked all confirmed. 156 + 44 + 15 + 1 = 216; 44 + 15 + 1 = 60.
- **The misfiled door report** `door-manifest-rows-report.md` byte-identical in all three places (`a6500a64…`).
- **Every cost figure**: 3,250,769 / 3,176,619 / 74,150 (sums) / largest 79,292 = `doors/banner-door-handoff.md` / `fix_plan.md` 1,285,736 / 692 / 855.
- **The manifest's own size column** sums to 3,176,619, agreeing with disk.
- **The sweep**: `sk-` 29 with the split 9 + 5 + 2 + 13 EXACT, the 13 all door reports; 34 e-mail occurrences in 32 files, every one `noreply@anthropic.com`; 0 private keys, 0 JWTs, 0 real tokens — every `ghp_`/`AKIA`/`xox`/`PGPASSWORD`/`GITHUB_TOKEN`/`GH_TOKEN`/`AWS_SECRET`/`DATABASE_URL`/`Bearer` hit read in context and every one a door report or the manifest naming the pattern it swept for; the only phone-shaped runs are two `555-0199` inside the fictional register. **"Zero credentials" holds.**
- **The two IP addresses**: `captures/ci-watch-116.txt` line 91, ONE line, the only such line in the file; `192.168.1.34` RFC-1918 and `20.207.73.85` named by the `api.github.com` URL on the same line; nothing else of that kind in the tree but the manifest's own disclosure.
- **The counting rule**: 43 files, 35 GREEN, 1 RED, 7 no-verdict, 6 kills matching the README's named six row for row, the seventh the named snapshot.
- **The stale denominator**: landed `README-captures.md` byte-identical to source (`1479712c…`), says "thirty-seven"; the new README states 42 beside it and that the six kills are unchanged; the reproduced block hashes `4c20df38…`, matching source tail exactly.
- **`grep -c` self-accusation**: every row of the corrected table reproduces (9/26/29, 10/14/15, 32/34/34, 59/71/74, 48/48/48).
- **The land message**: subject 111, longest body line 77, no placeholder, both trailers naming Claude Opus 5 (1M context), every count agreeing with the banner.
- **The window script**: every guard present and correct; the placeholder guard tested not to misfire under `set -e`; `fix_plan.md` has no CRLF so the rewrite is additions-only; the anchor is unique; the CHECKER banner is directly below it; **the manifest-verification read-back works and prints 156, not zero.**
- **The "ten paths"**: `WORK_MUST_EXIST` holds exactly ten; nine resolve under `evidence/`; the tenth is disclosed with its cure in `MANIFEST.md`.

DOOR CLOSED 2026-09-05. Repo untouched: `b677677`, clean, 0 modified paths.

---

# SECOND PASS — the cured texts, 2026-09-05 (after the first refusal)

Re-pinned:

    banner-evidence.txt          db146420e9df848d460774fd111424e27ae0ecebd02c0cfb98664295257410c6
    land-msg-evidence.txt        8f35565d3f0689ddbd313d0a54123252e2188c8487ef339a5884d295393c55ea (unchanged)
    free-tree-window-evidence.sh 3332bdf11f93be150ae207f26e3aa6661bfd2c3931b6f2f78f4d8150446237ff (unchanged)
    evidence/landings/README.md  dcf5dfa286a1a094586aa2b32b7c9d853579c9c7fb51466581c7d7dad6dd49fe
    evidence/README.md           8d617ce4a7e2d5cc9250042d07609703655a6e095e05b1f6139c29e0d31df9df

Repo `b677677`, clean, 0 modified. Staged tree **163** files. `manifest.tsv`
**156 OK, 0 FAILED** after the README edits; `landings/README.md`, `README.md` and
`MANIFEST.md` are correctly not manifest rows, so the edits could not disturb it.

## VERDICT: **BANNER REFUSED** (second pass)

Cure ② is correct in every clause. Cure ① is not, and it fails the way the
coordinator suspected. Two of the five lesser cures introduced new defects.

### REFUTED ③ — the vault sentence, still a wrong count, now twice

> "43 landed files mention the vault, of which 72 of the 86 occurrences are the
> gate's own `vault f17bd89` waiver line replicated across the captures, and the
> one landed file that cites vault paths, `CODEX_FACTS.md`, cites paths only"

**(a) 86 is the candidate figure. Over the landed 163 it is 85.**

    landed 163 -> 43 files, 85 occurrences        72 waiver + 13 non-waiver = 85
    172 candidates -> 46 files, 86 occurrences

The sentence scopes itself to "43 **landed** files" and then takes its denominator
from the 172. That is the same population mix the sentence was cured for, and it is
now in direct conflict with the sentence the coordinator added three clauses earlier
("The sweep counts below are over the 172 files considered, not over the 163 that
land"). One of the two must go.

**(b) Two landed files cite vault paths, not one.** `MANIFEST.md` lands and cites
`2_Internal`, `5_Axis`, `2_Business`, `3_Data_Governance` and `~/Work/Libration Docs/…`
in its own hold-close paragraph. The 13 non-waiver occurrences split:
CODEX_FACTS.md 5, MANIFEST.md 3, BOOT_PROMPT.txt 1 (states the law, no path),
three briefs 1 each and banner-rulings.md 1 ("the vault amendment", no path).

CORRECTION: "43 landed files mention the vault, 72 of the 85 occurrences being the
gate's own `vault f17bd89` waiver line replicated across the captures; the two that
cite vault paths, `CODEX_FACTS.md` and this manifest, cite paths only, which is the wall."

### REFUTED ④ — `MANIFEST.md` still carries falsehood ① into the repository

    MANIFEST.md:362  "Two files reference the vault and **both cite paths
                      only**: `CODEX_FACTS.md` … and `handoff-sections/02-walls.md`,
                      which states the law itself and does not land."

The coordinator asked me to check this rather than assume. It is **not cured**. The
banner's corrected sentence and the manifest that ships beside it now disagree, and
the manifest carries the version already refuted. (Its parenthetical "does not land"
is more careful than the banner's old wording, but "Two files reference the vault"
remains false, and the manifest is itself a third file that references it.)

### REFUTED ⑤ — the new recipe is the THIRD version of the same mistake

Asked to run it, I ran it exactly as printed.

    (a) a banner that IS present  (2026-09-05/banner-letter-records.txt) -> 1   correct
    (b) a banner that is NOT present (2026-09-03/banner-letter-records.txt) -> 0   correct

Both of the coordinator's two cases pass. But over all 18 landed drafts the printed
recipe returns **9**, not 17:

    banner-arc1.md arc2 arc3 arc3b arc4a arc5 arc5b drafts rulings.md  -> 0  (all nine)
    the six 2026-09-03 .txt drafts + the three 2026-09-05 .txt drafts  -> 1  (except the
                                                                            superseded one)

CAUSE: the nine `.md` drafts are stored **already hard-wrapped and already `> `-prefixed**
— `banner-arc4a.md` is 109 lines, every one beginning `>`. The recipe strips the prefix
from `fix_plan.md` but **not from the needle**, so the needle keeps its `> ` markers and
matches nothing. The bug moved; it did not go.

    $ grep -c '^>' banner-arc1.md   -> 25 of 25 lines
    $ grep -c '^>' banner-freeze.txt -> 0 of 1 line

THE FIX, verified — apply the same `sed` to the needle:

    sed 's/^> \{0,1\}//' fix_plan.md        | tr -s ' \n\t' ' ' > /tmp/flat
    sed 's/^> \{0,1\}//' banner-<landing>.* | tr -s ' \n\t' ' ' > /tmp/needle
    grep -cFf /tmp/needle /tmp/flat

Run over all 18: **17 of 18 present**, the one 0 being the superseded 2026-09-03
draft — reproducing the door's Python drive exactly.

SECOND DEFECT IN THE SAME SECTION: the README says *"Banners are one long line here"*.
False for those nine files (25–112 lines each). That sentence is what makes the
one-sided `sed` look sufficient.

THIRD: `landings/README.md` asserts "**17 of the 18 banner drafts here appear in the
ledger in full**" — which is TRUE, I verified it — but its own printed recipe yields 9.
A reader who follows the instructions gets a number that contradicts the claim three
paragraphs above it.

### REFUTED ⑥ — `evidence/README.md` now contradicts itself in one section

The L8 cure was added but the sentence it replaces was not removed. Four lines apart:

    "**It is superseded, not repointed:** … Nothing in *this* landing touches it"
    "That line is the whole reason for this migration and the coordinator repoints
     it as part of the landing."

Delete the second.

## CONFIRMED THIS PASS

- **Cure ② is right in every clause.** "still not wrap-safe … left in the `> `
  blockquote prefix … a second false negative … the 2026-09-05 draft **is** exactly
  what landed, and 17 of the 18 landed banner drafts match `fix_plan.md` in full, the
  eighteenth being a superseded draft" — every part matches my drive.
- **`landings/README.md`'s correction paragraph is honest.** Its only remaining
  mention of the third-revision claim is the italic paragraph recording that an
  earlier version asserted it and why it was false. That is a record, not a repetition.
  Keeping it is right.
- **No landed file still repeats falsehood ②.**
- **L2 cured correctly**: "43 capture files: 42 real runs and one mid-run snapshot …
  Seven of the 43 carry no verdict; six of the 42 real runs are kills" — matches my
  drive exactly (43 files, 35 GREEN + 1 RED + 7 no-verdict, 6 kills + 1 snapshot).
- **L3 cured correctly**: "about 0.70 MiB … depends on concatenation order … an
  estimate and not a measurement". MiB is the right unit; my two orders gave 0.6919
  and 0.7036 MiB.
- **L4 cured correctly**: "a projection the window script makes deterministic by
  asserting the staged count before it copies" — the assert is `[ "$N" = 163 ]`.
- **L5 cured correctly** in itself — but see ③(a): it now contradicts the vault sentence.
- **Manifest integrity**: 156 OK / 0 FAILED after the edits; tree still 163.

## ON THE POINTS PUT TO ME

- **L6, understatement.** No, it is not a defect. "a file … was caught" is an
  existential claim and it is true of three. A record that says less than it could is
  not a record that says something false. I do not ask for a change. ("three files"
  costs one word and is strictly better, but that is taste, not the door's business.)
- **L1, L7, L9 left.** I agree with all three. L1's clauses are each individually
  true (I drove 42/14/45/42 and the 45 splits 11+16+13+5). L7 is cosmetic. L9 is a
  maker-report defect the banner does not repeat.

---

# THIRD PASS — 2026-09-05

Re-pinned: banner `0397e7c83677c5499a39c36bd26963cc93dc261a0d50576404f6fcdc795db06f`;
land-msg `8f35565d…` (unchanged); MANIFEST.md `ffd4250187fc943320ab7944ff92a1a264e1acb1c362d28d3b05c783ed47bcc8`;
landings/README.md `8e249ee0…`; README.md `ac54151c…`. Repo `b677677`, clean.
Tree **163**. `manifest.tsv` **156 OK / 0 FAILED**.

## VERDICT: **BANNER REFUSED** (third pass) — one blocking finding

③ ④ ⑤ ⑥ are all genuinely cured. The repair of the broken file is sound. But the
cure edits moved a number the banner still quotes.

### REFUTED ⑦ — the cost byte figure is stale by exactly the cure edits

> "163 files totalling **3,250,769** bytes, of which the 156 moved account for 3,176,619"

    TOTAL over the 163, re-measured : 3,252,252     banner says 3,250,769   DELTA +1,483
    moved (the 156 manifest rows)   : 3,176,619     CORRECT and stable
    the 7 navigation files          :    75,633     was 74,150 at pass one, DELTA +1,483
    3,176,619 + 75,633 = 3,252,252                  the split still sums, to the new total

The 1,483 bytes are precisely the three cure edits — `MANIFEST.md`, `README.md`,
`landings/README.md`. The moved figure is right and cannot drift, because manifest
rows never change; the total drifts every time a navigation file is edited.

`MANIFEST.md` carries the same stale number and one derived from it:

    | tracked bytes | 17,220,741 | +3,250,769 | 20,471,510 (+18.9%) |
    tracked bytes re-measured  : 17,220,741   CORRECT
    should read                : +3,252,252 -> 20,472,993   (18.88%, still "+18.9%")
    tracked files 692 -> 855 (+23.6%)   CORRECT

CORRECTION: "163 files totalling 3,252,252 bytes, of which the 156 moved account for
3,176,619" — and the same two cells in `MANIFEST.md`. **Re-measure as the last act
before the window runs, or quote only the stable 3,176,619**, because any further
edit to a navigation file invalidates the total again. This is the third-order cost
of curing, and it has now bitten once.

## ③ CURED — all four numbers driven over the right population

    over the landed 163 : 43 files mention the vault, 85 occurrences
                          72 = `vault f17bd89`, the gate's waiver line
                          13 = the remainder (CODEX_FACTS 5, MANIFEST 3, BOOT_PROMPT 1,
                               three briefs 1 each, banner-rulings 1);  72 + 13 = 85
    files citing vault PATHS : 2 — `CODEX_FACTS.md` and `MANIFEST.md` itself

Exactly what the banner now says. **The two population sentences can both be true,
and both ARE true**: `sk-` = 29 and e-mail = 34 are over the 172 considered (I drove
both), and 43/85/72 are over the landed 163 (I drove all three). No contradiction.

## ④ CURED — and the repair checked harder than anything else

The regex that cut the sentence in half could have cut elsewhere. Four checks:

1. **Wrap-safe fragment hunt** over all 163 files (join lines, then match — a
   line-based grep misses anything that wrapped, and my own first attempt at this hunt
   did exactly that):
       "Two files reference the vault"      -> 0 anywhere
       "only**.md` (lines"                  -> 0 anywhere
       "49, 81, 89, 95, 148" / "lines 49"   -> 0 anywhere
       "both cite paths only"               -> 1, the legitimate new sentence
       "third revision"                     -> 1, the honest correction record
   **No fragment of the mangled sentence survives.**
2. **The check `shasum -c` cannot do.** `MANIFEST.md` is not a manifest row, so the
   manifest cannot detect damage to it. I cross-checked its own hash table instead:
   157 sha lines, **156 name a manifest path and all 156 AGREE with `manifest.tsv`,
   0 disagree**, 1 is prose. The regex did no collateral damage to the table.
3. **Structural integrity**: 6 ``` fences (even), 112 `**` markers (even), backticks
   balanced (958 after removing fences), 0 lines with an odd backtick count, file ends
   with a newline. Nothing left half-open.
4. **The paragraph reads coherently end to end** — law, then 163/43/85/72, then the
   two path-citing files named, then the third that does not land, then the refusal
   line. Rewriting the whole paragraph rather than patching it was the right call and
   it is what fixed it.

**On dropping the line numbers — right call, no evidence lost.** All five descriptors
resolve by name inside `CODEX_FACTS.md`: hooks path (1 hit), INITIATE read order (2),
`1_Truth/CONTINUITY_CHARTER.md` (1), a sibling `AGENTS.md` (13), `1_Truth/6_Witness-Codex.md` (1).
A name survives an edit to the file; a line number does not, and `CODEX_FACTS.md` is
not the oracle for its own line numbering. Names are strictly more durable here.

## ⑤ CURED — run as printed

    strip() { sed 's/^> \{0,1\}//' "$1" | tr -s ' \n\t' ' '; }
    over all 18 drafts -> 17 ones, 1 zero; the zero is 2026-09-03/banner-letter-records.txt

Matches the coordinator's count and my own Python drive. The 9/9 split is exact:
9 drafts are one long line with no prefix, 9 are stored already wrapped with every
line beginning `>` (`banner-arc4a.md` 109 of 109). 9 + 9 = 18.

## ⑥ CURED — `grep -rc repoints` returns 0 across the landed tree.

## LESSER — none block

- **The line you said you fixed is still there.** `landings/README.md` step 2 prose
  still reads *"Banners are one long line here"*. The 9/9 correction went into the
  code comment inside the fence, six lines below, which now contradicts the prose
  above it. The operative instruction is correct, so no reader is misled to a wrong
  answer — but the sentence is still false. One line.
- **"the vault figures just given"** points backwards; the vault figures appear
  *after* that sentence, in the next clause. Should read "that follow" or "below".
- `MANIFEST.md` still says gzip is "737,147 bytes (**0.70 MB**)" where the banner now
  correctly says "about 0.70 **MiB**". Current measure 738,462 = 0.7042 MiB. Both are
  estimates of the same thing; the unit disagreement between two landed files is worth
  one character.
- **"A third file that cites the law itself, `handoff-sections/02-walls.md`, does not
  land."** `BOOT_PROMPT.txt` also states the law ("the vault is readable and never
  writable, hold-close content never enters this repository") and it *does* land. The
  indefinite "A" makes the sentence existential rather than a count, so it is not
  false, but a reader may take the law-citing set as exhausted.
- No landed file contradicts any other on the vault count: the only vault figures
  anywhere in the tree are `MANIFEST.md` lines 362–364, and they match the banner.

---

# FOURTH PASS — 2026-09-05

Pinned: banner `d3cd1717a005b3d897055bcd94aa6c4f232ff52396cc72dbe0aa6e241e288978`;
land-msg `8f35565d…` (unchanged since pass one); MANIFEST.md `6022a9b5…`;
landings/README.md `8e249ee0…` (**unchanged since pass three**); README.md `ac54151c…`;
captures/README.md `c406cbd8…`; briefs/README.md `d1e2301a…`; doors/README.md `a530266f…`.
Repo `b677677`, clean, 0 modified.

## VERDICT: **BANNER REFUSED** (fourth pass)

**The banner itself is clean.** ⑦ is cured, and cured the right way. Three landed
evidence files carry defects — two of them the exact class asked about, and one is a
sentence reported cured twice that is still not cured.

## ⑦ CURED — verified

    manifest.tsv size column sum          -> 3,176,619
    stat over those same 156 paths on disk -> 3,176,619      two independent derivations, equal
    rows                                   -> 156
    manifest.tsv self-check                -> 156 OK, 0 FAILED
    tree                                   -> 163 files

No text anywhere quotes a total over the 163. All seven variants searched across the
whole landed tree plus both doored texts:

    3,250,769 / 3250769 / 3,252,252 / 3252252 / 20,471,510 / 20471510 / 20,472,993  -> 0 each

The banner now reads "163 files, of which the **156 moved account for 3,176,619
bytes** — the one figure here that cannot drift, because a manifest row never
changes — plus seven navigation files of roughly 75 KB, whose exact total moves every
time one of them is edited and is therefore not quoted." Measured: nav total is
**75,887 B** — "roughly 75 KB" holds, and it is declared to move. Correct.

## THE DRIFTING-NUMBER SWEEP — the answer to the direct question

I enumerated every number in every landed file and classified it by whether its
population includes any of the seven navigation files.

**BLOCKING — two counts whose stated definition does not yield the number given.**
These are the same disease inverted: the number is over the manifest rows, the
definition names the directory, and the directory holds one more file — its README.

    doors/README.md    "**14 files.** *Definition: every file in this directory;
                        one file per door run.*"
                        -> doors/ holds 15 files on disk. Applying the stated
                           definition gives 15, not 14.

    captures/README.md "Measured 2026-09-05 over the 50 files in this directory"
                        -> captures/ holds 51 files on disk.

The numbers 14 and 50 are RIGHT (14 door reports, 50 manifest rows). The definitions
are false. Their two siblings prove the author knows the correct form:

    briefs/README.md   "**46 files.** *Definition: every file in this directory
                        except this README.*"              CORRECT (47 on disk)
    landings/README.md "**42 files.** *Definition: every file under this directory
                        except this README.*"              CORRECT (43 on disk)

Fix: four words each. This is the campaign's own "a count must carry a definition
that produces it", and four landings have closed on arithmetic of this shape.

**BLOCKING — the same ⑦ defect, uncured, in `MANIFEST.md`.**

    "`gzip -9` over the concatenated tree is **737,147 bytes** (about 0.70 MiB,
     concatenation-order dependent)"
    measured now: 738,560 bytes (0.7043 MiB)   -> the quoted exact figure is stale by 1,413

The hedge covers the MiB, not the precise byte count, and that byte count is computed
over all 163 including the navigation files, so it re-stales on every cure — it has
already drifted twice in this door (737,147 → 738,462 → 738,560). The banner's own
cure (quote only what cannot move) was not carried into this line. Drop "737,147
bytes" and keep "about 0.70 MiB, concatenation-order dependent", which is what the
banner says.

**OF THE CLASS BUT SAFE — no action needed, recorded so they are known:**

| figure | where | why it holds |
|---|---|---|
| "about 20.5 MB (+18.9%)" | MANIFEST.md cost row | over the 163; actual 20,473,247 = 20.47 MB, 18.89%. Both hedged and rounded with wide margin. |
| "largest file landing is 79,292 bytes" | banner | a MAX over the 163. Largest nav file is `MANIFEST.md` at 36,008 — **43,284 bytes of headroom**. Cannot flip without the manifest more than doubling. |
| "roughly 75 KB" | banner | hedged, and the banner itself says it moves. |
| "163 files" / "692 to 855" | banner | counts, and the window script **asserts** `[ "$N" = 163 ]` before it copies — a drift becomes a refusal, not a lie. Guarded by construction. |
| per-directory table (50/14/46/42/4 = 156) | evidence/README.md | explicitly the 156 split, stated as "**156 files, 3,176,619 bytes**". Correct. |

## STILL NOT CURED — reported done twice

`landings/README.md` is **byte-identical to pass three** (`8e249ee0…`). Step 2's prose
still reads, wrap-safe over the joined file:

    "Banners are one long line here"                                 -> 1 occurrence
    "nine are stored as one long line"                               -> 0
    "nine already wrapped"                                           -> 0

The nine/nine correction exists only where it existed last pass — inside the fenced
code comment ("Nine of the drafts here are themselves stored already wrapped and
already `> `-prefixed"). The prose sentence six lines above it is unchanged and still
false: nine of the eighteen drafts are not one long line. Reported cured twice.

I keep my pass-three ruling on harm: the operative instruction is correct, so no
reader reaches a wrong answer. But it is a false sentence in a landed file, and the
read-back that was supposed to catch it has now missed it twice.

## THE OTHER THREE LESSERS — CURED

- "just given" -> **"stated further down"**. Correct; the vault figures do follow.
- `MANIFEST.md` gzip now says "about 0.70 MiB, concatenation-order dependent",
  matching the banner (but see the stale byte figure above).
- The "third file" sentence now reads: *"Other landed files state the law without
  citing a vault path — `BOOT_PROMPT.txt` among them — and `handoff-sections/02-walls.md`,
  which states it too, does not land."* The set is no longer read as exhausted. Correct.

## ON THE QUESTION PUT TO ME — stable figure, or true total re-measured?

**Quoting only the stable figure is the right call, and I would make it the rule
rather than the exception.** Four reasons, in order of weight:

1. **A re-measured total is correct only at the instant of measurement.** The banner
   is written before the window runs and there is always a gap; every cure re-opens
   it. Re-measuring makes the figure a race against your own editing, which is what
   you meant by "resetting the clock on the same defect".
2. **3,176,619 is the only figure in this landing with a machine oracle behind it.**
   `manifest.tsv` pins it and `shasum -c` proves it, 156 of 156. A record should
   prefer the quantity something can check over the quantity that merely happened to
   be true once.
3. **The count is guarded and the bytes are not.** The window asserts `N = 163` before
   copying, so a count drift refuses. No such guard exists for a byte total, so a byte
   total over a mutable population has nothing that can catch it going wrong.
4. **The reader loses nothing.** The exact total is one command away from the tree,
   and the tree is the oracle anyway — which the evidence README already says.

The caveat, so the rule is not over-applied: the principle is *prefer the quantity
that has an oracle*, not *never quote a total*. If a total over the whole tree were
genuinely needed, the honest form is to make the window script **assert** it the way
it asserts 163 — then a drift refuses instead of lying, and the figure earns its place.

---

# FIFTH PASS — 2026-09-05

Pinned: banner `d3cd1717…` (unchanged since pass four); land-msg `8f35565d…`;
window `3332bdf1…`; MANIFEST.md `34705ba3…`; captures/README.md `747793bf…`;
doors/README.md `3e9a16d5…`; landings/README.md `ee00e690…`; briefs/README.md
`d1e2301a…`; README.md `ac54151c…`. Repo `b677677`, clean, 0 modified.

## VERDICT: **BANNER REFUSED** (fifth pass) — one finding

The four cures are real. The definition sweep is clean. But the drifting-number
class has bitten one more figure, and it is the sentence that was scoped to the
mutable population at my own asking.

## THE FOUR CURES — all PASS, confirmed on JOINED text

    doors/README.md     "every file in this directory except this README"          present 1
                        "every file in this directory; one file per door run"      absent  0
    captures/README.md  "over the 50 files ... other than this README"             present 1
                        "over the 50 files in this directory:"                     absent  0
    MANIFEST.md         "737,147"                                                  absent  0
                        "about 0.70 MiB"                                           present 1
    landings/README.md  "Banners are one long line here"                           absent  0

`landings/README.md` step 2 now reads: *"Nine of these drafts are stored as one long
line and nine are stored already wrapped and `> `-prefixed…"* — the 9/9 split I drove
independently. Third time asked, cured.

## DEFINITION SWEEP — clean, no further mismatch

Every stated definition in a landed file, checked against disk:

    captures/README.md  50, "other than this README"   disk 51, rows 50   YIELDS 50  OK
    briefs/README.md    46, "except this README"       disk 47, rows 46   YIELDS 46  OK
    doors/README.md     14, "except this README"       disk 15, rows 14   YIELDS 14  OK
    landings/README.md  42, "except this README"       disk 43, rows 42   YIELDS 42  OK
    README.md (root)     4, names the four files       disk  7, rows  4   explicit    OK
    MANIFEST.md         "tracked files is `git ls-files | wc -l`"          692 exact  OK

No number in any landed file now has a definition that fails to produce it.

## REFUTED ⑧ — the vault occurrence figures are stale, and self-referentially so

> banner: "over the 163 files that land, 43 mention the vault in **85** occurrences,
> of which **72** are the gate's own `vault f17bd89` waiver line"
> `MANIFEST.md` hold-close paragraph: the identical stale pair.

    measured now over the LANDED 163 : 43 files, 88 occurrences, 73 waiver
    banner and manifest say           : 43 files, 85 occurrences, 72 waiver

The file count 43 is still right. The occurrence counts are stale by 3 and 1.

**CAUSE — the sharpest instance of the class yet.** `MANIFEST.md` is one of the 163
*and it describes this very sweep*, so every edit to its hold-close paragraph changes
the number that paragraph reports. It now holds **6** vault occurrences (5 plain plus
one `vault f17bd89` inside the phrase "the gate's own `vault f17bd89` waiver line"),
up 3 and 1 since the figures were written. Stating the count changes the count.

**THE FIX, by the rule you just adopted** — quote it over the population that has an
oracle. Over the **156 moved**, pinned by `manifest.tsv` and proved by `shasum -c`:

    over the MOVED 156 : 42 files, 82 occurrences, 72 the waiver line, 10 remainder

42 rather than 43 because the missing file is `MANIFEST.md` itself. Suggested wording:
"of the 156 moved files, 42 mention the vault in 82 occurrences, 72 of them the gate's
own `vault f17bd89` waiver line; the navigation files mention it too — this manifest
most of all, because it describes this sweep — a total that moves whenever one is
edited and is therefore not quoted." The path clause is unaffected and stays true:
`CODEX_FACTS.md` is a moved file and the manifest is named rather than counted.

## EVERYTHING ELSE — re-verified this pass, all correct

    tree 163 · manifest rows 156 · shasum -c 156 OK / 0 FAILED
    moved bytes 3,176,619 · largest file 79,292 (`doors/banner-door-handoff.md`)
    land-capture files 43 · no-verdict 7 · GREEN 35 · RED 1 · door reports 14
    briefs+windows 45 · landings 42 · tracked 692 · fix_plan.md 1,285,736
    the recipe, run as printed: 17 of 18 present
    repo b677677, clean, 0 modified

## LESSER — none block

- **Nav total is now 76,013 B.** The banner says "roughly 75 KB". It has moved
  74,150 → 75,633 → 75,887 → 76,013 across this door. The hedge ("roughly", and
  "moves every time one of them is edited and is therefore not quoted") still covers
  it, but it is at the edge of the word. "under 80 KB", or no number at all, would
  outlast the next cure.
- **Dangling modifier in the cured sentence.** "nine are stored already wrapped and
  `> `-prefixed **and are hard-wrapped inside `fix_plan.md`**" attaches the last clause
  to the second nine; all eighteen are hard-wrapped inside `fix_plan.md`. True of the
  nine as written, silent about the other nine. Prose only — the recipe below it is
  correct and complete.
- **The largest-file figure (79,292) is of the drifting kind but safe**: the largest
  navigation file is `MANIFEST.md` at 36,087, leaving 43,205 bytes of headroom.

---

# SIXTH PASS — 2026-09-05

Pinned: banner `953817d3c7470ced826daec88a1339d40a80970443b9eca5b22745963de8cfe4`;
land-msg `8f35565d…` (unchanged since pass one); window `3332bdf1…`;
MANIFEST.md `a29c55b2…`; landings/README.md `4e0e9c6e…`; captures/README.md `747793bf…`;
doors/README.md `3e9a16d5…`; briefs/README.md `d1e2301a…`; README.md `ac54151c…`.
Repo `b677677`, clean, 0 modified, `evidence/` untracked (0).

## VERDICT: **BANNER REFUSED** (sixth pass) — one finding, a leftover from the ⑧ cure

⑧ itself is cured and cured correctly. Both lessers are taken. But the ⑧ cure moved
the vault figures' population and did not move the sentence that *announces* their
population, so the banner now contradicts itself three clauses apart.

## REFUTED ⑨ — the banner announces the wrong population for its own vault figures

Three clauses of the same paragraph, in order:

> (A) "…so a reader grepping the landed tree will find different totals and the
>      manifest says so; **the vault figures stated further down are over the landed 163.**"
> (C) "…**over the 156 moved files**, the population `manifest.tsv` pins and
>      `shasum -c` proves, 42 mention the vault in 82 occurrences…"
> (D) "The count is stated over the moved set **rather than over all 163** because the
>      manifest is one of the 163 and describes this very sweep, so stating the count
>      would change the count."

(A) says 163. (C) says 156. (D) says explicitly *not* 163. (A) is the stale leftover
of the earlier "just given" → "stated further down" cure; it was written when the
figures really were over the 163 and was not revisited when they moved to the 156.

A wrong attribution of population, in the banner, in the family this pass was meant
to close. **Fix: delete clause (A)** — (C) names its own population in its own words
and (D) gives the reason, so nothing is lost — or amend it to "over the 156 moved,
for the reason given with them".

**The generalisation, because this is the second time in two passes:** when a figure's
population changes, the sentence that *announces* the population is a second site that
must change with it. Both misses had that shape — `landings/README.md` where the code
comment was cured and the prose above it was not, and here where the figure was cured
and the announcement above it was not. The operative text gets fixed; the text that
introduces it does not.

## ⑧ CURED — verified over the pinned population

    over the 156 MOVED (manifest rows, all 156 proved by shasum -c):
        files 42 · occurrences 82 · waiver line 72 · remainder 10      texts say 42 / 82 / 72
    and this figure is now STABLE: the 156 are pinned, so no edit to a navigation
    file can move it, which is the whole point of the change.

`MANIFEST.md` carries the identical figures, the identical reason clause ("this
manifest is one of the 163 and describes this sweep: stating the count would change
the count"), and no longer mixes populations — "Two files cite vault paths" has lost
its "of the 163". Banner and manifest agree.

## BOTH LESSERS — CURED

- Navigation figure is now a **bound**: "seven navigation files totalling under 80 KB,
  a bound rather than a figure because the exact total moves every time one of them is
  edited". Measured today: **76,334 B = 76.3 KB**. The bound holds and will outlive
  the next several cures.
- The dangling modifier is gone: "…nine are stored already wrapped and `> `-prefixed —
  and **every one of the eighteen** is hard-wrapped inside `fix_plan.md`, which is why
  the recipe below strips the prefix from both sides". Attaches to all eighteen and
  explains the recipe. Correct.

## EVERYTHING ELSE — re-verified this pass, all correct

    tree 163 · manifest rows 156 · shasum -c 156 OK / 0 FAILED · repo b677677 clean
    moved bytes 3,176,619 · largest file 79,292 · tracked 692 · fix_plan.md 1,285,736
    land-capture 43 · no-verdict 7 · GREEN 35 · RED 1 · doors 14 · briefs+windows 45
    landings 42 · recipe as printed 17 of 18
    sk- 29 and e-mail 34 over the 172 candidates (unaffected by navigation edits)
    the two IPs still one line of captures/ci-watch-116.txt, plus the manifest's disclosure
    every directory README's definition yields its number (50/51, 46/47, 14/15, 42/43)
    land message unchanged since pass one: subject 111, longest body line 77,
      both trailers present, and it carries no vault count to fall out of step

Delete clause (A) and the banner is clean.

---

# SEVENTH PASS — 2026-09-05

Pinned: banner `2e4a986339973866663c5d3b15a521a424336e3ec0b61263e201293af184b5f4`;
everything else byte-identical to pass six (land-msg `8f35565d…`, window `3332bdf1…`,
MANIFEST.md `a29c55b2…`, landings/README.md `4e0e9c6e…`, the three other READMEs
unchanged). Repo `b677677`, clean, `evidence/` untracked.

## VERDICT: **BANNER REFUSED** (seventh pass) — one finding, and it is my miss

⑨ is cured and the seam is clean. But driving the last unchecked count in the banner
turned up a wrong one that has stood since pass one, because I read it as prose.

## ⑨ CURED — verified on joined text

    "stated further down"                                   absent  0   PASS
    "over the landed 163"                                   absent  0   PASS
    "over the **156 moved files**, the population
     `manifest.tsv` pins and `shasum -c` proves"            present 1   PASS
    "stating the count would change the count"              present 1   PASS
    "over the 172 files considered"                         present 1   PASS

THE SEAM reads cleanly: *"…and the manifest says so. **E**very hit was read in context
and classed: the 29 occurrences of `sk-`…"* — full stop, capital, no orphaned
semicolon. Repaired correctly.

Three populations, each named where it is used: **163** for what lands, **156** for
the vault figures and the stable byte total, **172** for the credential and
person-data sweep. No clause now announces a population other than its own.

## REFUTED ⑩ — "three names collide" — there are two

> "the landings' banners and messages, split into dated directories because **three
> names collide** with different content and both versions are evidence"

    $ comm -12 <(ls landings/2026-09-03) <(ls landings/2026-09-05)
        banner-letter-records.txt      09-03 2c957458…  09-05 7a2a4f13…  DIFFERENT
        land-msg-letter-records.txt    09-03 93f95e43…  09-05 e398b9f0…  DIFFERENT
        count: 2

Two, not three. Both halves of the clause that follow are right — the contents do
differ and both versions are evidence — but the count is wrong.

Driven on the source side too, since that is where the collision was hit:
`W/` root holds 6 banner/land-msg files, `W/records-2026-09-03/` holds 36, and the
intersection of their names is the same **2**. Two by either reading.

The only other duplicate basename anywhere in the staged tree is `README.md`, which is
the five navigation files and not a collision of this kind.

**`landings/README.md` carries the same wrong count** (line 23): *"including revised
versions of **three files** that also exist in `2026-09-03/` under the same name."*
Both must change together.

CORRECTION: "split into dated directories because two names collide with different
content and both versions are evidence".

**A LINKED DOUBT, worth a look before the window runs.** "Three" appears twice in this
banner — *three names collide* and *it clobbered three files on its first build*. The
first is now driven to be two. The second is the self-accusation I ruled unverifiable
at pass one, and a flat copy of these 42 files into one directory would clobber
exactly **2**, not 3. I cannot refute the clobber claim — the directory was rebuilt
and nothing on disk records it — but the two figures may share one miscount. If the
maker's own note names the three files, that settles it; if it does not, the honest
form is "it clobbered files on its first build" without the number.

**MY MISS, stated plainly.** This clause has been in the banner since the first pass.
I drove the dispositions, the captures, the briefs and the sweep because the brief
named them, and read "three names collide" as prose. It is a count, and the standard
I have applied to every other number in this banner is that a count must be driven.
Seven passes is one more than it should have been, and this one is on me.

## EVERYTHING ELSE — re-verified this pass

    tree 163 · rows 156 · shasum -c 156 OK / 0 FAILED · repo b677677 clean · evidence/ untracked
    vault over the 156: 42 / 82 / 72   matches both texts
    moved bytes 3,176,619 · largest 79,292 · tracked 692 · fix_plan.md 1,285,736
    nav bound "under 80 KB": 76,334 B today
    43 capture files · 7 no-verdict · 35 GREEN · 1 RED · 14 doors · 45 briefs+windows · 42 landings
    sk- 29 (9+5+2+13) and e-mail 34 over the 172 candidates
    the recipe as printed: 17 of 18
    placeholder scan: 0 in both texts
    window asserts all hold against the current banner: head matches, anchor count 1,
      CHECKER banner directly below, and the banner wraps to 79 lines every one '> '-prefixed
    land message unchanged since pass one: 111 / 77, both trailers, no count out of step

Change "three names collide" to two, in the banner and in `landings/README.md`, and
the banner is clean.

---

# EIGHTH PASS — 2026-09-05

# VERDICT: **BANNER SAFE**

Nothing is refuted. Every sentence that carries a fact has been driven, and every
number in the banner and the land message has been re-derived from the tree by this
door. The banner may land.

## ⑩ CURED — the collision clause, driven against BOTH populations

> "…split into dated directories because **two** names collide across those
> directories with different content and both versions are evidence — the difference
> between them being the record of what a banner door refused; **a third name collided
> in the source**, a window script whose earlier copy points at a wiped scratchpad and
> guards 2 of the 32 paths it copies, **and that one does not land**"

LANDED TREE — two, and their contents do differ:

    comm -12 landings/2026-09-03 landings/2026-09-05
      banner-letter-records.txt     2c957458…  vs  7a2a4f13…   DIFFERENT
      land-msg-letter-records.txt   93f95e43…  vs  e398b9f0…   DIFFERENT     count 2

SOURCE — the same two, plus the third, all verified by hash:

    W/free-tree-window-letter-records.sh          c466e6e8…  3426 B   <- CURED, and it LANDS
    W/briefs/free-tree-window-letter-records.sh   4e9aac5a…  3328 B   <- superseded, does NOT land
    cmp evidence/briefs/… vs W root  -> identical;  vs W/briefs/ -> differs

"POINTS AT A WIPED SCRATCHPAD" — TRUE, and I nearly got this wrong. `[ -e "$S" ]`
returns true: the directory exists. But that tests the container, not the content, and
this campaign's own law is to prove a loss by SIZE:

    find "$S" -mindepth 1 | wc -l   -> 0 entries
    find "$S" -type f | stat sum    -> 0 bytes

Empty. Every path the script needs — `$S/banner-letter-records.txt`,
`$S/land-msg-letter-records.txt`, and `$R="$S/records-staging"` for its 32-file
assert — resolves to nothing. The claim holds.

"GUARDS 2 OF THE 32 PATHS IT COPIES" — exact. Line 13 asserts the staging is 32
files; line 14 guards exactly two (`crucible/THE_FOUNDERS_LETTER.md`,
`exchange/RULINGS_2026-09-03.md`); line 15 then `cp -R`s all 32 blind. The cured root
copy replaces that with a loop over every staged path (lines 15–19, `COLLIDE`), so it
guards all 32. Both halves confirmed.

`landings/README.md` now reads "revised versions of **two** files". No landed file
anywhere still says three collide, and the land message never carried the figure.

## THE LINKED DOUBT — SETTLED, from the maker's report and not from assurance

`evidence-report.md` §104, *"The three name collisions I nearly clobbered"*, names all
three: `banner-letter-records.txt` and `land-msg-letter-records.txt`, which both land,
and `free-tree-window-letter-records.sh`, which does not. So **"clobbered three" is
correct** — three were clobbered on that first build — and "three names collide" was
wrong only about the landed tree, because the third was superseded and dropped. One
true number, two populations. The doubt is closed.

## THE FINAL BATTERY — every figure, re-derived this pass

    tree 163 · manifest rows 156 · shasum -c 156 OK / 0 FAILED
    moved bytes 3,176,619 · largest file 79,292 · nav under 80 KB (76,334 today)
    dated-directory collisions 2 · land-capture files 43 · no-verdict 7
    GREEN 35 · RED 1 · kills 6 · doors 14 · briefs+windows 45 · landings 42
    vault over the 156: 42 files / 82 occurrences / 72 waiver line
    sk- 29 = 9 + 5 + 2 + 13 · e-mail 34, all noreply@anthropic.com, over the 172
    tracked 692 → 855 = 692 + 163 · fix_plan.md 1,285,736
    repo b677677 · clean · evidence/ untracked (0)
    recipe as printed: 17 of 18 · placeholders 0 in both texts
    window asserts: head matches · anchor count 1 · CHECKER banner directly below
      · banner wraps to 83 lines, every one '> '-prefixed · banner 6,128 bytes
    land message: subject 111 · longest body line 77 · both trailers naming
      Claude Opus 5 (1M context) · no count out of step with the banner

## THE RECORD OF THIS DOOR

Ten refutations across seven refusals, every one a real defect:

    ①  the vault sentence — a count wrong by an order of magnitude
    ②  "neither copy is what landed" — false; caused by a second wrap-safe failure
    ③  the cure to ① — right count, wrong population
    ④  MANIFEST.md still carrying ① after the banner was cured
    ⑤  the recipe — a third version of the same wrap-safe mistake
    ⑥  evidence/README.md contradicting itself in one section
    ⑦  a byte total that re-staled on every cure
    ⑧  the vault figures, re-staled by the manifest describing its own sweep
    ⑨  a clause announcing the wrong population for figures that had moved
    ⑩  "three names collide" — two, in the landed tree

Four of the ten were one family: a number true of one population stated as true of
another. That family is closed three ways — the figures quoted are the ones with an
oracle, the reason is written into the record, and the rule goes into doctrine.

Two things this door caught that would have entered the repository permanently and
been quoted as fact by the next reader: a `landings/README.md` telling every future
hand not to trust a directory that is in fact trustworthy, and the broken recipe that
would have proved it to them.

DOOR CLOSED. Repo untouched throughout: `b677677`, clean, 0 modified paths.
Nothing in this door was written by me except this report.

---

# NINTH PASS — 2026-09-05, after the RED. **My `BANNER SAFE` of the eighth pass is VOID.**

The banner changed materially: it grew a section on the `pii-lint` RED, the founder's
ruling 6, and the pin, and the landing is no longer records-only. Re-doored from scratch.

Pinned: banner `8213 B`; land-msg `2654 B`; both re-read. Repo HEAD `b677677`; the tree
is NOT clean — 163 `evidence/` paths staged (`A `) from the RED gate, plus ` M fix_plan.md`
and ` M packages/spine/tests/test_fictional_register.py`.

## FIRST, MY OWN MISS — recorded before anything else

At the first pass I wrote: *"E-MAIL — CONFIRMED: 34 occurrences … every single one is
the literal no-reply address … No human address, no `@gmail`, no `@libration`."* I read
that address, classed it a safe prose hit, and cleared it. **`pii-lint` refused it, and
the guard was right.** The register admits only the `example.*` domains; the vendor's
domain is registrable and real. A door that reads a value and reasons about who it
reaches is doing the thing a machine check exists to outlast, and this door did it.
That belongs in this report at least as plainly as anything I caught.

## VERDICT: **BANNER REFUSED** (ninth pass) — two findings

### REFUTED ⑪ — "18 occurrences across 12 of the 172 considered" is wrong

    LANDED 163                     files 33  occurrences 36     banner: 36 across 33   CORRECT
    THE 172 CONSIDERED             files 32  occurrences 34     banner: 18 across 12   WRONG

I rebuilt the 172 exactly as the disposition defines it — the 156 moved (byte-identical
to source, `shasum -c` 156 OK) plus the 15 superseded (13 `handoff-sections/`, 1 letter
draft, 1 window script) plus the 1 misfiled door report = 172 — and counted raw bytes:

    the 156 moved alone            files 32  occurrences 34
    the 15 superseded + 1 misfiled files  0  occurrences  0
    landed breakdown: doors 8/10 · landings 24/24 · MANIFEST.md 1/2  = 33/36

So the moved set and the 172 give the same 34/32, and the landed 163 adds only
`MANIFEST.md`'s 2. **34 was the right number for the 172 all along** — it is what I
measured at pass one and what the maker's own sweep table records (32 files / 34 lines
/ 34 occurrences). It was wrong only as a statement about the *landed* tree. The cure
replaced a correct figure with an incorrect one.

I could not reproduce 18/12 from any subset: `W/doors` alone is 9/15 (8/10 once my own
door report, which does not land, is excluded), `W/records-2026-09-03` is 21/21, `W/`
top level is 3/3, `W/captures` and `W/briefs` are 0.

CORRECTION: "34 occurrences across 32 of the 172 considered, and 36 across 33 of the
163 that land."

### REFUTED ⑫ — the land message still calls every hit a prose false positive

> "Zero credentials, zero person-data, nothing withheld; **every hit was read in context
> and is a prose false positive**, each split given in the banner."

Two paragraphs later the same message says:

> "…both the migration's sweep and the banner's door had read that address and called it
> safe, **and the guard was right and they were not**."

The first sentence is the exact classification the RED refuted, stated as fact, and the
message contradicts itself within four paragraphs. The banner handles this correctly —
it says the guard disagreed and was right — but the land message does not.

CORRECTION: drop "and is a prose false positive" — e.g. "…every hit was read in context;
the e-mail hits were cleared by that read and the gate refused them anyway, which is the
next paragraph."

## CONFIRMED — the pin, driven rather than read

I imported the changed module and drove `_exempt_email` directly rather than trusting
the shipped test:

    pinned address INSIDE evidence/                 -> exempt        (as ruled)
    a different local part at the same domain,
      inside evidence/                              -> STILL FIRES
    an unrelated real address inside evidence/      -> STILL FIRES
    the pinned address at fix_plan.md               -> STILL FIRES
    "evidence.md" / "evidence-lane/x.md" /
      "packages/spine/evidence/x.md"                -> STILL FIRE   (tree, not substring)
    _registered_email(other@same-domain)            -> False        (domain NOT admitted)

All four banner claims hold: any other address under `evidence/` fires, the same address
outside `evidence/` fires, the domain is not admitted, and `evidence/` keeps being
scanned in full (the scan walks every file; only the one pair is exempt).

**"a nine-mutation kill matrix in which every leg dies to at least one mutation"** —
CONFIRMED against `pii-pin-report.md` §3c: M1–M9 over legs L1–L10, control M0 all-held,
and the matrix's own closing line reads "LEGS THAT CANNOT FAIL: none". Every leg has at
least one killer and every mutation kills at least one leg. The report also records that
its first attempt at this matrix was wrong — per-test attribution hid an unevaluated leg
— and that it was redone per-leg against the shipped methods. That is the right shape.

**THE TESTS — my own run, not the coordinator's:**

    python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii
    Ran 24 tests in 19.814s — OK

**"33 of the landing's files"** — measured 33. CORRECT.

## CONFIRMED — the tree, including the restore the coordinator flagged

    git diff HEAD --numstat -- fix_plan.md   ->  112 added, 0 REMOVED   additions-only
    one hunk, at the anchor region
    banners matching "THE CAMPAIGN'S EVIDENCE ENTERS THE REPOSITORY"  -> exactly 1
    the superseded banner did NOT survive: "all 34 e-mail occurrences" -> 0 in fix_plan.md
    the new section IS there: "AND THEN THE GATE REFUSED IT"           -> 1
    the literal address in fix_plan.md                                 -> 0
    banner-evidence.txt present in fix_plan.md verbatim, wrap-safe     -> 1 occurrence

The `git checkout --` mistake left no trace: only one evidence banner is in the file and
it is the current text. The `git restore --source=HEAD --staged --worktree` was the right
instrument.

## ALSO RE-VERIFIED THIS PASS

    tree 163 · rows 156 · shasum -c 156 OK
    sk- over the 172 considered: 29        vault over the 156 moved: 42 / 82 / 72
    land message subject 111, longest body line 77
    the land message correctly drops "records only, no code, no test" and now says
      "No production code, no sealed path, nothing of his touched"; the banner says
      "So this landing is NOT records-only". Neither still claims the landing touches
      no test. CONFIRMED.
    the land message's one occurrence of the literal address is line 43, the required
      Co-Authored-By trailer — not prose, and outside any scanned tree.

Fix ⑪ in the banner and ⑫ in the land message and I will re-door.

---

# TENTH PASS — 2026-09-05

Pinned: banner `67ebb52f78f6477ad130e609b1cbf128e4884d3f9bec62eb0b0e88a2b9a86556`;
land-msg `99b9c4f4d93b7efe89a2bff7a8540d2c54a564d74053788134809daf601eeb03`;
test file `a0e920e33b350bacf8558cda70dae44191dca900fb1b7a86651dfcc424ff6931`.
HEAD `b677677`; tree carries the 163 staged `evidence/` adds plus ` M fix_plan.md`
and ` M packages/spine/tests/test_fictional_register.py` — nothing else.

# VERDICT: **BANNER SAFE**

Both cures hold. Nothing in either text now disagrees with the guard. One gate risk
is reported below that is not a banner defect and does not block it.

## ⑪ CURED — re-derived, both populations

    the 172 considered (156 moved + 15 superseded + 1 misfiled) -> 32 files / 34 occurrences
    the landed 163                                              -> 33 files / 36 occurrences
    banner: "34 occurrences across 32 of the 172 considered, and 36 across 33 of the
             163 that land"                                      BOTH CORRECT
    "18 occurrences" -> 0 · "across 12" -> 0 · in the banner and in fix_plan.md

## ⑫ CURED — the land message no longer contradicts itself

> "…every hit was read in context and classed, **and the classification of one of them
> was wrong**: the vendor's no-reply commit-trailer address was called a safe prose hit
> by the sweep and by the banner's door alike, and the gate refused it."

The refuted classification is now reported as refuted, in the same sentence as the
claim it qualifies, four paragraphs before the section that explains it. Correct.

## NOTHING ELSE DISAGREES WITH THE GUARD

I scanned both texts for every claim the RED touched. "safe prose hit" appears once in
each, both times reporting a *superseded* classification rather than asserting it.
"records-only" appears once in each, both times as a denial. Neither text still says
"no test".

LESSER, non-blocking — the banner's **"Zero credentials, zero person-data, nothing
withheld."** stands unqualified in the sweep paragraph, and its correction is five
sections away. It is TRUE: ruling 6 pinned the address rather than redacting it, and
the pin's own text says it "reaches nobody, names nobody, and is person-data in no
sense this register means". And the banner corrects itself explicitly and by name —
*"the sweep paragraph above quoted the address in order to say it was safe"*. But the
land message qualifies the same sentence inline, in the same breath, and the banner
does not. One clause would close the gap. It does not block.

## THE TREE — verified, including the restore

    git diff HEAD --numstat -- fix_plan.md   ->  112 added, 0 removed, 1 hunk
    evidence banners in fix_plan.md          ->  exactly 1
    current banner present verbatim (wrap-safe) -> 1 occurrence
    "18 occurrences" / "all 34 e-mail occurrences" in fix_plan.md -> 0 / 0
    "34 occurrences across 32"                                    -> 1
    the literal address in fix_plan.md                            -> 0
    tree 163 · rows 156 · shasum -c 156 OK
    modified paths: fix_plan.md and the one test file. Nothing else.

## THE PIN — re-driven this pass, not re-read

    pinned address inside evidence/            exempt
    other local part, same domain, inside      STILL FIRES
    an unrelated real address inside           STILL FIRES
    the pinned address at fix_plan.md          STILL FIRES
    evidence.md / evidence-lane/ / packages/spine/evidence/   ALL STILL FIRE
    _registered_email(other@same domain)       False — the domain is not admitted

## ⚠ A GATE RISK, NOT A BANNER DEFECT — the suite is intermittently failing

Running `python3 -m unittest packages.spine.tests.test_fictional_register
packages.spine.tests.test_pii`, I saw **two failures out of eleven runs**:

    Ran 19 tests — FAILED (errors=1)      (twice, early)
    Ran 24 tests — OK                     (nine times, including nine consecutive since)

The healthy total is 24 (10 + 14; each module passes alone). I could not capture the
error text — it has not recurred in nine consecutive runs — and I could not attribute
it. **I ruled out my own hand**: my `importlib` load of the module leaves no stray
`.pyc`, `__pycache__` is gitignored, `git status` shows no file I created, and running
the drive immediately before the suite reproduces nothing.

The likeliest cause is concurrency: `test_fictional_register` walks the whole
repository and reads every file, and the coordinator says the pin's own door is running
in parallel. A file rewritten or momentarily absent under that walk would error the
scan. **That is this campaign's own law — no tree work while a landing is in flight —
applied to the door as well as the maker.** Recommendation: let the pin's door finish
and the tree settle before gating, and if the gate REDs on this suite, re-run it before
treating the RED as a finding.

Reported, not blocking: it is not a claim the banner makes, and the gate is the oracle
for it.

---

# CLOSING — the record of this door

Twelve refutations across nine refusals. Five of the twelve were one family: a number
true of one population stated as true of another. Twice, a cure was worse than the
defect it fixed.

**And the finding that matters most is against me.** At the first pass I read the
vendor's no-reply address, reasoned about who it reaches, classed it a safe prose hit,
and wrote **CONFIRMED** beside it — in a door explicitly charged with the sweep. The
coordinator's sweep cleared it too, twice. `pii-lint`, a test the founder wired by
written amendment months earlier, refused it in nine minutes and was right. Both human
reads were wrong and the machine was not.

**A door that reads a value and reasons about who it reaches is doing the thing a
machine check exists to outlast.**

That happened inside the landing whose whole purpose is to make this campaign's
evidence portable, and it is the strongest argument in the campaign for why the machine
checks are worth their cost. It is not softened here and it should not be softened
anywhere it is carried.

DOOR CLOSED. The banner may land. Nothing in this door was written by me except this
report; the repository was never edited by this door.
