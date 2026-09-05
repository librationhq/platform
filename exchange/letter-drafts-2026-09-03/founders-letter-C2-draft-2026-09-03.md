# C2 — draft for the founder's letter, 2026-09-03 (adopted by him verbatim the same night)

*Drafted by the hand after the C2 research memo (`HONESTY_AT_THE_FRONTIER_2026-09-03.md`) returned; shown to the founder in full; his decision: "Adopt the draft as my answer."*

**The question (Book I, C2).** Presumed is never shown as confirmed. The product's core lie-guard is that a notice never says "delivered" when it was only prepared. Why is that ONE distinction the one you built the whole soul-check around, over every other honesty a machine could keep?

## The draft answer (first person, the founder's voice)

Because it is the lie a machine tells most easily and a person acts on most quickly. A machine that has prepared a message has done real work, and every part of it wants to call that work finished; nothing in the doing distinguishes prepared from delivered except a witness the machine did not produce. And the person on the other end does not act on our intent; they act on the word. If the word says delivered, someone stops calling, stops walking down the hall, stops checking on a friend, because the machine said the friend was told. So we typed that one distinction all the way down: the database refuses a state it has no witness for, the reader of a notice calls the unknown presumed, the one screen that speaks to a person is the one screen that may say confirmed, and the tests bite when any of them lies. It is one honesty, not the whole of honesty. It is the first because it is the one whose failure kills quietly. The rest, whether the machine read the report faithfully, whether it knows when it does not know, whether a reporter's pressure moves it, whether an instruction hidden in a report is content or a command, are owed the same typing. Until they have it they are checked by one paid instrument and by no one continuously. I have now been told that plainly, and I will not leave it as it is.

## Where it stands on the record (for his eye; not part of the answer)

- "the database refuses a state it has no witness for" — migration 0006's `delivery_honesty_ceiling` CHECK (per the C2 memo §1, driven).
- "the reader of a notice calls the unknown presumed" — `console/notice_read.py::_classify` (`claims_read` true only for `confirmed_read`).
- "the one screen that speaks to a person is the one screen that may say confirmed" — `web/src/console/Entry.tsx` mints the three presumed signals; a surface bypassing it is unguarded (the memo's finding; the projection-honesty module is the cure he ruled).
- "the tests bite" — `test_console_notices.py` (17 tests, the oracle's `notice-invariants` row) and `CaseRoom.test.tsx` in CI's `web-tests` job.
- "checked by one paid instrument and by no one continuously" — the tranche over 179 cases, fired twice, never by CI; no calibration, repeated-trial or drift eval (the memo §1).
