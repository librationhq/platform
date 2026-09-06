# HELD finding (mine): landing B rewrites a tracked file and neither record says so

Found while checking the window's preconditions against merged `main` at `574902c`,
**before** the banner door returned. Held rather than cured on the spot, because a
door is reading `banner-arch.txt` right now and editing under a door is a mistake I
already made once this session.

## The measurement

| | tracked at `574902c` | staged in `build/arch/` |
|---|---|---|
| `exchange/THE_HANDOFF.md` | **87,830** bytes / 1,636 lines | **122,727** bytes / 2,242 lines |
| sha256 | `6a7d5f49220b76d6…` | `a5c6d0544b1f6b85…` |

*The staged column was measured on 2026-09-06 and **moved again after it was
written**: a records door drove a command §3.14 publishes, it returned 1 where the
text said 12, and curing that grew this same file to **123,163 bytes**, sha
`0b3e2a347cf1b54f…`. The figures above are left as measured rather than
edited — that is the campaign's rule for a record — and this note is the
correction stated beside them. It is also the third time in this landing that a
cure moved a number some other document was counting.*

**+34,897 bytes, +606 lines; 1,174 lines added, 568 removed.**

The change is correct and intended — the diff retires the "one-way move to one
harness" framing under the founder's rulings of 2026-09-05 and adds *"It is not the
door. The door is `START_HERE.md`…"*. The window's `EXPECTED_OVERWRITE` list names it
alongside `CLAUDE.md` and `AGENTS.md`, so the window will not refuse.

## Ground 1 — the landing overwrites a tracked document and says nothing

`banner-arch.txt` mentions `exchange/THE_HANDOFF.md` **once**, only as a destination:
*"it sends the reader … to `exchange/THE_HANDOFF.md` for doctrine, ceremony and
judgment"*. The commit message mentions it once, the same way. **Neither says the
landing rewrites it**, and a 35 KB rewrite of a tracked file is the second largest
thing in this landing after the instrument itself.

## Ground 2 — it silently falsifies a claim that landed minutes ago

`evidence/MANIFEST.md`, merged in PR #124, states in the present tense:

> `cat handoff-sections/*.md` reproduces `THE_HANDOFF.md` **byte-for-byte** — sha256
> `6a7d5f49220b76d628df2934b54895540c915f230e4910debe3414bba002f6c2`, which is also
> the sha256 of the tracked `exchange/THE_HANDOFF.md`. … Landing them would put a
> second, silently-driftable copy of an 87,830-byte tracked document beside the
> original.

After landing B the tracked sha is `a5c6d054…` and the size is 122,727. **The claim
becomes false**, and the sixth records door verified it as true one hour earlier.

## How to cure it — and how NOT to

**Do not amend `evidence/MANIFEST.md`.** It is one of the seven *authored* files (0
rows in `manifest.tsv`, so the amend-nothing rule for moved evidence does not
formally bind it) — but it is now landed, it is stamped *Staged 2026-09-05* and
*Measured at `b677677`*, and it describes a completed act accurately as of that
moment. Editing a landed record so a later landing does not contradict it is the hand
that wants the green rewriting the record.

**Cure in landing B's own banner and commit message:** state that this landing
replaces `exchange/THE_HANDOFF.md`, give both shas and both sizes, and say plainly
that the evidence manifest's byte-for-byte claim was true of the file as it stood at
`574902c` and is superseded here — the thirteen `handoff-sections/` still reproduce
the **old** file, which is why they were correctly dropped, and they do not reproduce
the new one.

## Checks the cure must pass
- Re-measure both files; do not copy the numbers above forward.
- The claim about `handoff-sections/` must be stated over the file it is true of.
- Adding this paragraph grows the banner — verify no figure derived from the banner
  moves (it is not one of the seven navigation files, so the 100,947 is unaffected).
