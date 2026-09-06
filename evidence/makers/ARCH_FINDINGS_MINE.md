# What I found in the architecture before any door read it — 2026-09-05

*Written by the assembling hand, against its own work, while the round-trip
verifier ran on a clone. Recorded here so the record shows what I found myself
and what a door had to find for me. Nothing here is cured until it says so.*

## 1 · The resume path never reaches the handoff log — THE CENTRAL DEFECT

`session/HANDOFF_LOG.md` is where a pausing mind writes where it put the pen
down. It is the one artefact whose whole purpose is the founder's sentence
("pause in Claude Code, resume exactly in Codex"). And:

- `tools/session.py status` never prints its newest entry. The instrument knows
  the file — it treats an uncommitted entry as a declared benign dirty state
  (`session.py` around the `HANDOFF_LOG` constant) — but it does not read the
  entry to the reader.
- `START_HERE.md` does not name the file. `grep -c HANDOFF_LOG START_HERE.md` = 0.
- None of the eight adapters names it. 0 of 8.

So the canonical door sends a resuming mind to the instrument, the doctrine and
its own adapter, and never to the note that says what the last hand was doing.

**Status: CURED, in three places, and driven by this hand rather than taken from a
maker's report.** `START_HERE.md` step 1 now runs two commands — the instrument
and `tail -40 session/HANDOFF_LOG.md` — and calls the file *"the one artefact that
survives a change of harness."* `session.py resume` prints the newest pause entry
whole under the heading **WHERE THE PEN WENT DOWN**, and writes its own entry with
the `pause|resume` type field the format always required and the machine never
wrote. Eight of the nine adapters name the file; the ninth is a pointer with no
section of its own. An independent round trip found this defect separately and a
cold Codex session, given only the door, read the log and reported both what the
last hand did and that no entry covered the intervening commit.

## 2 · `campaign.repo` is an absolute path, checked as must-exist

`session/STATE.toml` line 25 is `repo = "/Users/deepankerseth/Work/Libration AI
Platform"`, and `cmd_verify` appends it to the paths that must exist. On any
other machine — a fresh clone on a different laptop, which is exactly the
founder's scenario — that check FAILS on something that has nothing to do with
the campaign's health. The first thing a resuming mind runs would red for the
wrong reason. **Status: CURED, and proved in the frame that matters.** The check now asks
whether `campaign.repo` *names* this repository rather than whether the path
exists: the same path is a PASS, a different path that exists here is a FAIL
naming both clones, and a path that is not on this machine is a **WARN**. Driven
in a fresh clone at a path the state file does not name: **63 of 63 checks hold,
0 FAILED**, one warning. `DEFAULT_REPO` and `DEFAULT_WORK` were deleted outright,
so no absolute machine path remains in the instrument and an unresolved repository
is a refusal at exit 2 rather than a silent fallback to one laptop's checkout.

The other absolute paths in the package are NOT this defect: the boot commands
in the adapters and `THE_HANDOFF.md` §7 must name absolute paths, because they
are run before you are anywhere, and the founder asked for absolute paths
verified at write time. `session.py`'s `DEFAULT_REPO` / `DEFAULT_WORK` are
last-resort fallbacks behind "this file's parent", which always wins because the
file ships at `<repo>/tools/session.py`.

## 3 · The handoff log's seed entry asserted a state nobody had measured — CURED

It read "**tree** clean at the start and at the end of each of the two landings"
and "**what is unfinished** Nothing." — written before either landing had
happened. That is the campaign's own oldest error class in the file whose
subject is honesty about where the work stopped.

Cured two ways: the entry was rewritten to carry fill markers filled at the
moment of the pause, and the format note now says every line of an entry is
measured when written and that a plan does not go in this file.

## 4 · Nothing stopped an unfilled fill marker from landing — CURED

Added a `FILL` family to `session.py verify`: no watched hand-written file may
carry an unfilled `__MARKER__`. Proven two-sided in a temp git repository — three
PASS rows when filled, one FAIL naming `__SHA__` when a marker is restored, and a
FAIL rather than a silent pass when a watched file is missing. A test was added
(`test_an_unfilled_fill_marker_turns_the_row_red_and_names_it`) and the existing
test that pins the set of check kinds was updated, which is how the suite caught
the change. 51 tests, 1.5 s.

**Still open:** the watch set is `START_HERE.md`, `session/HANDOFF_LOG.md`,
`session/STATE.toml`. A banner with `__PR__` unfilled has landed in this campaign
before, and `fix_plan.md` is not watched. Verified `fix_plan.md`, `FORKS.md` and
`DECISIONS.md` carry no match for the pattern today, so adding them costs
nothing — the six `__main__`/`__name__` hits are lower-case and do not match.

## 5 · A Claude-only mechanism sits in the shared body

`@START_HERE.md` is Claude Code's import directive. It is outside the
`## HARNESS BLOCK` fence, so `AGENTS.md` carries it too, where it is inert text.
Harmless, but it is precisely the thing the fence exists to hold, and the
paragraph above it already tells every harness to read the file in words.

**Status: REFUTED, and I was wrong.** A door raised the same point independently
and the maker who owns the two files drove the premise instead of accepting it:
`session/harness/copilot.md` records that Copilot CLI reads **both** halves and
honours `@`-includes, so "inert in `AGENTS.md`" is false and moving the directive
into a harness block would have falsified sentences in two adapters. The maker
moved it, found that, and reverted. **The fence is for text true of one tool; this
directive is honoured by at least two, so the shared body is where it belongs.**
A disclosure was added instead. This is the second finding tonight that did not
survive contact with the tree, and both refutations are on the record rather than
quietly dropped.

## 6 · The window script would have killed the gate on a deletion — CURED before it ran

The architecture landing deletes `exchange/check_handoff.py`. My window script
removed it with `git rm`, which stages the deletion. Driven in a throwaway
repository rather than assumed:

| how the file is removed | `git status --porcelain` | what `land.sh`'s staging step does |
|---|---|---|
| plain `rm` | ` D path` | `git add --pathspec-from-file` stages the deletion, exit 0 |
| `git rm` | `D  path` | `fatal: pathspec ':(literal)path' did not match any files` — **the gate dies** |

That is the identical failure `scripts/land.sh` documents in its own comment for
renames: once a change is already in the index the path is gone from disk, and
`git add :(literal)<gone>` takes the whole staging step down with it. The comment
was written about renames on 2026-08-19 and applies word for word to deletions;
nobody had connected the two, and this landing is the campaign's first to delete
a tracked file.

Cured: the window uses plain `rm` and leaves the deletion unstaged for the gate
to stage like every other path. Its read-back now asserts **one** unstaged
deletion and **zero** staged ones, with the reason on the line, so a future hand
that reaches for `git rm` is stopped by the check rather than by a killed gate.

## 7 · The banner under door was not the banner that would land — CURED by sequence

A door on the cures measured `build/briefs-arch/banner-arch-as-doored.txt` at
12,173 bytes against `build/banner-arch.txt` at 13,091 and observed that **the
artefact a door examined was not the artefact that would land**, differing in four
figures and a rewritten closing paragraph. It was right, and the cause is that I
snapshot the banner when I dispatch a door and then keep curing while the door
works.

The cure is not a better snapshot; it is an ordering. **The snapshot is refreshed
and the banner re-doored after the last cure, so the last examination is of the
bytes that land.** The fill script also now refuses to write while the landing it
names has no open pull request, which stops a banner from being filled against a
world that has moved on. What no mechanism gives is a guarantee that the tree does
not move between the final pass and the gate; that is the ceremony's own
one-land-at-a-time rule doing the work, and it is only as good as the hand.

## 8 · The window would have written an understated count into the log — CURED

`DIRTY="$(git status --porcelain | wc -l)"` collapses an untracked **directory**
into one line. This landing creates six of them, so the window measured **29**
where the real figure is **54**, and was about to write that into
`session/HANDOFF_LOG.md` under a format note saying every line of an entry is
measured at the moment it is written.

**It is the exact mutation the instrument's own maker had cured in `session.py`
hours earlier** — its M19 — reintroduced by this hand in the script that fills that
instrument's log. Found by the door on the cures. Cured with `--untracked-files=all`
and the reason in the comment, because the next hand to write a porcelain count
will reach for the default too.


## 9 · I called a live gate dead, on one bad poll — CORRECTED, four minutes wasted

The third gate attempt on the evidence landing stalled at 573 capture lines, which
is where every healthy run in this campaign stalls while `unittest` buffers. My
liveness poll was `pgrep -fc 'scripts/land.sh' 2>/dev/null || echo 0`; it printed
**0**, and I announced a killed gate on that alone.

**Everything I then measured, I measured to explain a thing that had not happened.**
Docker's virtual-machine process at 592% CPU, six containers consuming CPU, a load
of 11.6 on ten cores, a virtual machine whose uptime matched the capture's last
write to the second — a coherent story, wholly false. The gate was running: `ps`
showed `bash scripts/land.sh` at nearly six minutes, `evals/run_evals.py` and
`evals/statespec_shards.py` were both live, and the six containers I nearly called
orphans had been created **twelve seconds earlier** by the shards' own `start_db()`.
Re-run afterwards, `pgrep -f 'scripts/land.sh'` returns three process ids.

**What makes this the worst of my errors tonight is not the wrong number, it is that
I acted on it.** Three doors made the same class of mistake and every one caught
itself, because an absurd number announces itself: 198 files in a 156-file
population, 28 "other" files in a directory of 46. **Zero is the one wrong answer
that looks like an answer**, and there was no absurdity to stop me.

The campaign's killed-gate rule is measure, retry once, hold and page on the second.
I had reached the measure step and was about to spend a twelve-minute retry on a
gate that was already three quarters through. **The rule assumes the measurement is
sound and says nothing about how to know that it is** — which is the same gap as a
split that sums: the procedure was followed and the input was never checked.

Cured for this hand by using `ps -ax | grep` beside `pgrep` in the waiter now armed,
and recorded here because the next hand will reach for a one-line liveness check
too.
