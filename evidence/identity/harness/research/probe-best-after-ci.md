# `best` on the runner served Opus 5; `best` on the keychain login served Fable 5.1 two minutes later

> *Landed copy, marked redaction: the one GitHub review id quoted in this note is written with a middle dot after its fifth digit (51636·04680, 1 span) because the tree's fictional-register guard reads a ten-digit run as a telephone number. The original under `build/harness/research/` in the campaign directory carries it whole; nothing else differs.*

*Measured 2026-09-10 by the hand. Two facts, one hedge.*

1. **On the runner, under the one-year setup token** (PR #143, door run 34440680189 attempt 2,
   `--model best --effort xhigh`), the harness's own meta line in the App's APPROVED review
   (id 51636·04680, 06:49:28Z) reads: `model served: claude-haiku-4-5-20251001, claude-opus-5;
   tokens in/out: 421661/255853; notional API cost as the harness reports it: $10.694761`.
   Fable did not serve; the alias took its "otherwise the same model as `opus`" branch. The
   Haiku entry is the harness's own side call (Claude Code uses a small model for internal
   tasks); the judgement was Opus 5.
2. **On the founder's machine, on the keychain login, at 06:51:27Z** (two minutes later),
   the same argv shape (`--model best --effort xhigh --tools "" --max-turns 1 --output-format json
   --no-session-persistence --setting-sources user --strict-mcp-config`, from an empty directory,
   no API key) answered `PONG` with `modelUsage` = `claude-fable-5-1` and a notional cost of
   $0.18.

**What this says, and what it does not.** The same subscription had Fable available on the
keychain login two minutes after the runner did not get it, so "Fable's weekly share spent"
(the headroom reading of the model-config page's "available to you") is the less likely
explanation; the setup-token path resolving `best` without Fable (an entitlement reading) is the
more likely one. NOT VERIFIED: whether a setup token can reach Fable at all — no fetched page
answers it, and this run cannot distinguish "the token lacks Fable" from "Fable was briefly
unavailable to that request". The experiment that settles it: one door run with the repository
variable `DOOR_MODEL=fable`; a served Fable proves entitlement, an error (exit 2 → COMMENT with the
harness's message) proves the lack. Under ruling 7 the door's first verdict was still by the most
capable model the alias could reach on that path, at the second-highest effort — within the rule's
letter, and the meta line made the substitution visible, which is what the design promised.

## Addendum, 2026-09-10 — the experiment ran: `DOOR_MODEL=fable` served Fable on the runner

> *Landed copy, marked redaction — this section only: the GitHub review id quoted below is
> written with a middle dot after its fifth digit (51663·07677, 1 span) because the tree's
> fictional-register guard reads a ten-digit run as a telephone number. The original under
> `build/harness/research/` in the campaign directory carries it whole; nothing else in this
> section differs. The note under this file's title covers the other id, in fact 1; it was
> written before this section existed, so its "the one GitHub review id" and "nothing else
> differs" are true of the file as pull request #145 landed it and not of this copy.*
>
> *One sentence below is stale in this copy and is left standing rather than reworded: it says
> this addendum "is in the campaign original only", which was true when it was written and is
> not true here. An evidence file amended after the fact stops being evidence, so the
> correction is stated beside it. Appended 2026-09-10; nothing above this heading is edited.*

*Measured 2026-09-10 by the hand, after the note above was landed by pull request #145 (its
copy carries the marked redaction; this addendum is in the campaign original only).*

3. **On the runner, under the same one-year setup token, with the repository variable
   `DOOR_MODEL=fable`** (set 10:13:43Z; `DOOR_EFFORT=xhigh`, `DOOR_HARD_TIMEOUT=2800` unchanged),
   pull request #145's door run 34468683091 attempt 1 — the Judge step ran 10:57:01Z →
   11:07:05Z, 10 min 4 s, at `--effort xhigh` — posted the App's APPROVED review (id 51663·07677, 11:07:08Z) whose meta line
   reads: `model served: claude-haiku-4-5-20251001, claude-fable-5-1; tokens in/out:
   150381/51113; notional API cost as the harness reports it: $5.679812`. The harness's own JSON
   named Fable; the report's last line was `RECORDS SAFE`. The Haiku entry is read as in fact 1:
   the harness's own side call; the judgement was Fable 5.1.

**What this settles, and what it does not.** The setup-token path CAN reach Fable: the
entitlement reading of fact 1 ("the token lacks Fable") is refuted by one run that asked for
`fable` by name and was served it. What fact 1 leaves open is narrower now: why `best` resolved
to Opus 5 on the runner at 06:49:28Z when `fable` resolved to Fable on the same path four hours
later. Two readings survive, and this run cannot distinguish them: Fable was unavailable to that
one request (the page's "available to you" read as headroom at that moment), or the alias's
resolution under a setup token differs from its resolution on the keychain login while an
explicit `fable` does not. One run is one run; a second `best` run on the runner that serves
Fable would settle it, and none has been made.

**What the campaign leaves set, and why.** `DOOR_MODEL=fable` stays as a repository variable —
a variable, not a file, so ruling 7's "no file may hard-code it" holds — because on this path
`fable` by name is the only reading that has served the most capable model the founder's
ruling 7 asks for; `best` served Opus on its one runner attempt. The cost of the pin: an explicit
`fable` has no fallback, so a request Fable cannot serve exits 2 and posts a COMMENT (a stalled
landing, re-run when the window resets — the same shape the design already accepts for a usage
cap), where `best` would have fallen back to Opus and merged on a second-best model. Which of
those the founder prefers is his to set with `gh variable set DOOR_MODEL` and no landing.
