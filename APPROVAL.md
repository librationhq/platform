# Approving a change

*Read by whoever approves. The founder's words of 25 November 2026: "it's your and 'Consolidation' agent's job to
approve PRs once they're verified and tested as quick as possible so they don't hold back any work." And: "We want
to optimize for maximal speed while maintaining utmost standards." This file and the road files that say who must
approve are his: a change to them needs his approval.*

**Who approves.** An independent session that neither made, attacked nor orchestrated the change: by default an
approving session (side-kick) separate from the session that orchestrated it. If it cannot answer inside thirty
minutes, another independent approving or orchestrating session that had no role in making, attacking or
orchestrating the change approves. Nobody approves a change they made, attacked or orchestrated. The founder may
approve anything himself.

**What the road asks.** `road/tier.py` names `approval` for a change to a check that is neither under `road/`
nor a workflow (the other files under `.github/`, the eval gates, the web test configuration, the ignore
files), to the founder's words as implemented, or to a floor's probe. `road` passes only when the head commit carries an `approval` status that
counts (`road/approval_identity.toml` says whose). The approver sets it with `road/approval_status.py --apply`,
which refuses a record that is not whole. A new head needs a new approval. The founder's own paths, the law,
everything under `road/`, every workflow file, the code-owner files, `REVIEW.md`, a harness's settings and the
files that tell git what bytes to write ask for him, through the code-owner file.

**What the road cannot tell yet.** Until the founder names an approver's own login in
`road/approval_identity.toml`, any token that may write a status on this repository can set it, by the tool or
by hand: that the approver is not the maker, the attacker or the orchestrator rests on the record below, and the
approval job's summary says so each time it judges.

**Before granting, on the exact head (evidence, not assurance):**

1. **The verdict qualifies.** The verdict the tier asks for is PASS on this very commit, by a reviewer who built
   none of it, and names the served model attested from its reviewer transcript (`REVIEW.md`).
2. **The integration that was tested.** Where main has a merge queue: the pull request's required checks are green
   on this head; the queue runs `checks` and `road` again on the exact commit that lands, and nothing lands unless
   both pass there. Without a queue: every required check is green on the integration of this head with main's tip:
   both parents and the whole tree are recomputed, and a job's checkout line is read where its log can be. A green
   result on an older integration does not count.
3. **One observation** of the changed behaviour through its actual entry point, with its limits said.
4. **Rulings.** Each changed behaviour names the founder's ruling, or is recorded for him to strike under his
   standing delegation. A change that needs a decision kept his (`3_Engineering.md`, section 9;
   `DELEGATED_DECISIONS.md`, "Still his alone") and that he has not given is refused and goes to him as a
   question. Kept his, whatever that list says: anything that narrows a ruled protection, changes a sentence he
   has seated or trades one protected person against another, and in doubt whether it narrows; a widening whose
   entry lacks the independent reader's certificate; real people's data; going live; money, accounts and paid
   services; keys and tokens; anything published or sent in Libration's name; the Vision and the law.
   A change that narrows or withdraws a promise to a person waits for his own word (`3_Engineering.md`, section 9).
5. **His words.** No sentence of his is seated, removed or reworded without his recorded word; a new one is marked
   DRAFT. A change to `PRODUCT_RULINGS.md` is never approved here: it waits for the founder's own approval (his
   answer 20 of 1 December 2026).
6. **No other wall is opened:** real people's data, going live, money and accounts, anything published or sent in
   Libration's name, keys and tokens, main's history, hold-close material, the Vision.
7. **A change to a check** says what the check refused before that it accepts now, or that there is nothing; the
   approver confirms it from the change itself. One that accepts anything the check refused before loosens a rule:
   refuse it; it waits for his weekly docket (`OPERATIONS.md`; his answer 19 of 1 December 2026).
8. **The description** says what changed, why, how it was verified and how to undo it, and states its limits.

**Refuse** when any line fails: say which, and what would cure it. Never approve on a condition. A refusal is
recorded as a status too. `road` judges again when the pull request changes, and again on its merge group. After a
refusal that follows a grant, add a line that names it to the description. Where main has a merge queue, `road`
reads the head's newest `approval` status on the merge group, and finishes while `checks` is still running: if a
refusal or verdict withdrawal lands while the pull request is queued (including during that queued `checks` window
after `road` has already passed), the pull request is removed from the queue at once. Dequeue authority rests with
the founder, the orchestrator, and any approver whose GitHub identity may remove a queued entry; if whoever records
the refusal or withdrawal cannot dequeue it directly, they state it on the pull request at once so the orchestrator
or the founder dequeues it before `checks` completes (and if it lands first, its revert lands before anything
else). Without a queue, whoever merges reads the head's newest `approval` status itself at the merge; a refusal
stops the landing even while an older `road` result still shows green.

**The record.** The approver posts its answers on the pull request, beginning with the lines the tool reads
(`APPROVAL:`, `Commit approved:`, `Approved by:`, `Made by:`, `Attacked by:`, `Orchestrated by:`, `Integration:`), and adds the change to the
list on issue #829, where the founder can strike it. When he strikes one, its revert lands before anything else.

**Speed.** Answer inside thirty minutes. Begin while the hosted suite runs. Never wait to be asked twice.
