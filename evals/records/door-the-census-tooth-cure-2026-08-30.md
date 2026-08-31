# DOOR RECORD — THE CENSUS TOOTH, CURE ROUND (2026-08-30, REFUSE)

**The artifact:** `crucible/check_census.py` at sha256 `038671780ded058e…`, the
round answering `door-the-census-tooth-2026-08-30.md`'s sixteen findings and its
design fault. **The discipline:** maker ≠ checker; read-only, no Docker, no DB.

**SUPERSESSION, NAMED FIRST BECAUSE A LATER READER WILL RUN THE OLD NUMBERS.**
`evals/records/door-the-census-tooth-2026-08-30.md`'s VERIFIED TRUE block
describes **the REFUSED build**, not the artifact this record grades. Every one
of its four reproduction numbers is superseded: `--self-test` **26 → 62** ·
sweep AMBER **0 → 172** (175 after the tree moved) · files **558 → 596** ·
`--loose` **15 → 172/175**, because `--loose` is now the identity. **That block
stays exactly as written** — a VERIFIED TRUE block is a claim about what a door
executed and saw, and it is true as history; editing it would destroy the
evidence that the refusal was made against a different artifact. **Nothing is
owed to that record. The obligation ran to this one, and it is discharged here.**

---

## THE VERDICT

**REFUSE.** *Three fatal findings. Two are silent wrongness in the footprint deriver and the declared-census grader — the class the brief itself rules fatal. One is the `.env` question, and the maker's defence of it is false.*

### FATAL

**F17 · THE SEVENTEENTH FINDING — the enumerated census does not check the COUNT. A footprint that omits half the tree grades OK.**
```
derived truth:  ['x/a.py', 'y/a.py']
CENSUS `grep … unit=files` = [`a.py`]  → OK             "1 members, all derived"
CENSUS `grep … unit=files` = 1         → CENSUS_FALSE   "declares 1, derives 2"
```
`check()`'s members branch computes only `missing`/`phantom`, and `_matches` is a
**suffix** match, so one token satisfies both derived paths. **The verdict depends
on which notation the maker chose — and the failing notation is the one the
docstring recommends as most precise.** Live: the index carries **10 duplicate
basenames over 40 files**. The suffix match is deliberate (the house shortens
paths in prose), so the ambiguity is the idiom. **This is a silent wrong OK on a
DECLARED census — the half the maker insists must stay RED *"because it has
already been believed"*. Here the machinery says OK and the number is false.**
It is §11's founding failure in its exact shape. The prior door drove the OMITS
direction; nobody drove under-declare-by-collision.

**F18 · The worktree footprint collapses an untracked DIRECTORY to one member, so the three modes DISAGREE.**
7 new files → `derive_files(worktree)` returns **2 members** (`newlane/`,
`root_new.py`); `git status --porcelain -uall` returns all 7. `_git` pins
`-c status.showUntrackedFiles=normal` — **`normal` is precisely the collapsing
value; `all` is the cure. The F11 fix reached for the right knob and set it one
notch short.** Fatal because it DEFLATES; because `newlane/` is a directory no
declared token can seat against; and because it **falsifies the file's own
headline guarantee** — *"All three return the IDENTICAL member format… so a
census does not flip OK↔RED by which form names it"* — which was F1's entire
cure. Live: this campaign's arcs add directories; **the landing that merged
during this door added `packages/spine/console/`.** The self-test cannot catch it
— its F11 case writes a file at the repo ROOT, and a root-level file never collapses.

**F19 · The tool reads `.env` in full, TWICE per sweep, and its reporters print swept-file text. The "counts only" defence is false.**
Instrumented `open` on the real file: `repo_files()` read all 43 bytes through
the 8 KB sniff; `check()` then read it **again, entire**. Leak proven on a `/tmp`
fixture: **both planted fake secrets printed VERBATIM on stdout**, via the
undeclared classes' 150-character `note` and `CENSUS_MALFORMED`'s `excerpt`.
**The leak reaches BACKWARD** — a `.env` has no sentence terminator, so the whole
file flattens to one sentence and the note prints the 150 characters *preceding*
the match; the key need not be on the matching line. *"Deviation 7's defence is
true of the derivers and irrelevant. The egress is in the reporters, which the
maker did not trace."* The real file prints nothing today only because it is 43
bytes that fail the cheap pre-filter — **a property of today's FILE, not of the TOOL.**

### HIGH
**F20** `_literal_members` unwraps ANY single-argument call without checking the callee, so `set([…])` and `frozenset([…])` read with LIST semantics — `set(['a','b','a'])` → **3**, truth 2; even `len({'a','b','c'})` → 3 members. **F3's exact species, in the flagship deriver, on the most idiomatic alternative spelling of the tables it exists to read.** Latent — zero such bindings in the tree today.
**F21** The file states an absolute its own default mode contradicts: *"There is no arrangement of a maker's hand in which declaring scores worse than silence."* Measured, default sweep: silence → AMBER, **exit 0**; a declaration that proves false → RED, **exit 1**. True only under `--strict`.
**F22** `--declared-only` prints `declared 0 of 0 countable claims` — **the denominator, which is the entire point, is erased and the numbers read as a clean bill.** Mechanism 2 says the rate prints ALWAYS and mechanism 3 calls it *"the strongest, because it is unconditional."* It is not.

### MEDIUM
**F23** The dispositive paragraph gives **three different numbers for one measurement** — "FOURTEEN… in 9 distinct files", an enumeration summing to 11, and a closing "in thirteen places" — and all three under-count. Re-derived: **16 hits in 11 files** carry the 226-era claim, **4 in 3** the 191-era; the list omits two door records the tool does find. Safe direction, but *"an unmeasured claim about a measuring tool"* — in the paragraph that is the file's whole argument. · **F24** `ast kind=calls` answers **2** where two classes each define `fn` and each call `self.fn()` — the guard keys on the unparsed base string, so `self.` is one base for both; F4's "would be HIGH", surviving. · **F25** Nested `~~a ~~b~~ c~~` leaks `'b'` as live text.

### LOW
The docstring attributes `_SERVES` to `protect.py`, where it is only a comment — it is **bound in `notify/lifecycle.py`** · an HTML-comment `CENSUS` grades despite the docstring saying that form was rejected (lenient direction) · late-NUL files are swept, disclosed honestly as "first 8 KB".

---

## THE DOOR WITHDREW ONE OF ITS OWN FINDINGS, AND SAID SO

*"I measured struck spans of 945 and 823 characters, both over the 800 cap, and was ready to call the maker's 'the longest real span in this tree is 759' false. Re-derived: that file has **five** `~~` markers — odd — so the 'span' is an unpaired-marker artefact **my own uncapped regex invented**. The cap is exactly what stops it eating 940 characters of live text. **The maker's qualifier 'real' is doing honest work. Finding withdrawn.**"*

## THE THREE CONTESTED NUMBERS — THE MAKER WAS RIGHT ALL THREE TIMES

Re-derived by this door with its own regexes: **FOOTPRINT 143 hits / 65 files / 63 digits + 80 words / 145 with a bare `\b` — all four exact.** **SITES: plural-only 11 (the prior door's), `sites?` 14, digits alone ZERO — right on all three sub-claims.** **Struck-INVENTORY: exactly ONE hit removed, and it is `protect.py`.** And an **independent sample, seed `19730401`, 20 of 143: 20 genuine, 0 false** — cleaner than the maker's 19/20. *"Three independent samples now agree; the first build's 'twenty of twenty false' is refuted a third time."*

## VERIFIED TRUE
sha256 matches · `--self-test` **62 ALL PASS** · sweep **RED 0 · AMBER 172 · 143/14/15 · 595 of 596 · declared 0 of 172**, exit 0 · `--strict` exit 1 · `--declared-only` AMBER 0 · `--loose` the identity — **every published number reproduces.** **`CENSUS \`` occurs ZERO times outside the file**, re-derived: the premise of the redesign holds absolutely. F1 cured and generalizing (spaces, **newlines**, unicode, quotes, arrows each stay ONE member) · F2 cured and generalizing (octopus refuses; root commit and lightweight tag derive; nonexistent rev refuses) · F3, F6, F7, F8, F11(root-level), F13–F16 all re-driven. **Hygiene clean**: `check_cites.py` sha unchanged and ledger `RED 0 · AMBER 123 · files 6 · banners 148` exact · five §22 paths byte-exact · `check_pins` all ✓ · six BOOKs, `AGENTS.md`, `prompts.py`, all 123 migrations clean · **zero modified landed records** · no mutation by the door. **The tree moved under it** (PR #70 merged mid-audit) and the ledger re-derived **175, 596 of 597** — *"the maker's stamped disclosure anticipated exactly this. Working as designed."*

## `SKIP_DIRS` vs `git ls-files` — the door derived both
`git ls-files -z --cached --others --exclude-standard` drops exactly three files
(`.env`, a `.claude` artefact, `tsconfig.tsbuildinfo`) and gains two binaries the
NUL sniff removes anyway. *"On this tree it loses nothing real and drops the key
file because the founder's sealed `.gitignore` says so."* What it loses in
general: submodule contents (zero today) · **everything in a non-git tree — and
`self_test()` grades claims in a bare tempdir**, so a git-only index breaks the
proof harness · a census in an ignored dir (zero today) · and it re-opens an
F11-species hole via the user's global `core.excludesFile`, patchable with
`-c core.excludesFile=/dev/null`. **Honest alternative: use git to SUBTRACT, not
to define; walk otherwise; keep the NUL sniff; demote `SKIP_DIRS` to a
performance prune that is never a correctness boundary.** *"`SKIP_DIRS` is a
remembered census inside the index of a tool whose thesis is 'a number is
measured or it is remembered.' Its index is remembered."*

## THE FOUR ANSWERS
**1 · Does it read the key file, and can it print from it?** *"Yes, and yes."*
**2 · Is the incentive inverted, or softened?** *"Softened, materially — not inverted. The exit code is the only mechanism that gates, and there the asymmetry is fully intact: RED gates always, AMBER never. For any claim a maker is UNCERTAIN of, silence is still the safer play. `--declared-only` is worse than the first build: silence is invisible AND the ledger reads `declared 0 of 0`. Make the ledger line print the undeclared count in EVERY mode and the residual becomes a ceiling rather than a hole. It already computed the index; it just declines to look."*
**3 · The seventeenth finding?** F17, with F18 as an equally fatal runner-up.
**4 · Does it reach the failure it was built for?** *"**Yes — and this should be said plainly, because it is the real achievement.** `CENSUS \`` occurs zero times in the tree, so the graded-declaration half is empty by construction, while the undeclared half — default-on, no flag — reports 175 countable claims across ~83 files and finds UNAIDED the drift the previous maker found BY HAND: **16 hits in 11 files** still asserting '226 tests/witnesses across 9 files' when this morning's oracle measured **253 across 10**. **The door's closing has been answered.**"*
**But the honest size is smaller than 175 suggests, in three ways the file should state and does not:** it is a **shape detector, not a census** — 175 sentences, zero derivations, and a door still does every sum · **recall is narrower than the class names imply**: `FOOTPRINT` is literally `<count> files`, so it misses `16 test files`, `13 source files`, `a dozen files`, `thirty files`, and every footprint written as `N modules` or `N paths` — ***"the three shapes are three SPELLINGS, not three shapes"*** · **precision, though, is genuinely high**, on three agreeing independent samples. **Both judged decisions are RIGHT**: leaving the one test-label false positive in (suppressing test-file string literals would blind the class to the docstring censuses where three of the six rounds put theirs), and adding no preserved-history suppressor (*"a tool that decides a claim is history is worse than a reader who dismisses four lines"*).

---

## DISPOSITION (the orchestrator's)

**F19's MINIMUM STOP WAS TAKEN BY THIS HAND, IMMEDIATELY, AND IS DISCLOSED IN THE FILE ITSELF** — `SKIP_NAMES`/`SKIP_SUFFIXES` tested BEFORE the sniff, because the 8 KB sniff is itself a full read of a 43-byte file. Driven: `.env` neither indexed nor opened; `--self-test` still **62 ALL PASS**. **This is out of the usual order — the orchestrator is not the maker — and it is named here rather than left for a door to find, because a proven key-printing path on a runnable tool is not something to leave live while a round is dispatched.** It is the MINIMUM, not the cure.

**Everything else is dispatched to a cure round**, with the door's own honest alternative for the index, F17's `len(members) != len(derived)`, F18's `showUntrackedFiles=all`, F20–F25, the three unstated limits above, and **the noun set widened, because the door's sharpest small finding is that the three classes are three SPELLINGS, not three shapes.**

**And the door's own withdrawal is the standard this campaign has been trying to reach**: it measured, it was ready to refuse on it, it re-derived, it found the artefact was its own regex's, and it struck its own finding by name. **A door that will not correct itself is a door that only ever finds what it came for.**
