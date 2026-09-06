# COORD — the banner was doored five times, and what lands knowingly flagged

PR #132 was refused partly because the tree asserted a dooring that had never
happened: `banner-arch-as-doored.txt` was 12,173 bytes against a landed banner of
19,914, and `banner-door-arch-prompt.md` cited a report that was in no commit.
That ordering is now **mechanical** — `free-tree-window-arch.sh` refuses to run if
`banner-arch.txt` differs from the doored snapshot, printing both byte counts.

## The five doorings

| door | claims | refused | verdict |
|---|---|---|---|
| `banner-door-arch.md` | 106 | 5 | BANNER REFUSED |
| `banner-door-arch-cures.md` | 113 | 2 | BANNER REFUSED |
| `banner-door-arch-round3.md` | 121 | 1 | BANNER REFUSED |
| `banner-door-arch-round4.md` | 124 | 0 | **BANNER SAFE** |
| `banner-door-arch-round5.md` | 128 | 0 | **BANNER SAFE** |

**Every refusal after the first was a sentence the previous round's cure had
written.** Doors 2, 3 and 4 each refused or flagged prose the maker had just
introduced while curing the round before — by turning a specific claim into a
universal, by dropping a qualifier while compressing a source, or by breaking a
sentence's antecedent while reordering it. The fourth door was the first round in
which no cure over-reached, and it said so.

## What lands knowingly flagged

**F1 (door 5) — a pronoun that lost its anchor.** Curing door 4's F4, the maker
replaced `evidence/doors/README.md` with *"that file"*, so the banner now names
that file zero times while claiming to re-measure its counts, and the nearest
antecedent is `evidence/captures/README.md`, of which the same sentence says the
opposite. The door's own words: *"prose that lost its anchor, not a false
measurement; one word closes it."* **It is not cured, deliberately.** Curing it
changes the banner, which by the guard above requires a sixth dooring, and chasing
a flagged-but-true sentence is precisely the over-reach that cost this landing
four rounds. It is recorded here instead.

**P1 (doors 1, 3 and 5) — "the ones outside the repository".** `verify`'s
appositive resolves to one outside-repo row in a clone and none in the repository
where it runs, while `session/STATE.toml` says in this same diff that nothing
depends on a directory outside version control any more. True under the reading
*the ones that used to be outside*; three doors have reached the same place and
none has refused it.

**CNV1–CNV7** are self-accusations and one founder quotation with no artifact in
the tree. None is contradicted. **A door's COULD NOT VERIFY is not a licence to
assert the negative** — an earlier round did exactly that and was refused for it.

## Cured after door 5, without touching the banner

`fill-banner-arch.py`'s `STATEPATHS` was a **half-cure**: a previous round made
its `except` refuse but left `if rc in (0, 1) and out:`, so an empty output or the
instrument's own `rc=2` still fell through to the initialised `0` and printed a
confident count. Driven by mutation after curing: `rc=2`, 0 bytes → `REFUSE`,
exit 1, nothing written. The banner's sha is unchanged (`a7411879…`), so the
dooring still holds.

## A correction to door 4

Door 4 verified *"his own ruling of this morning"* by reading `#119`'s
`2026-09-05T14:12:38Z` as 07:12 local. This machine is `Asia/Kolkata`; that stamp
is **19:42 local, evening**. Door 5 caught it. The substance holds and the hour
returns to COULD NOT VERIFY, where doors 1 and 3 had left it.
