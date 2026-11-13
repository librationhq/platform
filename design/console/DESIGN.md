# DESIGN.md — the Libration Operator Console

**Status: LAW.** The founder locked the console design on 2026-08-11 —
*"Locked — build it"* — on
[`design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html`](variants/LOCK-CANDIDATE-the-quiet-cockpit.html)
(533 lines; every `L<n>` below cites it).

This file is the **extraction** of that artifact into buildable law. It is
written for a builder who has never opened the HTML: the token tables, the
component grammar, the layout spine, the states, and the DON'Ts are all here,
each traceable to the line it came from.

**The structure is the founder's and is SEALED.** Nothing here invents a
screen, a control, or a hierarchy the candidate does not draw. Where the
candidate is silent or self-contradictory, this file says **AMBIGUOUS**,
records my reading, and flags it for his eye — it never quietly decides.
Every AMBIGUOUS flag is also collected in §11 so he can rule on them as a set.

**What binds above this file:** `3_Engineering.md` (the constitution) and
`CONSOLE_VISION.md` (the human's six jobs, each mapped to a built API half).
This file governs *the surface only*. It cannot license a surface that
overstates what the spine did — §9's DON'Ts are the surface half of the
covenant, not decoration.

---

## 1 · THE FIVE LAWS (the physics of this console)

The candidate states its own physics in its header comment, L8–L22. These
five are the whole design; every rule later in this file is one of them made
specific.

| # | Law | Source |
|---|-----|--------|
| **L1** | **Darkness means all is well; illumination means deviation.** The resting console is a dark graphite field with almost nothing lit. Light is a *signal*, spent only where something deviates. | L12, L279 |
| **L2** | **Chroma is earned by state — never by decoration, never by taste.** Teal only for the sealed record; amber for attention; alarm-red only for truth-of-breakage. A surface with nothing wrong is monochrome. | L13–14, L323 |
| **L3** | **Interaction is carried by INK, not hue.** No colour means "clickable". The action fill is white ink (`--acc` *is* `--ink`); focus is an ink ring; the hold-to-sign progress is an ink ring. | L15, L28, L501, L512 |
| **L4** | **Elevation is light, never a border.** Cards lift by a top highlight + a deep soft shadow. Hairlines separate *within* a surface; they never draw a box around one. | L16, L34–35, L76–77 |
| **L5** | **Two voices, minimal words.** Switzer speaks every human word; JetBrains Mono speaks only what the machine produced. Always the fewest words that are still true. | L17–18, L527 |

**The covenant these serve** (`CONSOLE_VISION.md` L11–13): honest AI · a named
human always in the loop · proof that earns trust · care for the real person ·
the machine binds its own power.

---

## 2 · COLOUR TOKENS

**Dark is the primary theme** — the field the design was composed on. Light is
*derived* and runs **the same physics** (L20, L249). Light is not an
inversion: the field goes to hueless paper, cards go to white, and the action
ink flips to near-black — but "elevation is light" and "chroma is earned"
hold unchanged.

Every value below is **as used**, verbatim.

### 2.0 · The scoping contract

**Every token lives under `.console`, never `:root`.** The candidate uses
`:root` (L23) because it is a standalone artifact with one surface on the
page — the platform is not. `web/src/tokens.css` already owns `:root` with
the member surface's `--lb-*` palette, and two palettes on one root is a
collision that surfaces as a wrong colour in somebody else's screen. The
lineage does exactly this for exactly this reason: the demo's
`pulse-tokens.css` scopes everything under `.pulse` / `.drive` *"so the
palette cannot leak to any other root."*

**And the palette has exactly one home.** A colour literal anywhere in
`web/src/console/` other than `console-tokens.css` is a build failure
(§12) — a hex in a component is invisible to the contrast ledger, so it can
never be proven and never be re-themed.

### 2.1 · The field (the graphite instrument surface)

| Token | Dark | Light | Meaning | Cites |
|---|---|---|---|---|
| `--field` | `#0d0e10` | `#f1f2f4` | The page. The resting state of everything. | L24, L252 |
| `--raised` | `#17181b` | `#ffffff` | A card's base — the *bottom* of its gradient. | L24, L252 |
| `--raised-hi` | `#1b1c20` | `#ffffff` | A card's *top* — cards are a vertical gradient `raised-hi → raised`. | L24, L252, L76 |
| `--sunk` | `#08090b` | `#e5e7ea` | A well: recessed, for machine-authored text the human did not write. | L24, L252, L78 |

> In light the card gradient collapses (`raised-hi` = `raised` = `#ffffff`).
> That is deliberate: on paper, elevation is carried by the shadow alone
> (L262–263). Keep the gradient declaration — it is a no-op in light, and
> removing it would fork the two themes' component CSS.

### 2.2 · Ink (every word, and every interaction)

| Token | Dark | Light | Speaks | Cites |
|---|---|---|---|---|
| `--ink` | `#e8eaed` | `#1b1d20` | Primary text; headings; numbers that matter. | L27, L255 |
| `--ink-soft` | `#a9b3c9` | `#3a4459` | Secondary prose — the rest of the brief, quoted drafts, entry bodies. | L27, L255 |
| `--ink-muted` | `#8792ab` | `#46536e` | Captions, meta, attributions, key labels. 5.69:1 dark on `--raised` — the tightest *ink* pair, though not the tightest in the ledger (§2.5). | L27, L255 |
| `--acc` | `#e8eaed` | `#1b1d20` | The action fill's base. **Note it equals `--ink`** — this is L3 made literal: the accent is not a hue, it is the ink. | L28, L256 |
| `--acc-hi` | `#ffffff` | `#26282c` | The action fill's gradient top. | L28, L256 |
| `--on-acc` | `#101214` | `#ffffff` | The label *on* an action fill. | L28, L256 |
| `--on-acc-soft` | `rgba(16,18,20,.72)` | `rgba(255,255,255,.75)` | **NEW — cures a proven defect. See §11-A1.** The secondary line inside an action fill (`signs R. Okafor · reason required · sealed`). | derived from L71, L208, L268 |
| `--acc-line` | `rgba(232,234,237,.22)` | `rgba(27,29,32,.24)` | The underline beneath the sentence that names what needs a human. | L29, L257 |
| `--acc-wash` | `#1d1f24` | `#e7e9ec` | An active/selected wash. *Declared but unused in the candidate — see §11-A5.* | L29, L257 |

### 2.3 · The earned chroma (L2 — a register may only speak when its state is true)

| Register | Token | Dark | Light | May speak ONLY for | Cites |
|---|---|---|---|---|---|
| **Seal** (teal) | `--seal` | `#46b99a` | `#0f6f5c` | the sealed record's own fill (the export button) | L30, L258 |
| | `--seal-text` | `#5fcbad` | `#0f6f5c` | seal chips, chain-verified values, the one earned tick | L30, L258 |
| | `--seal-wash` | `#0c1b18` | `#e4f4ec` | a seal-register background | L30, L258 |
| | `--seal-line` | `rgba(70,185,154,.3)` | `rgba(15,111,92,.3)` | a seal-register hairline | L30, L258 |
| **Warn** (amber) | `--warn-text` | `#e2ab55` | `#7d590f` | *attention earned by state* — critical kickers, held marks, the correction label, presumption | L32, L260 |
| | `--warn-wash` | `#1d1610` | `#f5ecdd` | the critical band behind a case that needs a decision | L32, L260 |
| | `--warn-line` | `rgba(221,160,74,.3)` | `rgba(125,89,15,.32)` | the critical band's edge | L32, L260 |
| **Alarm** (red) | `--alarm-text` | `#ec8580` | `#b3362e` | **truth-of-breakage ONLY** — the chain broke, tamper shows | L33, L261 |
| | `--alarm-wash` | `#211112` | `#f8e9e7` | the breakage panel | L33, L261 |
| **Struct** (grey-blue) | `--struct-text` | `#909bb4` | `#4a5670` | machine-structural labels — panel headings, provenance lines | L31, L259 |
| | `--struct-wash` | `#14161a` | `#eaecee` | a structural band (the act row under a case; a correction body) | L31, L259 |

> **Alarm is never urgency theatre** (L360). The candidate's own storm screen
> ships the breakage panel with *nothing to say* — that is the specification,
> not a placeholder. A console that renders alarm red on a busy-but-working
> night is in violation of L2.

> **Note (minor drift, recorded not corrected):** `--warn-line`'s RGB triple
> `(221,160,74)` = `#dda04a`, which is **not** `--warn-text` (`#e2ab55`),
> while `--seal-line` and `--acc-line` *are* exactly their register's colour.
> Kept as-drawn. Flagged §11-A6.

### 2.3b · The six tokens these tables did not name

The tables above were extracted from the candidate's **token block** (L23–L39).
Six tokens in the shipped sheet come from somewhere else — three lifted out of
`.sealbtn` (L206–208 / L267–268) and three out of `.sandbox` (L49–55 / L266),
component rules the token block never hoisted. Two of the six carry a cure
rather than a drawing (`--sandbox-warn`, §11-A2; `--on-seal-soft`'s light
half, §11-A9). Until now they existed in the CSS and in no law, which is how a
token gets re-invented by the next builder — or deleted by one who cannot find
what it is for.

| Token | Dark | Light | What it is | Cites |
|---|---|---|---|---|
| `--seal-deep` | `#46b99a` | `#0d5f4f` | The export fill's gradient **bottom** stop. | L206–208, L267 |
| `--on-seal` | `#04140f` | `#ffffff` | The label *on* the export fill. | L208, L267 |
| `--on-seal-soft` | `rgba(4,20,15,.72)` | `rgba(255,255,255,.85)` | The export fill's **caption** — the seal register's twin of `.fill small`. **The light half cures a proven defect: §11-A9.** | L208, L268 |
| `--sandbox-field` | `#000000` | `#1b1d20` | The non-production strip's ground. | L49, L266 |
| `--sandbox-ink` | `#a9b3c9` | `#ede9e0` | Its sentence. | L49, L266 |
| `--sandbox-warn` | `#e2ab55` | `#e2ab55` | The word **SANDBOX** itself. **Theme-independent by cure, not by drawing: §11-A2** — the light theme re-darkened the strip and left the amber light, so the non-production marker fell to 2.66:1. Pinned to the dark amber, which reads **8.20:1** on the light strip and **10.19:1** on the dark one. | L51, L266, §11-A2 |

> **AMBIGUOUS §11-A12 — the dark export gradient is flat.** The candidate
> draws the export fill as `#5fcbad → #46b99a` in dark (i.e.
> `--seal-text → --seal`) and `#0f6f5c → #0d5f4f` in light (`--seal →
> --seal-deep`). The sheet models both as `--seal → --seal-deep`, which is
> exact in light and **collapses the dark gradient to one colour**. Recorded,
> not corrected — naming the dark top stop is a choice about his drawing.

### 2.4 · Hairlines and lift (L4)

| Token | Dark | Light | Use | Cites |
|---|---|---|---|---|
| `--hair` | `rgba(235,237,240,.09)` | `rgba(23,25,28,.1)` | a real division (under the safety line; the whisper rule) | L25, L253 |
| `--hair2` | `rgba(235,237,240,.055)` | `rgba(23,25,28,.06)` | a *list* division — between rows that belong together | L25, L253 |
| `--hair-strong` | `rgba(235,237,240,.18)` | `rgba(23,25,28,.2)` | the `.quiet` button edge; an input edge; the phone bezel | L26, L253 |
| `--top-hi` | `rgba(255,255,255,.055)` | `rgba(255,255,255,.55)` | the 1px inset top highlight that *is* the lift | L26, L254 |
| `--sh1` | `0 1px 0 var(--top-hi) inset, 0 18px 44px -28px rgba(0,0,0,.85)` | `0 1px 2px rgba(20,22,25,.06), 0 2px 8px rgba(20,22,25,.05)` | a card | L34, L262 |
| `--sh2` | `0 1px 0 var(--top-hi) inset, 0 26px 70px -34px rgba(0,0,0,.9)` | `0 4px 14px rgba(20,22,25,.09), 0 10px 34px rgba(20,22,25,.08)` | the page surface / a phone | L35, L263 |

**Hairlines are never the sole carrier of meaning.** Measured: `--hair-strong`
against `--raised` is **1.66:1** dark / **1.53:1** light — far under the 3:1
WCAG non-text floor. That is *lawful* here only because every control it
bounds also carries `--ink-soft` text at ≥8:1 (`.quiet`, L74–75), so the text
identifies the control and the hairline is decoration. **A control whose only
affordance is a hairline is a violation** — it would be invisible to a
low-vision operator.

### 2.5 · The machine-proven contrast ledger

The candidate claims *"every text pair inside the proven set"* (L11). I did
not take the claim — I computed it (WCAG 2.x sRGB relative luminance, the same
math the sister repo's `pulse-brand-check.mjs` uses).

**The ledger declares 34 pairs per theme — 68 assertions.** Run against the
candidate's **original** values, **64 of 68** hold, and **every failure is in
light** (dark 34/34, light 30/34):

| Failing pair, on the originals | Measured | Cured as |
|---|---|---|
| `--on-acc-soft` on `--acc` (light) | **1.08:1** | §11-A1 |
| `--on-acc-soft` on `--acc-hi` (light) | **1.20:1** | §11-A1 |
| `--sandbox-warn` on `--sandbox-field` (light) | **2.66:1** | §11-A2 |
| `--on-seal-soft` on `--seal` (light) | **4.18:1** | §11-A9 |

**The first audit measured 32 pairs per theme and found three of the four**
(61/64; light 29/32) — because the ledger it measured had no pair for the
export button's caption at all. That fourth is A9, and A1's own argument had
already leaned on it as *evidence*: see §11-A1.

Tightest pair in the cured palette: **`--on-seal-soft` on `--seal`, 4.64:1
dark** — the founder's own drawn caption ink, kept as-drawn because it clears,
and pinned to that exact value by the witness (§12). Tightest pair that no
cure created: **`--alarm-text` on `--alarm-wash`, 5.11:1 light.** *(An earlier
draft of this section named `--ink-muted` on `--raised` at 5.69:1 dark; that
is the tightest pair among the inks, not in the ledger.)*

The ledger is **declared as data inside the token sheet**, in the sister
repo's proven directive form, so the guard reads the law rather than a copy
of it:

```
   @contrast-dark  <fg-token> on <bg-token> >= 4.5   -- why it is load-bearing
   @contrast-light <fg-token> on <bg-token> >= 4.5   -- why it is load-bearing
```

**Silence is never a pass.** The witness fails if the ledger is empty, if a
theme redeclares tokens but has no pairs, if a light pair is not mirrored in
dark — **or if either theme stops declaring exactly 34 pairs**, because a
deleted pair takes its floor with it quietly and the numbers above would go
on being quoted. (`packages/spine/tests/test_console_design.py`.)

---

## 3 · TYPE

### 3.1 · The two voices (L5)

| Token | Value | Speaks | Cites |
|---|---|---|---|
| `--ui` | `'Switzer', system-ui, -apple-system, 'Segoe UI', sans-serif` | **every human word** — briefs, headings, labels, button faces, prose | L36 |
| `--mono` | `'JetBrains Mono', ui-monospace, SFMono-Regular, 'SF Mono', monospace` | **only what the machine produced** — IDs, timestamps, seals, spend figures, phone numbers, state literals | L37 |

**The rule that decides which:** ask *who authored this string.* A human wrote
"Tell Cadwell Commons" → Switzer. The machine minted `e-99f2`, `19:42`,
`$41.63 / $200`, `gateway_accepted`, `555-0199` → Mono. A number a human
*chose* (the cap of 150) is Switzer; a number the machine *counted* (143
people) is Switzer too — it is prose about people, not a machine artefact.
Mono is for machine *identity*, not for arithmetic. Cites: L46–47, L302, L352,
L372, L428, L275.

> **The third voice.** `CONSOLE_VISION.md` L99–107 names *three* voices — the
> calm institutional voice, the urgent-but-never-panicked safety voice, and
> the honest-machine voice. The candidate resolves this **without a third
> font**: the three voices are carried by *register and placement*, and only
> two typefaces exist (L17, and the sister repo's guard likewise approves a
> closed 3-family list). See §4.

### 3.2 · The ladder (closed set)

The candidate uses **20 distinct font sizes; 19 of them are product.** They
are recorded here as a **closed ladder** — a builder may use a rung, never a
new value. The one exclusion, named rather than rounded away: **`22px`**,
used once, at L60 on `.screenhead h2` — the per-screen title of the
six-screen presentation page, which §7.6 lists as artifact scaffolding that
must not be built.

| Rung | Size / line-height | Where it speaks | Cites |
|---|---|---|---|
| `--fs-brief` | 21px / 1.62 | the calm brief — the largest thing on a quiet night | L89 |
| `--fs-count` | 19px / — | the audience number in the act panel | L169 |
| `--fs-act` | 18px / 1.4 | the act's title; the storm brief | L96, L116 |
| `--fs-case` | 17px / 1.35 | a case title in the room | L126 |
| `--fs-brief-m` | 16.5px / 1.55 | the mobile brief | L220 |
| `--fs-body` | 16px / 1.6 | body default; the bolded term inside `.terms` | L44, L99 |
| `--fs-entry-l` | 15.5px / 1.4 | a ledger entry's headline | L193 |
| `--fs-entry` | 15px / — | the action fill's face; draft wells; case-room entries; the ask-well | L69, L97, L157, L109, L225 |
| `--fs-btn-m` | 14.5px / — | the mobile action fill | L227 |
| `--fs-link` | 14px / 1.2 | ghost buttons; the safety line; door links; the export fill | L72, L53, L105, L207 |
| `--fs-note` | 13.5px / — | the grave-act body and its input; a correction's body | L178, L180, L197 |
| `--fs-meta` | 13px / 1.7 | **the mono meta voice**; `.quiet`; key/value rows; refs; audience lines; fates | L46, L75, L135, L140, L168, L201 |
| `--fs-caption` | 12.5px / 1.6 | the sandbox strip; the breakage note; the weight-note; the honesty panel; `who` lines | L50, L145, L101, L172, L194 |
| `--fs-fine` | 12px / — | the export note; a ref's *why*; mobile door links | L209, L143, L229 |
| `--fs-mast` | 11.5px / — | the masthead meta; mobile terms | L87, L226 |
| `--fs-kicker` | 11px / 1.6 | **the kicker voice**; rail + panel headings; ledger times; case meta | L47, L133, L166, L192, L127 |
| `--fs-chip` | 10.5px / — | the fill button's second line; the ledger's verify chip | L71, L189 |
| `--fs-seal` | 10px / 1.8 | **the seal chip**; provenance lines; correction labels; the export button's second line | L79, L159, L199, L208 |
| `--fs-seal-m` | 9px / — | the mobile seal chip | L471, L484 |

**Weights: a closed set of three.** `500` (mono meta, quiet labels, `.ghost`),
`600` (every heading, every button face, `.terms b`, `.needs`), `700` (the
fate marks `✓ ◦ ✕` only). Cites: L46–47, L60, L69, L91, L204.

**Letter-spacing: a closed set of five.** `.06em` (every uppercase mono
label — the default), `.08em` (the correction label), `.14em` (the mobile
screen label), `.2em` (a screen number), `.34em` (**the wordmark only**).
Cites: L46, L199, L218, L59, L86.

**Uppercase is mono-only.** `text-transform:uppercase` appears exclusively on
`--mono` classes (L46, L47, L133, L160, L166, L200, L219, L239). **A human
sentence is never uppercased** — shouting is not a register this console has.

> **AMBIGUOUS §11-A3 — the ±0.5px clusters.** Seven pairs sit half a pixel
> apart (16.5/16, 15.5/15, 14.5/14, 13.5/13, 12.5/12, 11.5/11, 10.5/10). At
> these sizes that difference is below perceptual threshold and reads as
> incidental rather than intentional. My reading: they are drawing artefacts
> and the ladder wants collapsing to 12 rungs. **I did not collapse them** —
> that is a judgment on his drawing. Recorded as-drawn; his call.

---

## 4 · THE THREE VOICES — where each speaks

Not three fonts (§3.1). Three *registers*, each with a fixed vocabulary of
tokens, and a rule about who may raise their voice.

### Voice 1 · The calm institutional voice
**Owns the brief.** Switzer, `--fs-brief`, `--ink` for the sentence that names
what needs a human and `--ink-soft` for everything already handled (L89–92).
It **narrates in whole sentences** and never lists when it can say. It is the
console's default and largest voice — *on a quiet night it is the entire
product* (L280).

Its signature move: `.needs` — the clause naming what needs the human is
**600 weight with a `--acc-line` underline** (L91). Ink, not colour. On the
storm screen the same clause takes a `--warn-line` underline instead (L117) —
the register rises, the voice does not.

### Voice 2 · The urgent-but-never-panicked safety voice
**Owns the critical band and the safety strip.** It earns `--warn-text` and
`--warn-wash` and *nothing more* — it never takes alarm-red, and it never
takes size (a critical kicker is 11px, L47/L125). **Urgency is carried by
band, position, and word order — never by scale.**

Its permanent fixture is the safety line (L275): `Emergency now?` with `911`
and Campus Safety in **mono**, and the sentence that refuses a false promise —
*"This console routes notices — it never rescues."* This is the surface half
of `§5.1a`; it stands above everything, always, on every route.

### Voice 3 · The honest-machine voice
**Owns provenance, meta, and refusal.** Mono, uppercase, `--fs-kicker` or
`--fs-seal`, `--struct-text` when structural and `--warn-text` when it is
admitting a limit. It says `presumed`, `no human has confirmed it`,
`gateway_accepted is the most this room will claim — never "read"`,
`contents withheld by law`, `a claim until you act`. Cites: L293, L382, L400,
L447.

**The design problem `CONSOLE_VISION.md` L104–106 names, and how the candidate
solves it:** the three coexist because they are *separated by surface*, not by
volume. The calm voice owns the open field. The safety voice owns bands and
the top strip. The machine voice owns the *underside* of things — the line
beneath an entry, the chip beneath a record, the caption beneath a button.
**No two voices ever compete for the same block.** That is the rule; a screen
where the machine voice sits inline mid-sentence with the human voice is in
violation.

---

## 5 · COMPONENT GRAMMAR

### 5.1 · Atoms

| Atom | Spec | Cites |
|---|---|---|
| `.fill` — **the act** | `linear-gradient(--acc-hi, --acc)`, `--on-acc` text, **no border**, `--r-md`, 600/15px, padding `13px 22px`, inset top highlight + `0 2px 6px -2px rgba(0,0,0,.4)` | L68–70 |
| `.fill small` — **the accountability line** | block, 500/10.5px, `--on-acc-soft`, `margin-top:3px`. **Every `.fill` that sends carries one, and it names the signer.** | L71, §11-A1 |
| `.ghost` — **the gentle alternative** | no background, no border, `--ink-soft`, underline at `4px` offset, 500/14px | L72–73 |
| `.quiet` — **a lateral move** | transparent, `1px solid --hair-strong`, `--ink-soft`, `--r-md`, 500/13px | L74–75 |
| `.card` — **a raised thing** | `linear-gradient(--raised-hi, --raised)`, `--r-lg`, `--sh1`, **NO border** | L76–77 |
| `.well` — **a recessed thing** | `--sunk`, `--r-md`. Holds text the operator did **not** write. | L78 |
| `.sealchip` — **the record's mark** | `--seal-text`, 500/10px mono, uppercase, `.06em`, `⛓ ` prefix via `::before` | L79–80 |
| `.meta` / `.kicker` | mono, uppercase, `.06em`; 13px/1.7 and 11px/1.6 | L46–47 |

**The gravest button and the gentlest never wear the same clothes**
(`CONSOLE_VISION.md` L23–24). Measured in the candidate: `.fill` is a filled
white-ink slab that *holds*; `.ghost` is an underlined word with no box at
all; `.quiet` is a hairline outline. Three visibly different weights for
three different gravities.

### 5.2 · The action row (`.actrow`, L100)

`.fill` + `.ghost` + a **weight-note** — 12.5px `--ink-muted`, max 240px,
carrying the human consequence in bold ink: **"143 phones will ring. The hold
is the weight."** (L306).

**LAW: every send act states its human consequence in the action row, in
people, beside the button.** Not a count in a table — a sentence about phones
ringing. This is the single most important sentence on the calm screen and it
is not optional.

### 5.3 · The act card (`.theact`, L94–99)

Order is fixed: **kicker → title → draft well → terms → action row.**

- **kicker** (`--warn-text`): the state and its cost —
  `Awaiting signature · urgent · overrides quiet hours, recorded` (L295).
  When an act overrides a policy, **the kicker says so and says it is
  recorded.**
- **title**: 600/18px, an imperative in plain words — `Tell Cadwell Commons`.
- **draft well**: `.well.draftwell`, `--ink-soft`, in **typographic quotes**
  — the machine's proposed words, visibly not yet the operator's (L297–299).
- **terms** (L98–99, L300–302): a flex row of the send's whole truth —
  audience count **bold in `--ink`** with its cap, channel order, expiry, and
  a mono meta tail carrying the machine's own state:
  `epoch fresh · 2 stops honored · sent = gateway_accepted`.

**LAW: the terms row is never abbreviated.** Count, cap, channels, expiry, and
the delivery ceiling all appear before the button. The operator signs a
*specific set of people* (`CONSOLE_VISION.md` L59–61) and the surface must
show the set's size and its basis.

### 5.4 · The case card (`.case`, L121–131)

`.band` (title + kicker + mono elapsed) over `.caseact` (audience + `.fill` +
`.quiet` "Open the case-room").

**`.case.critical`** adds `--warn-wash` behind the band and a `--warn-line`
under it (L124). **That is the entire visual difference between a critical
case and a routine one** — a wash and a hairline. No size change, no icon,
no red. A routine case's kicker drops to `--struct-text` (L339).

### 5.5 · The rail (`.rail`, L132–146) — the console's standing truth

Three cards, in this order, and the order is meaning:

1. **This seat** (L348–353) — `.kv` rows: `Keeper` (the named human),
   `Sends` (open/frozen), `Model breaker` (open/closed), `AI spend` (mono,
   spent/ceiling), `Chain` (verified + time). **A `.kv .v.seal` renders
   `--seal-text` only when the value is the *good* state** (L139) — teal is
   earned by the state being true, never by the row existing.
2. **What did not go** (L354–357) — `.ref` rows, each a mark + a count in
   `--warn-text` and a `--ink-muted` *reason*: suppressed / refused / held.
   **LAW: no refusal is ever a bare number.** `◦ 2 suppressed` must carry
   *"they texted STOP — honored ahead of the roster"*. Every mark has a
   because.
3. **Truth of breakage** (L358–360) — the alarm register's only home, and it
   sits there saying it has nothing to say.

**AMBIGUOUS §11-A4:** the rail appears only on the storm screen (L347). Calm
(Screen 1) has no rail — its equivalents are the `.whisper` door links and one
seal chip (L309–312). My reading: the rail **materializes with the storm** and
is not merely hidden on calm; the calm screen's whisper row is the resting
form of the same information. His call.

### 5.6 · The case-room (Screen 3, L369–416)

`.cr-grid` = `1.5fr 1fr` (evidence | act), stacking under 920px (L154–155).

**The evidence entry (`.entry`, L157–164) — the console's most load-bearing
component.** Two lines: `.said` (the claim, 15px) and `.prov` (mono, 10px,
uppercase, `--struct-text` — *provenance and tier*).

Three variants, and the differences are **law, not style**:

| Variant | Renders | Says | Cites |
|---|---|---|---|
| *(confirmed)* | plain `--ink` | `confirmed · three agreeing reports · sealed e-99f2 ⛓` | L377–380 |
| `.presumed` | `.said` **italic**, `--ink-soft`, **dotted** bottom border; `.prov b` in `--warn-text` | `**presumed** · model inference from maintenance records · **no human has confirmed it**` | L161–163, L381–382 |
| `.withheld` | `.said` in `--ink-soft` | **TWO SURFACES, TWO WITHHOLDINGS — and this row carried only the first until A44 measured the gap.** **(a) DRAWN, for the INCIDENT-EVIDENCE list:** *"Reporter identities withheld from this seat."* + **why**: `you act on the incident, not the person · the sealed record binds for everyone`. The drawn entry sits in the drawn case-room's `.entries` column, whose siblings are reports (*"Odor near the second-floor stairwell; two staff corroborate"*), so what is held back there is **the people who REPORTED**. **That list is not built** — the incident `confirmed` tier is `spine.reports.verification_tier`, outside the card-scoped read's grant — so these words render nowhere today. **(b) BUILT, and what the DELIVERY LADDER renders:** *"Recipient identities are withheld from this seat"* + **why**: `you act on the audience, not the person`. That panel's rungs are (channel, state) → count, so what is held back is **the people the notice was SENT TO**, and `notice_read.py`'s `_DELIVERIES` proves it — the SQL selects no recipient ref, no endpoint, no page token, and groups to a count. **The noun differs because the withholding differs; the drawn sentence would be factually WRONG in the built slot.** The day the evidence read reaches this card the panel carries BOTH, and whether (a) returns verbatim then is §11-A44's flag F-A. | (a) L164, L383–384 · (b) `A44-RAT 2026-08-16` (§11-A44, row 1) |

**LAW — presumed ≠ confirmed, on the surface.** A presumed claim *leans* (it
is italic), it is *underlined dotted* (an unfinished line), and its provenance
carries the word **presumed** in amber plus an explicit sentence that no human
has confirmed it. Three independent signals. **A model inference rendered in
the confirmed style is the gravest surface defect this console can have** —
it is `CONSOLE_VISION.md` L47–49's "a tier is provenance, never a verdict"
broken at the last inch.

**LAW — a withheld thing says it is withheld, and why.** Never an absence,
never a blank. The ledger equivalent (L444–447) shows *that a case exists*,
its time, and its seal — and states `contents withheld by law`.

**The act panel** (L389–397): the same draft-well → `.audline` → `.fill`
sequence as §5.3, plus `.capbar` — a 5px `--sunk` track with an `--ink` fill
showing audience-against-cap (L170–171, L394). Ink, not colour, for a
proportion.

**The delivery-honesty panel** (L399–403) is a **required fixture** of any
surface that sends. Its content is law, not copy: `gateway_accepted` is the
ceiling claim, never "read"; a quiet-hours override is recorded *with the
class that earned it*; endpoints that said STOP stay honored unless a lawful
carve-out overrides, *and that override is recorded too*.

> This is not aspiration — the schema already enforces it. `spine.delivery_projections`
> carries a `delivery_honesty_ceiling` CHECK forbidding `confirmed_read`
> except on `in_app`/`push`/`voice`
> (`db/migrations/0006_approvals_and_projections.sql:124`). **The surface law
> and the storage law already agree; the console must not be the layer that
> breaks the chain.**

**The grave acts (`.grave`, L174–180, L404–413)** — `<details>` folded shut,
below everything, behind a hairline. Each opens to a **required reason input**
and a `.quiet` (never `.fill`) commit. Their summaries state the law in the
label:
- `▸ End this notice early — **a recorded act, never an erasure**` → *"The page will say ENDED by name and reason; the original stays sealed."*
- `▸ Issue a correction — **an event beside the original, never over it**` → *"The correction reaches the same audience through the same machinery."*

**LAW: gravity folds down and slows down.** The gravest acts are *lower on the
page, folded, slower to open, and require typed reasons* — the inverse of the
usual "primary action top-right".

### 5.7 · The ledger (Screen 4, L419–453) — the sealed-record read surface

Single column, `max-width:760px`, centred (L184). **Time is the spine**:
`.lentry` is a `74px | 1fr` grid with a right-aligned **mono** timestamp
(L190–192).

Every entry: headline → `.who` (**act of *name*** — always attributed) →
optional body → **`.sealchip` carrying the event id and its sealed time**
(`e-99b1 · sealed 18:22:40`).

**LAW — THE HEADLINE IS HIS SENTENCE WHERE HE GAVE ONE, AND THE MACHINE'S
TERM WHERE HE HAS NOT (R8, 2026-08-12).** The wire serves
`spine.events.literal`; `web/src/console/lexicon.ts` is the ONE home that
turns a wire word into a human one, and every sentence in it is his, carrying
either the line of the locked candidate it was drawn on — `Case opened`
(L426), `Notice ended` (L430), `Correction issued` (L438) — or the sitting
that ratified it: `Notice drafted`, `Notice signed`, `Audience assessed`,
`Notice withdrawn`, `A human says they reached them`, `Shown a better door`
(`A35-RAT 2026-08-14`). **The VOICE moves with the answer**: a mapped headline
is Switzer (`.lentry h4`'s own rule is `var(--ui)`), an unmapped one keeps
`.mono`, because a machine term set in the human face reads as something a
person wrote. Nine of 82 words are answered; the other 73 render raw and stand
on §11-A35 — the newest being C5-7's `quarantine.readmitted` (0102), which
reaches this very slot the moment a re-admitted report's card is opened. The map is machine-held TOTAL over every registry a console
surface reads (§12).

- **A correction** (L437–443) renders `.correction` on `--struct-wash` with a
  `--warn-text` label `corrects e-9987`, the old text **struck through** in
  `--ink-muted`, then `→` and the new text. **The original is never removed.**
  The chip states it *"reached the same audience through the same machinery"*.
- **Fates** (L432–435) — one row per outcome, each a bold mark + a count + the
  reason: `✓ 138` in `--seal-text` labelled **"gateway_accepted — the ceiling
  claim"**; `◦ 2` in `--warn-text` suppressed *at mint*, endpoints that said
  STOP; `✕ 1` in `--ink-soft` release refused, stale epoch, **re-approved,
  re-sent**. Note the refusal mark is *ink*, not alarm — a refusal that worked
  is the system behaving, not breaking (L204).
- **The export** (L448–452) is the **only** `.fill` in the system that is not
  ink: `.sealbtn` is a teal gradient (L206–208). It is the one place chroma
  earns a *fill*, because the act is the record proving itself. Its caption:
  *"a file a skeptic verifies offline — no database, no trust in us"*, beside
  a note that the export carries the chain, the Merkle root, and the anchor
  receipt.

**LAW: the ledger's header states the chain's condition** —
`chain verified 19:42 · 41 entries · 0 breaks` (L424). Entry count and break
count are **both** shown; "verified" without "0 breaks" is a soft claim.

### 5.8 · The freeze switch — **specified only by its motion and its readout**

The candidate specifies the freeze switch **twice, and draws it zero times**:

1. **Its motion** (L504–507): a **cover** that lifts over 180ms, then a
   **throw face** requiring a further **3000ms press** with an ink ring
   rendered *in the alarm register* — *"the only place alarm ever animates"*.
2. **Its readout** (L350): the rail's `This seat` card, row `Sends: open`, in
   `--seal-text` when open.

Everything else — where the switch lives, what its face says, how lifting is
distinguished from throwing, whether it takes the reason before or after the
hold — **is not drawn.**

**AMBIGUOUS §11-A7. This is the largest gap in the artifact and it is the
gravest control in the product** (`CONSOLE_VISION.md` L74–84). My reading,
for his ruling, built strictly from what *is* specified:

- It lives at the **bottom of the case-room's grave stack** (§5.6's law:
  gravity folds down), or on its own surface reachable from the rail's
  `Sends` row.
- The **cover** is a `.card` face carrying the consequence in the
  weight-note's voice — *"Every send stops. The ones already held stop too."*
- Under the cover, the **throw face** is the one `.fill` rendered in the alarm
  register, with a **required reason input** above it (the schema refuses an
  unnamed actor or empty reason — `packages/spine/notify/freeze.py:58–60`).
- The `.fill small` reads `signs <name> · reason required · recorded as an
  episode`.
- **Lifting a freeze is the same ceremony as throwing one** — it is a new
  episode, never an erasure (`freeze.py:26–27`).

**What the design must make unmissable** (`CONSOLE_VISION.md` L81–84): the
switch records *what* and *when* — the named human and the reason are the
design's job to demand. The spine now demands them too (migration 0083); the
surface must not offer a path that the schema will refuse.

**I DID NOT BUILD THE FREEZE SWITCH UNTIL HE RULED, AND THEN I BUILT ONLY
WHAT IS ABOVE.** The founder blessed this reading at R2 (2026-08-12): *"A7
BLESSED — §5.8's READING IS THE DRAWING."* Every bullet above is now built
(§10 carries the route and the component). What the motion does NOT specify
was flagged rather than invented — the cover's own affordance wording, both
button labels, and the LIFT's entire face are **§11-A32**; the throw's
duration is **§11-A33** (his ruling's prose says 900ms and this drawing says
3000ms — the drawing was built); and what the act SEALS is **§11-A34**.

### 5.9 · The ask-well (`.askwell`, L107–112, L313–316)

A `--sunk` input + an ink `.go` button, **at the bottom of the calm screen**,
placeholder: `Ask, or act — "who's unreached?" · "hold everything routine"`.

The law is in the founder's own caption (L280): **"asking is free; acting
signs your name."** The ask-well may answer freely; anything that *acts* must
raise the act into a `.fill` with a hold, a name, and a reason. **A natural-
language act must never commit from inside the input.**

---

## 6 · THE SPINE (layout)

| Rule | Value | Cites |
|---|---|---|
| Page max width | **1040px**, `padding:0 24px` | L63 |
| The reading column (calm brief, act card, ask-well) | **640px**, centred | L85, L88, L107 |
| The act card | max **600px** | L94 |
| The storm brief | max **720px** | L116 |
| The ledger column | max **760px**, centred | L184 |
| Storm room | `1fr 288px` (content | rail), collapses to `1fr` at **920px** | L119–120 |
| Case-room | `1.5fr 1fr`, collapses to `1fr` at **920px** | L154–155 |
| A card's body padding | `14px 16px` (rail) · `16px 18px` (panel) · `20px 22px` (act) | L132, L165, L94 |
| Calm page padding | `64px 32px 56px` | L83 |
| Storm / case-room / ledger padding | `36px 32px 48px` | L115, L149, L183 |
| Radii | `--r-sm:7px` · `--r-md:11px` · `--r-lg:14px` · `--r-xl:20px` | L39 |

**Radius means scale, and the mapping is fixed:** `--r-sm` inputs inside a
folded act; `--r-md` buttons, wells, washes; `--r-lg` cards; `--r-xl` the page
surface. Cites L179, L69/L78, L77, L65.

**Spacing.** The candidate's px values cluster on a **2px grid with a
6/10/14/16/18 core** (`14px` is by far the most used — 22 occurrences; then
`16px`, `12px`, `10px`). Section gaps are `36px`/`44px`/`48px`; the whisper
row sits `48px` below the act (L103).

> **AMBIGUOUS §11-A3b:** the candidate does not use a named spacing scale
> (unlike its lineage, which has `--pl-s1..s6`). My reading is that a 6-rung
> scale `4 · 6 · 10 · 14 · 18 · 24` plus section rungs `36 · 48` covers ~90%
> of as-used values, but **collapsing his spacing is a structural edit** and I
> did not make it. Phase 1 ships the values as-drawn.

**The masthead** (L84–87, L282–285): wordmark left (`600/15px`, **`.34em`
tracking** — the wordmark's tracking is unique and reserved), and a mono meta
right carrying **campus · time · the named seat**: `Meridian Ridge · Tue
20:04 · desk R. Okafor`. **The operator's name is on screen at all times.**

**Two permanent strips above everything** (L274–275): the black `.sandbox`
non-production strip, and the `.safety` line. Both are structural — they
belong to the shell, not to any page.

**Both exist in `web/src` as of phase 1b, and the one that arrived last is the
one whose contrast this file cured.** `router.tsx:51, 66` renders
`<SafetyLine />` from the root route (and again on the stranded route) — that
is the safety line, structural exactly as this section requires. **The sandbox strip is rendered by ConsoleShell (phase 1b) per the candidate's L49-55 with the A2-cured tokens — before 1b it existed nowhere in `web/src`, a gap said plainly here because the strip's own word is what A2 keeps legible.** Its three tokens are declared and
proven (§2.3b), the word `SANDBOX` is the string §11-A2 was cured to keep
legible, and `ConsoleShell.tsx` is what puts it on the screen — with
`ConsoleShell.test.tsx` holding both its wording verbatim and the `<b>` that
A2 keeps amber. The non-production marker **was** a build item and is a done
one; the cure was in place before the strip, so the strip could not arrive
carrying the defect. **Two flags came with it, neither decided: the strips
render in the opposite order to the candidate's (§11-A16), and the line the
console shows is the member surface's wording, not the console's own drawn
sentence (§11-A19).**

---

## 7 · STATES

### 7.1 · Empty — **the product's best state**
The calm screen *is* the empty state (L279–280): one paragraph, one seal, at
most one act. **There is no "no data" illustration and no zero-state card.**
Nothing to do is expressed as a *sentence in the calm voice*, and the correct
rendering of a perfect night is a nearly dark page. Never invent filler to
occupy the space.

### 7.2 · Loading — **materialize, never spin**
The candidate specifies no spinner anywhere. The transition into structure is
the *materialize* (L496–499): cases fade-rise 12px over **260ms**, staggered
**40ms**, **the brief re-flows first so the narration never jumps**, and
nothing slides in from off-screen.

> **AMBIGUOUS §11-A5b:** a first-paint state (before any data) is not drawn.
> My reading: render the shell (strips, masthead, brief slot) immediately and
> materialize content when it lands — never a full-page spinner, never a
> skeleton that mimics content that may not exist. ~~His call if he wants
> something explicit.~~ **RULED 2026-08-29 (the 4AM council): the reading
> above IS the ruling — loading-is-nothing stands, on his own §7.2. §11-A5b
> is CLOSED.** *(His ruling; recorded by the build as his scribe.)*

### 7.3 · Refusal — **a fact with a reason, never a silent drop**
Refusals have a permanent home (§5.5's rail card) and a permanent grammar:
**mark + count + reason**. The ledger renders the same fate rows inline
(§5.7). `CONSOLE_VISION.md` L86–95 is the law: a hold is a fact with a release
moment; a suppression names its reason; **an unreached person is a task for a
named human, never a dashboard number nobody works.**

**Alarm-red is reserved for breakage** — a refusal is *not* breakage. `✕ 1
release refused` renders in `--ink-soft` (L204).

### 7.4 · Sealed — **the one earned flourish**
A new seal **ticks once**: scale `1 → 1.06 → 1` over **320ms** in seal-teal
(L519–522) — *"the record's only flourish, earned each time."* After a
successful hold-to-sign, **the button itself becomes the sealed entry** — the
act visibly becomes record (L501–502).

### 7.5 · Motion (Screen 6, L489–523) — complete and binding

| Rule | Value | Cites |
|---|---|---|
| **The one easing** | `cubic-bezier(.22,.61,.36,1)` — settling, never springing. **No bounce exists in this product.** | L38, L493–495 |
| Calm ⇄ storm | 260ms fade-rise 12px, 40ms stagger, opacity + translateY **only** | L496–499 |
| **Hold to sign** | ink ring fills over **900ms**; early release drains at **2×** (450ms); completion commits, then the button becomes the sealed entry; ring **2px ink** | L500–503 |
| Freeze | cover lifts **180ms**; throw face holds **3000ms**; ring in the alarm register — the only animated alarm | L504–507 |
| Theme crossfade | **200ms** on background-color, color, border-color, box-shadow — *"the world dims, never repaints"* | L508–510 |
| Focus | **ink ring 2px, offset 2px, on every interactive element** | L511–514 |
| Keyboard | `/` focuses the ask-well from anywhere; **sign requires pointer-hold or Space-hold — no accidental Enter** | L512–514 |
| **Reduced motion** | crossfades become cuts; materialize is instant; **the sign-hold keeps its full duration — "it is safety, not decoration"** — with a static progress arc | L515–518 |
| Seal tick | 320ms, scale 1→1.06→1 | L519–522 |

**The reduced-motion rule is a safety law, not an accessibility courtesy.**
The 900ms hold and the 3000ms freeze throw are *deliberation time*. They
survive `prefers-reduced-motion` intact.

**LAW — the exemption is written in the selector, never in a comment.** A
blanket `prefers-reduced-motion` override (`.console * { animation-duration:
1ms !important }`) reaches `--dur-hold-sign` and `--dur-freeze-throw` and
deletes them, whatever the paragraph above it says; the first cut of the token
sheet stated this law and then broke it three lines later. The rule the sheet
now carries:

- an element that spends a **safety duration** marks itself
  **`data-safety-motion`**;
- **every** duration-cutting selector inside a `prefers-reduced-motion` block
  excludes that marker — the element *and its own* `::before` / `::after`,
  because the hold ring is a pseudo-element;
- nothing inside such a block may redeclare a `--dur-*` token;
- the two durations keep their drawn values, and the witness pins both
  (§12).

**Who this protects, exactly:** the operator whose vestibular disorder set
`prefers-reduced-motion`. Cutting the hold to 1ms for them turns a signature
that must be *deliberate* into one that lands on a twitch, and turns the
freeze — the gravest control in the product — into a control with no
deliberation at all. Reduced motion removes *decoration*; it may not remove
*ceremony*. The marker itself is flagged §11-A10.

### 7.6 · What is artifact scaffolding, not product

These classes exist only to present six screens on one page and **must not be
built**: `.screenhead` (L58–61), `.frame` (L63), `.mobilewrap` / `.phone` /
`.notch` / `.plabel` (L212–219), `footer.colo` (L245–247), `.mo-grid` / `.mo`
(L236–243). `.surface` (L64–65) is the page container and **does** carry into
the product as the app frame.

---

## 8 · MOBILE (Screen 5, L456–486)

**The same two faces, one hand.** Calm is a paragraph + one act. Storm leads
with the case, band first.

Fixed rules: **the sign act stays full-width and heavy** (`.pcard .fill`
`width:100%`, 14.5px, `padding:14px 16px` — L227); nothing shrinks below
legibility; the brief drops to 16.5px and its `.rest` to 14px (L220–222); the
seal chip drops to 9px but **never disappears** (L471). The card body padding
tightens to `14px 15px` (L223).

**LAW: mobile removes structure, never honesty.** The count, the signer's
name, and the seal chip survive at every width. The mobile storm card still
carries `signs R. Okafor · critical override recorded` (L480).

---

## 9 · THE DON'Ts (each one embodied by the candidate)

1. **No decorative chrome.** No borders around cards (L4/L76–77), no icon
   set, no illustrations, no gradients that are not the two functional ones
   (card lift; action fill).
2. **No unearned chroma.** A hue may appear only when its state is true (L2).
   Teal for the sealed record; amber for attention; **alarm only for
   breakage**. No brand colour, no category colours, no chart palette.
3. **No hue for interaction.** Buttons, links, focus and progress are all ink
   (L3). If a thing is clickable, its *weight* says so.
4. **No soft claims — presumed is never confirmed.** §5.6's three signals are
   mandatory. Prepared guidance is **never** shown as delivered; a targeted
   reach is **never** "everyone notified"; the sealed record **never** claims
   a delivery was read. `gateway_accepted` is the ceiling (L400).
5. **No bare numbers.** Every count carries its basis or its reason — an
   audience carries its cap, a refusal carries its why, a fate carries its
   label (§5.5, §5.7).
6. **No silent anything.** No silent drop, no silent edit, no silent
   expiry. Corrections stand *beside* originals (L439); ending a notice says
   ENDED by name and reason and the original stays sealed (L406).
7. **No urgency theatre.** No red for busy, no size jumps for importance, no
   badges, no counts that blink. Critical earns a wash and a hairline (L124).
8. **No uppercase human speech.** Uppercase belongs to the mono machine voice
   alone (§3.2).
9. **No commit without ceremony.** Every send requires a **hold** (900ms), a
   **name**, and — for grave acts — a **typed reason**. No Enter-to-send, no
   one-click send, no undo-instead-of-confirm (L513, L396, L407).
10. **No spinner, no bounce, no slide-in.** Content materializes in place with
    the one easing (L494, L498).
11. **No anonymous gravity.** The operator's name is in the masthead, in the
    button's second line, and in every ledger entry's `who`. A screen where an
    act could be taken without a name on it is in violation.

---

## 10 · SURFACE ↔ SPINE MAP (what each screen reads)

Written so the build plan's routes are traceable to a screen. **Built** = the
API half exists today; **owed** = a read path this console needs and the API
does not yet expose.

| Screen | Needs | Status |
|---|---|---|
| Calm brief, storm cases | the operator queue | **BUILT** — `GET /api/console/queue` → `packages/spine/console/queue.py::read_queue` (`app.py:342`) |
| Case-room entries + provenance | one card's evidence | **BUILT** — `GET /api/console/cards/{card_id}/evidence` (`app.py:359`) |
| Rail `This seat` → `Sends` | `spine.send_policy` + `spine.tenant_send_freeze` | **BUILT** — `GET /api/console/send-posture` → `packages/spine/console/posture.py::read_send_posture` (`api/console_api.py:57`, mounted `app.py:48`), and **rendered live** by the rail since phase 1b |
| Rail `This seat` → `Model breaker` | `spine.provider_health` | **owed** — reader exists (`understand/health_store.py`), no route |
| Rail `This seat` → `AI spend` | the model-spend ceiling (migration 0080) | **owed** |
| Rail `This seat` → `Chain` | `spine.chain_state` / `spine.checkpoints` | **half owed** — the CONDITION is now read (`console/ledger.py::ChainCondition`: entries, breaks, first break, and the layers it did and did not check), but only card-scoped and only on the ledger's own header. **No seat-scoped route feeds this rail row, so the rail still refuses it** — a `Chain: verified` filled from a card's walk would be a claim about the campus made from one card |
| The act card / terms row | `spine.notices` + `spine.approvals` (owner · approval · expiry) | **BUILT (phase 2b — the READ half)** — `GET /api/console/cards/{card_id}/notices` → `packages/spine/console/notice_read.py::read_notices` (`api/console_api.py`), rendered by `web/src/console/CaseRoom.tsx`'s triad. **The APPROVE half of the act card is now BUILT** (see `Hold to sign` below) and the read carries `recipient_count` for it; the SEND `.fill` (dispatch) and the grave acts are still owed |
| Rail `What did not go`; ledger fates | `spine.delivery_projections` (0007's `endpoint_suppressions` is DECLARED DEAD — ruling 5, migration 0090; one store for one law) | **half BUILT (phase 2b)** — the per-channel delivery ladder is read and classed presumed-vs-confirmed (`notice_read.py`, aggregated so no recipient identity rides out), and the FATES render in the case-room's delivery panel (§5.6, `CaseRoom.tsx`). Still owed: the RAIL's `What did not go` is SEAT-scoped, not this card-scoped read; the LEDGER-screen fates + correction body are §5.7's L432-443 block, whose correction body waits on the payload-disclosure ruling (§11-A22); `spine.channel_suppressions` itself is not read here — the `◦ suppressed` fate is the delivery row's own `endpoint_suppressed` state |
| **The last inch** — the unreached-person-as-task (§7.3, CONSOLE_VISION job 6; §11-A26's follow-up list) | `spine.restore_reach_tasks` (0007 + 0091) + `spine.notices` for context | **BUILT (read) — safety fork #2** — `GET /api/console/escalations` → `packages/spine/console/escalation_read.py::read_escalations` (`api/console_api.py`), rendered by `web/src/console/Escalations.tsx`. The OPEN restore-reach tasks a named human must work, HIGH-NEED first: who is unreached (`member_ref`), on which notice, why (`unreached_timeout` vs `endpoint_suppressed`), the founder's page mark, when it opened, and the notice's own context (owner · urgency · whether it is a harm correction · state). **NOT a pretended NOC** (§8.4) — it surfaces the mark `notify/restore_reach.py` set (`high_need = true`; no pager exists in the repo), landing LOUDLY on the seat. High-need earns AMBER, never alarm (§2.3/§7.3: attention, not truth-of-breakage — nothing broke, a person was not reached). **It NAMES the person** — the first console read to, the §11-A26 departure the founder ruled built this arc. **It and the export (C2-3) are the two console reads behind auth: `Depends(require_operator)`, ruled 2026-08-12 (R3 — *"gate that one read now; the named-person surface stays on this seat"*).** No session → the acting-plane guard's flat 401, which names nobody; the surface admits it in amber (a signed-in seat is needed to see the last inch) and NEVER shows the calm "no one unreached". Every aggregate read on this router stays open per the declared T0 posture. The read also carries `task_id`, which is the only thing the act below needed from it: a row cannot be acted on if the surface cannot name it. **The "work it" act is BUILT — see the row beneath this one** |
| **Close the last inch** — the resolve act (§7.3's *"a task for a named human"*, the other end of it) | `spine.restore_reach_tasks` (0007 + 0091 + **0095**) | **BUILT — R4a, ruled 2026-08-12** (*"the RESOLVE act behind require_operator — named human closes the last inch, reasoned, sealed — the withdraw precedent"*) — `POST /api/console/escalations/{task_id}/resolve` behind `Depends(require_operator)` (`api/console_api.py::console_resolve_escalation` → `notify/restore_reach.py::resolve_restore_reach_task`), rendered by `Escalations.tsx`'s `ResolveAct` on each queue row. **THE CEREMONY IS THE APPROVE CEREMONY, reused rather than restated**: the typed reason well, §5.2's action row, the `.fill small` naming the human, §7.5's **900ms** ink ring marked `data-safety-motion`, Space-hold or pointer-hold and never Enter, an early release committing nothing. **THE RESOLVER IS THE SESSION'S** (`operator.handle`), never the body's — `ResolveIn` is `extra="forbid"`. Until this route, `resolved_at` was a column nothing in `packages/` had ever written and the queue could only fill. **IT RECORDS A CLAIM, NOT A RECEIPT** — no wire proves a knock on a door, so the sealed word (`restore_reach.resolved`, minted in 0095 beside 0094's `restore_reach.opened`) says the TASK is closed and the weight-note says *"your claim to have reached them — never a delivery the wire proved"* (§5.6a, DON'T 4). The row's three resolution columns move together or not at all (0095's `restore_reach_resolved_together`), and the seal stages in the SAME transaction as the CAS, so there is no closed task with no record of the walk. Refusals: flat 401 naming nobody · 422 on a smuggled resolver or a blank reason · **409 on a second close, naming the OPERATOR who already walked it and never the person** · flat 404 for a task this seat cannot see. Residual: §5.2's consequence is stated as *one person off the queue* rather than a count (§11-A31) |
| The ledger | `spine.events` (INSERT-only chain) | **BUILT** — `GET /api/console/cards/{card_id}/ledger` → `packages/spine/console/ledger.py::read_ledger` (`api/console_api.py`), rendered by `web/src/console/Ledger.tsx` |
| Export sealed proof | `packages/spine/proof/export.py::export_card` | **BUILT, AND BEHIND THE SEAT SINCE C2-3 (2026-08-13)** — `GET /api/console/cards/{card_id}/export` carries `Depends(require_operator)` (its payloads name people; §11-A21), round-tripped through `proof/verify.py::verify_export` in `test_console_ledger.py`. The button is still an `<a download>` and takes no name — asking is free — but it renders only for a signed-in seat, because an anchor is a NAVIGATION: no code on this surface sees the 401, so it can say nothing about it, and the browser is left to show a bare error or to save the refusal as a file named `libration-proof-<card>.json`. **Two measured limits ride with it: it serves the tenant's WHOLE genesis-rooted chain (export.py's own inherited residual), and a campus with more than one card and one checkpoint gets a bundle that fails COVERAGE rather than one that verifies** |
| Hold to sign | `record_approval`; the §5.6 triad | **BUILT — the covenant-central act** — `POST /api/console/notices/{notice_id}/approve` behind `Depends(require_operator)` (`api/console_api.py::console_approve_notice`), rendered by `CaseRoom.tsx`'s `SignPanel`: §5.3's act-card order, §5.2's action row with the consequence **in people**, the typed reason, the `.fill small` naming the signer, and §7.5's **900ms** ink ring marked `data-safety-motion`. **THE APPROVER IS THE SESSION'S**, never the body's — `approver_ref = operator.handle`, so the sealed `notice.approved` names a human the system WITNESSED. This closes the last major trust-the-arg boundary in the acting plane (the C1 door's F1). The count beside the button is the `recipient_count` of the snapshot the approval BINDS (one derivation, `compose.NEWEST_SNAPSHOT`) — **shown == bound**. Residual: §5.3's terms row cannot state cap or channel order (§11-A28), and the `.capbar` is therefore not built |
| **Freeze switch** — the gravest control in the product | `spine.tenant_send_freeze` + `spine.send_freeze_episodes` (0067 + 0083 + **0093**), via `packages/spine/notify/freeze.py::set_freeze` | **BUILT — R2, ruled 2026-08-12** (*"A7 BLESSED — §5.8's READING IS THE DRAWING … hold-to-throw + typed reason → sealed send_freeze_episodes row → the standing strip flips FROZEN with owner/reason/time; unfreeze is the same ceremony reversed"*) — `POST /api/console/send-posture/freeze` and `…/freeze/lift` behind `Depends(require_operator)` (`api/console_api.py::console_throw_freeze` / `console_lift_freeze`), rendered by `ConsoleShell.tsx`'s `FreezeSwitch` at the foot of the rail's `This seat` card — §5.8's *"own surface reachable from the rail's `Sends` row"*. **THE MOTION IS THE DRAWN ONE**: the cover (`--dur-freeze-cover`, 180ms) then the throw face — the one `.fill` in the **alarm register** with the required reason above it, §7.5's **3000ms** ring marked `data-safety-motion`, Space-hold or pointer-hold and never Enter, an early release committing nothing — and the `.fill small` reads §5.8's own line verbatim. **THE THROWER IS THE SESSION'S** (`operator.handle`), never the body's — `FreezeIn` is `extra="forbid"`. The act's answer IS `read_send_posture`, so the strip above it flips from the server's own reading. Refusals: flat 401 naming nobody · 422 on a smuggled actor, a blank reason, or one 0083 would refuse (>512 or control characters) · **409 on a second throw, naming the OPERATOR who already stopped the campus and their reason** · 409 on a lift with nothing frozen, naming nobody. Residuals: the face's undrawn words + the lift's whole shape (§11-A32), the **900ms-vs-3000ms conflict between R2's prose and the drawing** (§11-A33), and the freeze's record being an episode and no `spine.events` word (§11-A34) |
| **Operator sign-in** — the console's front door (`SignIn`, §6's masthead seat) | `spine.operators` (0092) + **`spine.operators.oidc_subject` (0099)**, via `packages/spine/api/session.py` | **BUILT, AND IT NOW HAS TWO DOORS ONTO ONE CORRIDOR — ARC-η, founder ruling C3-1c (2026-08-13)** — `POST /api/console/session/login` (the T0 sandbox password, bcrypt in the directory) and the T1 crossing `GET /api/console/session/oidc/start` → `…/oidc/callback` (OIDC authorization-code against the campus IdP, `api/oidc.py`). **THE IdP REPLACES THE PASSWORD CHECK AND NOTHING ELSE**: both doors end on the identical `mint_token` + `SESSION_COOKIE`, and every acting route behind `Depends(require_operator)` is untouched — the session token carries the spine's own `operator_id`, never an IdP subject, so the directory is still re-read on every request. **THE DIRECTORY DECIDES:** a validated subject is looked up in `oidc_subject` and an identity with no row gets the flat 401 and provisions NOTHING (a seat is an institutional act; 0099 seeds none). **THE POSTURE IS THE ENVIRONMENT AND IT IS HONEST BOTH WAYS** — unconfigured (this whole tree today), the sandbox password stands and the crossing's routes answer 503 *"no identity provider is configured"*; configured, the password refuses **410** naming the crossing, and `ConsoleShell.tsx` renders that sentence verbatim with a link to the crossing instead of the retired form. Witnessed end-to-end against a loopback fake issuer in `test_session_oidc.py` (36 tests: the real code exchange, RS256 against a published JWKS, and one flat refusal for tampered · expired · wrong-nonce · wrong-aud · foreign-azp · wrong-iss · `alg:none` · HMAC-confusion · **an HS header over a valid RS256 signature that isolates the alg-pin** · unknown-kid · no-seat · disabled-seat · mismatched-state · **non-ASCII state (no 500)** · no-flow-cookie; plus **two interleaved flows proving the fake cannot cross tokens**, and the **`SPINE_OIDC_REQUIRED` latch** that fails a lost-secret deployment CLOSED instead of back to the published password). Residual: the face of the crossing (its words, whether it earns a button before the retired door is tried) and every registration fact are **§11-A41** |
| End / correct | `notify/lifecycle.py`, `notify/correction.py` | **owed** (phase 3) |

**PHASE 2 STOPPED AT ONE OF THE TWO SEALED-RECORD SURFACES, AND THE TABLE
NOW SAYS SO.** Three rows above read "owed (phase 2)"; phase 2 built the
ledger and the export and stopped there, at the boundary between the RECORD
(§5.7 — events, the chain, the export) and the DELIVERY (§5.6 — a notice's
triad, its per-person per-channel rungs, the confession linkage). Two rows
therefore had to be re-marked **phase 2b** rather than left claiming a phase
that has closed without them: **the notice/case read** (`spine.notices` +
`spine.approvals` + `spine.delivery_projections`, and with it §5.6's
presumed-vs-confirmed evidence entry and the case-room surface). Rewriting
"phase 2" to "phase 2b" is the only honest edit available — the alternative
is a map that says a thing is coming in a phase that is over.

**PHASE 2B BUILT THE NOTICE/CASE READ, AND THE TABLE SAYS SO — WITH ITS
RESIDUAL NAMED.** `console/notice_read.py` + `GET …/notices` + `CaseRoom.tsx`
now carry §5.6's case-room read: each notice's triad (owner · the NAMED
approver + reason + time · expiry), its per-channel delivery ladder classed
presumed-vs-confirmed (`gateway_accepted` is the ceiling and never a read;
`confirmed_read` is the one rung that is, and the 0006 CHECK guarantees it
only on first-party channels), the withheld variant (recipient identities
aggregated out — 0015's reason), and the confession linkage
(`correction_event_id`). **What 2b did NOT build, said plainly rather than
left to a reader:** the §5.6 evidence entry's `confirmed` tier ("three
agreeing reports") needs `spine.reports.verification_tier`, which lives
behind the reduced-role queue view and outside this card-scoped read's grant
— a MEASURED refusal, so this surface renders the delivery honestly and never
claims that incident tier (§11-A25); the LEDGER-screen fates + correction
body (§5.7 L432-443) stay deferred because the correction body needs the
payload-disclosure ruling (§11-A22); the rail's seat-scoped `What did not go`
needs a seat-scoped delivery read, not this card-scoped one; and the
quiet-hours override detail (`delivery_projections.deferred_until` + the
notice's `urgency`/`safety_adjacent`) is read-but-unrendered — a 2c
refinement, not a gap in the honesty floor.

**THE RAIL DRAWS FIVE ROWS AND THIS MAP CARRIES FOUR — the missing one is
not an omission.** §5.5 draws `Keeper`, `Sends`, `Model breaker`, `AI spend`,
`Chain`; the rows above are `Sends`, `Model breaker`, `AI spend`, `Chain`.
**`Keeper` has no row here and will never get one:** the named human comes
from the session layer §6 puts in phase 2, not from a spine read — the same
wall the masthead's seat meets (§11-A14). So the arithmetic the built shell
works to is: **one row rendered** (`Sends`, BUILT above), **three owed in this
map** (`Model breaker`, `AI spend`, `Chain`), and **four refused on the
surface** — the three owed plus `Keeper`. Two lists that differ by exactly
that one row, said here rather than left for a reader to reconcile.

**SAFETY FORK #2 BUILT THE LAST INCH (read), AND THE TABLE SAYS SO.** The
founder ruled that the ascent's safety forks close as a hard precondition
before any realness; #2 is THE REAL PAGE PATH. The gravest escalation was a
mark no one received — `notify/restore_reach.py` opens a task and sets
`high_need = true`, and nothing surfaced it to the named human. This arc is
the coming-to-look-at: `escalation_read.py` + `GET …/escalations` +
`Escalations.tsx` render the OPEN restore-reach tasks on the seat,
high-need LOUDLY in amber. **What it is NOT, said plainly: a pretended NOC.**
Canon §8.4 is *"honest visibility, never a pretended NOC"*, so the "page"
the escalation law names (ARCHITECTURE.md:803-807) is not a faked pager — it
is the mark, already written, made undeniable. **The READ still takes no
ACT — but the surface now does, and this sentence used to say otherwise.**
Working a task (resolve → `resolved_at`) is a named human's deed behind
`require_operator`, and it landed exactly on the withdraw route's precedent
it was predicted on: R4a, ruled 2026-08-12, the row above. `read_escalations`
is unchanged in kind — it surfaces and never resolves — and carries only the
`task_id` the act needs to name a row. **And it is the first console read to
NAME a person**
(`member_ref`), because a last-inch task cannot be an aggregate the way the
case-room's deliveries are (0015/§11-A26) — a human cannot walk the last
inch without knowing WHO. That person-data-on-the-seat was §11-A26's flag,
and the founder closed it on 2026-08-12 (R3): the surface **stays here**, and
the read now sits behind `require_operator` — the one gated read on the
console. The amber-not-alarm reading is §2.3/§7.3, honored as law, and it
carries the refusal too: no witnessed seat is an amber admission, never the
calm best-state.

---

## 11 · THE AMBIGUOUS REGISTER — flagged for the founder

Collected so he can rule on them as a set. **Nothing below was decided.**

| # | The ambiguity | My reading | Why I did not decide |
|---|---|---|---|
| **A1** | `.fill small` (L71) hardcodes `rgba(16,18,20,.72)`. In **light** theme the fill face is dark (`--acc:#1b1d20`) with white text — so this caption computes to **1.08:1 / 1.20:1: invisible.** | An oversight, not intent. **Cured in the token sheet** as `--on-acc-soft` (the lineage's own `--pl-on-acc-soft` name), per-theme, now pinned by the witness. | It changes a drawn value. But the string it hides is *"signs R. Okafor · reason required · sealed"* — losing the signer's name is a soul failure, so I cured it and flagged it rather than shipping a known-invisible accountability line. **Please confirm.** |
| **A1 · CORRECTION** | **The argument printed above was wrong, and the way it was wrong matters more than the conclusion.** It read: *"its sibling `.sealbtn small` (L208) has the identical shape and IS cured at L268, which is the evidence this was an oversight."* The sibling's cure is **itself under AA** — `rgba(255,255,255,.75)` on the export gradient's top stop `#0f6f5c` is **4.18:1** (§11-A9). **The audit found two defects of three and used the third as proof of the first.** | The conclusion survives on its own legs: the light value is invisible, and an invisible accountability line is a soul failure whether or not a sibling was cured. The *evidence* does not survive and is withdrawn. | Recorded rather than quietly rewritten: an audit that cites an unchecked pair as proof is the failure mode the ledger exists to end, and hiding the instance would repeat it. The pair is now IN the ledger, both themes, so the citation can never again be made without being measured. |
| **A2** | `.sandbox b` (L51) uses `--warn-text`. The light override (L266) keeps the strip **dark** (`#1b1d20`) but does not re-light the amber → `#7d590f` on `#1b1d20` = **2.66:1**, under AA. The word failing is **"SANDBOX"** — the non-production marker. | The `.sandbox` strip is an **inverted surface in both themes**, so its inks must be theme-independent. Pinned to the dark-theme amber `#e2ab55`, which reads **8.20:1** on the light strip (`#1b1d20`) and 10.19:1 on the dark one (`#000000`). *(A first draft of this row quoted 10.15 against the light strip — the dark strip's number, measured against the wrong background and repeated twice.)* | Same reason as A1: a cure to a proven, measured failure on a safety-bearing string. **Please confirm.** |
| **A3** | 19 font sizes, seven of them ±0.5px apart. | Drawing artefacts; the ladder wants collapsing to ~12 rungs. | Collapsing type is a judgment on his drawing. **Recorded as-drawn.** |
| **A3b** | No named spacing scale (its lineage has `--pl-s1..s6`). | A 6-rung scale `4·6·10·14·18·24` + `36·48` covers ~90% of as-used values. | Same — structural. Ships as-drawn. |
| **A4** | The rail exists only on storm (L347); calm has the `.whisper` row instead (L309–312). | The rail **materializes with the storm**; the whisper row is the same information at rest. | Could equally be "the rail is always there and calm just isn't shown with it." |
| **A5** | `--acc-wash` (L29/L257) is declared and **never used**. | Reserved for an active/selected state the candidate never had to draw. | Kept in the token sheet, marked reserved. Deleting a founder token is not mine. |
| **A5b** | No first-paint / loading state is drawn (only the calm⇄storm materialize). | Shell paints immediately; content materializes; **never** a full-page spinner or a content-mimicking skeleton. | ~~He may want something explicit.~~ **CLOSED — RULED 2026-08-29 (the 4AM council): LOADING IS NOTHING STANDS, on his own §7.2.** The reading in this row IS the ruling; no explicit first-paint state is drawn, and DON'T 10's no-spinner law is unqualified. *(His ruling; recorded here by the build as his scribe, 2026-08-29.)* |
| **A6** | `--warn-line` is `rgba(221,160,74,…)` = `#dda04a`, **not** `--warn-text` `#e2ab55` — while `--seal-line`/`--acc-line` *are* exact. | Incidental drift. | Non-text hairline; harmless; not mine to normalize. |
| **A7** | **THE FREEZE SWITCH IS NEVER DRAWN.** It is specified only by its motion (L504–507) and its readout (L350). | §5.8 records the reading I would build from what *is* specified. | **BLESSED AND BUILT — A7 IS CLOSED.** It was the gravest control in the product (`CONSOLE_VISION.md` L74–84) and the one screen where "the weight must be most felt", and it blocked phase 3 until **the founder ruled on 2026-08-12 (R2): *"A7 BLESSED — §5.8's READING IS THE DRAWING … Anything the motion under-specifies lands as a §11 flag, never my invention."*** §5.8's five bullets are built as written (§10 carries the route, the component and the refusals). What the motion still does not specify did NOT become a face by default: it is **A32** (the undrawn words), **A33** (the duration his prose and his drawing disagree on) and **A34** (what the act seals) — three new rows below, and each is open. |
| **A8** | The ask-well accepts *acts* ("hold everything routine", L314) but the candidate never draws what an act typed into it looks like. | It must raise into a normal `.fill` act with hold + name + reason (§5.9) — it can never commit from the input. | The confirm surface is undrawn. |
| **A9** | **THE THIRD CONTRAST DEFECT, and the one the audit walked past.** `.sealbtn small` (L208) is the export button's caption. Its light half (L268) is `rgba(255,255,255,.75)` on the gradient's **top** stop `#0f6f5c` = **4.18:1** — under AA. It was in no ledger, and **no token expressed it at all**, so a builder had to hardcode the literal that §12's guard then rejects: the system could not say the export button's caption. | Minted as `--on-seal-soft`, per-theme. **Dark is the founder's own value as-drawn** (`rgba(4,20,15,.72)` — 4.64:1 on both stops, it clears, so it stands). **Light is raised to `.85`** — the alpha that clears BOTH stops (4.88:1 / 5.99:1); `.80` was the bare minimum and left 0.02 of margin. Both pairs, both themes, are now in the ledger (§2.5). | Same class as A1 and A2 — a measured failure on a string that names what the record is (*"a file a skeptic verifies offline"*). Raising the alpha is the smallest change that clears; **the dark value I did not touch**, because it passes and it is his. **Please confirm the light alpha.** |
| **A10** | **The reduced-motion exemption needs a hook, and the candidate draws none.** §7.5's law — the sign-hold and the freeze throw keep their duration — cannot be expressed by a blanket override, and the two components that carry it (the hold ring, the freeze throw face) are NOW BOTH BUILT (hold-to-sign; R2 closed A7). | An attribute, **`data-safety-motion`**, excluded from every duration-cutting selector in the block. A marker on the *behaviour* invents no component name and survives whatever those two components end up being called. | It is a new authoring contract on a sealed surface: from here on a builder must remember to mark. The alternative — naming `.holdring` / `.freezethrow` now — would invent two component names both now built under his rulings (hold-to-sign; R2). **His call on the hook; the law itself is his own words (L515–518).** |
| **A11** | `.kv .v.warn` exists in the token sheet and **not in the candidate**, which draws only `.kv .v.seal` (L139). | An invented complement, and probably a right one: the rail's `Sends` row is teal when open, and the row has an amber state to be in when it is not — §5.5's law is that teal is earned by the value being the *good* state, which implies a not-good one. | It is a component rule I added, not one he drew. Cheap either way: delete it and the rail loses an amber it may need; keep it and a builder may reach for amber where the state does not earn it. **His eye.** **Phase 1b gave it a live consumer:** the rail's `Sends` row renders `.v.warn` on a frozen switch and again on a read that failed, so the amber is now earned by a state the wire reports — deleting the rule would take the clothes off a state already on screen. |
| **A12** | The export fill's **dark** gradient. The candidate draws `#5fcbad → #46b99a` in dark (`--seal-text → --seal`) and `#0f6f5c → #0d5f4f` in light (`--seal → --seal-deep`); the sheet models both as `--seal → --seal-deep`, which is exact in light and leaves **dark flat**. | Incidental — one gradient expressed by two different token pairs across themes, resolved to one pair. | It drops a colour he drew. Naming `--seal-text` as the dark top stop would fix it in one line; that is a change to his gradient. **Recorded as-shipped.** |
| **A13** | **THE RAIL'S `Thrown by` AND `Reason` ROWS ARE SERVED BY THE WIRE AND DRAWN BY NOBODY.** `posture.py` returns the attribution out of the INSERT-only episode log (migration 0083) and §7.3 / DON'T 5 say no state on this rail is ever bare — but the candidate draws a single `Sends` value (L350) and no rows beneath it. Phase 1b renders two. | An invented complement, and probably a right one — **the A11 precedent, one layer up**: a freeze in force that does not name the human who threw it and the reason they gave is precisely the bare state DON'T 5 forbids, and `notify/freeze.py` refuses a throw that carries neither, so the fact always exists to be shown. Each row is gated on its own value, so a missing one is absent rather than blank (DON'T 6). | Two rows I added to his rail, not two he drew. He may want them folded into the `Sends` value, given to a `What did not go`-shaped card, or held for a freeze face that does not exist yet (A7). **His eye.** **· NOTE APPENDED 2026-08-21 (the re-door's freeze F6), the ratified text above untouched:** ~~"a freeze face that does not exist yet"~~ is RETIRED — the freeze face was built at R2 and §11-A7 is closed (`console_api.py::console_throw_freeze` + `/lift`, `ConsoleShell.tsx`'s throw face). The third option this row offered has since become available, so the choice it puts to him is now between three live homes rather than two live and one hypothetical. Nothing else in the row changes; the rows are still the ones this hand added. |
| **A14** | **THE SEAT HAS NO SESSION-LESS FORM.** §6's masthead meta carries `campus · time · the named seat` and the candidate draws exactly one such string (L284). It draws **no placeholder variant**, and T0 has no session layer to ask instead — `console_api.py` states the house posture in its own words: "§6 puts SSO in Phase 2, so there is no session layer to authenticate against." | Render his drawn string as a named `DEMO_SEAT` fixture rather than invent a placeholder or blank the slot. DON'T 11 is that no screen may allow an act to be taken without a name on it, the SANDBOX strip above says on every console screen that every person and place is fictional, and `ReportPage.tsx` meets the same wall on the member surface with a named `DEV_MEMBER`. | **The masthead takes a fixture while the rail refuses one, and that line is mine, not his:** a masthead label is an identity claim about the room, a rail row is a readout of machine state. He may want an explicit session-less string instead. Phase 2's session layer replaces the fixture either way. |
| **A15** | **A 640px MASTHEAD OVER A 1040px ROOM.** `.mast` is drawn only on the calm screen (L282) and capped at the calm reading column's width (L85). The shell also carries the rail, whose room is the 1040px page — so the masthead sits centred and narrow above a wider composition. | Recorded as-drawn, seam and all. The other reading is that the 640px cap belongs to the calm **screen** and the masthead spans the frame. | Widening his masthead is a judgment on his drawing (A3's class), and the seam resolves the day the calm and storm screens land — A4 may take the rail off calm entirely, which would make the cap right as drawn. **His call.** |
| **A16** | **THE TWO STRIPS RENDER IN THE OPPOSITE ORDER.** The candidate draws `.sandbox` above `.safety` (L274 then L275). The built shell shows the safety line first, because that line belongs to the root route's own `<header>` and the console is a child of it. | Kept as inherited. The property that buys it — every matched route carries the line **by construction**, including routes that do not exist yet — is the one `router.tsx`'s own comment says was bought at the cost of a proven door, after a "structural" fix that was not. Order is a preference; the line's reach is a floor. | Restoring his order means either a console-local second line (two lines in different words, which §6 says must not happen) or moving the sandbox strip into the root, where it would ride every member page too. **His call.** |
| **A17** | **THE CONSOLE'S OWN `.safety` RULES ARE DECLARED AND UNUSED.** The token sheet carries `.console .safety`, its `b`, and its mono numbers — while §6 blesses `router.tsx`'s existing `<SafetyLine />` as this section's line, and that component renders with the member surface's classes. | Kept, unused, on the `--acc-wash` precedent (A5): they are his drawn rules for the day the line moves inside the console's scope. | Deleting a founder rule is not mine, and *using* them means building the second line §6 says must not exist. **Recorded.** |
| **A18** | **`.frame`'s `padding:0 24px` GUTTER WAS DISCARDED WITH ITS CLASS.** §7.6 lists `.frame` (L63) as artifact scaffolding that must not be built and keeps `.surface`; §6's page rule (max-width 1040px) moved onto `.surface`, and the gutter did not move with it. | Harmless as-built: `.surface`'s own 32px inner padding is wider than the discarded 24px, so no content reaches the edge, and below 1040px the field simply stops being visible beside the frame. | It drops a value he drew, in a class §7.6 says must not be built — which is exactly the kind of quiet loss this register exists to make loud. **Recorded, not decided.** |
| **A19** | **TWO CONSEQUENCES OF INHERITING THE MEMBER SHELL, both measured on the built page.** **(i)** The line on the console reads *"This page never waits on AI for an emergency"* — the member surface's wording. The console's own drawn sentence, *"This console routes notices — **it never rescues**"* (L275), is on **no screen in the product**. **(ii)** `web/src/tokens.css` declares one dark `:root` and no `prefers-color-scheme` at all, while `console-tokens.css` carries a full light theme (L171): **on a machine set to light, the console renders light with a dark member-palette safety band across the top of it.** | (i) One standing line beats two competing ones (§6), so the member's words stand and his sentence waits for the day the line is the console's own (A17's day). (ii) Recorded, not patched: theming the member sheet is the member surface's work, not this phase's, and scoping a console override onto `.safety-line` would restyle a component this phase does not own. | Both are the price of the structural inheritance §6 blessed, and both are visible to him in one look at `/console` on a light machine. **His ruling — the second especially: it is the first place the two design systems touch, and the answer decides whether the console theme leads the app or is scoped inside it.** |
| **A20** | **THE LEDGER'S HEADLINE IS A MACHINE LITERAL, AND HE DREW A SENTENCE.** §5.7's entries lead with human prose — *"Case opened — gas odor, Halvorsen Hall"* (L426), *"Notice ended — steam outage, Wexler"* (L430). The wire serves `spine.events.literal`: a term from the closed vocabulary in `spine.event_literals` (`notice.approved`, `understand.pipeline_degraded`). | **CLOSED TO THE MAP'S EXTENT — the founder ruled it 2026-08-12 (R8): *"A20: HIS DRAWN SENTENCES ARE LAW. One lexicon map (literal → his sentence, machine-checked TOTAL so no literal escapes), sweep all surfaces; raw literals survive only in the mono machine-voice where the drawings themselves used them; unmapped literals = §11 flags."*** The map is `web/src/console/lexicon.ts`, keyed `<axis>:<literal>` and ~~TOTAL over 120 words~~ **TOTAL over 122 words** — the six registries a console surface can be handed a word from (`spine.event_literals` 94 · `notices.state` 10 · `notices.urgency` 4 · `delivery_projections.state` 9 · `.channel` 5 · `restore_reach_tasks.reason` 5, **127 in all**) (**2026-11-12 census correction:** the prior values were `notices.state` 9 · `restore_reach_tasks.reason` 4 · 125 in all.) minus the five raw ones — the three the drawings keep raw and the two he ruled raw as an axis at `A35-RAT 2026-08-14`. **HE DREW EIGHT WORDS, FIVE OF WHICH CHANGE WHAT THE OPERATOR READS** (`email` and `voice` are byte-identical to the wire's own term and `SMS` only moves the case — kept because a map that omits the words he DID write is not total) — `Case opened` (L426), `Notice ended` (L430), `Correction issued` (L438), `awaiting signature` (L295/L339/L465), `they texted STOP — honored ahead of the roster` (L355), `SMS` (L300/L393/L467), `email` (L300/L467), `voice` (L393) — and `test_console_lexicon.py` reads the candidate HTML to prove each one is on the line it cites. **AND AT `A35-RAT 2026-08-14` HE RATIFIED EIGHTEEN MORE** — every word the four built slots could then render, so the last inch's `why`, the notice kicker, the delivery fate row and six ledger headlines now read in his voice (row **A35-RAT**). Every other word at that sitting rendered RAW and stood on **A35**. **F-EX1 FACTUAL UPDATE, 2026-11-12:** one new notice-state word is null and on A35; the fifth reason then had a visibly DRAFT, BUILD_AUTHORED operator explanation awaiting the founder's wording seat. **FOUNDER SEATING, 2026-11-13 (A53.4):** `reason:dispatch_expired` now carries exactly *“The notice expired before dispatch finished. The record does not confirm reach for this person. A human must check the last inch.”* (direct record `FOUNDER-EXPIRY-WORDING-20261113.json`, SHA256 `0dc5c41d8deddd0a1d7be4e5ca69ec0b06fcf8b96fe4af85c8cff8e6a9bbd8f7`). Its sole BUILD_AUTHORED exception is deleted, not emptied; the separate `notice_state:dispatch_expired` remains null and unseated. This later seat is not part of A35-RAT's historical result. | **THE ~60 WAS AN UNDERCOUNT: it was 94 event literals and 125 words in all; as of F-EX1 (2026-11-12) it is 94 event literals and 127 words in all, and the drawings give EIGHT.** The writing job the original flag named is still his — this arc did the half a machine can do (find every word, prove which ones he answered, make a new one impossible to miss) and refused the half it cannot: 98 words had no sentence and this build wrote none of them. **THE SHEET THAT WENT TO HIM CLOSED THAT HALF: 18 came back ruled and ~~94 still wait~~ 95 still wait after F-EX1.** The two exceptions this arc disclosed rather than smuggled — the last inch's two reasons, already build-authored prose in `Escalations.tsx::why()` that R8 MOVED rather than re-authored — went to him as candidates in the sheet's §4 and came back ratified unchanged, so the `BUILD_AUTHORED` set is **deleted, not emptied** (its own guard demanded exactly that) and at that sitting there was no longer a sentence anywhere on the console that was not his. F-EX1 disclosed one new fictional DRAFT reason in BUILD_AUTHORED on 2026-11-12; the founder seated that exact operator sentence under A53.4 on 2026-11-13, so its sole exception is now deleted. This current map has 27 seated sentences and 95 null entries; the notice-state label remains unseated. |
| **A21** | **THE EXPORT ROUTE SERVES THE WHOLE CAMPUS'S SEALED RECORD, FROM ONE CARD ID — ~~UNAUTHENTICATED~~ NOW BEHIND THE SEAT (C2-3).** `proof/verify.py` refuses a chain that cannot prove its own prefix, so `export_card` carries the tenant's FULL genesis-rooted chain — every card's events and payloads. §6 still owes SSO. | Built as §10 asked and flagged at full volume. The queue read has a column-level shield under it (0015); this has none, **because the proof is the whole chain or it is not a proof.** | It is not a defect of the route — it is the shape of the guarantee meeting the shape of the deployment. The fix is auth, or a Merkle consistency proof that lets one card travel alone (`export.py` names it as its own residual). **Both were his to sequence, and he sequenced the first: THE SECOND COUNCIL, 2026-08-13 (C2-3) — *"the export is gated now — one Depends(require_operator) on the R3 precedent."*** `GET /api/console/cards/{card_id}/export` carries the guard; a cookieless caller gets the flat 401 and no payload. **HALF-CURED, and the surviving half is named:** auth landed; the whole-chain-from-one-card-id SHAPE is unchanged, so a witnessed seat still receives the campus's whole sealed record from any card id, and the Merkle consistency proof is still owed. E10.6's affected-person path is a FUTURE LAWFUL DOOR, ruled in the same breath — the gate must never become the reason a harmed person cannot see their own case. Measured second limit, unchanged: a campus with two cards and one checkpoint gets a bundle that fails COVERAGE honestly rather than one that verifies. |
| **A22** | **THE LEDGER WITHHOLDS EVERY PAYLOAD VALUE, AND NOTHING DREW THAT LINE.** `spine.events.payload` is `jsonb NOT NULL` with no shape constraint and no shield view over it. §5.7's entries carry bodies (a correction's old and new text, L441–442). | The read carries the payload's KEYS and never its values; the surface renders neither. 0015/0017 exist to keep person-data off exactly this console, and a `payload` is whatever a literal's author put there. | **A withholding this file did not ask for is as much a decision as a disclosure.** §5.6's law is that a withheld thing SAYS it is withheld and why — this one currently says nothing, because saying it would itself be an invention on his sealed structure. **His ruling: which literals may show a body, and does the ledger announce the withholding.** |
| **A23** | **THE LEDGER READS THE CARD FROM `?card=`, AND NO PICKER IS DRAWN.** The candidate's route into the record is the case-room's door (L344's `Open the case-room`), which needs §5.6's surface; the queue read that would populate a list is BUILT and unwired. | A query parameter, because it invents no control at all — a dropdown, a card list, or a search box would be inventing structure on a surface this file's preamble calls SEALED. Absent, §7.1 applies exactly: nothing shown, no prompt, no empty-state card. | It is a URL rather than a screen, and it disappears the day the case-room door exists. **He may want the ledger reachable only through that door**, in which case phase 2b deletes the parameter rather than keeping two ways in. |
| **A24** | **THE LEDGER ENTRY'S HEADING LEVEL MOVED, `h5` → `h4` (L193).** In the artifact these sit under a `.screenhead h2` that §7.6 lists as scaffolding which must not be built — so in the product the `h3` above jumps to `h5`. | Moved to `h4`. **axe reports `heading-order` as a real violation on the built render**, so this is a measured accessibility failure, not a preference. The font rule is his, byte for byte; only the tag level changed. | It edits a tag he wrote, which is A3's class. Recorded rather than done silently — and if he wants `h5` kept, the fix is a level ABOVE it, not the hole. |
| **A25** | **THE §5.6 EVIDENCE ENTRY'S `confirmed` TIER IS NOT BUILT, BECAUSE THE TIER IT NEEDS IS OUTSIDE THIS READ (phase 2b).** §5.6 draws the confirmed variant as *"three agreeing reports"* — an INCIDENT tier carried by `spine.reports.verification_tier`, exposed only through `console.queue` (the reduced-role view), never on a notice or its deliveries. The card-scoped notice read runs as the connected role over `spine.notices`/`approvals`/`delivery_projections`; joining the tier is a reach across a role and a scope boundary. | The case-room classes DELIVERY honestly (`confirmed_read` is a delivery confirmation, `gateway_accepted` a presumed ceiling) and does **not** claim the incident `confirmed` tier at all — a MEASURED refusal, rendered presumed-honestly rather than overclaimed (DON'T 4). The evidence read that already carries the tier (`GET …/evidence`) is where it belongs. | Building the join means a `console.` DEFINER view over reports (a migration `db/migrations` owns), or wiring the queue's tier into the case-room. Both are his to sequence, and both cross the grant this arc was handed. **His ruling: does the case-room show the incident tier, and through which read.** |
| **A26** | **THE CASE-ROOM SEES DELIVERY FATES, NEVER THE PEOPLE — AND THE FOLLOW-UP LIST THAT DOES NAME THEM IS NOW BUILT, BY HIS RULING.** `notice_read.py` still aggregates `delivery_projections` to `(channel, state) → count`, carrying no `recipient_ref` — the case-room keeps person-data off. But `CONSOLE_VISION` L86-95's other half — *"an unreached person is a task for a named human, never a dashboard number nobody works"* — pointed toward a per-person follow-up list, and the founder RULED it built this arc: **the last-inch read (§10, safety fork #2) NAMES the unreached person (`member_ref`).** | The case-room stays aggregated (0015's floor, unchanged). The follow-up list is its OWN surface — `escalation_read.py` / `Escalations.tsx` — and it names the person because a human cannot work the last inch without knowing WHO (§7.3). That is the departure this arc owed a flag, and it carries one, top of the commit (`restore_reach_tasks.member_ref`, and nothing more of the person). | **BUILT, AND THE PLACEMENT IS NOW RULED — A26 IS CLOSED.** §10 and this register agree (they disagreed before the safety-fork-#2 pass: §10 read BUILT while this row still read *"real and unbuilt / the aggregate is the safe floor"*). The open question — whether the named-person surface stays on THIS seat, sits behind a named lawful reach, or lives on a different surface entirely (A22's class — a placement, not a build) — **the founder ruled on 2026-08-12 (R3): *"gate that one read now; the named-person surface stays on this seat."*** It stays here, and `GET /api/console/escalations` now carries `Depends(require_operator)` — the FIRST gated read on the console router, the aggregates staying open per the declared T0 posture. The person's ref is served BY THIS READ to a witnessed seat or to nobody. (**~~AND SINCE C2-3 THAT IS AN ABSOLUTE ACROSS THE ROUTER.~~ — RETIRED 2026-08-21, it was never true; see **A26 · CORRECTION** immediately below.** The export served the sealed chain's payloads verbatim — `member_ref` and the harmed roster — to anyone with a card id; its route flagged it, the flag was QUEUED, and he drained it at THE SECOND COUNCIL 2026-08-13: the export carries the same `Depends(require_operator)`. A26's placement is closed for `/escalations`; the chain-export leakage question is CLOSED for auth and stays OPEN for scope — see A21's surviving half.) |
| **A26 · CORRECTION** | **THE ABSOLUTE ABOVE WAS FALSE ACROSS THE ROUTER, AND IT WAS MEASURED FALSE, NOT ARGUED FALSE** (the re-door's WAVE-2 F-01, 2026-08-21, on main at `4d41ebc`). Cookieless, in two hops: `GET /api/console/queue` → **200**, ungated (`api/app.py`), which hands out `card_id`s; then `GET /api/console/cards/<card_id>/ledger` → **200**, ungated (`api/console_api.py`), whose entries carry `actor_ref` — and for a `report.received` that actor **is the reporter**, their own telephone number or address, written by `intake/intake.py` as `_actor {type: human, ref: reporter_ref}`, popped into `spine.events.actor_ref` by `store/fold.py` and served by `console/ledger.py`. So a caller with no session read a card id off the open queue and got a person's contact back from the open ledger — the state at `4d41ebc`, before the ledger was gated 2026-08-27. | **WHAT IS TRUE, IN THE SCOPE THAT EARNED IT:** the C2-3 act closed the EXPORT (sealed payloads verbatim — `member_ref` and the harmed roster) and R3 closed `/escalations`. *Those two* are served to a witnessed seat or to nobody, and the absolute is theirs. The QUEUE is open by the **declared T0 posture** (§6 — SSO is Phase 2, the campus is fictional and the repo is a sandbox), which `console/escalation_read.py` records beside its own gate; it serves only `card_id`, never an `actor_ref`. The LEDGER was **gated on 2026-08-27** (the reckoning's reporter-shield ruling), joining the C2-3 class — its entries name the reporter, and a witnessed seat is not an accused party. | **RULED — THE LEDGER GATED (2026-08-27), THE QUEUE OPEN.** Extending the C2-3 class to the ledger was a ruling about what an open record costs a reporter, and the founder took it in the reckoning: the ledger now requires a witnessed seat; the queue stays open by the same declared posture. The moment arrived as an EVENT, not a quiet green — `packages/spine/tests/test_console_ledger.py::test_the_LEDGER_REFUSES_without_a_session_and_NAMES_NOBODY` re-graded the pin, and `api/session.py`'s docstring carries the same retirement. |
| **A27** | **THE CASE-ROOM STACKS ABOVE THE LEDGER ON ONE `?card=`, AND THE SCREENS ARE DRAWN SEPARATE.** The candidate draws the case-room (Screen 3) and the ledger (Screen 4) as distinct screens joined by the *"Open the case-room"* door (L344); phase 2b mounts both card-scoped reads in the shell's one content column, above each other, on the A23 URL. | Stacked, because both read the SAME card and inventing a screen-switch control (a tab, a router segment) would be structure on a surface the preamble calls SEALED — the A23 precedent, one screen wider. The drawn door (L344) is the real navigation and it needs the ACT surfaces, which are phase 3. | It composes two of his screens into one column, which he may not have drawn them for. The seam resolves the day the case-room door and the act panel land (phase 3) — until then a URL that shows both beats a control this arc invented. **His eye on whether they stack or switch.** |
| **A28** | **§5.3's TERMS ROW SAYS "NEVER ABBREVIATED" AND THIS SEAT CAN SERVE THREE OF ITS FIVE LEGS.** The law asks for count, **cap**, channel order, expiry, and the delivery ceiling before the button. The notice read carries the count (`recipient_count`, from the snapshot the approval binds) and the expiry, and the delivery-honesty panel above the act carries the ceiling — but **no cap read exists anywhere in the repo** (no blast-radius cap column, no route), and channel order is `notify/cascade.py`'s, not this card-scoped read's. The `.capbar` (L170-171, L394) is therefore drawn against a number nobody serves. | Build the three legs that are true, and **say the two that are missing** in the machine voice under the row (`cap · channel order withheld from this read — not yet on the wire`), rather than abbreviate the row silently. The `.capbar` is **not built**: a proportion rendered against an invented cap is the surface asserting a limit nobody set — the same class as a rail row filled from a fixture (§5.5's own line). | It leaves one of his drawn components unbuilt and adds a line he did not draw. The alternative — inventing a cap constant so the bar has something to fill — would put a number the operator reads as policy into a surface that never got one. **His ruling: what the cap is and where it is read, or whether the terms row stands at three legs and says so.** **And one honesty tension inside his own sentence, named rather than edited:** L306 reads *"143 phones will ring"*, while `recipient_count` is **people** (0057) and the channel mix is the leg this read cannot state — some of those people are reached by email or in-app, and no phone rings for them. His words are kept verbatim (the structure is sealed, and the sentence is the most important one on the screen), with the machine voice under it saying what the number IS: a to-be-reached audience, never a delivery. If he wants the sentence to track the channels, it needs the channel read this row is asking for. |
| **A29** | **THE ACT PANEL STANDS INSIDE THE CASE-ROOM'S READ COLUMN, AND §5.6 DRAWS A `1.5fr 1fr` GRID** (`.cr-grid`, L154-155: evidence \| act). Phase 2b built the evidence column at the ledger's width and recorded that the grid "lands with its act half". The act half has landed — and it is stacked UNDER the notice's evidence rather than beside it. | Stacked, deliberately, and it is the same reading §5.6's own law produces: *"gravity folds down"*, and **you approve what you are looking at** — the count, the triad and the delivery evidence are directly above the button that binds them. Making the room a two-column grid at this width would put the signature beside evidence the operator scrolls independently. | It is a composition choice on his drawn grid (the A27 class, one screen in). The seam resolves the day the case-room gets its own route rather than stacking with the ledger on one `?card=`. **His eye on whether the act sits beside the evidence or beneath it.** |
| **A30** | **§7.4 SAYS THE BUTTON BECOMES THE SEALED ENTRY, AND THIS BUILD LETS THE RECORD SAY IT INSTEAD.** *"After a successful hold-to-sign, the button itself becomes the sealed entry — the act visibly becomes record"* (L501-502), with the 320ms seal tick. What is built: the signature commits, the case-room **re-reads**, and the notice's own triad comes back naming the approver, their reason and the time — the act becoming record, one component up. The `.sealchip` transformation and its tick are **not built.** | Not built, because the chip states *"the event id and its sealed time"* and at that instant there is neither: `record_approval` stages `notice.approved` into `event_staging`, and it is not folded into the chain until `fold_staging` runs. A chip reading `sealed` over a staged event is the console claiming a chain position that does not exist yet — the exact overclaim §5.6a's delivery ladder refuses one panel over. | It drops a drawn flourish, and the flourish is the emotional payoff of the whole ceremony. The honest version needs the **sealed event id back from the act** (the route could return it once the fold is on this path) — then the chip is true and the tick is earned. **His ruling: does the approve route wait for the fold so the button can honestly say `sealed`, or does the re-read triad stand as the record's answer.** |
| **A31** | **THE SECOND HOLD-TO-SIGN CEREMONY LIVES ON A QUEUE ROW, AND §5.3 DRAWS AN ACT CARD.** R4a's resolve act (§10, BUILT) reuses the drawn ceremony byte for byte — the reason well, `.actrow`, the `.fill` + its `small`, the 900ms ring marked `data-safety-motion` — but it stands inside a `.esc` row rather than in a `.theact` card with its own kicker and title, and §5.2's action-row law (*"every send act states its human consequence in the action row, in people, beside the button"*) is met by a SENTENCE about one person rather than a count: **"One person comes off the last inch."** The person's own ref is on the row two lines above and is deliberately not repeated in the note. | Built this way for the same reason A29 stacked the act under the evidence: **you close what you are looking at.** A resolve is about ONE named person who is already rendered directly above the button, so a card around it would wrap a single row in a second frame, and a count would be the number `1` where the drawing asks for the weight of a consequence. The register is unchanged — amber attention and struct, and NOTHING from the `--alarm-` set (`test_console_design.py` reads the sheet for exactly that). The one thing the note refuses to say is the thing a closed task most invites: it says **your CLAIM to have reached them, never a delivery the wire proved** (§5.6a, DON'T 4). | It is a composition on his grammar (the A27/A29 class) and a paraphrase of his §5.2 sentence, both on a surface he never drew (A26's follow-up list). **His eye on two things:** whether the last inch's act earns its own act CARD, and whether "One person comes off the last inch" is the sentence he wants where "143 phones will ring" stands one screen over. Neither changes what is recorded. |
| **A32** | **§5.8 DRAWS THE THROW AND SAYS ONLY THAT THE LIFT IS "THE SAME CEREMONY" — SO THE LIFT'S WHOLE FACE, BOTH BUTTON LABELS AND THE COVER'S OWN AFFORDANCE ARE MINE.** What the candidate specifies is: a cover carrying *"Every send stops. The ones already held stop too."*, a throw face that is the one `.fill` in the alarm register with a required reason above it, and a `.fill small` reading *"signs &lt;name&gt; · reason required · recorded as an episode"*. It does not say what the cover's own control says, what either button says, or what a LIFT looks like. **And it does not say WHICH SWITCH the face throws** — `set_freeze` has a campus switch and a platform-wide one. | Built: the cover's control reads **"Lift the cover"**; the throw reads **"Hold to stop every send"** and the lift **"Hold to let sends resume"**; the lift's consequence line is mine — **"Sends can move again. The fence re-opens; nothing is re-sent by lifting."** — written strictly to what lifting actually does, since `resume_send` is a separate act and lifting sends nothing. The lift reuses the whole ceremony but in **ordinary ink, not the alarm register**: §2.3 lets a register speak only when its state is true, and lifting a freeze is a return to normal, not a breakage — §5.8 puts alarm on the THROW's ring alone (*"the only place alarm ever animates"*). And the route throws the **CAMPUS** switch only: one campus's operator does not get to stop every other campus from their rail, so the platform switch stays `notify/freeze.py`'s. The direction is read off `frozen_for_campus`, never offered as a toggle — §5.8's own law that *"the surface must not offer a path that the schema will refuse"*, and 0083 refuses a write that moves nothing. | Five sentences on the gravest control in the product that he did not write, on a surface he did not draw. The register decision in particular is a reading of §2.3 against §5.8 and could go the other way — a campus that is STILL stopped while the operator holds the lift is arguably alarm's true state until the moment it lands. **His eye on all five, and on the scope: should this seat ever be able to throw the PLATFORM switch, and if so behind what.** |
| **A33** | **HIS RULING'S PROSE AND HIS DRAWING DISAGREE ON THE THROW'S DURATION, AND I BUILT THE DRAWING.** R2 (2026-08-12) says *"hold-to-throw with the full **900ms** ceremony + typed reason"*. §7.5's motion table, L504–507 and §12's machine-proof all say the freeze throw holds **3000ms** — a row of its own, beside the 900ms hold-to-sign, and `--dur-freeze-throw: 3000ms` has been in the token sheet since before this act existed. | **3000ms**, because the same ruling's headline is *"§5.8's READING IS THE DRAWING"* and §5.8's reading is 3000ms — the prose most plausibly names the *ceremony* (the hold-to-sign machinery, reused byte for byte from the approve act) rather than re-setting its clock for an act the drawing already timed. Building 900ms would also have gone RED at the gate: §12 pins `--dur-freeze-throw` at 3000ms and `test_console_design.py` now binds the component's `FREEZE_HOLD_MS` to that token. The component constant is deliberately NOT called `HOLD_MS` for exactly this reason — the guard would have bound the gravest act's clock to the wrong drawing. | A resolution of a conflict inside his own words, decided by me in the direction of the drawing and the machine-proof. It is three and a third times the deliberation the ruling's prose names, on the one control where deliberation is the whole point. **If he meant 900ms literally, the reversal touches ~5 load-bearing values (the token, the constant, and THREE guards that hardcode 3000 independently: test_console_design SAFETY_DURATIONS, ConsoleShell.test.tsx, test_console_freeze) plus §5.8/§7.5/§10/§12 prose — priced honestly, not one-line.** |
| **A34** | **THE FREEZE'S RECORD IS AN EPISODE ROW AND NOT A SEALED CHAIN EVENT, AND NOTHING RULED THAT.** R2 says *"sealed send_freeze_episodes row"*, and that is exactly what is built: 0083's trigger writes actor · reason · at, INSERT-only, `ENABLE ALWAYS`-guarded against UPDATE/DELETE/TRUNCATE, ordered by 0093's monotonic key. But it is **not** in `spine.events`, so the gravest act in the product does not appear in the hash chain, the Merkle root, or the sealed export a skeptic verifies offline. | The episode row IS the record, and no word was minted. There is no `freeze.*` literal in any of the three homes one must live in (`spine.event_literals`, `statespec/model.py::CLOSED_LITERALS`, ARCHITECTURE §5.7's authoritative table — *"a literal not in this table does not exist; adding one is a versioned schema act"*), and §5.8 names an episode and no event word. Minting one would also force a schema decision he has not made: a **platform** freeze has no card, so `freeze.*` would have to widen `0002`'s `card_scope` CHECK to a fifth system-scoped namespace — which 0094 explicitly declined to do for `restore_reach.*`. | An act that stops every send on a campus is invisible to the proof machinery, and the asymmetry is worth his eye: a *notice* being approved is in the chain, and a *campus being silenced* is not. **His ruling: does the freeze earn a sealed literal — and if it does, does the platform-scoped throw widen `card_scope` or ride a card the way `restore_reach.*` does?** Nothing here decided it; the episode log is honest and complete for what it is. |
| **A35** | **~~NINETY-FOUR~~ NINETY-FIVE WIRE WORDS STILL REACH A CONSOLE SURFACE WITH NO SENTENCE, AND THIS IS THE LIST — down from ninety-eight, plus 0114's new word, 0120's three page words (`page.sent`, `page.acknowledged`, `page.stale_escalated`), 0122's two assignment words (`assign.reassigned`, `assign.acknowledged_on_behalf`), 0123's supersession word, 0127's three governed-handoff words, 0128's `verification.negative`, 0130's restore-reach reason `outcome_unknown` and PG-1's `page.delivery_attempted` (It seats no sentence. Provenance: the substitute founder settled this under A41, provisionally; the founder may overrule it at any time.).** R8's map is TOTAL over ~~120~~ **122 words** (the six registries' ~~125~~ 127, minus the five raw ones); he DREW eight, and at the ratification sitting `A35-RAT 2026-08-14` he ruled on twenty more — eighteen seated, two ruled raw (row **A35-RAT**, below). What is left renders as the machine's own term — the safe direction, honest-ugly rather than fluent-false — and each one is a claim about what an event MEANS that only he can make. `test_console_lexicon.py` holds this row equal to the map's `null` keys, so the register can never quietly fall behind the code. **EVENT LITERALS (85 of his 94):** `event:access.audience_viewed` · `event:access.door_answered` · `event:access.export_generated` · `event:access.export_superseded` · `event:access.holder_registered` · `event:access.member_view` · `event:anchor.superseded` · `event:appeal.answered` · `event:appeal.opened` · `event:appeal.routed` · `event:assign.acknowledged` · `event:assign.acknowledged_on_behalf` · `event:assign.assigned` · `event:assign.reassigned` · `event:assign.stale_escalated` · `event:card.merged` · `event:card.proof_finalized` · `event:card.reopened` · `event:card.reterminalized` · `event:claim.ratified` · `event:claim.reratified` · `event:correction.reach_expired` · `event:degrade.entered` · `event:degrade.exited` · `event:delivery.endpoint_suppressed` · `event:delivery.page_fetched` · `event:delivery.post_gap_attested` · `event:delivery.reconciled_send` · `event:delivery.release_refused` · `event:delivery.resent_on_ambiguity` · `event:delivery.state_changed` · `event:delivery.suppressed_shadow` · `event:emergency_handoff.artifact_ratified` · `event:emergency_handoff.artifact_revoked` · `event:impact.danger_flagged` · `event:impact.expanded` · `event:impact.reassessed` · `event:notice.addition_dispatched` · `event:notice.clarify_sent` · `event:notice.corrected` · `event:notice.dispatched` · `event:notice.expired` · `event:notice.rejected` · `event:notice.stale_escalated` · `event:notice.updated` · `event:page.acknowledged` · `event:page.delivery_attempted` · `event:page.sent` · `event:page.stale_escalated` · `event:protect.obligation_discharged` · `event:quarantine.readmitted` · `event:redirect.contact_attempted` · `event:redirect.handoff_confirmed` · `event:redirect.handoff_progress` · `event:report.dispositioned` · `event:report.media_stored` · `event:report.stale_escalated` · `event:restore.performed` · `event:restore_reach.opened` · `event:retention.clock_paused` · `event:retention.clock_resumed` · `event:retention.exit_accounting` · `event:retention.hold_lifted` · `event:retention.hold_placed` · `event:retention.shredded` · `event:route.exception` · `event:route.resolved` · `event:understand.abstained` · `event:understand.card_landed` · `event:understand.pipeline_completed` · `event:understand.pipeline_degraded` · `event:understand.step_completed` · `event:verification.class_selected` · `event:verification.confirmed` · `event:verification.negative` · `event:verification.ride_back_sent` · `event:verification.sample_sent` · `event:verification.unobtainable` · `event:workorder.closed` · `event:workorder.conflict_detected` · `event:workorder.drafted` · `event:workorder.linked` · `event:workorder.pushed` · `event:workorder.status_changed` · `event:workorder.sync_degraded`<br>**NOTICE STATES (1 of 10 — F-EX1's non-serving dispatch ending has no seated operator sentence):** `notice_state:dispatch_expired`<br>**DELIVERY STATES (6 of 9 — `gateway_accepted` he writes raw, `endpoint_suppressed` he drew, `failed` he ratified):** `delivery:carrier_delivered` · `delivery:confirmed_read` · `delivery:dispatched` · `delivery:outcome_ambiguous` · `delivery:queued` · `delivery:sending`<br>**CHANNELS (2 of 5):** `channel:in_app` · `channel:push`<br>**RESTORE-REACH REASONS (1 of 5 — the first three other reasons were ratified in one sitting; the fifth was founder-seated under A53.4 on 2026-11-13 and is not on this unmapped list; this one is 0130's, ruling 131 of 2026-09-30, and the last inch renders it raw until he seats its sentence, which is DRAFT, not seated — SR-5, ruling 147):** `reason:outcome_unknown` | **RAW, AND FLAGGED — NOTHING HERE WAS INVENTED, AND THE THREE ROWS THAT DESERVED HIS EYE FIRST NOW HAVE HIS ANSWER.** A20's own objection is that a literal→sentence lexicon is *"this build writing prose ABOUT sealed events and then showing it as the record — the one surface where that is least allowed"*. R8 licensed HIS sentences, not mine, so a word he has not ruled on keeps the machine's term and waits. **All three of the loud rows closed at the sitting** — the reason that was BARE on a live safety surface, the two readings, and the urgency axis — and every one of them is recorded in **A35-RAT** rather than settled by silence. **What remains is the queue with no surface**: of the 85 event literals, 50 have no producer anywhere and 30 are staged by organ code the console has no wire to (the newest, 0127's two: `emergency_handoff.artifact_ratified` and `emergency_handoff.artifact_revoked`, staged CARD-FREE by 0127's triggers when triage/handoff.py ratifies or revokes a standing authority, so the card Ledger can never render them; before them, 0123's `claim.reratified`, staged by triage/ratify.py beside its own sibling — the second named human's verdict replacing a first) — and FIVE reach a real surface TODAY: C5-7's `event:quarantine.readmitted` (0102), sealing against the card a re-admitted report mints, D-137's `event:understand.card_landed` (0114), sealing against every card the two-phase landing makes operator-visible while the mind still thinks, and Cut C's `redirect.handoff_progress` (0127), staged CARD-SCOPED by 0127's own triggers from the worker's `emergency_handoff` organ — its discovery of an episode and every move it captures — and sealed by the chain organ, and 0128's `verification.negative`, staged CARD-SCOPED by `ride_back.py` when a reporter answers No to the ride-back ask, and PG-1's `page.delivery_attempted`, staged CARD-SCOPED by `page_delivery.py` for a page that has a card, on each delivery attempt over a configured SMS wire (fakes only in this repository) — `Ledger.tsx` renders each the moment its card is opened, raw, which is the safe direction and this row's whole purpose; the 6 delivery states reach only the `.prov` mono tier line, which his own drawing (L378) fills with machine words; the 2 channels are the two the wire never plans. **Each gets its sheet when its surface lands** — that standing rule is what this row records now, in place of a list of open questions. | **His hand, a word at a time, or a ruling that the literal is enough — and he has now given both kinds.** The 80 event literals with no surface are the largest ask and not one of them can reach an operator until a producer is wired to the ledger; the 8 left on the other two axes are two small questions (which delivery fates get words beyond the two that speak, which channels). **Nothing is blocked on this:** every one renders honestly today, and after that sitting the four built slots read entirely in his voice. F-EX1's fifth operator reason was visibly DRAFT on 2026-11-12 and was founder-seated verbatim under A53.4 on 2026-11-13, as recorded in A20 above; that seat does not answer the separate null notice-state label or the fourth reason. |
| **A35-RAT** | **THE RATIFICATION SITTING — `A35-RAT 2026-08-14`, and this row is the record of what it settled.** The sheet carried every word that can reach a slot a built surface actually renders — 18 rows across the four live slots, plus the 2 sentences already live on the last inch that were NOT his (build-authored prose R8 moved into the map and marked rather than re-authored, put to him as candidates like any other). He ruled every row in one sitting, in four rounds, and **struck nothing.** **SEATED — 18 sentences, his words, each carrying this cite in the map where a drawn word carries its `L<n>`:** `reason:channel_failed` · `reason:endpoint_suppressed` · `reason:unreached_timeout` · `notice_state:draft` · `notice_state:approved` · `notice_state:dispatching` · `notice_state:notice_active` · `notice_state:notice_resolved` · `notice_state:expired` · `notice_state:withdrawn` · `notice_state:rejected` · `delivery:failed` · `event:notice.drafted` · `event:notice.approved` · `event:impact.assessed` · `event:notice.withdrawn` · `event:restore_reach.resolved` · `event:redirect.deflection_sealed`<br>**RULED RAW AS AN AXIS — 2:** `urgency:routine` · `urgency:elevated`, his reasoning *"the two you never drew match the two you did"*. They leave the map exactly as the three deliberately-raw words do, and the kicker keeps rendering the wire's own word. | **A RULING IS RECORDED WHERE A SENTENCE WOULD BE, so a future reader sees a decision and not an empty slot.** Both readings were taken as drafted (R-a `notice.approved` → *Notice signed*, the act's word over the column's; R-b `impact.assessed` → *Audience assessed*, the drawing's noun over the wire's), and the long headline kept its length on purpose — *A human says they reached them*, because the resolve act records a CLAIM and no wire proves a knock on a door. **The two raw rulings are held in `RULED_RAW` in the guard and NOT beside the three drawn-raw words, and the reason is measured:** `elevated` appears nowhere in the locked candidate, and `routine` appears only as ordinary English (L291 *"Three routine items hold for morning"*, L314's ask-well example) and never as the urgency class — so filing them above would have cost either a cite that reads verified and is false, or a guard branched to skip its own check for two of its members. | **DECIDED — by him, in one sitting.** What this build did was measure which words can reach a built surface (18 of the 98) and put each in front of him beside its nearest drawn precedent; the words are his. **The sitting also killed the last unmarked sentence on the console:** the fate row's build-authored fallback tail (*"… · did not reach the channel"*) lived OUTSIDE the map because a fallback is not a map entry, and ratifying `delivery:failed` gave that slot his words — the tail is deleted, and `test_console_lexicon.py` now refuses prose at any lexicon call site. |
| **A36** | **THE HEARTBEAT DRIVES UNDERSTANDING WITH NO ROUTE, AND HIS RULING'S WORDS WERE "THE MISSING ORGAN ROUTES".** C2-1 (2026-08-13) named four routeless organs — understand · assess/draft · dispatch · confession. Measured at tip, only the confession is a human's act: `run_pipeline` is STATE-DRIVEN (`enter_understanding` is a CAS off `received`; `_seal_pipeline` and `walk._advance_to_triaged` carry the rest), so the trigger for understanding and drafting is a card's own state and not a request. | **BUILT AS A WORKER ORGAN, NOT A ROUTE** (`packages/spine/worker.py`, organ 1). A `POST /understand/{card}` would be a button whose only lawful caller is a machine — and it would let anyone holding a card id spend model budget with no ceremony. The confession DID get its two routes (`/cards/{id}/corrections`, `/cards/{id}/confessions`), because both halves are a named human's grave act. | **✅ BLESSED — HE RULED IT 2026-08-13 (C3-4, THE THIRD COUNCIL), verbatim: *"A36 BLESSED (the card's state is the trigger; the worker is the caller)"*.** The deviation from the letter of his C2-1 (*"the missing organ routes"*) is ratified as the reading of its point, so understanding and assess/draft keep NO route and this row closes on the shape that is built. Nothing changed in the code for this ruling — a blessing is a row moving from *mine, disclosed* to *his, ratified*, and that is the whole edit. **ONE SMALLER QUESTION IS STILL OPEN AND WAS NOT PUT TO HIM:** whether the console eventually wants a *"re-drive this stalled card"* act for a card sitting in `triage_review` or stranded in `understanding`. That is a NAMED HUMAN choosing to spend again on a card the machine already declined — a different act from the beat, owed its own ceremony — and it is not blocked by anything here. |
| **A37** | **SOMETHING HAD TO ARM AN APPROVED NOTICE, AND NOTHING EVER DID.** `authorize_confession_send` arms its own item on §5.7's rail; for an ORDINARY approved notice nothing in `packages/` has ever written one — every send witness in the repo hand-INSERTs it. A dispatch worker with nothing to drain is not a heartbeat. | **THE WORKER ARMS** (`_arm_approved`): one `notice.dispatch` row per approved notice that carries none, guarded by `NOT EXISTS`. It mints NO authority — every question of whether the send may happen is re-derived at the fence (approval · tokens · freeze · cap · signed snapshot · now the expiry). It is deliberately NOT in `record_approval`: `compose_and_approve_confession` calls that function, so arming there would arm every confession twice and its own double-arm guard would refuse the confession it had just composed. **AND SINCE HIS RULING THE RAIL HAS TEETH: migration 0097** — `CREATE UNIQUE INDEX outbox_one_dispatch_per_notice ON spine.outbox (tenant_id, (payload_ref->>'notice_id')) WHERE side_effect_type = 'notice.dispatch'`. Both writers survive it (the worker's arm and `authorize_confession_send`'s), the guards stay where they are as the reason the ordinary path never meets an exception, and `test_living_loop.py::test_the_RAIL_REFUSES_A_SECOND_ARM_AT_THE_SCHEMA` drives the INSERT *past* both guards — sequentially and with two connections racing — to prove the DATABASE is what refuses, with the index dropped in a rolled-back transaction as its own positive control. | **✅ RULED — 2026-08-13 (C3-2, THE THIRD COUNCIL), verbatim: *"WORKER ARMS + UNIQUE INDEX — DECIDE and DRIVE stay separate powers; the rail's double-arm refusal becomes SCHEMA law (migration, census pre-measured)."*** Both halves answered in one sentence. **PLACEMENT:** arming STAYS in the worker — the approve route DECIDES, the worker DRIVES, and a notice approved while the worker is down is armed on the worker's clock. **TEETH:** yes, and they are in (0097). The census was pre-measured and did not move: governed edges 32, internal RI triggers 322 — an index adds neither. **WHAT THE INDEX IS NOT:** it is keyed on ONE notice's id, so it does NOT enforce 0087's *"one sealed correction is confessed once"* (a second confession composes a NEW notice with a NEW id and passes it untouched). That law is still `confession.py`'s guard + its advisory lease, over a `notices.correction_event_id` that stays mutable at rest with no unique index — **STILL A FUTURE MIGRATION'S, and named here so this ruling is not read as closing it.**<br>**⚠ AND THE ARC-ε DOOR REFUSED THIS ARC ONCE, ON A DEFECT THIS ROW'S OWN BUILD MADE REACHABLE — RECORDED BECAUSE A CURE WITHOUT ITS EPISODE TEACHES NOTHING.** `_arm_approved` armed EVERY `approved` notice carrying no rail item, and that set includes `confession.py`'s documented STRAND — a confession where C1b committed and the arming did not, left `approved` · `harm_correction` · **`expiry IS NULL`**. The fence only refuses a NON-NULL expiry that has passed, so it let the orphan through, and `send.py` seated `COALESCE(expiry, now() + 7 days)` — a clock nobody chose, on the gravest send in the product. The door drove it live twice. **THE HARM HAS TWO FACES AND THE SECOND IS WORSE:** beside the human's lawful retry it put TWO texts on one harmed person's phone past a live STOP (0087's own episode, through a new door) — and when the machine's flight lands FIRST, 0087's guard then REFUSES the human, verbatim *"has ALREADY been confessed by notice(s) ['… (notice_active)']"*. A race decides whether we over-apologise or cannot apologise at all. **CURED:** `AND NOT n.harm_correction` in `_arm_approved` — the LINEAGE column, because it is `NOT NULL DEFAULT false` (0086) and written by `compose_notice`'s single INSERT for every notice, where `correction_event_id` is nullable and a direct `compose_notice(harm_correction=True)` would slip past a predicate keyed on it. **A confession is armed by ONE act — the named human's — and by nothing else, ever.** Witnessed in `test_confession.py::test_a_STRANDED_first_attempt_does_not_block_the_real_confession`, which now runs a real beat. |
| **A38** | **NOTHING ON ANY SURFACE SAYS WHETHER THE HEARTBEAT IS ALIVE.** The worker logs one line per beat and writes no liveness row; the console has no NOC. A campus whose worker died looks exactly like a campus with nothing to do — and every organ this arc wired (dispatch, the expiry sweep, the last-inch sweep, the fold) stops silently with it. | **THE HONEST MIDDLE, BUILT EXACTLY AS HE RULED IT AND NO WIDER.** `spine.tenants.last_beat_at` (migration 0098 — one column on the one row a campus is guaranteed to have; **no new table, so the censuses do not move**) is stamped by the LAST act of `worker.py::beat`, by the DATABASE's clock so no caller can hand it one. `console/posture.py` serves it on the model the rail already reads — in its OWN statement, never folded into the fence expression whose agreement with `send.py`'s own SQL is what `test_console_posture.py` exists to hold. `ConsoleShell.tsx` renders a `Last beat` row as an ELAPSED AGE (the F4 law, shared with the freeze's `Since`), in ordinary ink: **no colour, no threshold, no verdict, and nothing anywhere WATCHES the column.** `NULL` renders *"no heartbeat recorded"* — never amber, because at T0 no worker is deployed anywhere and a missing heartbeat is the ordinary answer, not a breakage. The mark is NOT an organ: it survives a broken organ (witnessed), and it stays out of the beat's log so an idle tick still prints nothing. | **✅ RULED + BUILT — 2026-08-13 (C3-4, THE THIRD COUNCIL), verbatim: *"A38 HONEST MIDDLE (last-beat timestamp on the posture read — a fact, never a pretended NOC)."*** He took the middle option this row offered, in this row's own words, so what is built is his shape and not an interpretation of it. **WHAT IS STILL NOT BUILT, said so the ruling is not read as wider than it is:** there is no health verdict, no staleness threshold, no page, no alarm — the very things §8.4 warns about. An operator can now see WHEN, and must still decide for themselves what a given age means. **The one row on this card §5.5 never drew**, on the A13 precedent (the freeze's `Thrown by`/`Reason`) — flagged rather than smuggled, and lawful for the same reason the four refused rows are not: it has a real read behind it and takes no verdict. |
| **A39** | **ONE OPERATOR MAY SEAT THE CLOCK ON A COLLEAGUE'S CONFESSION.** `authorize_confession_send` takes the APPROVER out of the sealed `correction.issued` — *"a confession's authority is the person who NAMED the harm; no fresh sign-off is invented"* — while the EXPIRY (§5.6's third triad leg) is chosen by whoever POSTs `/cards/{id}/confessions`. So `ops-lead` can decide how long `dean-rivera`'s apology stands. | **PRESERVED EXACTLY AS MEASURED, AND REPORTED AT THE EDGE.** No same-person rule was invented: the route answers with BOTH names (`approved_by` read back out of the chain, `authorized_by` from the session) so a reader can never mistake one for the other, and `test_living_loop.py` drives the two seats apart to prove it. | **✅ RULED — 2026-08-13 (C3-3, THE THIRD COUNCIL), verbatim: *"ANY WITNESSED SEAT may set a confession's expiry, as built — the authority name is unforgeable; the operator who set the window is itself sealed; an apology never waits on one person's shift."*** No same-person predicate is added, and the reasons he gave are the three properties already standing: the approver is re-derived from the sealed `correction.issued` (unforgeable from route, body or session), the authorizer's own seat is recorded, and the desk's reality — the person who found the harm may be off shift when the apology is ready — outranks a tidier rule. **NO CODE CHANGED FOR THIS RULING**, and that is the point of the row: what was *measured and disclosed* is now *ratified*. `test_living_loop.py` still drives the two seats apart, which is the witness that keeps this ruling from silently becoming a same-person rule by accident. |
| **A40** | **THE MIND IS WIRED AND STILL CANNOT SPEAK — THREE OF ITS SIX INGREDIENTS HAVE NO RATIFIED SOURCE, AND THE RULING THAT ORDERED IT NAMED ONLY ONE.** C3-1a's condition was *"unconfigured honesty preserved until his funded key lands in the environment"* — the key as the one gate. Measured at this tip, three more are missing and none of them is a machine's to fill. **(1) PROMPTS: there is no prompt text anywhere in `packages/` and none in the database** — `spine.ai_runs` stores a `prompt_hash`, never a prompt. The seam is `prompts_for(card_id) -> {step: prompt}`, a CALLABLE, because the prompt must carry the reporter's own words; so what is missing is not eight strings but what this company TELLS a model about a real person's report, eight times, under `pii.assert_no_person_data`. **(2) THE MODEL: `router.py` already ruled this one** — *"per-step model choice and per-(provider,model) prices are founder-RATIFIED ROWS (`ai_model_routing` / `ai_model_prices`, the registry-rows slice)"* — and that table does not exist. **(3) THE CALENDAR WINDOW: the vocabulary is ratified and the CLOCK is not.** 0032 seeds `business_hours` / `after_hours` and says which seat answers in each; when it *is* one of them exists only as English in a node label (*"Weekdays 08:00-17:00"*). | **THE WIRE IS BUILT WHOLE AND THE GAPS ARE NAMED RATHER THAN FILLED.** `worker.assemble_understanding` builds the real call (`router.build_call` → `provider.make_anthropic_call` → `client.stream_call`), the real durable breaker (`durable_health` — P5 discharged, the obligation `test_pipeline.py::walk_known` could only ever *instruct*), reads the taxonomy release out of the founder's own `spine.releases` row (0039's ruled *"in force = most recently ratified"*, id as tiebreak, Q-17's residue inherited), and passes `pipeline.BUDGETS` themselves so the client's deadline and the runner's cannot drift. `understanding_gaps` returns what is missing BY NAME, `main()` logs it once and the beat keeps its `{"unconfigured": …}` honesty. `test_living_loop.py` drives a real card, over a real socket, through the real transport into eight sealed `ai_runs` rows carrying the provider's own token counts — so the day these three land, what lights up is already witnessed. | **HIS, ALL THREE, AND EACH FOR ITS OWN REASON.** The prompts are AUTHORSHIP — the machine writing what the machine is told about a person is the one place it must not hold the pen. The model is a RATIFIED ROW by this repo's own written law, and a model id this module picked would be `model_for`'s silent `("fake-model","v0")` P1 one row further down, sealed into a table that forbids repair. The window is a ROUTING DECISION ABOUT WHO WAKES UP — `resolve.py`: *"a routing decision that cheerfully assigns a closed desk is a card nobody picks up until morning"* — and Q-31's precedent is that we refuse *"to send a holdable notice on a guessed clock"*. **The smallest unblock, if you want one:** a one-line ruling per item — the eight prompts in your words (or "derive them from the ratified release + the step contracts, then show me"), one model id for all eight steps until the registry-rows slice lands, and the campus's business-hours boundaries — and each becomes a migration, not an invention. **Nothing is decided.** **TWO MORE FOR THE SAME ROW, BOTH MINE AND NEITHER RATIFIED.** **(4) `MAX_TOKENS_PER_STEP = 2048`** — `build_call` REQUIRES an output cap, §5.1 quotes its budgets only in seconds, and no canon names one, so a machine chose a MONEY LEVER: eight steps × 2048 output tokens is ≤16k per card ≈ **$0.24** at 0080's ratified $15/MTok-out, inside D-015's own "≈$0.15–0.45 Sonnet-heavy" arithmetic for a whole card. Truncation is not silent (a cut-off claim becomes an honest `Abstained("invalid_output")` in front of a person), so the cost of it being too LOW is an operator's attention and the cost of it being too HIGH is your card — re-set it in one line. **(5) `.gitignore` DOES NOT NAME `.env`** (measured; the file is drift-guarded and executable, so this is a note and not an edit). Nothing in the repo writes one today and the key is read from the environment only — but the day a deploy drops a `.env` beside the code, one `git add -A` commits the funded key. **Your file, your hand.** |
| **A41** | **THE T1 CROSSING IS BUILT AND EVERY FACT THAT MAKES IT A REAL SIGN-IN IS THE FOUNDER'S — THE RULING NAMED THE SHAPE, NOT THE VALUES.** C3-1c said *"OIDC authorization-code, the IdP replaces only the password check"* and gave the GO. Measured at this tip, **nine facts have no ratified source and not one of them is a machine's to fill.** **(1) WHICH PROVIDER, AND WHETHER IT SPEAKS OIDC AT ALL.** The ruling says OIDC; a campus running Shibboleth or ADFS in **SAML-only** mode does not answer this flow at all, and that is a build, not a config. **(2) THE ISSUER + (3) THE CLIENT REGISTRATION** (`SPINE_OIDC_ISSUER`, `SPINE_OIDC_CLIENT_ID`, `SPINE_OIDC_CLIENT_SECRET`) — **environment only, never a committed file**, the `SPINE_SESSION_SECRET` law applied identically; no REAL value of any of them exists anywhere in this tree (the witness carries fictional ones). **(4) THE REDIRECT URI**, which must match the registration TO THE BYTE — derived from the request today, overridable with `SPINE_OIDC_REDIRECT_URI`, and behind a TLS-terminating proxy the derivation is wrong unless the server runs with proxy headers honoured (the same knob decides whether the session cookie earns its `Secure` flag). **(5) HOW A SUBJECT EVER REACHES A SEAT.** `spine.operators.oidc_subject` (0099) is seeded with NOTHING and **no PRODUCTION code writes it — only the arc's own witness does, by hand, to prove a seating** — so on landing day every real operator is refused until somebody puts their subject in the directory, and there is no surface, no route and no ceremony for that act. It is an `UPDATE spine.operators SET oidc_subject=…` by a human with a psql prompt, and whether that is acceptable — or whether the seat needs its own admitted ceremony — is yours. **AND A NARROWNESS TO KNOW BEFORE YOU SEAT (N1):** 0099's CHECK is `^[!-~]{1,255}$`, which excludes SPACE (0x20) — narrower than OIDC's full 255-ASCII. A real `sub` is opaque and space-free in practice, but if one ever carried a space your seating UPDATE would fail LOUDLY with a named CheckViolation (widen the CHECK), never a silent sign-in lockout. **(6) THE SEEDED SANDBOX SEATS, AND THE FAIL-OPEN THEY IMPLIED.** 0092's three fictional seats and their PUBLISHED password still exist when the crossing goes live. The password path refuses only while ALL THREE OIDC secrets are present — so a crossed campus that LOSES ONE secret would silently un-retire the password and let those published seats sign back in, the acting plane with them: the most dangerous state (config lost) made the most permissive, decided by no human. **THE LATCH IS THE FIX AND IT IS BUILT (auth panel B2): `SPINE_OIDC_REQUIRED`** (default off — T0 untouched). Set it — your act declaring the crossing binding — and a missing or partial config FAILS CLOSED (503, nobody signs in, the sandbox password does NOT return) instead of falling back. Whether to ALSO disable the sandbox rows outright at seating time is still yours. **(7) `password_hash` IS STILL `NOT NULL` — AND STILL BCRYPT-SHAPED.** An SSO-only seat provisioned tomorrow needs a value in a column nobody will ever check against, AND that value must satisfy 0092's `operators_hash_is_bcrypt` CHECK (`^\$2[aby]?\$…`) — a bcrypt of a throwaway, not an empty string or a sentinel — or the INSERT is refused (N2, so your seating act is not surprised). (`DROP NOT NULL` is an enumerated WEAKENING under L6, a review this arc had no ruling to spend.) **(8) THE SCOPE IS `openid` AND NOTHING ELSE.** I did not ask for `profile`/`email`, so `display_name` stays the directory's own word and no person-data is imported from the provider — a PII decision I made by refusal and you may want the other way (a seat whose name changed at the registrar's stays stale here). **(9) THE FACE OF THE CROSSING:** the drawn candidate has no SSO affordance at all, so *"Sign in with your campus account"* is my sentence on a drawn `.fill` slab, and it appears only AFTER an operator tries the retired door — showing it beforehand needs a new public read that says *this deployment uses SSO*, which is a surface nobody has ruled on. **AND ONE THAT IS MINE, DISCLOSED RATHER THAN SMUGGLED: (10) THE DEPENDENCY.** The repo declares four runtime dependencies and there is **no PyJWT, no JOSE library and no `cryptography`** in the tree, so the ID token's RS256 signature is verified by **stdlib arithmetic I wrote** (`pow()` + a constructed EMSA-PKCS1-v1_5 block compared whole, never parsed — the one shape that is safe to hand-write). D-081.4 makes adding a dependency a declared, pinned act, which is a ruling and not an import. | **THE MACHINERY IS BUILT WHOLE AND THE GAPS ARE NAMED RATHER THAN FILLED.** `api/oidc.py` + `api/session.py` do the real thing: discovery, the authorization redirect with an unguessable `state`+`nonce` in a signed `SameSite=lax` flow cookie (**`lax` is load-bearing — a `strict` cookie is not sent on the cross-site navigation the IdP redirects back through, so a `strict` flow cookie fails every sign-in**), the back-channel code exchange authenticated the way DISCOVERY advertises (`client_secret_basic` or `client_secret_post`, never a guess), the JWKS fetch, and the whole validation — RS256 pinned (which closes `alg:none` and the HMAC-confusion forge in one line), signature, `iss`, `aud`/`azp`, `exp` with 60s of skew, and the `nonce` this browser started with. Then the ONE thing that decides anything: the directory lookup. **Unconfigured, none of it runs and both routes say so (503).** The witness drives all of it over a real socket against a loopback fake issuer with a real 2048-bit key; the no-test-may-leave-this-machine tripwire means no test can ever reach a real provider. **THE SMALLEST UNBLOCK, IF YOU WANT ONE:** three environment variables and one row per operator. Everything else above is a preference, not a blocker. **Nothing is decided.** | **HIS, ALL OF THEM, AND EACH FOR ITS OWN REASON.** The provider and its registration are a CONTRACT WITH AN INSTITUTION — a machine cannot register a client, and a client id invented here would be `model_for`'s silent `("fake-model","v0")` in another costume (A40's own lesson, one arc old). **The subject→seat mapping is the covenant itself**: it is the act of granting a real person the power to approve a send to a campus, and the whole reason the callback refuses an unseated identity instead of provisioning one is that *no machine may seat an operator*. Deleting the sandbox seats is a decision about the demo you still show people. The dependency is a declared law (D-081.4) — if you want `pyjwt[crypto]`, say so and everything below `_rs256_ok` is deleted in one commit, with nothing above it moving; I disclosed it rather than quietly adding a wheel to the CI install. And the face is yours because §11-A7's reason still holds: **the drawing is the law, and there is no drawing of this door.** |
| **A42** | **THE DEAD-LETTER HAS A READ AND AN ACT, AND THE CANDIDATE DRAWS NEITHER — SO NO SCREEN WAS INVENTED FOR IT.** Founder ruling C4-3 (the fourth council, 2026-08-14) built `GET /api/console/quarantine` and `POST /api/console/quarantine/{id}/readmit`: the reports the machine DESTROYED, and a named human putting one back. Measured across the whole design corpus — this file, `BRIEF.md`, `THE_DEMO_STUDY.md`, `THE_DESIGN_CHARGE.md`, all nine `variants/*.html` including the LOCK CANDIDATE, and `CONSOLE_VISION.md` — there are **zero** occurrences of quarantine, dead-letter, destroyed or re-admit, and §10's SURFACE ↔ SPINE map has no row for it, not even an owed one. **Three separate questions sit inside that silence: (1) is there a screen at all** (the six jobs are yours; a seventh — *what did we lose* — was never one of them); **(2) if there is, is it a card in the content column beside the last inch, or its own surface** (this list is a MACHINE-FAILURE queue, not a person queue, and putting it beside the unreached could read as if a person were waiting); **(3) every word on it would be mine.** The wire words here are not a ratified vocabulary at all — `reason` is FREE TEXT the machine composes at the moment of destruction (`queue row names no usable source_channel`, `undrainable intake_overflow row: <ExceptionType>`), so it is outside R8's six registries and no lexicon entry can be made total over it. A surface would render an exception class name to an operator, or I would write the sentences. | **BUILT, IN ONE PASS, AGAINST A READ THAT WAS ALREADY SHAPED FOR IT — and it declares NO **STYLED** CLASS OF ITS OWN** — it adds exactly one, `.qqueued`, which carries no CSS rule at all and exists only so its witness can tell the `overflowed` note from a failed read in the DOM. `web/src/console/Quarantine.tsx` + its witnesses; it stands SECOND in the content column, below the last inch, because an unreached PERSON outranks a destroyed RECORD even when the record is an emergency. Every atom is `Escalations.tsx`'s, taken byte for byte: the section, the card, `.esc` / `.esc.high`, `.esckick`, `.escwho`, `.escmeta`, `.escact`, the reason well, the `.fill` + its `small`, the 900ms ink ring, the weight-note, the amber refusal and the `.unsigned` no-seat sentence. The ONLY line of CSS this arc wrote is `.console .quarantine` joining `.console .escalations` on one existing rule — which buys two things beyond tidiness: the amber-never-alarm guard reads every `.esc*` selector in that sheet, so this surface inherits it, and §7.5's ceremony can never move on one of the two surfaces only. **THE LOUD ROW IS THE LANE, NEVER TASTE:** `claimed_lane === 'tripwire_lexicon'` earns the amber attention register — *an EMERGENCY was destroyed* — and amber, never alarm (§2.3: alarm is truth-of-breakage; nothing is breaking NOW, a human is owed a judgment). **AND THE `readmittable` FALSE ROW IS SHOWN WITH NO BUTTON**, so the face can never offer an act that would fabricate a report out of a staged event. **`overflowed` IS NOT SMOOTHED:** the act's answer travels up to the section, because the row drops off either way and *back in the queue* and *on the desk* are two different facts. | **✅ RULED — 2026-08-14 (C5-8, THE FIFTH COUNCIL), verbatim: *“§11-A42: the quarantine gets A CARD IN THE ESCALATIONS GRAMMAR”*** — reusing the last-inch surface's exact shape, inventing no visual language he did not draw. Questions (1) and (2) answered in one line; question (3) — *every word on it would be mine* — is what remains, and it is below. **AND THE SEAL HE OWED IT CAME IN THE SAME SITTING: C5-7, *“a named human's reversal of the machine's destruction belongs in the sealed chain, not only on the row”*** — minted as `quarantine.readmitted` in **0102**, its own namespace, CARD-SCOPED against the card the re-entry mints, staged by `readmit_quarantined` in the SAME transaction as the CAS and the re-entry, actor = the witnessed human. The chain now shows a HUMAN beside the reporter's `report.received`. <br>**⚑ THE PROSE PROBLEM, DECIDED WHERE IT COULD BE AND FLAGGED WHERE IT COULD NOT — this is question (3)'s answer and it is two halves.** **(a) THE MACHINE'S `reason` IS RENDERED VERBATIM, IN THE MACHINE VOICE, AND THAT IS A MEASUREMENT NOT A CHOICE.** Its domain is UNBOUNDED — the next migration's exception class is already in it — so no lexicon can ever be TOTAL over it, and a partial map is worse than none: the misses render bare anyway while the hits look authoritative. It therefore stands raw in `.escwho`, the same MONO slot the last inch gives the member ref, under §3.1's own law (*JetBrains Mono speaks only what the machine produced*). `quarantine_read.py` already refused to re-word it and said why: the P1's whole shape was a reason FALSE about the payload it filed, and judging that claim is the operator's entire job — a surface that smoothed it would destroy the only evidence the judgment rests on. Held by `test_console_design.py::test_the_MACHINE_COMPOSED_reason_stays_in_the_MACHINE_VOICE` (the mono slot, and NO lexicon read on this surface) and from the DOM side by `Quarantine.test.tsx`. **(b) EVERY OTHER HUMAN SENTENCE ON THIS CARD IS MINE, LISTED HERE FOR YOUR HAND** — the §11-A32 precedent (the freeze switch's unruled wordings), and they are chrome rather than wire words, so R8's map does not reach them: the count line *“N destroyed · never became a report”*; the kicker *“destroyed”* / *“emergency lane · destroyed”*; the meta's *“the payload names no channel”* and *“destroyed <age> ago”*; the act's label *“Why this should not have been destroyed, in your words”*, its button *“Hold to put it back”*, its accountability line *“re-admitted by <name> · reason required · sealed”*, its weight-note *“It goes back through the real intake door”* / *“the cap and the lexicon decide again — it does not jump the queue”*; the calm *“The machine has destroyed nothing that is still unreconciled”*; the un-readmittable line *“Not a queued report…”*; **the act's no-seat sentence *“Asking is free; acting signs your name. Sign in to put this back.”***; **the section's `aria-label` *“Destroyed — what the machine could not process”***; the four read states — **the amber admission *“what the machine destroyed could not be read from this seat”*, the 401 *“no operator is signed in — what a campus destroyed answers only to a witnessed seat”*, the fallback *“the read failed (&lt;status&gt;)”* and *“the read answered with no record”*** — and the `overflowed` note. **⚑ THE THREE IN BOLD ARE THE F4 REPAIR, BROUGHT LEVEL WITH THE FILE IN A43's SEATING ACT (`A43-RAT 2026-08-15`), and the drift was ONE-DIRECTIONAL: this list under-enumerated by three and misquoted nothing.** The `.unsigned` line was the near-miss — the *built* column names that atom as taken from `Escalations.tsx` and this column then forgot it; the `aria-label` is the whole surface's NAME to a screen-reader user and appeared in no register at all; and *“the amber read-failure”*, singular, was four distinct sentences on four branches wearing one name. A register that has quietly fallen behind the code is the exact class `test_console_lexicon.py` exists to refuse one layer down. **Every one is written to say what happened to the RECORD and never what any person was or was not told** — that is the T1 question you reserved at C4-3, and this card answers it in neither direction. <br>**⚑ ONE THING C5-7 DOES NOT YET REACH, AND IT IS YOURS: a re-admission the cap OVERFLOWS seals nothing.** That branch mints no card, and 0002's `card_scope` refuses a card-free `quarantine.*` seal — staging one anyway would be refused at the fold and QUARANTINED, a dead-letter row about a dead-letter row. So on that path the human's act stays on the row (0101) exactly as before: no worse than yesterday, not yet the ruling. Two ways close it and both are yours — `quarantine` joins 0002's four card-free namespaces (a CHECK widening, which C5-10's own new discipline says owes an explicit justification), or the seal rides the DRAIN that mints the card, which means carrying a human's act through `intake_overflow.payload` and sealing it inside a worker's transaction minutes later. Pinned by `test_console_quarantine.py::test_an_OVERFLOWED_re_entry_SEALS_NOTHING_and_the_LIMIT_IS_DECLARED`, which goes RED the day it changes. |
| **A43** | **THE SECOND RATIFICATION SITTING — `A43-RAT 2026-08-15`, and this row is the record of what it settled.** `A43_PANEL_SENTENCES.md` carried 23 rows: the refusal panel's sentences (`web/src/console/CaseRoom.tsx`'s `RefusePanel`) and the quarantine card's (all of `web/src/console/Quarantine.tsx`), drafted together under founder ruling P-6 (*“ONE SHEET, BOTH PANELS”*). **These are `BUILD_AUTHORED` CHROME, not wire words** — R8's lexicon has no registry to derive a domain from here, so `lexicon.ts` could not host them and extending it would have reddened its own `extra` assertion. **He ruled all 23 in three rounds and struck nothing.** **ROUND 1 RULED ROWS 1–4 AS CLASSES — F1's scope settled: the class, all five ceremonies** (the sign panel, the last inch's resolve act, the refusal, the re-admission, the freeze switch), because a class ruling either binds all of them or forks the grammar on purpose. **Row 1's unification, and it moves nothing of his:** his two DRAWN forms stand untouched (`signs <name> · reason required · sealed`, L304; and the freeze throw's `signs <name> · reason required · recorded as an episode`, §5.8) — the three acts he did not draw unify on `<past-participle> by <name>`, so *closes as* became **closed by** and *refuses as* became **refused by**, and *re-admitted by* was already the ruled shape. The rule it seats, in one line: **the drawn present-tense form where he drew it; the participle-by form for every act he did not.** **ROUND 2 CUT ONE CLAUSE — the only other wording that moved.** The refusal's `.terms` row read *“A refusal ends this notice. **Nobody is reached**, and it can never be signed or sent afterwards.”* while the weight-note fifty pixels below read *“**Nobody is reached, and this notice ends here.** The hold is the weight.”* — the same thing in the same words, twice. The terms row now carries what only it can carry, PERMANENCE: *“A refusal ends this notice. It can never be signed or sent afterwards.”*, and §5.2's weight-note keeps the consequence. **ROUND 3 RATIFIED THE CARD'S WHOLE READ** including the two sentences no register had ever carried — the section's `aria-label` and the 401 — and §11-A42's held list was brought LEVEL with the file in the same act (F4; the three bolded additions in that row). **SEATED — 40 sentences, each carrying this cite in the surface file where a drawn sentence carries its `L<n>`, and nine of them carrying BOTH** (his drawn clause and the build's tail): **row 1 · the accountability line (`.fill small`, five ceremonies) —** `act:sign.small` · `act:freeze.small` · `act:close.small` · `act:refuse.small` · `act:readmit.small`<br>**row 2 · the reason well's question (`.reasonlabel`, six fillings) —** `ask:sign` · `ask:close` · `ask:refuse` · `ask:readmit` · `ask:freeze`<br>**row 3 · the hold label (`.fill`, six) —** `hold:sign` · `hold:close` · `hold:refuse` · `hold:readmit` · `hold:freeze`<br>**row 4 · no seat, no act (`.unsigned`, five) —** `noseat:sign` · `noseat:close` · `noseat:refuse` · `noseat:readmit` · `noseat:freeze`<br>**rows 5–9 · THE REFUSAL PANEL —** `refuse:title` · `refuse:terms` · `refuse:wnote` · `refuse:wmeta` · `refuse:fallback`<br>**rows 10–13 · THE QUARANTINE CARD's ACT —** `readmit:wnote` · `readmit:wmeta` · `readmit:fallback` · `readmit:noreport`<br>**rows 14–23 · THE QUARANTINE CARD's READ —** `quarantine:aria` · `quarantine:count` · `quarantine:kick` · `quarantine:nochannel` · `quarantine:age` · `quarantine:calm` · `quarantine:unreadable` · `quarantine:401` · `quarantine:readfail` · `quarantine:norecord` · `quarantine:overflowed`<br>**F3 RULED, AND IT IS A RULING RATHER THAN A WORDING — THE MONO VOICE SPEAKS THE MACHINE'S CLASSIFICATION, WHOEVER WORDED IT.** §3.1 says *JetBrains Mono speaks only what the machine produced*, and four slots put build-authored English into that face: `.wmeta` on both panels, `.escwhat`, `.esckick` (and `.termsmeta` on the sign panel). Reading (a) carried: the mono register is the machine's CLASSIFICATION, not its authorship — which is what `Escalations.tsx` has done since R4a and what A42 built on. Reading (b), the literal one, would have moved `unreached` / `destroyed` out of the register that makes them scannable. Recorded here because until this sitting it was a practice nobody had stated. <br>**F2 DOCKETED — THE SIGN PANEL AND THE LAST INCH ARE A43's SECOND HALF, AND THEY ARE LISTED SO THE DOCKET IS A LIST AND NOT A GESTURE.** ~20 build-authored sentences neither panel of this sitting reached, measured: in `CaseRoom.tsx` — *Approve this notice* · *not yet — no human has signed this notice* · *none recorded* · *Nothing has been dispatched for this notice yet.* · *the wire proves &lt;state&gt;, no more — never a read* · *Recipient identities are withheld from this seat* (**his L383 says REPORTER identities — a different noun, and that divergence is part of the docket**) · *no sealed assessment in this notice's lineage — the consequence cannot be stated…* · *cap · channel order withheld from this read — not yet on the wire* · *a to-be-reached count — the audience this signature binds, never a delivery* · *✕ no case* · *No notice has been drafted on this card yet.* · the confession line's two tails; and in `Escalations.tsx` — its calm, its count line, its kicker, its 401 and its `.escmeta`. Two are flagged at §11-A31; the rest are in no register anywhere. **Nothing is blocked by this** — every one renders honestly today — but the true shape of the job is four panels and P-6 bought two. | **THE GUARD IS A NEW SIBLING AND NOT A WIDENING OF THE LEXICON'S, AND THE REASON IS STRUCTURAL.** `test_console_lexicon.py`'s power is a DERIVED domain — it reads the migrations, computes every `<axis>:<literal>` the six registries admit, and holds the map's keys exactly equal to it. Panel chrome has no registry to derive from, so a chrome sentence in `lexicon.ts` would go red on that guard's own *THE MAP CARRIES A WORD NO REGISTRY ADMITS* assertion. What transplants cleanly is the CITE DISCIPLINE, and it is the valuable half: an `L<n>` verified against the locked candidate's actual line, a `RAT` cite verified against this register row. `packages/spine/tests/test_console_panel_sentences.py` is that sibling, **with all four teeth as he ruled them** — PRESENCE (every ratified sentence is really in its file, so a silent re-wording goes red) · CITE SHAPE (`L<n>` or `A43-RAT <date>`, and nothing else, so no hand invents an authority) · AUTHORITY (the `L` cites read against the drawn HTML; the `A43-RAT` cites read against THIS ROW, so a cite the register never recorded is a build granting itself his authority one sentence at a time) · **TOTALITY, HONESTLY BOUNDED** — a JSX-text scan over the two panels ONLY, failing on any human-readable string not in the table, with a count control so a regex gone deaf reds instead of passing over nothing, and its residual named in the docstring rather than claimed closed. The bound is F2's own line: three of the five ceremonies are not on this sheet, and a guard that demanded cites for sentences nobody has ruled on would be a red gate against his own queue. | **DECIDED — by him, in one sitting, three rounds, nothing struck.** What this build did was MEASURE: every user-visible string on the two panels including the branches a happy path never renders (no-seat, disabled, server-refused, 401, non-JSON body, and the row that offers no act at all), the three live sibling ceremonies alongside them because four of the rows were one atom worded four different ways, and §11-A42's held list against the file line by line. **Twenty-one of the twenty-three candidates were the LIVE sentence, put to him for his cite rather than churned** — two asked him to move a word and both said why. The two that moved are the two above. **And the direction of an untouched row was different here from A35 and it was declared before he ruled:** on A35 an untouched row stayed `null` and the surface fell back to the machine's own word; there is no machine word behind panel chrome, so an untouched row here KEPT RENDERING — silence cannot make a button lose its label — which is why a strike was not free on rows 1, 2, 3, 7 and 10 and would have owed a replacement. |
| **A44** | **THE THIRD RATIFICATION SITTING — `A44-RAT 2026-08-16`, and this row is the record of what it settled.** `A44_PANEL_SENTENCES_2.md` carried 24 rows: the SIGN PANEL (`web/src/console/CaseRoom.tsx` outside `RefusePanel`) and the LAST INCH (`web/src/console/Escalations.tsx` whole) — A43's own F2 docket, drafted under his ruling *“the sign panel + last inch get their own short sheet on the same law”*. Sixty-four strings were measured, including every branch a happy path never renders; twelve were already his, five belong to the lexicon or the machine, and forty-seven became the twenty-four rows. **He ruled all 24 in three rounds and struck nothing.** **TWO MOVED A RENDERED THING AND BOTH WERE DECLARED BEFORE HE RULED.** **ROW 2 — ONE HOME.** The act card's kicker hard-coded *Awaiting signature* while its sibling ten lines up asked the lexicon, and `APPROVABLE` renders that panel on BOTH draft and pending-approval — so on a DRAFT the room said two different things about one state, ten pixels apart: the notice card read *drafted, unsigned* and the act card read *AWAITING SIGNATURE*. Both sentences were his; neither was wrong; a second home is how the two-voices drift starts, which is A43 row 2's own rationale, live on this panel. **The words did not change — the SLOT changed where it gets them.** The state leg now asks the one home, the urgency leg stays RAW (his A35 ruling on the whole axis), *harm correction* is untouched. **THE DECLARED BEHAVIOUR CHANGE:** on pending-approval nothing moves; on a DRAFT that kicker now renders *drafted, unsigned*. **ROW 12 — THE DRAWN WORD BACK.** The delivery panel's heading read *Delivery*; L399 draws **`Delivery honesty`**, and §5.6 leans on that name three times (*“the delivery-honesty panel … a required fixture of any surface that sends”*, whose *“content is law, not copy”*). The build had kept the panel's law and dropped the half of the heading that says what the panel is FOR. Restored. **ROW 1 — THE MEASUREMENT, AND THE VERDICT IS THAT THE NOUN IS RIGHT AND THE REGISTER WAS BEHIND.** His drawn pair (L383–384) says *Reporter identities withheld from this seat.*; the build renders *Recipient identities are withheld from this seat*. Four things had moved, not one — the noun, the verb, the *why*, and a dropped clause. **The drawn entry belongs to the case-room's INCIDENT-EVIDENCE column** (its siblings are reports), where the identities held back are the people who REPORTED. **The built entry sits at the foot of the DELIVERY LADDER**, whose rungs are (channel, state) → count, where the identities held back are the people the notice was SENT TO — and `notice_read.py`'s `_DELIVERIES` proves the claim: no recipient ref, no endpoint, no page token, grouped to a count. **The drawn sentence would be factually WRONG in that slot.** His reporter sentence is not missing; its slot is not built. **What HAD fallen behind is §5.6's own component table**, which quoted the drawn pair as what renders — it is brought LEVEL in this same act and now carries BOTH, each with its own cite and its own surface named (the A42 class again, and the second time in two sittings). The dropped clause *· the sealed record binds for everyone* stays OUT, by his ruling. **§11-A31's WORDING HALF IS CLOSED BY ROW 20** — *“One person comes off the last inch”* is the sentence he wants where *“143 phones will ring”* stands one screen over, because §5.2 asks for the consequence IN PEOPLE and here the people are one; a count would render the numeral 1 where the drawing asks for a weight. **A31's LAYOUT half — whether the last inch's act earns its own act CARD — IS EXPLICITLY STILL OPEN.** A sheet of sentences cannot close a flag about a card. **AND THE DOCKET THAT SENT THIS SHEET UNDER-ENUMERATED BY NINE, WHICH IS RECORDED HERE RATHER THAN LEFT TO THE NEXT READER.** §11-A43's F2 list misquoted nothing, but the drift was one-directional — the same shape A43 found in §11-A42. **The nine it never reached:** the CONFIRMED rung's tier line (twin of the presumed one that IS listed) · the terms row's COUNTABLE branch (only the null branch was listed) · the triad's FIVE `.kv` labels · the delivery panel's HEADING · the act card's own KICKER · the WEIGHT-NOTE (drawn — it owed a cite, not a ruling) · the notice card's `h3` · `Escalations`' section `aria-label` · its AMBER read-failure lead. **And two more the docket named only as one word:** its `.escmeta` is FOUR fragments, ruled as four. **Two of the nine are the same two shapes A43 found missing one surface over** — an `aria-label` in no register at all, and a read-failure whose lead sentence was folded into a name — which is why the repair is written as a class. | **SEATED — 46 sentences, each carrying this cite in the surface file where a drawn sentence carries its `L<n>`, and four carrying BOTH.** *One of the 46 carries no ratification cite at all: row 7's weight-note (sign:wnote) is DRAWN L306 in both halves and takes `L306` ALONE, because a RAT cite over a drawn sentence would be the build granting itself an authority it does not need.* **row 1 · the withheld entry (`.entry.withheld`) —** `withheld:said` · `withheld:prov`<br>**row 2 · the act card's kicker —** `sign:kicker` (+ L295)<br>**rows 3–8 · the sign panel —** `sign:title` · `sign:terms` · `sign:noassessment` · `sign:termsmeta` · `sign:wmeta`<br>**rows 9–11 · the triad (five labels ruled AS ONE CLASS, per-instance markers) —** `triad:owner` · `triad:approver` · `triad:reason` · `triad:approved` · `triad:expiry` · `triad:unsigned` · `triad:noexpiry`<br>**rows 12–15 · the delivery-honesty panel —** `delivery:kicker` (+ L399) · `delivery:none` · `delivery:confirmed` · `delivery:presumed` · `delivery:said` · `delivery:fate`<br>**row 16 · the confession linkage —** `confession:lead` · `confession:sealed` (+ L410) · `confession:unreadable`<br>**rows 17–19 · the room's two read states and the card's name —** `case:nocase` · `case:nonotice` · `case:h3`<br>**rows 20–21 · the last inch's act —** `close:wnote` (+ L306) · `close:wmeta`<br>**rows 22–23 · the last inch's five read states and its NAME, ruled AS ONE CLASS —** `esc:kick` · `esc:calm` · `esc:count` · `esc:unreadable` · `esc:401` · `esc:aria`<br>**row 24 · the `.escmeta`, ruled as FOUR —** `escmeta:owner` · `escmeta:nocontext` · `escmeta:harm` · `escmeta:waiting`<br>**A43 §2.4's FALLBACK CLASS, SEATED — it was ruled at that sitting and owed only its cite, six instances over two files —** `sign:fallback` · `case:readfail` · `case:norecord` · `close:fallback` · `esc:readfail` · `esc:norecord`<br>**THE GUARD WIDENED IN SEVEN MEASURED PLACES, and `packages/spine/tests/test_console_panel_sentences.py` is where every one of them is stated.** (1) **The bound moved from two panels to THREE SURFACES WHOLE** — `refuse_panel()` is RETIRED, because its only reason was *“the rest of that file is F2's docket”* and he has now ruled that docket. (2) **The count control was RE-MEASURED at the new tip, never guessed** — that is the whole point of a count control. (3) **`_LITERAL` gained a JSX-ATTRIBUTE arm**, and this is the one that mattered: row 1's entire sentence lives in `<Entry>`'s `said` / `tier` props, so without the arm the most carefully measured row on the sheet would have ratified UNGUARDED. (4) **The concatenated-throw residual has its FIRST LIVE INSTANCE and is named rather than folded** — the last inch's 401 is two adjacent literals and the Error arm captures only the first chunk. (5) **`design_row()` reads PER SITTING** — §11-A43 and §11-A44 each answer for their own cites, so a key ruled at one ceremony cannot be covered by the other's row. (6) **`Entry.tsx` stays a NAMED residual** (flag F-A): two of its three minted strings are DRAWN L382, and only its `withheld · ` prefix is build-authored. (7) **`ConsoleShell.tsx` was deliberately NOT widened into**, and that is A44's own docket — §11-A32's five sentences plus a SEVENTH fallback, *the switch was refused ({status})*, which A43's six-member fallback class never measured. A guard demanding cites for sentences nobody has ruled on would be a red gate against his own queue. | **DECIDED — by him, in one sitting, three rounds, nothing struck.** Twenty-one of the twenty-four rows were the LIVE sentence put to him for his cite rather than churned; two asked him to move something and both said why; one needed no ruling at all. **FOUR FLAGS ARE CARRIED OPEN AND NONE WAS ASKED IN THE SITTING.** **F-A — THE REPORTER SENTENCE HAS NO HOME YET, AND ONE DAY IT WILL:** when the evidence read lands, the delivery panel carries TWO withholdings and his L383 sentence gets its slot; the ruling then is whether it returns verbatim and whether the two withheld entries share one shape. Recorded so the noun is never “tidied” by a later hand reading §5.6 and thinking the build made a typo. `Entry.tsx`'s minted `withheld · ` prefix rides here too. **F-B — TWO OPEN FLAGS ARE TOUCHED AND NEITHER IS CLOSED:** §11-A28 asks what the cap is and where it is read (row 6 ruled the sentence that ADMITS the cap is missing, not the cap), and §11-A31's layout half stands as written above. **F-C — TWO SENTENCES RENDER IN NO DESIGNED FACE AT ALL, AND IT IS AN ACCIDENT, SO IT GOES TO A DESIGN PASS AND NOT TO A QUIET RE-STYLE.** Measured: the case-room's failure line `<div class="who">` (*✕ no case*) gets NO rule, because the sheet scopes `.who` to `.console .lentry .who` and this one is inside `.caseroom`; and its empty-state twin (*No notice has been drafted on this card yet.*) is a bare `<p>`. Both inherit `.console`'s full-ink body face, so **the case room's failure sentence and its empty sentence are LOUDER than every sibling state on this console** — `.escrefused` is amber `--fs-caption`, `.esccalm` is `--ink-soft`, `.nodeliv` is `--ink-muted`. Their WORDS are ruled (rows 17 and 18); their FACE is his. **F-D — §5.3's FIXED ORDER IS kicker → title → DRAFT WELL → terms → action row, AND THERE IS NO DRAFT WELL.** `.well.draftwell` (L297–299) appears nowhere in `web/src/`, and `CardNotice` carries no body field — **the read does not serve the notice's words at all**, so the drawn well has nothing to fill: §5.3 names a draft well that does not exist, and the operator signs a notice whose text is not on the card. `CaseRoom.tsx` says *“YOU APPROVE WHAT YOU ARE LOOKING AT”* and this is the one part of that claim the surface cannot currently keep. **A BUILD, and his to order** — not a sentence, not a row, and named here rather than sat on. |
| **A45** | **THE FOURTH RATIFICATION SITTING — `A45-RAT 2026-08-20`, and this row is the record of what it settled: THE WORDS A FRIGHTENED PERSON READS.** `A45_NOTICE_TEMPLATES.md` carried the seven notice-template candidates (`spine.notice_templates`, 0103 — one per reachable `(urgency, harm_correction)` shape), a three-round plan of nine questions, and the two rulings the words depended on. **He ruled all ten in session, 2026-08-20, and struck nothing; all seven bodies ratified AS BUILT, VERBATIM** — seated as `notice-templates/v1` by **0104**, `FOUNDER_RATIFIED`, cite `A45-RAT 2026-08-20`, and **machine-verified byte-for-byte** against the vault record (`1_Truth/decisions/2026-08-20-A45-sitting-the-words-a-frightened-person-reads.md`, vault `0fdd352`; `test_notice_templates.py::test_the_SEVEN_ratified_rows_are_HIS_byte_for_byte`, 7/7). **THE RULINGS:** Q1 (F-A45-1) **(a) an OPERATOR-TYPED instruction slot** — a NAMED HUMAN types the instruction into a declared slot, shown in the draft well, signed for at approval; D-086 bans a MODEL authoring, never a human, and this is what his drawing depicts · Q2 (F-A45-5) **the 911 line on the five** (critical · urgent · unclassified · both corrections; not elevated, not routine) · Q3 **seven rows, no collapse; the unclassified admission stands** · Q4 **the key `(urgency, harm_correction)` RATIFIED** (`safety_adjacent` stays a DELIVERY fact; the leaf is F-A45-2's own sitting) · Q5–Q8 **rows 1–7 ✓** — *may be* stands on row 1 (the hedge is about the reader), *nobody is being hurt while it waits* stands on row 4 (the band's own commitment), the unclassified admission stands on row 5, *someone is being harmed by what we got wrong* stands unsoftened on row 7 · Q9 (F-A45-4) **the signature is the INSTITUTION ALONE** (`{campus}` = `spine.tenants.display_name`; no department word invented). **THE HONEST CONSEQUENCE OF Q1(a), DECLARED NOT SMUGGLED:** the seven bodies ratified WITHOUT an `{instruction}` slot — WHERE it sits in each body, what an EMPTY slot renders, and the guard on a human's typed text are wordings he has not seen (sheet law 6). That is **`notice-templates/v2`**, one follow-on page, and it lands WITH D-086 piece 2 because the typed text must enter `artifact_hash` before signature — it cannot land before the binding exists. **THE SHEET'S CLOSE:** `ub.band.critical.02` → **URGENT** on his ruling (a dark library with no person named is not a named person in danger NOW; the ratified text's first line is *judge by what happens to A PERSON*); the case converted with `case_ruled = A45-RAT 2026-08-20`, the `needs_his_ruling` mark lifted, and the countable critical set is pinned BY ID in `test_corpus` (two: `ds.silence.critical.01` · `ub.band.critical.01`) — **measured at seating, because the sheet's own "ONE counted case" was already stale on disk**, a fact recorded append-only in the vault record. | **⚑ STILL OWED AFTER THIS SITTING, NAMED:** **F-A45-6** — the AC-7 readability floor has a corpus with no guard over it (the candidates cleared FK 4.87 / 100% ≤ 20 words by MEASUREMENT; the scan does not reach the store) · **F-A45-8** — where ratification lives (`authority` on the row, as built, vs a column on `spine.releases`): HIS fork, one migration either way · **F-A45-2** (what changed has no word — the leaf reaches no table) and **F-A45-3** (the correction names no place) stand as reported · **the v2 instruction-slot sheet** rides piece 2. | **✅ RULED — 2026-08-20, in session, ten selections on the sheet's own round plan.** The first sentences this machine will ever put in front of a real person were drafted by a hand, bounded by what the record actually knows, and made law by the founder's mark — and where the record does not know what to tell a person to do, a named human is the only one who may say more. |

---

## 12 · THE MACHINE-PROOF

`packages/spine/tests/test_console_design.py` — stdlib only, no container, no
network. It reads `web/src/console/console-tokens.css` for everything about
the palette itself, and — for items **6**, **7** and **9**, the three laws
about what a *builder* writes — **every file in `web/src/console/`**. It
fails RED on:

1. any `@contrast-dark` / `@contrast-light` pair under its declared floor
   (real WCAG 2.x relative-luminance math, alpha-composited where the ink is
   translucent);
2. an **empty** ledger, a theme that redeclares tokens with no pairs declared
   against it, or **either theme declaring other than 34 pairs** — *silence is
   never a pass, and neither is a ledger that quietly shrank*;
3. a light pair **not mirrored** in dark;
4. regression of **A1**, **A2** or **A9** — the three proven defects are
   re-measured on the candidate's original values and must still fail;
5. **the tightest translucent pair drifting off its exact value** —
   `--on-seal-soft` on `--seal` is pinned at **4.64:1 ± 0.05**, not merely
   ≥ 4.5. Every other assertion here is an inequality, and an inequality
   cannot tell a composited ink from a raw one: delete the alpha blend and
   that pair reads 7.79:1 — a *better* number for a colour that is not on
   the screen;
6. a colour literal outside the token sheet (the palette has exactly one
   home) — in **any** form a builder can write one: hex, `rgb`/`hsl`,
   `hwb`, `lab`/`lch`, `oklab`/`oklch`, `color()`, `color-mix()`,
   `light-dark()`, or a CSS named colour. This guard has read the whole
   directory since it was written (phase 1b landed ConsoleShell.tsx + its
   css + test — and it CAUGHT the test's own prose on first contact: the
   word "green" in a comment; reworded rather than carved out, because a
   prose exemption is how the one-home rule dies), and a second test proves
   the regex itself catches every form and cries wolf on none;
7. a `font-family` that is not one of the two voices — **including a LITERAL
   family sitting in the `font:` shorthand's family slot.** That slot took
   nothing but `var()`s until phase 2: `font: 500 var(--fs-meta)/1.7 "Comic
   Sans MS"` offered the check nothing to iterate and carried no raw px, so
   it passed both this item and item 9 while the loop's own comment named it
   as "where a third face would actually sneak in". The shorthand must now
   **end** in `var(--ui)` or `var(--mono)`;
8. **a `prefers-reduced-motion` block that reaches the two safety durations**
   (§7.5) — every duration-cutting selector must exempt `data-safety-motion`,
   the block may not redeclare a `--dur-*` token, and `--dur-hold-sign` /
   `--dur-freeze-throw` are pinned at 900ms / 3000ms;
9. **a font size that is not a rung** — the `--fs-*` set must be exactly the
   closed ladder §3.2 records, no file may write a raw `px` size beside it,
   and **no file OTHER than the sheet may mint a `--fs-*` at all.** The
   second half is phase 2's: the set was pinned in the sheet while the
   value scan accepted anything spelled `var(--fs-…)`, so `--fs-huge:44px`
   declared in a component sheet was a twentieth rung with a rung's name;
10. **a `style=` attribute in any console `.tsx`.** Items 6, 7 and 9 read CSS
    syntax, and JSX writes CSS in camelCase — `style={{ fontSize:'21.3px' }}`
    walked past both font guards. **This is not hypothetical: the candidate's
    own L352 carries `style="font-size:12px"` on the rail's `AI spend` row**,
    so faithful transcription is the path in. The guards now normalise
    `fontFamily`/`fontSize` before reading, and the attribute itself is
    refused outright — a guard per property is a race the properties win, and
    an inline style is invisible to the contrast ledger either way.
11. **an act's clock that does not match the ring it draws.** Item 8 pins
    `--dur-hold-sign` and `--dur-freeze-throw`, so the *rings* can be trusted
    — but the `setTimeout` in the component is what actually **commits the
    act**, and it lives in a layer no CSS scan reaches. Cut it to 1ms and the
    ring still crawls for its full duration while the act has already landed:
    §7.5's deliberation time deleted in the one place it decides anything.
    **The guard reads BOTH drawn clocks since R2** — every `HOLD_MS` (bound to
    `--dur-hold-sign`, 900ms) and every `FREEZE_HOLD_MS` (bound to
    `--dur-freeze-throw`, 3000ms) in `web/src/console/*.tsx` — and it **fails
    when either name is missing**, because a guard with nothing to check
    passes exactly like one that checked. The freeze constant carries its own
    NAME for a load-bearing reason: called `HOLD_MS`, the gravest act in the
    product would have been bound to the wrong drawing and a 900ms kill switch
    would have passed green.

**AND A TWELFTH LAW LIVES IN ITS OWN MODULE —
`packages/spine/tests/test_console_lexicon.py` (R8).** The eleven above guard
what a builder *writes*; this one guards what the console *says a wire word
means*. It re-derives, from `db/migrations` alone, every word the six
registries admit — `spine.event_literals`' 81 seeded literals plus the CHECK
vocabularies of `notices.state`, `notices.urgency`,
`delivery_projections.state`, `delivery_projections.channel` and
`restore_reach_tasks.reason` — and holds that set, minus the five raw words,
EQUAL to `web/src/console/lexicon.ts`'s domain. It fails RED on: a word the
schema gained with no entry (it renders bare and nobody is asked to rule on
it); an entry for a word no registry admits; **a sentence with no cite of
either lawful shape** — a drawn `L<n>` or the sitting that ratified it,
`A35-RAT <date>`; **a cite whose line does not actually contain those words**
— it reads the locked candidate's own HTML, so "his, verbatim" is measured and
not asserted; **a ratified cite the register does not record** — §11's
`A35-RAT` row must name exactly the words the sitting settled, the sentences
citing it plus the two it ruled raw, so `A35-RAT` cannot be a string any hand
types above a sentence it wants to keep; a `BUILD_AUTHORED` declaration that
is empty, false, or missing — **and, now that the declaration is gone because
its last two entries were ratified, an entry still MARKED build-authored with
no declaration to name it**; §11-A35's list drifting from the map's `null`
keys; and **a console surface falling back from a lexicon read to prose
written at the call site**, which is the defect R8's sweep left alive in
exactly one place (the fate row's `"… · did not reach the channel"`, retired
when `delivery:failed` was ratified) and the one this scan now refuses
structurally — it reads all seven `??` sites on the four surfaces, unqualified,
because a scan anchored on `sentence(` would have watched that slot and never
seen it. **It reads the LAST declaration of a CHECK, not the first**, and that is
load-bearing twice over: 0006 declared six delivery states and 0070 declared
nine, 0091 declared two restore-reach reasons and 0094 declared three. Its
statement anchor and its comment-strip are load-bearing too — 0069's
send-attempt table references `spine.notices` and carries its own `state IN`,
and 0091's CHECK has a `(ARCH:803-807)` inside it whose paren ends an
unstripped value scan on an EMPTY vocabulary. Both mutations were driven and
both go RED. **The `DELIBERATELY_RAW` set is PINNED to its three keys and its
cite check is word-bounded**, because an exclusion SHRINKS the domain and is the
one input here a hand writes freely — a cold door added a fourth whose cite
matched only as a substring (`draft` inside *"is drafted"*, L289) and this
file stayed green. **The two words he RULED raw are pinned in their own set
(`RULED_RAW`), not filed beside those three**, and the split is measured
rather than tidy: a drawn-raw word pays for its exclusion with lines of the
candidate that carry it, and `urgency:elevated` appears nowhere in the
candidate while `urgency:routine` appears only as ordinary English (L291,
L314). Filing them above would have cost either a cite that reads verified and
is false, or that cite check branched to skip two of its members — a guard
bent around a ruling. The drawn-raw pin did not move; the new one moves with
the ruling and cites it.

**AND IT STATES ITS OWN TWO CEILINGS, because a guard that hides them is
worse than one that does less.** (i) **It proves his words are on the line
cited; it cannot prove the line belongs to that literal.** Reading L426's *Case
opened* onto `report.received` — rather than onto some other word — is a HUMAN
reading, and the two the map makes are recorded in §11-A35 for exactly that
reason. (ii) **Totality is over the MAP, not over the call sites.** It proves
every registry word HAS an entry; nothing proves a surface ASKS. A component
that renders a registry word without calling `sentence()` is invisible here —
`Escalations.tsx`'s `.mono` urgency span is the live inert case (lawful today: §5.8's
machine voice, and the two words it can carry are drawn raw), and it is inert by
review, not by proof.

**Items 7, 9 and 10 got a STRING-FED DOOR in phase 2**, on item 6's own
precedent (`test_the_literal_guard_CATCHES_every_form_it_claims_to`): the
font scans were split into functions a test can feed the exact mutations to,
and all three sneaks above were verified GREEN against the pre-cure guard and
RED against the cured one. A scan is only ever as good as its regex.

**Items 7 and 9 only reached the directory when a door asked them to.** Both
were reading `console-tokens.css` alone — the one file in the console where a
builder never writes and a rung is only ever *declared* — so
`font-family:"Comic Sans MS"` and a raw `21.3px` in `console-shell.css` sat
under a fully green run of this file, and `console-shell.css:14-16`'s own
claim ("no font size that is not a rung") was a sentence rather than a fact.
Item 6 had been pointed at the whole directory from the start; 7 and 9 are now
pointed the same way, and the mutation that was invisible to both is the
mutation that turns them red.

**Why Python and not vitest:** `web/` sits outside every gate — CI runs
`python evals/run_evals.py`, whose GATES are three Python commands, and
`web/src/a11y.test.tsx:25–29` says so in its own words: *"`npm test` is a
command a human must remember."* A Python module under
`packages/spine/tests/` is **auto-discovered** by `evals/statespec_shards.py`
(`GLOB = "test*.py"`, round-robin partition, `check_complete` refuses to run
if any discovered module is unassigned) — so this witness **rides the existing
gate today, with zero edits to `evals/`.**

**And it closes a hole nothing else can reach:** `a11y.test.tsx:141–144`
records that under jsdom, colour-contrast is `incomplete`, not a pass —
axe *cannot* check contrast in this harness. A token-level proof is the only
layer that can.

---

*Extracted 2026-08-11 from the locked candidate. Where this file and the
HTML disagree, the HTML is the founder's hand and wins — tell me and I will
re-extract.*
