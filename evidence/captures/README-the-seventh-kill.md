# The seventh killed gate — the first with a measured cause

*Written by the coordinator on 2026-09-05/06, for the record that travels with the
architecture. The campaign's own note beside its captures says of the six earlier
kills that **"the cause has never been measured."** This one is.*

## What happened

The evidence landing's fifth gate attempt died at 573 capture lines — after the
frontend build, before `run_evals` produced a line. No `RESULT:`, one
`BINDING HOLDS` of the two, no `pull/`. **The operating system killed the shell for
low memory.**

## What was measured, and why with six probes

| probe | result |
|---|---|
| `ps -ax \| grep land.sh` | no process |
| `pgrep -f 'bash scripts/land.sh'` | empty |
| `run_evals` / `statespec_shards` children | 0 |
| the capture | 573 lines, no verdict, one binding, no pull request |
| a pull request for the landing | none — #119, #120, #121 all CLOSED |
| free memory / swap | **66 MB / 0.00 MB** |
| largest consumer | Docker's virtual machine, **2.4 GB** |

Six, because forty minutes earlier this hand had declared a **live** gate dead on
one malformed poll — `pgrep -fc 'scripts/land.sh' 2>/dev/null || echo 0` printing
**0** — and spent four minutes building a diagnosis for an event that had not
happened. That gate finished GREEN twelve minutes later. **Zero is the one wrong
answer that looks like an answer**, and there was no absurdity to catch it.

## The rule, and why the retry was not spent

The campaign's rule is *measure → retry once → second kill is a hold and a page.*
The retry was available and was **not** taken. The cause was environmental,
unchanged, and outside what this hand may lawfully touch: Docker's engine is what
the gate needs, the stopped containers belong to other workers with `spine-the62`
among them, and `pkill` is forbidden. **Retrying into 66 MB free would most likely
have produced the second kill and reached the same hold having burned the retry.**

So: HOLD, a written record with the resume conditions, and a page. The founder
freed memory — Docker's virtual machine fell from 2.4 GB to 1.3 GB — and the next
attempt went GREEN and opened pull request #122.

## What this adds to the counting rule

The captures' own note defines a killed gate as **a capture with no verdict line,
and only if no pull request for that landing exists**. That rule held here and gave
the right answer. What it does not carry, and now can, is that **a kill has a cause
that can be measured while it is fresh**: free memory, swap, the largest consumer,
and whether the gate's own children are still alive. Six of the seven kills in this
campaign were recorded without those four numbers, and none of the six can be
diagnosed now.

**The addition worth making:** when a capture has no verdict, take those four
measurements *before* deciding anything, and write them beside the capture. They
cost seconds and they are unrecoverable later.

## And the correction to a rule this hand had already written

*A measurement that licenses an action needs a second oracle before the action, not
after it.* The killed-gate rule assumes its input is sound and says nothing about
how to know that it is — which is the same gap as a split that sums: the procedure
was followed and the input was never checked.

---

## And an eighth capture with no verdict that is NOT a kill

Minutes after the seventh kill, a gate run stopped at **177 lines** with no
`RESULT:` line, one `BINDING HOLDS`, and no pull request — the same three
signatures the counting rule uses. It was not a kill. It was a **lawful refusal**,
printed and exited cleanly:

```
land: ✗ REFUSED — origin already carries a branch
      'evidence-the-campaign-s-captures-door-reports-and-briefs-ent'.
      Pushing onto it would add this commit to a branch whose pull request was
      reviewed as something else. Rename the subject.
```

The previous attempt's pull request had been closed and its **local** branch
deleted, but the delete of the **remote** branch had failed silently in a compound
command whose error went to a discarded stream. The gate caught what the hand had
not: a push onto that branch would have attached a fresh commit to a pull request
four doors had already reviewed and refused.

**This matters for the counting rule.** *A capture with no verdict is a kill only
if no pull request for that landing exists* — true, and it gives the right answer
here. But a hand reading only those three signatures cannot tell a **kill** from a
**refusal**, and they call for opposite responses: a kill is measured and retried,
a refusal is read and obeyed. **The tell is in the capture's last lines**, and it
costs one `tail` to find:

| outcome | verdict line | last lines |
|---|---|---|
| GREEN | `RESULT: GREEN` | a `pull/N` URL |
| RED | `RESULT: RED` | the failing gate named |
| refused | none | **`land: ✗ REFUSED —` and the reason** |
| killed | none | whatever it was mid-way through, and nothing more |

So the rule's second half, learned the same night as its first: **when a capture
has no verdict, `tail` it before you decide what happened.** The seventh kill was
diagnosed by six probes taken while they were fresh; this refusal needed one, and
the hand that had just written the six-probe rule still armed a waiter that could
not tell the two apart.
