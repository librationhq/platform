// Issue 515: operator-only labels for withheld delivery rungs
// (`delivery_projections.state = 'endpoint_suppressed'`) whose recorded cause
// (`packages/spine/notify/withheld.py`) is NOT an SMS STOP opt-out.
//
// Routine operator labels under Founder Ruling B6 / F5 (`PANEL-SITTING-1`),
// carrying the `DRAFT, not locked` mark. Genuine SMS `opted_out` rows remain
// routed exclusively through `lexicon.ts` (`'delivery:endpoint_suppressed'`,
// L355 verbatim) in `CaseRoom.tsx`; this module never duplicates founder-drawn
// STOP prose and never claims a person texted STOP.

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
 *  `opted_out` here serves non-SMS channels (e.g. email, voice, push, in_app);
 *  SMS `opted_out` renders founder-locked L355 from `lexicon.ts`. */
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
