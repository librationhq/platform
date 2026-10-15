*Saved verbatim by the orchestrating hand from door 5158's round-2 SubagentHandback message (the delta read of version 5 of the Codex handoff prompt, sha256 0827ca1f274e9c8675103e36ee539b726238aadecaf966fd35dd8eeec3e1f4ed: SAFE, BLOCKING none, two advisories; this report is the prompt's signing report; the harness refuses sub-agent report writes); extracted by scratchpad/handback2.py at 02:39 IST, 2026-10-16. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR-HANDOFF-TEST-r2-5158.md: door 5158, round 2, reads only the change from version 4 to version 5 of the Codex handoff prompt

## STATE

- **Clock (IST, from `date`):** opened 02:37:23 and closed 02:38:37 on Fri 2026-10-16.
- **The file under test:** `exchange/session-2026-10-11-claude/HANDOFF-TO-CODEX-2026-10-16.md` in H, at the session branch's tip `e6e798d1f`.
  - Version 5: 94 lines, 46,680 bytes.
  - **sha256 `0827ca1f274e9c8675103e36ee539b726238aadecaf966fd35dd8eeec3e1f4ed`.** It hashed the same at open and at close.
- **The baseline:** `<S>/engine/HANDOFF-v4.md` is 94 lines, 45,449 bytes, sha256 `92ef1f009325f09d…`. These are the bytes I signed in round 1.
- **H:** porcelain 0 at open and at close.
- **The guard:** I copied main's `packages/spine/pii.py` into `<S>/5158/g/` and loaded it by file path with `python3 -I`. H's `main` and `origin/main` refs carry the same blob, `f1fca34e…`.
- **What I did not do:** I ran no modules and fetched nothing. I deleted `<S>/5158/` at close; `ls` answers "No such file or directory".

## THE FIVE

- **A1: CURED, at :25.**
  - Ruling 64 is now given in its own words: "a third door of a different vantage whose written charge is "enumerate every check before and after; does any weaken or gain a bypass?" (:105–106)".
  - Ruling 123 is cited at `RULINGS_2026-09-30.md:15–19` and quoted as "charged only with 'does this bind unreviewed bytes or weaken the instrument?'".
  - Door 5064 is described as answering both charges, and its round-9 title is quoted verbatim.
  - The appeals' second door carries both questions.
  - The engine's question about the 64(b) door is put to the founder. One gap remains (my A1).
- **A2: CURED, at :92.**
  - The subjects are now exact, with "(local save, not pushed)": `records: the handoff's pins (local save, not pushed)` and `records: his word on the paste (local save, not pushed)`.
  - It says "`git log` prints them newest first".
  - Commit (2) now touches "only STATE and the chapter-close record".
- **A3: CURED, at :92 and :3.** `git show <pinned tip>:… | shasum -a 256` must equal the doored digest named in the signing report, and :3 says that report is named in §10.
- **A4: CURED, at :32 and :92.**
  - :32 now reads "never from the worktree … may hold uncommitted bytes".
  - §10 lists every value: the pinned tip, the doored digest and signing report, main's sha, the twelve unit heads, the report that signed MB-1's closing claim, the commit count, the largest worker id, and `<S>`'s size, count and `SUMS`.
- **A5: CURED, at :68.** It reads "held the 1-minute load at 42 at 02:00 IST with no agent and no gate running (STATE)". That matches STATE:2015, "The host's load of 42 at 02:00 is Spotlight (`mds`) indexing that copy — no agent, no gate". STATE does not say which load figure it was; "1-minute" is the prompt's own reading.

## THE DELTA

- **The changed lines:** `diff v4 v5` reports exactly `3c3`, `25c25`, `32c32`, `68c68` and `92c92`: five lines replaced, ten diff lines in all. No other line of the prompt changed. Commit `e6e798d1f` touches four files (+122 −6): the prompt (10 lines changed), the cost ledger, STATE, and my round-1 report.
- **The ruling quotes against the bytes:**
  - `RULINGS_2026-09-24.md:78` is ruling 64's heading.
  - Lines :105–106 read "(b) a third door of a different vantage from the first two, whose written charge is / "enumerate every check before and after; does any weaken or gain a bypass?"". v5's quoted span is verbatim; its unquoted lead-in leaves out "from the first two".
  - `RULINGS_2026-09-30.md:17` reads "…a second door, charged only with 'does this bind unreviewed bytes or weaken the instrument?', answers NO in writing". v5's quoted span is verbatim; :15–19 is ruling 123's whole entry.
  - Where I read them: this round on H's local `main` ref (`a2eed0dfb`), and in round 1 on GitHub main `fafca3cf0`. The lines are identical in both.
- **The guard and greps:** `non_fictional_pii` over v5 returns 0 hits. Each of these greps gives 0:
  - the account name (from `id -un`, never printed);
  - the given name, `/Users/`, `/private/`, `/home/`, `claude-501`;
  - email shape;
  - `ghp_|gho_|github_pat_|sk-…|xox[bp]-|AKIA…|PRIVATE KEY`;
  - `session_` followed by four or more alphanumerics;
  - phone shape;
  - mail-provider names.

## BLOCKING

**None.**

## Advisory

- **A1. The engine's question has no stop attached (:25).**
  - :25 makes "whether the engine … owes 64(b)'s bypass door beside ruling 278's two doors" a question for his first digest. It does not say that the engine's landing (road item 3) waits for his answer.
  - Ruling 278's own selected text is "doored by two doors", so landing under two doors follows a ruling. That is why this is not blocking.
  - Simplest cure: say the engine does not land before he answers, or charge one of its fresh doors with 64(b)'s question as well, as door 5064 did.
- **A2. Two values are named loosely.**
  - §10's "its two packages' `SUMS` digests" does not say which two. `<S>` holds seven package directories (:35); name them.
  - :32 says "the landing windows name that worktree as their `H`", in the plural. But §6.1 (c) re-points only the appeals' window. If EM-1's as-cut window does the same, its re-cut should re-point it too. I could not verify that window.

## Could not verify

- **Under `<S>`, by my brief's wall:**
  - whether every landing window, or only the appeals' window, sets `H=` to the previous hand's worktree;
  - which two packages §10 means.
- **§10's values and the founder's word on the paste.** Both are filled later, by design.

SAFE
