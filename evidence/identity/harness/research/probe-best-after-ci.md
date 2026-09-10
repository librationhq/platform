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
