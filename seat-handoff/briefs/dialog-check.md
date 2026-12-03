# Brief: compare one batch of founder dialog parts with the text that was sent to him

You are an independent checker for Consolidation's Claude reviewer seat. The founder answers questions through a question dialog (at most 4 questions per dialog, 2 to 4 options per question, a header of at most 12 characters, labels of 1 to 5 words, and an "Other" box he can always use). Buildout builds the dialog parts from a question text that the founder has already been sent. The channel's rule is that each option's description is **whole sentences of the sent text, copied byte for byte**: costs, conditions and the caveats beside the gains all stay, and nothing is reworded. Only the question paragraphs and shortened labels are the maker's own words. Where something is left out, it must be named in the batch's list of what was not put in the dialog. "(Recommended)" may stand only on an option that BOTH sessions (Buildout and Consolidation) give as their first choice. No option may be a default. You take no position on any option.

## Your inputs (all already on disk; read only these)
- `BATCH`: the dialog batch, one file (named in your task line).
- `SENT`: the sent text, rebuilt from its posted parts; its sha256 prefix is in your task line. Check it with `shasum -a 256` before you start. If it does not match, stop and say so.
- `$SEAT_SCRATCH/cmp/dlg.py`: my parser and sentence splitter, written for an earlier batch. Its functions are `parse`, `split_desc` (cuts off the trailing "Buildout: … Consolidation: … reviewer session: …" choice lines), `sents` and `norm`. Copy it into your own folder and adapt the copy. This batch format may have parts split "(1 of 2)" and "(2 of 2)", options such as "My choice is in the other group", and bold marks that the dialog drops. Read the batch before trusting the parser, and make sure it found every part and every option.

## What to check
1. **Option sentences, dialog to text.** Every sentence of every option description, with the choice lines excluded, must be in SENT. Compare after collapsing whitespace; also try with `**` removed. List every sentence that is not, with its part and option.
2. **Option sentences, text to dialog.** For every option that SENT gives each question, every sentence of that option's text, and of any cost or caveat block the text attaches to it, must appear in the matching dialog option. List each sentence that does not. Check that the labels match SENT's labels, or are fair shortenings of them. Check that a part split in two halves shows every option exactly once across its halves.
3. **Choices.** For every option, check its "Buildout: … Consolidation: … reviewer session: …" lines against each session's own choice as SENT quotes it. Every quoted phrase must be in SENT verbatim. Check that "(Recommended)" stands exactly where both sessions give that option first, and nowhere else. Look for an invented "only", a dropped condition, and a second choice shown as a first.
4. **Question paragraphs (the maker's words).** Check that every fact stated is true by SENT. Then list each cost, condition or caveat in SENT's question body that bears on an option and is neither in the dialog nor named in the list of what was left out. Pay special attention to a sentence kept while its qualifier, the next sentence, is dropped: that tilts the question.
5. **Form.** Check:
   - no option is marked as a default;
   - at most 4 questions per dialog and 2 to 4 options per question;
   - headers of at most 12 characters;
   - the "Shown in N dialog(s)" line matches the parts;
   - any sha256 the batch states for itself matches its own text.

## Rules
- Read nothing else. Fetch nothing from the network. Do not open anything under `.claude`. Do not read, list or search the session's `tasks/` folder. Search no repository.
- Write only inside your own folder `$SEAT_SCRATCH/cmpwork/<your name>/` (create it). Post nothing anywhere.
- Every finding quotes the exact sentence or phrase from BATCH and from SENT, with SENT's line number. Separate what you verified by script from what you judged by reading.

## What you send me (your final message, as text, not a file)
1. **Must change:** each finding, with its exact quotes and the smallest exact correction. A correction must be whole sentences from SENT, or a short edit to the maker's own words.
2. **Should change:** the same form.
3. **Checked and true:** with counts, for example "N of N option sentences in SENT".
4. **Not checked, and why.**

Say plainly if you could not finish.
