*Saved by the orchestrator from investigator 4811's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# LA-1: PLAN by investigator 4811. A member's language goes on the record. The notice composes in that language where a reviewed template exists, and says plainly when it is English instead.

## Basis

- **Tips read.** `origin/main` = `e1273607aef850f73a6adba3d08d67d7eda3bcd3` and r17 `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`, both re-read at 07:17 IST (machine clock) after the resume. `git diff --stat d3c31be4 e1273607` touches only `exchange/`, `evidence/` and `session/HANDOFF_LOG.md`, so the two product trees are equal. Every product line below was read in my own detached worktree at `e1273607`, which has now been removed. W2's local `main` is the stale `cc207fd5`, so I used `origin/main`.
- **Records checkout C** at `850ad271b`. I used ruling 187 (`exchange/RULINGS_2026-09-30.md:420`), ruling 188 (`:422`), the audit of forks and the handoff note `HANDOFF-2026-10-01-usage-limit-stop.md` §5 step 7 (the stack's queue).
  - `main`'s rulings file stops at ruling 160 (`## 160` at its line 282).
  - Rulings 161 and later, including 175, 185, 187 and 188, exist only in C.
  - **Rule 36 therefore binds the maker:** landed text cites ruling 187 "by date only, never by number or content" until the records carrying it land. That rule is quoted from C `…/briefs/r17-SMS1-accept-rung-WITNESS-MAKER-4808.md:9`.
- **Effort.** My definition pins extra-high effort and the founder asked for high. I ran as defined, at extra-high.
- **Session.** The run was cut once by the harness session limit. I resumed from my own state: the worktree was clean at `e1273607` and the scratch directory held only the worktree.
- **Measurements.** No database, no container and no test was run, because my unit brief allows no measurement. The one computation run was the pure-Python `evals/statespec_shards.py::partition` over `discover()` (§5).

### What the brief has wrong against the bytes

1. **`test_fictional_register` is not a roster.** It is the pii-lint: "THE FICTIONAL REGISTER, MACHINE-CHECKED… `pii-lint`" (`packages/spine/tests/test_fictional_register.py:1-7`). No roster feed exists in production. Outside migrations, the only production writer of `spine.member_contacts` is the SMS STOP/START path at `packages/spine/api/app.py:962`. `spine.memberships` and `spine.declared_dependencies` have no production writer: only tests and `db/apply_harness.py` write them.
2. **"AC-14's lanes" are not notice languages.** They are the tripwire corpus's language and script lanes for the intake emergency floor (`exchange/MERGED_FLOORS_PROPOSAL.md:66`: "12 language/script lanes × 200"). The list of twelve is NOT FOUND in any permitted source. Program Part F reads: "English, Spanish, and 'Simplified/Traditional as separate script lanes' are named" (C `PROGRAM-PHASE-1.md:988`). The pilot campus's "top-3 languages" are campus-dependent and also NOT FOUND (`:976`).
3. **"Ruling 90's lane" is not the template-ratification lane.** Ruling 90 seats the English ride-back, sample, disposition and console sentences (`exchange/RULINGS_2026-09-24.md:1038-1060`). Notice templates are ratified at A-sittings (cite shape `A<n>-RAT <date>`) and arrive as new releases: 0104 and 0106 under D-086. That is the lane LA-1's ratified languages ride in.
4. **"SMS-1/AU-2 keep it unchanged — D-5" is half right.** AU-2's D-5 is "`artifact_hash` unchanged" (C `au2-audience-step2-PLAN-INV-4764/PLAN.md:335`). SMS-1's D-5 is "The order against DL-1" (C `sms-accept-rung-INV-4749/SMS1-PLAN.md:448`) and says nothing about the hash. LA-1 must change what the artifact binds, and it does so without moving any existing artifact's hash (§1.4).
5. **The notice page carries no notice words.** `api/app.py:1307` reads "The notice's own content is not published here yet." Its `lang=en` (`:1295`) is true of its English chrome, so LA-1 changes no page.
6. **F-002's own letter was not kept.** The ruling reads "The language attribute enters the first migration" (`FORKS.md:80`). `git grep -i -E "\blang(uage)?\b|locale|preferred_lang|bcp" -- db/migrations` finds three hits, all in prose about database locale (0045:28, 0107:58, 0107:146), and no language column in 0001–0128. Canon still calls F-002 "open fork" (`ARCHITECTURE.md:82`), although it was ruled on 2026-07-20. This is a disclosure, not a fork.

---

## §0 What exists

### The member record. There is no person table; each belief lives in its own store.

- **`spine.memberships`** (`0050:75`). One row per (member, entity, relation): "THE PAIR THAT IS THE MAP." Its column set is pinned whole by `test_memberships.py:315-325` ("a column landed on the memberships mirror…"). A language column there would turn that test red.
- **`spine.member_contacts`** (`0069:23`). A mirrored belief per (member, channel), changed only by supersession:
  - `a_contact_changes_by_supersession` refuses rewrites of the enumerated columns (`0070:103-118`);
  - `contacts_one_live_per_member_channel` allows one live row per (member, channel) (`0070:134-136`);
  - no DELETE and no TRUNCATE (`0069`, `0070:127-132`).
  - The kept-forever class is pinned to exactly `["spine.delivery_projections", "spine.member_contacts"]` (`test_schema_immutability.py:463-467`).
- **`spine.declared_dependencies`** (`0006:155`): "the dependency, NEVER the diagnosis", with `target_kind IN ('asset','route','space','service')` (`0006:175`). A language is not a dependency on a target.
- **No language attribute exists anywhere** (Basis item 6).

### The composer. There is one notice-level artifact and one body.

- **`notify/templates.py::release_in_force:213`.** "a release holding at least one FOUNDER_RATIFIED row outranks EVERY release holding none, and recency decides only within a class". The SQL is at `:264-272`.
- **`select_and_fill:348`.** It selects `WHERE release_id = %s AND urgency_key = %s AND harm_correction = %s` with `fetchone()` (`:373-378`). Its determinism rests on 0103's `one_template_per_reachable_shape UNIQUE (release_id, urgency_key, harm_correction)` (`0103:260-261`).
- **`render:426`** is a pure one-pass substitution. **`render_body:510`** refuses a non-`FOUNDER_RATIFIED` row (`:540-546`) and scans the finished body with `non_fictional_pii` (`:565-568`).
- **The store, `spine.notice_templates` (`0103:228-287`).** It is global (`0103:140-148`) and INSERT-only through `forbid_release_mutation`, ENABLE ALWAYS (`0103:328-332`). Its constraints:
  - the cite CHECK `^A[0-9]+-RAT [0-9]{4}-[0-9]{2}-[0-9]{2}$` (`:271-272`);
  - body ≤ 1000 characters (`:286`);
  - the slot-equality CHECK (`:273-274`).
- **The release in force** is `notice-templates/v2`: seven `FOUNDER_RATIFIED` English rows, cite `A45-RAT 2026-08-20` (`0106:102-174`).
- **The notice freezes its selection at draft.** `template_release`, `template_id` and `template_slots` (`0103:422-437`) plus `instruction` (`0106:83`) are sealed after approval by `forbid_notice_content_change_after_approval` (`0106:178-246`).
- **`notify/compose.py::rendering_artifact:139`** returns one dict per notice with `rendered_body` (`:318`) and `link_rule` (`:319`).
  - `LINK_RULE:132` says the signed body is "PERSON-FREE; each recipient's capability link is appended AT SEND TIME, OUTSIDE the signed bytes".
  - `artifact_hash:323` is `commit_fields` over thirteen named fields (`:343-359`). `commit_fields` is length-prefixed and counts its fields (`token.py:459-489`).
  - `record_approval:573` inserts `artifact_hash(artifact)` and the artifact (`:850-857`).
- **Per recipient today: nothing.** One body serves every person. Only the link and the email opt-out line are per row.

### The send path

- **`notify/send.py::run_send:522`** mints one `delivery_projections` row per (person, channel) inside one transaction with the `approved → dispatching` move (`:650-727`). The INSERTs are at `:701` and `:713`.
- **`_drive_queued:803`** recomputes the hash and refuses a mismatch (`:894-899`). Its belt holds the four content fields against the notice's columns (`:907-915`). It then takes `rendered = artifact["rendered_body"]` (`:916`), sets `subject = rendered` (`:972`) and sends `body = f"{rendered}\n{base}/n/{page_token}"` (`:1008`). Email gets `EMAIL_STOP_LINES` appended (`:1009-1015`; constant at `:1299`).
- **`signed_words:778`** is the one reader of `rendered_body`, shared with the console read.
- **The delivery row is frozen by default.** `delivery_moves_are_lawful` (newest body `0089:81-150`) refuses any UPDATE whose `to_jsonb(NEW) - mutable` differs. Here `mutable` is `['state','detail','receipt_ref','attempt_count','updated_at','first_fetched_at','fetch_count','deferred_until','accepted_at']` (`0089:84-87`). **Any column LA-1 adds is frozen from birth with no guard change.**
- **No SMS segment rule exists.** "the segmentation the carrier actually performs is not modelled anywhere in this repo" (`0103:279-281`), and `git grep -i segment` finds none in `notify/`.
- **`delivery.state_changed`** "carries no ruled payload band (0002's literal row, note NULL)" (`send.py:180-181`). No verifier or fold code reads that payload's keys (`git grep state_changed -- verifier packages/spine/proof packages/spine/store/fold.py` finds nothing).

### The member surfaces

- **The notice page** is `app.py::notice_page:987` → `_notice_html:1248`: `lang=en` and no notice words.
- **The reporter's pages** are `ride_back.py::_html:800` (`lang=en`, with `DRAFT_MARK = "DRAFT, not locked"` at `:120`).
- **The web app** declares `lang="en"` (`web/index.html:2`). Canon says console i18n is deferred (`ARCHITECTURE.md:81`).

### The console

- **`console/notice_read.py::NoticeWords:176`** has `extra="forbid"`. Its law: after approval the words come from the signed artifact through `send.signed_words`; before approval they are rendered through `render_body` (`_words:323-359`).
- **The delivery aggregate** is `(channel, state) → count` with no person (`_DELIVERIES:312-320`).
- **`web/src/console/CaseRoom.tsx:77-82`** types `NoticeWords`, and `:510-511` renders the body well.

### Prompts

`templates.py:137` imports `NAMEABLE, graph_release_in_force` from the sealed `understand/prompts.py`. **LA-1 changes nothing there.** The understanding step never reads a member's language, and LA-1 adds no read in `packages/spine/understand/`.

### Witnessed today

| Witness | What it holds | Lines |
|---|---|---|
| `test_notice_templates.py` | the store's teeth, including `test_TWO_templates_for_ONE_shape_are_refused`, which asserts the constraint name `one_template_per_reachable_shape` | `:449-461` |
| `test_notice_templates.py` | v2 byte pins | `:559-600` |
| `test_notice_templates.py::OnlyReader` | only `templates.py` names the store or reads `t.body` / `SELECT body` | `:1747-1796` |
| `test_notify_compose.py` | the artifact binds the content, and every content field moves the hash | `:802-861` |
| `test_send_worker.py` | the wire refuses a broken seal, using a hand-built artifact dict with no new keys | `:800-821` |
| `test_journey_3_recipient_guided.py` | wire bodies per phone; reads payload keys selectively | `:505-512` |
| `test_living_loop.py` | reads payload keys selectively | `:1227-1239` |

---

## §1 The design

### 1.1 The attribute: a new tenant-scoped belief table

Migration `01NN` (number taken at integration) creates:

```sql
CREATE FUNCTION spine.is_language_tag(t text) RETURNS boolean
LANGUAGE sql IMMUTABLE STRICT AS $$ SELECT t ~ '^[a-z]{2,3}(-[A-Z][a-z]{3})?$' $$;
-- plain CREATE (0103's rule). The vocabulary is F-1's lawful default:
-- a language subtag with an optional script subtag (es, zh-Hant).

CREATE TABLE spine.member_languages (
  language_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
  member_ref    text NOT NULL CHECK (member_ref ~ '^[!-~]{1,64}$'),
  language      text NOT NULL CHECK (spine.is_language_tag(language)),
  source        text NOT NULL CHECK (source ~ '^[!-~]{1,64}$'),
  as_of         timestamptz NOT NULL,
  mirrored_at   timestamptz NOT NULL DEFAULT now(),
  superseded_at timestamptz,
  CHECK (as_of <= mirrored_at));
-- ENABLE + FORCE RLS; POLICY tenant_isolation USING (tenant_id = spine.current_tenant()).
-- UNIQUE INDEX member_languages_one_live ON (tenant_id, member_ref) WHERE superseded_at IS NULL.
-- Its OWN function spine.a_language_belief_moves(): on UPDATE refuses a change to any column
-- but superseded_at, and refuses any change once superseded_at is set; on DELETE refuses;
-- on TRUNCATE refuses.
-- Two ENABLE ALWAYS triggers: member_languages_supersede_only
-- (BEFORE UPDATE OR DELETE FOR EACH ROW) and member_languages_no_truncate
-- (BEFORE TRUNCATE FOR EACH STATEMENT).
```

- **Why its own function.** 0128's precedent applies: "its OWN function, not 0005's or 0069's, so neither immutability class grows". Reusing `a_contact_belief_is_not_deleted` would grow the pinned kept-forever class and turn `test_schema_immutability.py:463` red.
- **Why a new table.**
  - A language belongs to the person, not to an (entity, relation) pair or a channel.
  - A column on `memberships` would break `test_memberships.py:315`.
  - A column on `member_contacts` would let SMS and email rows disagree. It would also slip past `a_contact_changes_by_supersession`, which enumerates columns. See D-1.
- **"Unknown"** means no live row. It composes English, unmarked (F-3's default).
- **Who writes it.**
  - Fixtures write it directly, exactly as fixtures write `member_contacts` today.
  - The production writers are the SIS roster adapter (unbuilt for every mirror table; `SC-P2.sis`, `exchange/CAPABILITY_LEDGER.md:318`) and the member's own declaration at ruling 144's record door (a later unit).
  - **LA-1 builds no writer** (D-11). When one comes, it must use the house idiom from `app.py:940-967`: supersede, then insert, and only on a change.

### 1.2 A template's language: a column on the template row, with the shape unique per language

```sql
ALTER TABLE spine.notice_templates ADD COLUMN language text NOT NULL DEFAULT 'en'
  CHECK (spine.is_language_tag(language));
ALTER TABLE spine.notice_templates DROP CONSTRAINT one_template_per_reachable_shape;
ALTER TABLE spine.notice_templates ADD CONSTRAINT one_template_per_reachable_shape
  UNIQUE (release_id, urgency_key, harm_correction, language);
```

- **The name is kept on purpose.** `test_TWO_templates_for_ONE_shape_are_refused` (`:449-461`) inserts a second `critical` row (language defaults to `en`) and still meets a UniqueViolation that names this constraint, so that test stays green untouched.
- **Why `DEFAULT 'en'` stays.** All 21 seeded rows and all six fixture INSERTs in `test_notice_templates.py` (`:352`, `:1238`, `:1403`, `:1460`, `:1662`, `:1698`) are English, so none of them is touched (D-3).
- **Why the language is on the template row and not on `spine.releases`.** A release carries several languages. Ratification on `spine.releases` is the founder's open flag F-A45-8 (`0103:136-138`).
- **His Spanish ratification arrives as a new release.** It carries the seven English rows byte-identical (same cite) plus that language's rows, each with its own `template_id`. Recommended convention: `<shape>.<tag>`, for example `ordinary.critical.es`.

### 1.3 The reader, in `notify/templates.py` (the one module `OnlyReader` allows)

- **`select_and_fill`** gains `AND language = 'en'`. The English row is the base and is always the one selected; without this, the widened UNIQUE makes `fetchone()` pick by planner order.
- **`release_in_force`'s EXISTS** gains `AND t.language = 'en'`. A ratified release with no English rows can then never displace the English base (D-9).
- **New `notice_variants(conn, *, tenant_id, notice_id) -> dict[str, dict]`.**
  1. Read the notice's frozen `template_release`, `urgency`, `harm_correction`, `template_slots` and `instruction`.
  2. Select `FOUNDER_RATIFIED` rows of that same release with the same `(urgency_key, harm_correction)` and `language <> 'en'`.
  3. Render each with the notice's frozen fill plus the instruction rule (the same merge as `render_body:557-558`).
  4. Scan each finished body with `non_fictional_pii`.
  5. Return `{tag: {"template_id": …, "rendered_body": …}}`.
  - A `BUILD_AUTHORED` row in another language is never a variant: it is skipped, because a candidate is not reviewed.
  - A ratified variant that will not render (a slot mismatch, a stray brace, person-data) **refuses**, by `NoLawfulTemplate` or `PersonDataInNotice`, because the release itself is broken (D-8).
- **New `LANGUAGE_MARK`** is the DRAFT mark text (F-2).
  - **New `language_mark(conn, tenant_id) -> str | None`** returns it only when `spine.tenants.synthetic` is true. That is the ride-back enclosure (`ride_back.py:180-184`) and ruling 69's "used by fictional builds only" (D-6).
  - The landing that seats his words deletes this branch. Comment it `ponytail:`.

### 1.4 The artifact: notice-level, with per-language variants

- `rendering_artifact` adds `"variants": notice_variants(…)` and `"language_mark": language_mark(…)`. `rendered_body` stays the English base, so `signed_words` is unchanged.
- **Why notice-level and not per recipient.**
  - B-11: the artifact never inlines people, and per-recipient artifacts would mean one signature per person.
  - The approver signs a bounded set: the base, each ratified language the release carries for that shape, and the mark.
  - The artifact reveals nothing about the audience's languages. The variants come from the release, not from the people (D-7).
  - A member whose language changes between approval and send still finds every signed variant.
- **`artifact_hash`, conditionally.** When `"variants" in artifact`, two fields are appended: `json.dumps(variants, sort_keys=True, separators=(",",":"))` and `json.dumps(language_mark)`.
  - An artifact without the keys hashes exactly as today, so in-flight approvals still verify (D-4).
  - The hand-built dicts in `test_send_worker.py:807-819` and `test_notify_compose.py:843-861` stay valid.
  - `commit_fields` counts and length-prefixes its fields (`token.py:485-488`), so the two forms cannot collide.
- **Cost on the send path:** one dict lookup per row.

### 1.5 The choice per recipient, made at the mint and frozen

New columns on `spine.delivery_projections`:

```sql
ALTER TABLE spine.delivery_projections
  ADD COLUMN composed_language text CHECK (composed_language IS NULL OR spine.is_language_tag(composed_language)),
  ADD COLUMN language_marked   boolean,
  ADD CONSTRAINT a_composition_is_whole CHECK (num_nonnulls(composed_language, language_marked) IN (0, 2)),
  ADD CONSTRAINT only_english_is_marked CHECK (language_marked IS NOT TRUE OR composed_language = 'en');
```

- Both columns are frozen by 0089's `to_jsonb(NEW) - mutable` diff because LA-1 does not add them to `mutable` (D-5).
- NULL means the row was minted before LA-1, or it is a suppression row that carries no words.

In `send.py`:

- **`_member_languages(cur, tenant_id, members)`** reads `SELECT member_ref, language FROM spine.member_languages WHERE tenant_id = %s AND superseded_at IS NULL AND member_ref = ANY(%s)`. It runs in `run_send`'s first cursor block, beside `_consent_why`.
- **`_words_for(language, variant_tags, mark) -> (composed_language, marked)`** is pure:
  1. `None` → `('en', False)`.
  2. `language in variant_tags` → `(language, False)`.
  3. Primary subtag `en` → `('en', False)`.
  4. `mark is None` → `('en', False)`.
  5. Otherwise → `('en', True)`.
- **The mint.** The queued INSERT (`:713`) writes both columns. The suppression INSERT (`:701`) writes NULLs. `run_send`'s SELECT (`:556-568`) gains `a.artifact->'variants'` and `a.artifact->'language_mark'`.
- **The drive.** It selects `composed_language` and `language_marked` per queued row, then:
  - `words = rendered` when the composition is NULL or `en`;
  - else `words = variants[lang]["rendered_body"]`;
  - when the language is absent from the artifact, it raises `ValueError` naming the delivery, before any row moves.
  - When marked, it sends `body = f"{words}\n{mark}\n{base}/n/{page_token}"` and raises when the mark is `None`.
  - Otherwise it sends today's `body = f"{words}\n{base}/n/{page_token}"`.
  - Email: `subject = words`, and the stop lines are appended unchanged.
  - **For an unknown or English member the bytes are exactly today's.**
- **New `signed_variants(artifact) -> (dict, str | None)`** sits beside `signed_words`. It is the one reader shared by the wire and the console.

### 1.6 Failures, crash points, races, clock, locks

- **The worker dies between the language read and the mint.** Nothing persists. The read is redone by the next `run_send`.
- **The worker dies mid-drive.** Queued rows keep their composition, and `resume_send` / `release_deferred` send the same words.
- **The database refuses a composition CHECK in the mint.** The whole mint rolls back, which is send.py's documented crash schedule (ii) (`:54-58`). The refusal cannot arise from `_words_for`, which returns only `'en'` or an artifact key that the store's CHECK already holds to the vocabulary.
- **The member's language changes after the mint.** The row keeps its mint-time words. This is residual R-1, named. The drive re-asks consent (the STOP law) but not language.
- **Two workers race.** This is unchanged: the claim fence and the `queued → sending` CAS (`_move:216-247`).
- **A human edits the release at the same moment.** A release is INSERT-only. A row added to a release after approval does not reach that notice, because the wire reads only the signed artifact.
- **The approval is stale (pre-LA-1, no keys).** Every recipient gets English unmarked, and the rows record `('en', false)`. This is residual R-2: a finite set of fictional in-flight notices.
- **The seam is absent.** Unchanged: the row is counted `unroutable`.
- **The session is interrupted.** Nothing new.
- **Clock.** No new clock. `as_of <= mirrored_at` holds at rest.
- **Locks.** No new lock and no new transaction. All writes ride `run_send`'s existing ② transaction.
- **Idempotency.** The mint runs once, under the notice CAS (`:659-668`).

---

## §2 What the machine may not do

- **Never translates.** No model is in the loop for member text. Only the founder's ratified rows of the notice's own release are rendered. `understand/prompts.py` is untouched, and no module under `understand/` reads `member_languages`.
- **Never sends an unratified sentence.**
  - A `BUILD_AUTHORED` variant is never bound.
  - The English base still refuses through `render_body:540`.
  - The DRAFT mark is bound only on a synthetic tenant.
- **Never sends words the approver did not sign.** Every variant and the mark are inside `artifact_hash`. A row naming a language the artifact lacks refuses at the wire.
- **Never claims a person reads a language the record does not hold.** Unknown composes English unmarked (F-3).
- **Never shows a member's language per person to an operator.** The console shows aggregates by composition class only (F-6). The chain and the export carry no language by default (F-6).
- **Never rewrites what a person was sent.** The composition is frozen by 0089's guard.
- **Never decides a language.** The roster and the member decide it, through later units. LA-1 has no writer.
- **What stays a named human's act:** ratifying a language's templates and its mark (the founder, F-4) and approving each notice (unchanged).

---

## §3 What a person sees

- **A member with a ratified variant** (none in production until he ratifies). SMS: the variant body, a newline, the link. Email: the subject is the variant body, then the link. **The opt-out line (ruling 116's words) stays English** (residual R-3, carried in F-4).
- **A member whose language has no variant.** The English body, then the mark, then the link. The mark is DRAFT, English, and only on a synthetic campus until seated.
- **An unknown or English member.** Today's bytes, unchanged.
- **The notice page.** Unchanged: no notice words and English chrome under `lang=en`. If a later unit publishes words there, the element carrying them must state the composed language as `lang="<tag>"` (WCAG 3.1.2). MB-1's pages are the reporter's, in English, and LA-1 does not change them.
- **The operator (CaseRoom, ruling 147).**
  - The words section shows the English well and one well per variant, labelled by its raw tag in mono, plus the mark in a well labelled raw `language_mark`.
  - Before signing, the source is `notice_columns` (`notice_variants` plus `language_mark`). After signing, it is `signed_artifact` (`signed_variants`).
  - After dispatch: counts of people by composition class under raw keys `own_language`, `english_marked`, `english`.
  - No new sentence is written: each label is a raw key, following SR-5's "renders raw". The changed screen carries "DRAFT, not locked" and goes to a design door.
  - The operator can see that a notice went out in English to people whose language has no reviewed words. Their next act (asking for a translation) is outside the machine.
- **The verifier.** Nothing new in the export by default. A stranger cannot tell which language a delivery went out in; stated, and F-6 offers to add it.
- **The maintainer.** One new table under its own guard, two delivery columns frozen by the incumbent guard, and one widened UNIQUE. To add a language: his release, a byte pin of its rows, and the variant witnesses re-run.
- **Every new word a member or operator reads:**
  - **the mark**, DRAFT (F-2): *"This message is in English. We do not have it in your language yet."* (DRAFT — not seated);
  - **console labels:** none; raw keys.

---

## §4 The paths

### Files a maker may change

1. `db/migrations/01NN_a_members_language_is_on_the_record.sql` (new): §1.1, §1.2, §1.5.
2. `packages/spine/notify/templates.py`: the two language predicates, `notice_variants`, `LANGUAGE_MARK`, `language_mark`.
3. `packages/spine/notify/compose.py`: the two artifact keys and the conditional hash fields.
4. `packages/spine/notify/send.py`: `signed_variants`, `_member_languages`, `_words_for`, the mint columns and the drive's composition.
5. `packages/spine/console/notice_read.py`: `NoticeWords` gains `variants` and `language_mark`; `CardNotice` gains `composition` (people per class).
6. `web/src/console/CaseRoom.tsx` and `CaseRoom.test.tsx`: the wells and counts, DRAFT-marked.
7. `packages/spine/tests/test_your_language_or_marked_english.py` (new; the witness maker's).

### Incumbent instruments the unit meets, and the lawful move for each

Every move below is an instrument change under ruling 64 and owes a register entry, an ordinary door and a bypass door.

| Instrument | The lawful move |
|---|---|
| `test_migrations.py` ALWAYS anchor | +2 over the tip's value (106 at `e1273607`, `:1731`; OV-1 moves it to 108 if it lands first). Re-measured in all three places 0128 used: the `_WEAKENING` note `:1355-1357`, the docstring `:1709-1715`, the assertion |
| `test_migrations.py` RLS anchor | 64 → 65 (`:1737`) |
| `test_migrations.py` `ALLOWED_WEAKENINGS["01NN"]` | `["DROP CONSTRAINT"]`, with its reason and the cited `named=` probe. `KNOWN_WIDENINGS` does not move: the new CHECKs are regexes, not `IN` lists |
| `db/apply_harness.py` | One new `named="one_template_per_reachable_shape"` probe (a duplicate (release, urgency, harm, language) row refused) and its lawful positive (an `es` row beside an `en` row of the same shape lands), in a probe release |
| `test_access_matrix.py:254` | 85 → 86, its message naming `spine.member_languages` (tenant-scoped, RLS enabled and forced, no matrix grant; spine_app via 0116's DEFAULT PRIVILEGES) |
| `test_tenant_coherence.py:387` | RI triggers 456 → 460 (one FK `tenant_id → tenants`, ×4). The governed pin 53 (`:285`) does not move |
| `test_rls_probe`, `test_schema_immutability` ALWAYS census, apply-harness §3 RLS | Derive from the live catalog; expected to move automatically, not run |
| `test_schema_immutability` `INSERT_ONLY_TABLES`, kept-forever class | Unchanged, because of the table's own function |
| `GLOBAL_TABLES` / `GLOBALS` | Unchanged |
| `test_notice_templates` | Unchanged and expected green: the constraint name is kept and `OnlyReader` holds, since all new store reads are in `templates.py` |
| `test_console_lexicon`, DESIGN §11, `test_human_act_actor`, `test_statespec` | No new event literal, human act or state |
| `test_living_loop`, the five journeys, `test_capability_ledger` (bound) | Unchanged: no fixture holds a language row, so the bytes are identical, and payload keys are not added (F-6 default). **No re-binding (ruling 123).** W1 imports `test_living_loop` helpers by module (journey 3's pattern), which edits nothing |
| `ARCHITECTURE_MAP.md` | Regenerated by `tools/archmap.py` at integration only |

- **The ledger row and the register entry** are records acts, the hand's: `exchange/CAPABILITY_LEDGER.md`, `CAPABILITY_LEDGER_IDS.txt` (append-only past its pinned prefix) and `exchange/CHECKER_CHANGES.md`.
- **Not on the list:** any of the sealed fifteen (including `understand/prompts.py`), any bound file, and canon.

---

## §5 The witnesses, red first

All seven go in the new module `test_your_language_or_marked_english`.

- **Partition.** `partition(discover() + [name], 6)` at `e1273607` (153 modules) places it in shard 4 and moves **0** modules. By comparison, `test_member_language` would move 77 and `test_the_notice_speaks_their_language` 13. Other units' new modules will change this at integration, so re-measure there.
- **Classes.** Two DB-backed classes, about 40 s of container and migrations at the brief's 18–20 s each, plus test bodies. Not measured.
- **The two-stage red.** With no migration, each class first meets `UndefinedTable` or `UndefinedColumn`, which is red. After the builder's migration commit and before the code commit, each witness's first failing assertion is named below.
  - That stage-2 red is reasoned from the code read and not measured; the builder records the measured line.

### W1 (end to end): `TheNoticeSpeaksTheirLanguage.test_a_member_READS_their_language_or_is_TOLD_it_is_English_and_the_others_read_what_they_read_before`

- **Failure mode.** A Spanish reader is sent English with no word that it is not their language, or an English reader's message changes.
- **Construction.**
  - `setUpClass`: `db_util.start_db()` then `test_living_loop.prepare_living_campus(cls)` (`:404`; its docstring asks that `start_db` stay explicit).
  - Borrowed helpers: `_beat`, `_report`, `_notice_of`, `_rows`, `_sign_in`, `_authority`, `_skeptic` (`test_living_loop.py:558-2597`).
  - A local `Phones(loop.FakeWire)` that keeps each body.
- **Steps.**
  1. **First assertion:** `SELECT to_regclass('spine.member_languages')` is not NULL.
  2. Seat release `notice-templates/la1-witness`: `FOUNDER_RATIFIED`, `ratified_at '2026-10-01'`, `ratified_by` naming it a test fixture and not the founder's ratification. It holds the seven `RATIFIED_BODIES_V2` (imported) as `en` plus seven `es` rows whose bodies visibly say `[es fixture, not a translation]` and declare the same slots.
  3. Seat languages: OKAFOR `es`, TAM `fr`, NADIA `es` (her STOP suppresses her), WREN none.
  4. Report and beat; GET `/api/console/cards/{card}/notices`.
  5. **Stage-2 first red:** `words.variants` is absent, because `NoticeWords` is `extra="forbid"` and does not carry it.
  6. Approve through the POST route; check that the signed words equal the shown words.
  7. `beat(phones)` and assert:
     - OKAFOR gets the `es` body plus the link;
     - TAM gets English, the mark, then the link;
     - WREN gets exactly `f"{english}\n{base}/n/{token}"`;
     - NADIA gets nothing.
  8. Rows hold their compositions. An UPDATE of `composed_language` is refused (0089's message).
  9. The console composition reads `{own_language: 1, english_marked: 1, english: 1}`.
  10. `_skeptic` verifies the export GREEN, and no payload carries a language key.
- **σ (any one of these hunks reddens it).** The variant choice in `_drive_queued`; the mark append; `notice_variants` in `rendering_artifact`.
- **Finite.** No skip and real beats only. Seconds: not measured.

### W2: `ALanguageNeverBecomesTheBase` (class B, one ordered method)

- **Failure mode.** With `en` and another language in one release, the base becomes the other language.
- **Construction.** Own DB and a `seal_assessment` card (the `_CardFixture._card` shape, `test_notice_templates.py:710-744`). Release `la1-de` in force, with its `de` rows inserted **first** so that both heap order and the new unique index (`de` < `en`) return `de` first.
- **Stage-2 first red.** `compose_notice`'s `template_id` is the `de` row's.
- **σ.** `AND language = 'en'` in `select_and_fill`. W1 does not refuse this, because there `en` < `es` in index order.

### W3: in the same method, after W2

- **Failure mode.** A newer ratified release with no English rows displaces the base.
- **Construction.** Seat it and assert that `release_in_force` stays `la1-de`.
- **σ.** `t.language = 'en'` in the EXISTS.

### W4: the belief's law (class B)

- **Failure modes.**
  - Each of these is refused by name: an UPDATE of `language`, un-superseding, DELETE, TRUNCATE CASCADE, a second live row, and the tags `es-MX`, `Spanish`, `EN`, `''`.
  - `es` and `zh-Hant` land.
- **σ.** Each one hunk of the migration: the function's branches, the partial index, `is_language_tag`.

### W5: the seal covers the words (class B)

- **Failure mode.** A variant body or the mark changes after approval and the hash does not see it.
- **Construction.** An approved notice; tamper `variants.es.rendered_body` and then `language_mark`, and assert that `artifact_hash` differs; a key-less copy of the artifact hashes as before.
- **σ.** The conditional fields in `artifact_hash`.

### W6: only reviewed, clean words are bound (class B)

- **Failure modes.**
  - A `BUILD_AUTHORED` `fr` row is absent from `variants`.
  - A ratified `it` row whose body carries `_asm`-assembled person-data refuses `record_approval` with `PersonDataInNotice`.
- **σ.** The authority filter; the pii scan in `notice_variants`.

### W7: the wire never improvises (class B)

- **Failure mode.** A row whose composition names a language its artifact lacks is sent English.
- **Construction.** INSERT a queued row with `composed_language 'de'` under an approval with no `de` variant, then call `_drive_queued` with a fake. Assert that `ValueError` names the delivery and that `adapter.sent == []`.
- **σ.** A silent English fallback.

---

## §6 Decisions for the orchestrator

1. **D-1, where the attribute lives.**
   - First: the new `spine.member_languages`.
   - Second: a column on `member_contacts`, which needs `CREATE OR REPLACE` of its supersede function (a weakening entry) and lets the two channels disagree.
2. **D-2, where a template's language lives.**
   - First: a column on `notice_templates` with the widened UNIQUE.
   - Second: a separate global `notice_template_variants` table. That avoids the DROP but moves `GLOBAL_TABLES`, `GLOBALS` and the access count.
3. **D-3.** First: keep `DEFAULT 'en'`. Second: drop it and edit the six fixture INSERTs.
4. **D-4.** First: conditional hash fields. Second: mandatory fields, which refuse every in-flight approval (ruling 163's shape).
5. **D-5.** First: the composition is chosen at the mint and frozen. Second: chosen at the drive, written at the `queued → sending` move (fresher, more writes).
6. **D-6.** First: bind the DRAFT mark only on a synthetic tenant. Second: no enclosure, since Phase 1 reaches no real person (ruling 138).
7. **D-7.** First: bind every ratified variant in the release. Second: bind only the audience's languages, which leaks the audience's language composition and races language changes.
8. **D-8.** First: a broken ratified variant refuses the approval. Second: skip it.
9. **D-9.** First: `release_in_force` keyed on English ratified rows. Second: unchanged, relying on the ceremony.
10. **D-10.** First: the module name `test_your_language_or_marked_english`. Second: host the classes in `test_notice_templates` and `test_send_worker`.
11. **D-11.** First: no writer in LA-1. Second: a `record_member_language` helper with no production caller (YAGNI).
12. **D-12.** First: one landing with three doors (§8). Second: split the console into its own landing. That leaves the operator signing the mark unseen on the fictional campus in between, so it is not recommended.

---

## §7 Forks for the founder (SR-13 shape, ruling 188; I resolve none)

### F-1. The attribute's vocabulary

Ruling 187: "A member's language on the record."

- **(1)** Language subtag plus optional script (`es`, `zh-Hant`), exact match. Regional forms are refused at rest until a writer normalizes them. Cost: a roster sending `es-MX` fails loudly instead of quietly.
- **(2) Ambitious:** full BCP 47 with RFC 4647 lookup (`es-MX` → `es`). Cost: a few lines and a wider CHECK; regional templates become possible, each his to ratify.
- **(3)** A closed set he names. Cost: no list exists (Part F NOT FOUND), so every other member is "unknown".

First (1), second (2). **Buildable now: (1).**

### F-2. The mark's words and place (DRAFT — not seated)

- **(1)** *"This message is in English. We do not have it in your language yet."* placed after the body, before the link; English only.
- **(2)** The same placed first. Cost: on a critical notice it pushes the operator's instruction, which the council placed first, to the second line.
- **(3) Ambitious:** the mark also in the member's language, one native-reviewed sentence per language, which is cheaper than seven bodies.

First (1) now, with (3) as each language's first reviewed sentence; second (2). **Buildable now: (1), DRAFT, synthetic campus only.**

### F-3. An unknown language

- **(1)** English, unmarked: today's bytes. The mark would assert something nobody knows.
- **(2)** English with a neutral offer of another language. Cost: it promises a pathway that does not exist.
- **(3) Ambitious:** the member is asked at ruling 144's record door, and "unknown" is counted on the console.

First (1) with (3) as a later unit; second (2) never before its pathway exists. **Buildable now: (1).**

### F-4. What makes a translated template "reviewed"

Ruling 187: "templates themselves stay yours to ratify"; rulings 84 and 141.

- **(1) Ambitious:** a native speaker's written review (ruling 141's search), then his ratification as a new release carrying the English rows byte-identical plus that language's seven bodies, its mark and its email opt-out line. The reviewer is named by a reference he chooses, never by person-data in the repository.
- **(2)** His ratification alone.
- **(3)** The reviewer ratifies under his standing word.

First (1), second (2). **Buildable now: the mechanism. No production language until he acts.**

### F-5. The operator's typed line inside a notice in another language

- **(1)** The variant carries the line as typed, through the ratified template's own `{instruction}` slot; never machine-translated.
- **(2)** A notice with a typed line goes to every non-English member in English, marked.
- **(3) Ambitious:** the line is typed and signed per language, which needs a schema change and a console field per language.

First (1), second (3) at pilot. **Buildable now: (1).**

### F-6. A member's language in the permanent, exported record

- **(1)** The delivery row only; the console aggregates by class. This is reversible: keys can be added to the chain later and never removed.
- **(2) Ambitious:** the `queued → sending` seal also carries `language` and `language_marked`, so the export proves which language each delivery used (Title VI evidence). Cost: a national-origin proxy per delivery in a chain that is permanent, exported and cannot be shredded.

First (1), second (2). **Buildable now: (1).**

### Words to seat

The mark (F-2). Console labels are raw keys; if he wants sentences, they are his.

### Provisional numbers

None.

### The ledger row (ruling 175: its metadata is his), drafted

`| SC-P1.member-language | scope | A member's language on the record; the notice composes in it where a ratified template in that language exists, and says plainly when it is English instead (F-002, ruled 2026-07-20; the founder's word of 2026-10-01). The attribute's writers (the roster adapter; the member's own declaration) are not built | — |  | n/a | FORKS.md | RED |`

### Canon cells (his ratification)

- **`ARCHITECTURE.md:80-83`**, replacing "…open fork F-002 and this line is conditioned on its ruling (cures CF-5)" with:
  > "…console i18n is deferred; guidance reaches a member in their recorded language where a ratified template in that language exists, and in English, marked as English, where none does (F-002, ruled 2026-07-20)."
- **§5.6, after "Templates answer the Goal §4.7 questions"**, adding:
  > "A template release carries each ratified language's bodies beside English; a notice is composed for each member from the body in their recorded language when the release carries one, otherwise from English with his mark; the machine never translates."

### Disclosure

F-002's "enters the first migration" was not kept (Basis item 6). LA-1 cures it late.

---

## §8 The cut

- **Queue position.** Lane S (migration-bearing). After IF-2, which rewrites the drive in `send.py`, and after LK-2, which touches the approval and wire path. Before AR-1, so AR-1's mint for an added person calls `_words_for` and that person is told in their language. After SB-1, which shares `notice_read.py` and `CaseRoom.tsx`; SB-1 owns those files first and LA-1 rebases. MB-1 shares nothing but the `lang` rule named in §3.
- **LA-1W, the witness maker (not the builder).** Writes W1–W7 on the queue's tip, commits them red, and records stage 1 (`UndefinedTable` / `UndefinedColumn`, verbatim).
- **LA-1B, the builder, in four commits.**
  1. The migration. Then record each witness's stage-2 first red, measured.
  2. The instrument moves (§4).
  3. The product code.
  4. The CaseRoom change.
- **Doors.** One ordinary door (product, witnesses, each σ applied and read back). One bypass door on the anchors and the weakening entry (ruling 64). One design door on CaseRoom (ruling 147).
- **The hand.** The register entry, the ledger row (after his word on its metadata) and the forks batch.
- **Done, as evidence:**
  - `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_your_language_or_marked_english -v` ends `OK`;
  - the same command, one module at a time, for `test_notice_templates`, `test_notify_compose`, `test_send_worker`, `test_console_notices`, `test_console_instruction`, `test_notice_page`, `test_delivery_receipt_matrix`, `test_migrations`, `test_schema_immutability`, `test_access_matrix`, `test_tenant_coherence`, `test_rls_probe`, `test_memberships`, `test_living_loop`, the five `test_journey_*`, `test_capability_ledger`, `test_suite_integrity` and `test_archmap` (after `python3 tools/archmap.py` at integration), each ends `OK`;
  - `npm --prefix web test` is green;
  - the oracle's db-apply row is GREEN, with the new `named=` probe printed.

---

## §9 What I could not establish

1. **Seconds.** No module, shard wall time or container cost was measured (no measurement was allowed).
2. **W2's planner order** (index scan or sequence scan) is reasoned, not run.
3. **That `ADD COLUMN … DEFAULT 'en'` fires no statement-level UPDATE trigger on the INSERT-only store.** This is PostgreSQL's documented behaviour, not measured here.
4. **That `test_rls_probe` can seed `member_languages`.** Its docstring lifts triggers inside its own transaction; not run.
5. **What `prepare_living_campus` seeds beyond its first lines.** Only its head was read, so a clash with the fixture release is possible though none is visible.
6. **CaseRoom's other tests and the console design guards** were not read past the types.
7. **AC-14's twelve lanes and the pilot campus's languages:** NOT FOUND.
8. **SMS cost when a variant forces UCS-2:** modelled nowhere.
9. **Other English member-facing texts are out of LA-1's scope and not planned:** the ride-back ask, the STOP and HELP replies, the email opt-out line. They are named as residuals R-3 and F-4.
10. **The partition result holds only at `e1273607`.**

---

## Closure

- **Worktree.** My detached worktree `<S>/4811/wt` was removed with `git worktree remove --force`. `git worktree list | grep -c 4811` returned `0`, and `<S>/4811/` is empty.
- **Containers.** None started.
- **Written.** Nothing in any tree. This plan is returned as text only.
- **Clock.** The last reading was 07:26:19 IST, 2026-10-01 (machine clock, `date`).
