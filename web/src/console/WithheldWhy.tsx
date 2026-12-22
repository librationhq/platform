// Issue 515 & Issue 873: operator-only labels for did-not-go delivery rungs on
// the Case Room ladder — non-STOP withheld causes
// (`delivery_projections.state = 'endpoint_suppressed'`, `notify/withheld.py`)
// and wire-refused delivery rungs (`DeliveryRung.refused`,
// `notify/send.py::Unsendable.kind`, including composed issue 483 ended notices).
//
// Routine operator labels under Founder Ruling B6 / F5 (`PANEL-SITTING-1`),
// carrying the `DRAFT, not locked` mark. Genuine non-refused SMS `opted_out`
// rows remain routed exclusively through `lexicon.ts`
// (`'delivery:endpoint_suppressed'`, L355 verbatim) in `CaseRoom.tsx`; this
// module never duplicates founder-drawn STOP prose and never claims a person
// texted STOP or read a message.

export const DRAFT_MARK = 'DRAFT, not locked'

export type WithheldWhyKey =
  | 'opted_out'
  | 'no_endpoint'
  | 'declaration_revoked'
  | 'sibling_delivered'
  | 'notice_resolved'
  | 'notice_expired'
  | 'notice_dispatch_expired'
  | 'unclassified'

/** Non-STOP operator labels covering every cause in
 *  `packages/spine/notify/withheld.py` (`WHY` + `UNCLASSIFIED`).
 *  `opted_out` here serves non-SMS channels (e.g. email, voice, push, in_app)
 *  and wire-refused ended rows; non-refused SMS `opted_out` renders
 *  founder-locked L355 from `lexicon.ts`. */
export const WITHHELD_WHY_LABELS: Record<WithheldWhyKey, string> = {
  opted_out: 'opted out on this channel — honored ahead of the roster',
  no_endpoint: 'no contact address on file for this channel',
  declaration_revoked: 'declaration was revoked — withheld before sending',
  sibling_delivered: 'not sent — carrier reported delivery on another channel first',
  notice_resolved: 'withdrawn before sending — notice ended by a human',
  notice_expired: 'withdrawn before sending — notice ended on its clock',
  notice_dispatch_expired: 'withdrawn before sending — notice expired during dispatch',
  unclassified: 'withheld — reason not classified on the record',
}

export type WireRefusedKey =
  | 'seal'
  | 'belt'
  | 'legacy'
  | 'malformed'
  | 'no_artifact'
  | 'no_snapshot'
  | 'no_reason_refs'
  | 'unclassified'

/** Operator-only labels covering every concrete `Unsendable.kind` in
 *  `packages/spine/notify/send.py` plus the `unclassified` fallback (issue 873,
 *  Founder Ruling B6/F5, DRAFT, not locked). None ever claims a send,
 *  delivery, read, or recipient STOP opt-out. */
export const WIRE_REFUSED_LABELS: Record<WireRefusedKey, string> = {
  seal: 'wire refused — signed words do not match the approval hash',
  belt: 'wire refused — signed artifact does not match this notice',
  legacy: 'wire refused — approval predates signed words',
  malformed: 'wire refused — approval artifact is missing fields needed to verify its seal',
  no_artifact: 'wire refused — no signed approval artifact on the record',
  no_snapshot: 'wire refused — signed audience snapshot is missing',
  no_reason_refs: 'wire refused — signed audience snapshot names no recipient traces',
  unclassified: 'wire refused — refusal reason not classified on the record',
}

/** True iff the wire reported a refusal kind on this delivery rung. Fails
 *  closed on any non-empty string (including whitespace/control-only or
 *  unknown values) AND any malformed non-string runtime value (e.g. number,
 *  object, array, boolean `true`) so a corrupted payload can never drop a
 *  refusal, leak into `.entry.presumed`, or falsify SMS STOP. */
export function hasWireRefusal(refused?: unknown): boolean {
  return refused !== null && refused !== undefined && refused !== '' && refused !== false
}

/** Normalize any wire `refused` kind onto the closed `WireRefusedKey` set
 *  (using `Object.hasOwn` so prototype keys such as `toString`, `__proto__`,
 *  and `constructor` and non-string runtime values fall back safely to
 *  `unclassified`). */
export function normalizeWireRefusal(refused?: unknown): WireRefusedKey {
  if (typeof refused === 'string' && Object.hasOwn(WIRE_REFUSED_LABELS, refused)) {
    return refused as WireRefusedKey
  }
  return 'unclassified'
}

/** Grouping and React-key discriminator for wire-refused fate rows: empty
 *  string when not wire-refused; normalized `WireRefusedKey` otherwise. */
export function wireRefusalKey(refused?: unknown): string {
  return hasWireRefusal(refused) ? normalizeWireRefusal(refused) : ''
}

/** Plain operator label for a wire-refused kind (`DRAFT, not locked`). */
export function wireRefusalLabel(refused?: unknown): string {
  return WIRE_REFUSED_LABELS[normalizeWireRefusal(refused)]
}

/** Normalize any wire `why` value (including null, undefined, blank, unknown,
 *  or Object.prototype property names) onto the closed `WithheldWhyKey` set. */
export function normalizeWithheldWhy(why?: string | null): WithheldWhyKey {
  if (typeof why === 'string' && Object.hasOwn(WITHHELD_WHY_LABELS, why)) {
    return why as WithheldWhyKey
  }
  return 'unclassified'
}

/** Grouping and React-key discriminator for fate rows in `CaseRoom.tsx`:
 *  SMS `opted_out` (`isStop === true`) stays in its own bucket; every other
 *  `endpoint_suppressed` row groups by its normalized withheld cause; other
 *  fates (`failed`, etc.) carry an empty cause key. */
export function withheldCauseKey(
  state: string,
  why: string | null | undefined,
  isStop: boolean,
): string {
  if (isStop) return 'stop'
  return state === 'endpoint_suppressed' ? normalizeWithheldWhy(why) : ''
}

/** Plain operator label for a non-STOP withheld cause (`DRAFT, not locked`). */
export function withheldCauseLabel(
  why?: string | null,
  _channel?: string,
): string {
  return WITHHELD_WHY_LABELS[normalizeWithheldWhy(why)]
}

/** Inline label rendered inside a non-STOP `.fate.held` row of `CaseRoom.tsx`,
 *  carrying the F5 `DRAFT, not locked` mark beside the operator label. */
export function WithheldWhyLabel(
  { why, channel }: { why?: string | null; channel: string },
) {
  return (
    <>
      {withheldCauseLabel(why, channel)}
      {' · '}
      <span className="exportnote">{DRAFT_MARK}</span>
    </>
  )
}

/** Inline label rendered inside a wire-refused `.fate.gone` row of
 *  `CaseRoom.tsx` (issue 873), carrying the F5 `DRAFT, not locked` mark. When an
 *  ended notice's `endpoint_suppressed` rung also carries a wire refusal
 *  (composed issue 483 + issue 873), preserves BOTH the wire refusal label AND the
 *  withheld cause so ending the notice never erases the refusal. */
export function WireRefusedLabel(
  { refused, state, why, channel }:
  { refused?: string | null; state: string; why?: string | null; channel: string },
) {
  const refusal = wireRefusalLabel(refused)
  const withheld = state === 'endpoint_suppressed'
    ? withheldCauseLabel(why, channel)
    : null
  return (
    <>
      {withheld ? `${refusal} · ${withheld}` : refusal}
      {' · '}
      <span className="exportnote">{DRAFT_MARK}</span>
    </>
  )
}
