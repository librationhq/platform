-- 0107 — A STATED LINE MUST BE VISIBLE: one predicate for the whole class,
--         and the store stops accepting a line that shows a person nothing.
--
-- **THE DEFECT, DRIVEN ON THIS TREE AT `99d6815` RATHER THAN PREDICTED.**
-- The repo spells "this line was actually stated" two ways. The server says
-- it in `packages/spine/reasons.py::has_visible_character` (cured 2026-08-19,
-- D-078's covenant point). The STORE says it as `btrim(x) <> ''` — 0083's
-- two reasons, 0092's display name, 0095's closer, 0101's re-admitter, 0106's
-- instruction — and `btrim` with no second argument strips ONE character,
-- ASCII space. Every other invisible walks straight through it. Against the
-- shipped chain 0001-0106, on a scratch container, with the freeze GUCs set
-- so the reason law is what each probe actually reaches:
--
--     column                                          value        verdict
--     spine.tenant_send_freeze.reason                 U+200B x1    STORED
--     spine.send_freeze_episodes.reason               U+200B x1    STORED
--     spine.operators.display_name                    U+3000 x1    STORED
--     spine.restore_reach_tasks.resolved_by/_reason   U+FEFF x1    STORED
--     spine.staging_quarantine.reconciled_by/_reason  U+00AD x1    STORED
--     spine.notices.instruction                       U+200B x1    STORED
--     spine.approvals.approver_ref + .reason          U+200B x1    STORED
--
-- The second row is the one that matters most: `send_freeze_episodes` is the
-- append-only record of the gravest switch in the product, guarded by three
-- ENABLE ALWAYS triggers so that no later hand can repair it — and it took a
-- freeze, from `dean-rivera`, for a reason that renders as nothing at all.
-- The last row is a hole with no guard at all on it: 0006 gave
-- `spine.approvals` a NOT NULL and never a visibility law, and NOT NULL is
-- satisfied by `''`.
--
-- **§21 CLASS-EDIT: ONE PREDICATE, NOT NINE COPIES.** Nine per-site spellings
-- is how the server half and the store half drifted apart in the first place,
-- and it is how the next column added to this class inherits the hole. So the
-- law becomes a FUNCTION, `spine.is_visible_text(text)`, and every column in
-- the class gets a constraint that calls it. A tenth column added tomorrow
-- writes one CHECK and inherits the whole measurement below.
--
-- **NEW CONSTRAINTS BESIDE THE OLD, NEVER AN EDIT TO A SHIPPED MIGRATION.**
-- 0083, 0092, 0095, 0101 and 0106 are untouched; their `btrim` clauses still
-- stand and still refuse what they always refused. This file only adds what
-- they miss. A reader of 0083 still reads the law 0083 shipped.
--
-- ── THE PREDICATE, EXACTLY ───────────────────────────────────────────────
-- `spine.is_visible_text(t)` is TRUE when BOTH hold:
--
--   (1) VISIBLE — after removing every character in Unicode's `Other` (C*)
--       and `Separator` (Z*) general categories, something is left. That is
--       the same question `reasons.py` asks with
--       `any(c.isprintable() and not c.isspace() for c in t)`: Python's
--       `isprintable()` is false for exactly C* and Z*, ASCII space excepted,
--       and `isspace()` then excepts the exception.
--   (2) UNBROKEN — the value carries no character that would break the line
--       it is read on: C0 controls, DEL, the C1 controls, and Unicode's LINE
--       and PARAGRAPH SEPARATOR. This is 0083's own second clause
--       (`reason !~ '[[:cntrl:]]'`) extended to the five columns that never
--       got one, and spelled by CODE POINT rather than by POSIX class on
--       purpose: `[[:cntrl:]]` resolves through the database's LC_CTYPE, and
--       a predicate whose answer depends on the locale the cluster happened
--       to be initdb'd with is not IMMUTABLE in any sense a reader should
--       trust. Probed here: under `en_US.utf8` the POSIX classes call U+200B,
--       U+FEFF, U+00AD and U+2060 `[[:graph:]]` = TRUE and `[[:cntrl:]]` =
--       FALSE, so neither class could have carried this law.
--
-- **WHY AN ENUMERATED CLASS AND NOT A CHARACTER-DATABASE QUESTION.**
-- `reasons.py` argues, correctly, that a denylist is exactly as current as
-- the last person who remembered to extend it, and asks `unicodedata` instead.
-- PostgreSQL's regex engine has no `\p{C}` — there is no way to ask the
-- character database from a CHECK constraint. So the class below is
-- ENUMERATED, at Unicode 16.0, which is the same version this repo's Python
-- carries (`unicodedata.unidata_version == 16.0.0`). That is a real ceiling
-- and it is stated rather than glossed.
--
-- **THE TWO HALVES WERE DRIVEN AGAINST EACH OTHER, ALL 1,112,063 OF THEM.**
-- Every non-surrogate code point U+0001-U+10FFFF was passed as a one-character
-- string to `spine.is_visible_text` in a live PG 18 container and to
-- `reasons.py::has_visible_character` in this repo's Python:
--
--     SQL says visible, Python refuses  ....  819,533   ALL category `Cn`
--     Python says visible, SQL refuses  ....        0
--
-- The zero is the number that matters — FOR SINGLE CODE POINTS, which is
-- what that drive measured (belt-door BLOCKING-1 caught the header claiming
-- more). For MULTI-CHARACTER values, clause (2) below is DELIBERATELY
-- stricter than the guard: the guard asks only "is at least one character
-- visible?", while this wall also refuses a line-breaking or control
-- character hiding INSIDE an otherwise visible line — a stated line is read
-- on ONE line, beside a name, and a value that would wrap, tear, or smuggle
-- a terminal sequence is not that line. The edge twin that keeps this
-- stricter wall from surfacing as a wordless 500 is
-- `api/console_api.py::_a_reason_is_one_plain_line` (the _CONTROL guard,
-- wired to every reason field whose value lands here) — a stricter edge can
-- only turn a 500 into a 422, never the reverse. The 819,533 are unassigned
-- code points, which PostgreSQL cannot know about and the guard refuses
-- first; the wall is wider
-- there, in the fail-safe direction, and no spelling available in SQL removes
-- it. This is the same shape as the version skew `reasons.py` already records
-- against the console mirror, measured the same way.
--
-- ── THE ONE CHOICE THIS FILE MAKES, AND IT IS NOT THE STRICTER ONE ───────
-- The stricter predicate was specified for this arc: refuse a value that
-- carries a zero-width character ANYWHERE, on the argument that a hidden
-- U+200B inside an otherwise readable sentence is a forgery surface. It is
-- NOT what this file implements, and the reason is a law already on this tree
-- rather than a preference:
--
--   `packages/spine/reasons.py` — *"A reason that is visible-plus-invisible
--   is ACCEPTED and stored byte-for-byte as the operator typed it. Refuse or
--   accept, never silently mutate."*
--
-- and its driven witness,
-- `test_reason_visible.py::test_the_operators_words_are_sealed_exactly_as_typed`,
-- which posts a real sentence carrying one U+200B to the freeze route and
-- asserts it reaches `spine.send_freeze_episodes.reason` unedited. The strict
-- spelling REDS that witness — it would make the store refuse the exact value
-- a ratified test requires it to keep, and the operator would meet a
-- constraint violation where the guard had already said yes. Retiring that
-- law is the founder's act, not this migration's. **PARKED FOR HIM, with its
-- evidence: if the forgery-surface reading wins, the change is one `AND t !~`
-- clause in the function below plus a re-grade of that witness — and it must
-- move at BOTH layers in the same act, or the guard and the wall disagree
-- again, which is the defect this file exists to close.**
--
-- ── THE COLUMNS ─────────────────────────────────────────────────────────
-- Eight are the `btrim` class itself. Two more — `spine.approvals.reason` and
-- `.approver_ref` — carry no visibility law at all and are the same covenant
-- point D-078 named (*"an approval with no reason is a signature with nothing
-- above it"*, `notify/compose.py::record_approval`'s own words). Guarding the
-- eight lesser columns while leaving the signature itself open would be the
-- cure re-creating its defect one table over.
--
-- **EXISTING ROWS: NOT VALID FIRST, THEN VALIDATE, IN THAT ORDER, ON PURPOSE.**
-- These tables hold only fictional sandbox rows, so the safety is not in
-- doubt — the ORDER is the point. `ADD CONSTRAINT ... NOT VALID` binds every
-- future write; `VALIDATE CONSTRAINT` then scans every stored row and fails
-- the migration if one violates. The apply is therefore its own proof that no
-- row in the chain — seeded, or written by any earlier migration — was
-- carrying an invisible line all along.
--
-- Fictional register only: this file names no person and stores no value.

BEGIN;

-- ── the predicate ───────────────────────────────────────────────────────
-- IMMUTABLE for real, not by assertion: the two classes below are literal
-- code-point sets, so this function's answer depends on nothing outside its
-- argument — no locale, no collation, no `initdb` choice. That is what makes
-- it lawful in a CHECK constraint and in an index if one is ever wanted.
-- NOT `SECURITY DEFINER` (the apply harness refuses one anywhere in a
-- non-system schema) and not `STRICT`: NULL in, NULL out, so a nullable
-- column's CHECK reads the way SQL means it.
CREATE FUNCTION spine.is_visible_text(t text) RETURNS boolean
LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $fn$
    -- (1) VISIBLE: Unicode C* (Cc, Cf, Cs, Co) + Z* (Zs, Zl, Zp), enumerated
    -- at Unicode 16.0. Strip them all and something must be left.
    SELECT regexp_replace(t, '[\u0000-\u0020\u007F-\u00A0\u00AD\u0600-\u0605\u061C\u06DD\u070F\u0890-\u0891\u08E2\u1680\u180E\u2000-\u200F\u2028-\u202F\u205F-\u2064\u2066-\u206F\u3000\uE000-\uF8FF\uFEFF\uFFF9-\uFFFB\U000110BD\U000110CD\U00013430-\U0001343F\U0001BCA0-\U0001BCA3\U0001D173-\U0001D17A\U000E0001\U000E0020-\U000E007F\U000F0000-\U000FFFFD\U00100000-\U0010FFFD]', '', 'g') <> ''
    -- (2) UNBROKEN: C0 + DEL + C1 + LINE/PARAGRAPH SEPARATOR, by code point
    -- so the answer never rides LC_CTYPE.
       AND t !~ '[\u0000-\u001F\u007F-\u009F\u2028-\u2029]'
$fn$;

COMMENT ON FUNCTION spine.is_visible_text(text) IS
    'A STATED LINE MUST BE VISIBLE (D-078''s covenant point, store half). '
    'TRUE when the value keeps at least one character after every Unicode '
    'Other/Separator character is removed, AND carries nothing that would '
    'break the line it is read on. The SQL half of '
    'packages/spine/reasons.py::has_visible_character; driven against it '
    'across all 1,112,063 non-surrogate SINGLE code points, where this one '
    'is never the stricter of the pair. For multi-character values it IS '
    'deliberately stricter: a control or line-breaking character inside an '
    'otherwise visible value is refused here and admitted by the guard, and '
    'the console edge (_a_reason_is_one_plain_line) refuses it first with '
    'words so no caller meets this wall as a wordless error. Enumerated at '
    'Unicode 16.0 because PostgreSQL regex has no \p{C}; unassigned code '
    'points read as visible here and are refused by the guard in front. It '
    'ACCEPTS a real sentence carrying an invisible character and never '
    'rewrites anything: refuse or accept, never silently mutate.';

-- ── the class, one constraint per column ──────────────────────────────

-- 0083's covenant point, the campus half: the switch that stops every
-- send this campus would make. Its `btrim` clause stands beside this one.
ALTER TABLE spine.tenant_send_freeze
    ADD CONSTRAINT tenant_send_freeze_reason_is_visible
    CHECK (spine.is_visible_text(reason)) NOT VALID;
ALTER TABLE spine.tenant_send_freeze VALIDATE CONSTRAINT tenant_send_freeze_reason_is_visible;

-- the append-only record of the same throw — three ENABLE ALWAYS triggers
-- forbid its repair, which is exactly why an invisible reason may never
-- land in it.
ALTER TABLE spine.send_freeze_episodes
    ADD CONSTRAINT send_freeze_episodes_reason_is_visible
    CHECK (spine.is_visible_text(reason)) NOT VALID;
ALTER TABLE spine.send_freeze_episodes VALIDATE CONSTRAINT send_freeze_episodes_reason_is_visible;

-- the masthead's "who is here". 0092 asked only `length(btrim(...)) > 0`,
-- so a seat could sit under U+3000 and every surface would render a blank.
ALTER TABLE spine.operators
    ADD CONSTRAINT operators_display_name_is_visible
    CHECK (spine.is_visible_text(display_name)) NOT VALID;
ALTER TABLE spine.operators VALIDATE CONSTRAINT operators_display_name_is_visible;

-- the named human who says they reached a person the machine could not.
-- NULL is lawful (the task is open); 0095's own CHECK is what pairs it
-- with resolved_at.
ALTER TABLE spine.restore_reach_tasks
    ADD CONSTRAINT restore_reach_resolved_by_is_visible
    CHECK (resolved_by IS NULL OR spine.is_visible_text(resolved_by)) NOT VALID;
ALTER TABLE spine.restore_reach_tasks VALIDATE CONSTRAINT restore_reach_resolved_by_is_visible;

-- how that person was reached, or why the obligation is closed.
ALTER TABLE spine.restore_reach_tasks
    ADD CONSTRAINT restore_reach_resolved_reason_is_visible
    CHECK (resolved_reason IS NULL OR spine.is_visible_text(resolved_reason)) NOT VALID;
ALTER TABLE spine.restore_reach_tasks VALIDATE CONSTRAINT restore_reach_resolved_reason_is_visible;

-- the named human who put a destroyed report back into intake.
ALTER TABLE spine.staging_quarantine
    ADD CONSTRAINT staging_quarantine_reconciled_by_is_visible
    CHECK (reconciled_by IS NULL OR spine.is_visible_text(reconciled_by)) NOT VALID;
ALTER TABLE spine.staging_quarantine VALIDATE CONSTRAINT staging_quarantine_reconciled_by_is_visible;

-- and why they did. `staging_quarantine.reason` is NOT in this class and
-- deliberately: it is the machine's own record of what it could not
-- process, not a line a human stated.
ALTER TABLE spine.staging_quarantine
    ADD CONSTRAINT staging_quarantine_reconciled_reason_is_visible
    CHECK (reconciled_reason IS NULL OR spine.is_visible_text(reconciled_reason)) NOT VALID;
ALTER TABLE spine.staging_quarantine VALIDATE CONSTRAINT staging_quarantine_reconciled_reason_is_visible;

-- the operator's typed line, which renders into the words a frightened
-- person reads. 0106's clause stands beside this one; NULL still means
-- OMITTED, exactly as the fifth council ruled.
ALTER TABLE spine.notices
    ADD CONSTRAINT notices_instruction_is_visible
    CHECK (instruction IS NULL OR spine.is_visible_text(instruction)) NOT VALID;
ALTER TABLE spine.notices VALIDATE CONSTRAINT notices_instruction_is_visible;

-- NEW LAW, not an extension: 0006 gave this column NOT NULL and nothing
-- else, and `''` satisfies NOT NULL. An approval signed by nobody is a
-- false record of who was in the loop.
ALTER TABLE spine.approvals
    ADD CONSTRAINT approvals_approver_ref_is_visible
    CHECK (spine.is_visible_text(approver_ref)) NOT VALID;
ALTER TABLE spine.approvals VALIDATE CONSTRAINT approvals_approver_ref_is_visible;

-- the same, one column over — D-078's sentence itself: an approval with no
-- reason is a signature with nothing above it.
ALTER TABLE spine.approvals
    ADD CONSTRAINT approvals_reason_is_visible
    CHECK (spine.is_visible_text(reason)) NOT VALID;
ALTER TABLE spine.approvals VALIDATE CONSTRAINT approvals_reason_is_visible;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0107', '(computed by the apply harness at apply time)');

COMMIT;
