# The door manifests captures — design note (2026-09-10, after #143 merged)

## The measured need

`tools/door.py` refuses a diff over `MAX_DIFF_BYTES = 800_000` (exit 2 → COMMENT, "it needs a
door with a human hand"). Under the flipped protection the App's APPROVE is required on every
pull request, so a landing whose diff exceeds the cap can never merge. The proof's evidence
landing (L4b) is measured at about 2.4 MB: 35 gate captures under `evidence/captures/`
(1,888,315 bytes), the identity proof files (9,922), the previous landing's three door reports
(259,251 as landed, one of them with a marked redaction of seven review-id spans), the harness design and research (138,543), and this landing's capture (52,746).
Gate captures are pure evidence — tens of kilobytes of test-runner output each — whose bytes a
judge without tools cannot verify against anything; inlining them to the harness has no judging
value and trips the cap. The local records doors, which have tools, read them whole.

## The change (one file, one witness)

`tools/door.py`:
- `MANIFEST_PREFIXES = ("evidence/captures/",)` — paths under these prefixes are MANIFESTED,
  never inlined: for each changed path there, the brief carries one line with the git status,
  the path, the byte size of the blob at head (`git cat-file -s head:path`; a deletion carries
  "deleted" and no size), and the sha256 of that blob's bytes.
- `build_brief`: `paths` (name-status) as before; the inlined diff is `git diff <range> -- .
  ':(exclude)evidence/captures/'` (one exclude per prefix); the byte cap applies to the inlined
  diff only; the user turn gains a section after PATHS CHANGED: "MANIFESTED EVIDENCE (N paths;
  their bytes are not in this brief — judge their names, count and digests against the banner,
  the README and the commit message): …"; the sentence "The diff below is `git diff {rng}` in
  full; if it is not, refuse." becomes "…in full for every path outside the manifested prefixes;
  if it is not, refuse."; the transcript header line gains "manifested: N".
- Nothing else in door.py moves (the harness call, the verdict grammar, the exit codes).

`packages/spine/tests/test_door_verdict.py` (a temporary git repository per test): a capture
added under `evidence/captures/` and a normal file changed → the normal file's hunk is inlined,
the capture appears once in the manifest with its exact size and sha256 and NOT in the diff;
a capture large enough to exceed the cap on its own does not trip the cap; a non-manifest diff
over the cap still refuses with the same reason; a deleted capture is manifested as deleted;
a file outside the prefixes is never manifested; the manifest section is absent when nothing
is manifested.

Carried: the previous landing's door reports (`banner-door-model.md`, `code-door-harness.md`,
`records-door-143.md`), 259,251 bytes as landed, inlined and judged.

## What this does not change

`.github/workflows/door.yml` (untouched); THE_HANDOFF §4.5–§4.7 (the rubric is read at run
time; checks unchanged); the ceremony; the flip. A judge without tools judged captures by
nothing before this change and judges their names, count and digests after it.
