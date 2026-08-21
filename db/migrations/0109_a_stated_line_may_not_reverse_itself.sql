-- 0109 - A STATED LINE MAY NOT REVERSE ITSELF: 0107's clause (2) learns the
--        bidi controls, so a reason cannot render backwards beside the name
--        of the human who typed it.
--
-- **THE DEFECT, DRIVEN ON THE SHIPPED CHAIN 0001-0108 RATHER THAN PREDICTED**
-- (2026-08-21 re-door, F4b). On a scratch container carrying every migration
-- up to and including 0108, with the freeze GUCs set so the reason law is
-- what the probe actually reaches:
--
--     spine.is_visible_text('stopping sends' || U&'\202E' || 'detacnuf')  TRUE
--     spine.is_visible_text(U&'\202A' inside a visible line)              TRUE
--     spine.is_visible_text(U&'\2066' inside a visible line)              TRUE
--     spine.is_visible_text(U&'\202E' alone)                              FALSE
--
--     INSERT INTO spine.send_freeze_episodes (..., reason)
--       VALUES (..., 'stopping sends' || U&'\202E' || 'detacnuf')      STORED
--
-- The last line is the one that matters. `send_freeze_episodes` is the
-- append-only record of the gravest switch in the product, guarded by three
-- ENABLE ALWAYS triggers precisely so no later hand can repair it - and it
-- took a freeze whose stated reason RENDERS BACKWARDS on the standing row,
-- beside the name of the operator the record says typed it. The value ALONE
-- is refused (clause (1) strips the whole Cf class, so a line of nothing but
-- controls has nothing left); the value INSIDE a visible sentence is not, and
-- that is the shape a forgery takes.
--
-- == WHY THIS IS CLAUSE (2)'s OWN LAW AND NOT THE READING 0107 PARKED =====
-- 0107 explicitly PARKED a stricter predicate for the founder: refusing a
-- value that carries a ZERO-WIDTH character anywhere. That reading is not
-- taken here and is not touched by this file. Its ratified counter-law
-- stands - `packages/spine/reasons.py`: *"A reason that is visible-plus-
-- invisible is ACCEPTED and stored byte-for-byte as the operator typed it.
-- Refuse or accept, never silently mutate"* - and its driven witness
-- (test_reason_visible.py::test_the_operators_words_are_sealed_exactly_as_typed,
-- a real sentence carrying one U+200B) is GREEN before and after this
-- migration. Nothing in the zero-width class moves.
--
-- What moves is clause (2), whose law 0107 states in its own words:
--
--     (2) UNBROKEN - the value carries no character that would break the
--         line it is read on.
--
-- A bidi OVERRIDE does not hide a character; it REORDERS the run after it. A
-- reader is shown a different sentence than the one stored, which breaks
-- "the line it is read on" more thoroughly than a TAB - the character clause
-- (2) already refuses. The parked reading is about a value that is partly
-- invisible AND stored as typed; this is about a value that cannot be READ
-- as typed at all. Different acts, and only one of them was ever deferred.
--
-- == THE CLASS, AND WHAT IS DELIBERATELY NOT IN IT =======================
-- ADDED to clause (2): U+202A-U+202E (LRE, RLE, PDF, LRO, RLO) and
-- U+2066-U+2069 (LRI, RLI, FSI, PDI). All nine, not U+202E alone: the
-- embeddings and the isolates set the same reordering state and the pops end
-- it, so a class admitting any of them lets the reversal in through another
-- door. The console edge drives all nine, one subTest each
-- (test_reason_visible.py::TheEdgeRefusesControlCharactersWithWords).
--
-- NOT added, and the omission is a judgment rather than an oversight:
-- U+200E/U+200F (LRM/RLM) and U+061C (ALM). Those are MARKS - they give one
-- character a direction and reorder no run - and they are ordinary content in
-- correctly typeset bidirectional text. Refusing them would refuse lawful
-- multilingual writing to catch nothing this file is about. They stay
-- stripped by clause (1) (a value made only of them is still refused) and
-- admitted inside a visible line, exactly as before.
--
-- U+202F (NARROW NO-BREAK SPACE) sits between the two added ranges and is a
-- SPACE, not a control. It is deliberately excluded from clause (2) and stays
-- in clause (1)'s strip set, where it has always been.
--
-- == CREATE OR REPLACE, NOT AN EDIT TO A SHIPPED MIGRATION ===============
-- 0107 is untouched, exactly as 0083/0092/0095/0101/0106 were untouched by
-- it. The ten CHECK constraints reference `spine.is_visible_text` BY NAME, so
-- they follow the replacement with no ALTER: replacing the body is how a
-- CLASS-EDIT reaches ten columns in one act, which is the whole reason 0107
-- made the law a function instead of nine copies. Clause (1) below is 0107's,
-- byte for byte, so the two clauses can be diffed apart.
--
-- **AND THE APPLY IS STILL ITS OWN PROOF.** `CREATE OR REPLACE` does NOT
-- re-validate stored rows - a widened predicate would silently bless a row
-- already carrying an override. So the scan below asks the NEW predicate of
-- every column in the class, DERIVED from the constraints themselves rather
-- than hand-listed (an eleventh column added tomorrow is scanned without
-- anyone remembering), and RAISES if one row fails. That is 0107's
-- NOT VALID -> VALIDATE property, kept by the only means a replace has.
--
-- Fictional register only: this file names no person and stores no value.

BEGIN;

CREATE OR REPLACE FUNCTION spine.is_visible_text(t text) RETURNS boolean
LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $fn$
    -- (1) VISIBLE: Unicode C* (Cc, Cf, Cs, Co) + Z* (Zs, Zl, Zp), enumerated
    -- at Unicode 16.0. Strip them all and something must be left. UNCHANGED
    -- from 0107, byte for byte.
    SELECT regexp_replace(t, '[\u0000-\u0020\u007F-\u00A0\u00AD\u0600-\u0605\u061C\u06DD\u070F\u0890-\u0891\u08E2\u1680\u180E\u2000-\u200F\u2028-\u202F\u205F-\u2064\u2066-\u206F\u3000\uE000-\uF8FF\uFEFF\uFFF9-\uFFFB\U000110BD\U000110CD\U00013430-\U0001343F\U0001BCA0-\U0001BCA3\U0001D173-\U0001D17A\U000E0001\U000E0020-\U000E007F\U000F0000-\U000FFFFD\U00100000-\U0010FFFD]', '', 'g') <> ''
    -- (2) UNBROKEN: C0 + DEL + C1 + LINE/PARAGRAPH SEPARATOR, by code point
    -- so the answer never rides LC_CTYPE - and, since 0109, the BIDI
    -- CONTROLS, which reverse the run after them.
       AND t !~ '[\u0000-\u001F\u007F-\u009F\u2028-\u2029\u202A-\u202E\u2066-\u2069]'
$fn$;

COMMENT ON FUNCTION spine.is_visible_text(text) IS
    'A STATED LINE MUST BE VISIBLE, AND MAY NOT REVERSE ITSELF (D-078''s '
    'covenant point, store half; clause (2) widened by 0109). TRUE when the '
    'value keeps at least one character after every Unicode Other/Separator '
    'character is removed, AND carries nothing that would break the line it '
    'is read on: control characters, LINE/PARAGRAPH SEPARATOR, and the bidi '
    'controls U+202A-U+202E / U+2066-U+2069, which REORDER the run after '
    'them so a reader is shown a different sentence than the one stored. '
    'The SQL half of packages/spine/reasons.py::has_visible_character; '
    'driven against it across all 1,112,063 non-surrogate SINGLE code points '
    '(0107), where this one is never the stricter of the pair. For '
    'multi-character values it IS deliberately stricter, and the console edge '
    '(_a_reason_is_one_plain_line) carries the same class so no caller meets '
    'this wall as a wordless error. Enumerated at Unicode 16.0 because '
    'PostgreSQL regex has no p{C}; unassigned code points read as visible '
    'here and are refused by the guard in front. Bidi MARKS (U+200E, U+200F, '
    'U+061C) are NOT refused: they reorder no run and are ordinary content in '
    'bidirectional text. It ACCEPTS a real sentence carrying an invisible '
    'character and never rewrites anything: refuse or accept, never silently '
    'mutate.';

-- == the apply proves no stored row was already carrying an override =====
DO $scan$
DECLARE
    r        record;
    bad      bigint;
    scanned  int := 0;
BEGIN
    FOR r IN
        SELECT c.conrelid::regclass AS rel, a.attname AS col
        FROM pg_constraint c
        JOIN pg_attribute a ON a.attrelid = c.conrelid
                           AND a.attnum = ANY (c.conkey)
        WHERE c.contype = 'c'
          AND pg_get_constraintdef(c.oid) LIKE '%is_visible_text%'
        ORDER BY 1, 2
    LOOP
        -- ROW_COUNT rather than `EXECUTE ... INTO`: the migration corpus
        -- lint refuses any `SELECT ... INTO <name>` shape outright, because
        -- `SELECT ... INTO` is also how a table gets created invisibly, and
        -- a lint that had to tell the two apart would be a lint with a
        -- carve-out. Same answer, no ambiguous shape.
        EXECUTE format('SELECT 1 FROM %s WHERE %I IS NOT NULL '
                       'AND NOT spine.is_visible_text(%I)',
                       r.rel, r.col, r.col);
        GET DIAGNOSTICS bad = ROW_COUNT;
        IF bad > 0 THEN
            RAISE EXCEPTION '0109: % stored row(s) in %.% fail the widened '
                'predicate - a line already in the record reverses itself, '
                'and CREATE OR REPLACE would have blessed it silently',
                bad, r.rel, r.col;
        END IF;
        scanned := scanned + 1;
    END LOOP;
    -- A scan that scanned nothing passes exactly like one that scanned. 0107
    -- put TEN columns in this class; fewer means the constraints were dropped
    -- or renamed and this proof is empty.
    IF scanned < 10 THEN
        RAISE EXCEPTION '0109: only % column(s) carry an is_visible_text '
            'CHECK - 0107 declared ten, and a class this file cannot find is '
            'a class it cannot prove anything about', scanned;
    END IF;
END
$scan$;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0109', '(computed by the apply harness at apply time)');

COMMIT;
