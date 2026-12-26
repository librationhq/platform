// ISSUE 1090: on the console's row screens, each control in a row says, in the
// accessibility tree, which row it acts on.
//
// An operator who uses a screen reader moves through the console by its
// controls, or opens a list of them. She hears a control's name and its
// description, never the row drawn above it. Before this change two open pages
// each said "Hold to acknowledge the page", two record requests each said
// "Answer", two notices in flight each said "Hold to resolve the notice": she
// heard the act and never the page, the request or the notice it lands on.
// Pull request 1080 cured the last inch alone (`Escalations.row-names.test.tsx`).
//
// Everything below drives the PRODUCTION router and shell, with `fetch`
// answered by one hand-written world (the pattern of `ConsoleDrafts.test.tsx`)
// in which every row kind with an act appears on two rows that differ in the
// identity they show and are alike in everything else. Refs and ids are
// fictional.
//
// THE TABLE collects every control the room shows (buttons, text, choice and
// number boxes, and each confirm step's group, opened with Enter) from the
// accessibility tree as testing library computes it, and holds each one either
// to a named exemption or to all of these:
//   - its name is its row's name source, then its own label as it reads with no
//     row reference (so the label is kept whole);
//   - its description is its row's description source, then the weight-note
//     beside it when it is a hold;
//   - every id it references resolves inside its own innermost row (never a
//     row nested in it: a request's folded members are rows of their own);
//   - a text box's name is the same before and after she types;
//   - no id in the document repeats;
//   - two controls share a name and a description only when their rows render
//     the same text, and in a row kind that leads its name with an identifier
//     (pages, assignments, requests, floods, audiences, Holds notices, Holds
//     tasks) two rows that render different text never share a name;
//   - her words, and a request's tripwire and flood lines, are in no name and
//     no description, whole or in part.
// It fails when a control is neither named by its row nor exempt, when a row
// kind the world serves with an act yields no control on a row, and when a
// control of a role it does not read is on the page.
//
// WHAT IT CANNOT SEE: a list this world does not serve (a row kind added with a
// read it does not answer); speech output and browse-mode reading order (this
// is testing library's computation, not a screen reader); and the case room's
// notices, whose sign and refuse wait for issue 493 and are exempt here. Two
// rows that render the same text read the same (issue 1128): the twins below
// are allowed to share, and nothing here tells them apart.
//
// Ways it can fail, each driven below: row two references row one's headline;
// an id is keyed by list position (the first row of every list dropped at
// once: each control that stands keeps its ids), or by a field rows share
// (two live notices on one audience slot; two cards' audiences, each from 0,
// in one document); a parent request's control points into
// its folded child; one identity shown on two screens (one card on Dispatch and
// Holds, one notice in the case room and in Holds, a page whose subject is a
// Holds task) yields one id twice; an exempt control rendered by a changed
// component (the overlay row's acts, the assign form, Cancel) gains a name or
// a description; after an act lands and the re-read drops
// that row, the next row's controls name the wrong row; a text box labelled by
// itself, so her typed words become its name; ages and "ack due" moving with
// the wall clock (the time is fixed, and holds advance on fake timers switched
// on after the world has mounted); a seat the record-requests read refuses
// (403), for which the table neither demands its controls nor passes over the
// other screens; a refused act, after which the row stays and is still named.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import type { CardNotice } from './CaseRoom'
import type { DispatchAssignment, DispatchFollowUp, DispatchPage, OpenDispatch } from './Dispatch'
import type { Escalation } from './Escalations'
import { HOLD_MS, Holds } from './Holds'
import type { CardHolds } from './Holds'
import type { Quarantined } from './Quarantine'
import { router } from '../router'
import './ConsoleShell' // before the first test: /console loads it on demand

const NOW = new Date('2026-11-30T12:00:00.000Z')
const AT = '2026-11-30T11:00:00.000Z'
const DUE = '2026-11-30T11:30:00.000Z'

/** A seat the record-requests read answers (a shield seat), and one it refuses. */
const SHIELD = {
  operator_id: '00000000-0000-4000-8000-0000000000cc',
  handle: 'shield-officer',
  display_name: 'Shield Officer',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Shield Officer',
}
const DEAN = {
  operator_id: '00000000-0000-4000-8000-0000000000aa',
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Dean Rivera',
}
const COLLEAGUE = 'a colleague already answered this one a moment ago'

// ONE card shown on Dispatch (an assignment's headline, the pages' card) and
// on Holds; the two pages' subjects are Holds' two open clocks; the first
// notice in flight in Holds is also listed in the case room.
const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
const WO_LINKED = 'eeeeeeee-0000-4000-8000-000000000077'
const CARD_2 = 'eeeeeeee-0000-4000-8000-000000000002'
const CARD_3 = 'eeeeeeee-0000-4000-8000-000000000003'
const CARD_4 = 'eeeeeeee-0000-4000-8000-000000000004'
const TASK_1 = 'bbbbbbbb-0000-4000-8000-000000000001'
const TASK_2 = 'bbbbbbbb-0000-4000-8000-000000000002'
const LIVE_1 = 'aaaaaaaa-0000-4000-8000-000000000011'
const LIVE_2 = 'aaaaaaaa-0000-4000-8000-000000000012'
const DRAFT_1 = 'aaaaaaaa-0000-4000-8000-000000000021'
const DRAFT_2 = 'aaaaaaaa-0000-4000-8000-000000000022'
const PAGE_1 = 'cccccccc-0000-4000-8000-000000000011'
const PAGE_2 = 'cccccccc-0000-4000-8000-000000000012'
const MINE_1 = 'dddddddd-0000-4000-8000-000000000001'
const MINE_2 = 'dddddddd-0000-4000-8000-000000000002'
const THEIRS_1 = 'dddddddd-0000-4000-8000-000000000003'
const THEIRS_2 = 'dddddddd-0000-4000-8000-000000000004'
const Q_1 = 'c0c0c0c0-0000-4000-8000-000000000001'
const Q_2 = 'c0c0c0c0-0000-4000-8000-000000000002'
const TWIN_1 = 'c0c0c0c0-0000-4000-8000-000000000011'
const TWIN_2 = 'c0c0c0c0-0000-4000-8000-000000000012'
const ESC_1 = '99999999-0000-4000-8000-000000000001'
const ESC_2 = '99999999-0000-4000-8000-000000000002'
const REQ_1 = 'a1a1a1a1-0000-4000-8000-000000000001'
const REQ_2 = 'a1a1a1a1-0000-4000-8000-000000000002'
const MEMBER_1 = 'a1a1a1a1-0000-4000-8000-000000000011'
const MEMBER_2 = 'a1a1a1a1-0000-4000-8000-000000000012'
const FLOOD_1 = 'f1f1f1f1-0000-4000-8000-000000000001'
const FLOOD_2 = 'f1f1f1f1-0000-4000-8000-000000000002'
const RET_POL_1 = '00000000-0000-4000-8000-000000000201'
const RET_PROP_1 = '00000000-0000-4000-8000-000000000101'
const RET_PROP_2 = '00000000-0000-4000-8000-000000000102'
const RET_HOLD_1 = '00000000-0000-4000-8000-000000000301'
const RET_HOLD_2 = '00000000-0000-4000-8000-000000000302'
const RET_CLOCK_1 = '00000000-0000-4000-8000-000000000401'
const RET_CLOCK_2 = '00000000-0000-4000-8000-000000000402'
const RET_REP_1 = '00000000-0000-4000-8000-000000000701'
const RET_REP_2 = '00000000-0000-4000-8000-000000000702'
const RET_PAUSE_1 = '00000000-0000-4000-8000-000000000501'
const RET_PAUSE_2 = '00000000-0000-4000-8000-000000000502'
const RET_PAUSE_3 = '00000000-0000-4000-8000-000000000503'
const RET_PAUSE_4 = '00000000-0000-4000-8000-000000000504'

/** Her words (fictional), and the parts of them and of a request's other
 *  lines that no control's name or description may carry. */
const HER_WORDS = 'Zephyrine asked what Quillfeather Hall holds about her.'
const NEVER_HEARD = ['Zephyrine', 'Quillfeather', 'tripped the emergency wire',
  'Marked by flood', 'No report was filed']

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status, headers: { 'Content-Type': 'application/json' },
  })
}

// ── the world ────────────────────────────────────────────────────────────

function escalation(task_id: string, member_ref: string): Escalation {
  return {
    task_id, member_ref, notice_id: DRAFT_1, reason: 'unreached_timeout',
    high_need: false, opened_at: AT, notice_owner_ref: 'ops-lead',
    notice_urgency: 'urgent', notice_harm_correction: false,
    notice_state: 'notice_active',
  }
}
function destroyed(quarantine_id: string, reason: string): Quarantined {
  return {
    quarantine_id, reason, quarantined_at: AT, source: 'spine.intake_overflow',
    readmittable: true, claimed_channel: 'member_sms', claimed_tier: 'unverified',
    claimed_lane: 'normal',
  }
}
function page(page_id: string, subject_id: string): DispatchPage {
  return {
    page_id, subject_kind: 'escalation_task', subject_id, card_id: CARD,
    contact_ref: 'oncall-night', channel: 'seam', sent_at: AT, ack_deadline: DUE,
    stale_sealed_at: null, manual_required_at: DUE,
  }
}
function assignment(assignment_id: string, card_id: string, assignee_ref: string): DispatchAssignment {
  return { assignment_id, card_id, assignee_ref, assigned_at: AT, ack_deadline: DUE }
}
function followUp(task_id: string, notice_id: string): DispatchFollowUp {
  return {
    task_id, notice_id, card_id: CARD, holding_id: `${task_id}-holding`,
    held_by: SHIELD.handle, held_since: AT, ack_due: null,
  }
}
function lane(): OpenDispatch {
  return {
    pages: [page(PAGE_1, TASK_1), page(PAGE_2, TASK_2)],
    assignments: [assignment(MINE_1, CARD, SHIELD.handle),
                  assignment(MINE_2, CARD_2, SHIELD.handle),
                  assignment(THEIRS_1, CARD_3, 'facilities-day'),
                  assignment(THEIRS_2, CARD_4, 'facilities-day')],
    follow_ups: [followUp(ESC_1, DRAFT_1), followUp(ESC_2, DRAFT_1)],
  }
}
type Request = Record<string, unknown> & { request_id: string; reference: string }
function request(request_id: string, reference: string, folded: Request[] = []): Request {
  return {
    request_id, reference, created_at: AT, age_minutes: 60, state: 'waiting',
    routed_to: 'shield_officer', escalated: false, passed_by: null, pass_reason: null,
    interim_class: null, interim_by: null, final_class: null, final_by: null,
    words: HER_WORDS, words_removed: false, tripwire: true, flood: 'f1cccccc',
    folded_count: folded.length, folded,
  }
}
function listing() {
  return {
    requests: [request(REQ_1, 'r1aaaaaa', [request(MEMBER_1, 'm1aaaaaa')]),
               request(REQ_2, 'r2bbbbbb', [request(MEMBER_2, 'm2bbbbbb')])],
    floods: [{ flood_id: FLOOD_1, reference: 'f1cccccc', opened_at: AT, marked: 2, unanswered: 2 },
             { flood_id: FLOOD_2, reference: 'f2dddddd', opened_at: AT, marked: 2, unanswered: 2 }],
    second_seat: true,
    reference_is: 'a reference for finding the request, never proof of identity',
  }
}
function notice(notice_id: string, state: string): CardNotice {
  return {
    notice_id, state, owner_ref: 'ops-lead', urgency: 'urgent', harm_correction: false,
    expiry: '2026-12-01T20:00:00.000Z',
    approval: state === 'draft' ? null
      : { approver_ref: 'ops-lead', reason: 'the water main is real', approved_at: AT },
    recipient_count: 143, deliveries: [], confession: null,
    words: {
      source: 'notice_columns',
      body: 'Campus notice about Cadwell Commons. Use the Hargrove Hall entrance '
        + 'until this is cleared. If this is an emergency, call 911. — Meridian Ridge College',
      refusal: null,
      instruction: 'Use the Hargrove Hall entrance until this is cleared.',
    },
  }
}
function cardHolds(): CardHolds {
  return {
    card_id: CARD, overlay: 'contact_attempted',
    live_overlays: ['contact_attempted', 'engaged'],
    unserved: [{ audience_idx: 0, status: 'unserved' }, { audience_idx: 1, status: 'unserved' }],
    // two live notices on ONE audience slot: an id keyed by the slot, not
    // the notice, would repeat
    in_flight: [{ notice_id: LIVE_1, audience_idx: 2, state: 'notice_active' },
                { notice_id: LIVE_2, audience_idx: 2, state: 'notice_active' }],
    open_tasks: [{ task_id: TASK_1, kind: 'waiting_card', opened_at: AT },
                 { task_id: TASK_2, kind: 'waiting_card', opened_at: AT }],
    correction_holds: [], rest_holds: [], sms_only: true, attempt_open: true,
  }
}

type Answer = [unknown, number]

/** The wire. Reads answer from `w.reads` (mutable mid-test); every POST is
 *  logged and answered by `w.answer`. */
function world(who: typeof SHIELD = SHIELD) {
  const w = {
    who,
    reads: {
      escalations: [escalation(ESC_1, 'esc-row-one'), escalation(ESC_2, 'esc-row-two')],
      quarantined: [destroyed(Q_1, 'undrainable intake_overflow row: ValueError'),
                    destroyed(Q_2, 'undrainable intake_overflow row: KeyError'),
                    // the pair that renders identically (issue 1128)
                    destroyed(TWIN_1, 'queue row names no usable source_channel'),
                    destroyed(TWIN_2, 'queue row names no usable source_channel')],
      dispatch: lane(),
      requests: listing(),
      notices: [notice(DRAFT_1, 'draft'), notice(DRAFT_2, 'draft'), notice(LIVE_1, 'notice_active')],
      holds: cardHolds(),
      retention: {
        active_policy: {
          policy_id: RET_POL_1,
          data_class: 'report_content',
          policy_ref: 'meridian-30d-v1',
          retention_seconds: 2592000,
          established_by: DEAN.handle,
          established_at: AT,
          superseded_at: null,
          superseded_by: null,
          co_signed_by: SHIELD.handle,
          proposal_id: null,
        },
        policy_history: [],
        pending_proposals: [
          {
            proposal_id: RET_PROP_1,
            data_class: 'report_content',
            policy_ref: 'meridian-60d-v2',
            retention_seconds: 5184000,
            action_commitment: 'a'.repeat(64),
            state: 'pending',
            proposed_by: DEAN.handle,
            proposal_reason: 'Adopt 60-day schedule',
            proposed_at: AT,
            ttl_seconds: 86400,
            expires_at: DUE,
            co_signed_by: null,
            co_sign_reason: null,
            co_signed_at: null,
            decided_by: null,
            decision_reason: null,
            decided_at: null,
            resulting_policy_id: null,
          },
          {
            proposal_id: RET_PROP_2,
            data_class: 'report_content',
            policy_ref: 'meridian-90d-v3',
            retention_seconds: 7776000,
            action_commitment: 'b'.repeat(64),
            state: 'pending',
            proposed_by: DEAN.handle,
            proposal_reason: 'Adopt 90-day schedule',
            proposed_at: AT,
            ttl_seconds: 86400,
            expires_at: DUE,
            co_signed_by: null,
            co_sign_reason: null,
            co_signed_at: null,
            decided_by: null,
            decision_reason: null,
            decided_at: null,
            resulting_policy_id: null,
          },
        ],
        legal_holds: [
          {
            hold_id: RET_HOLD_1,
            scope: { kind: 'card' as const, card_id: CARD },
            placed_by: SHIELD.handle,
            placed_at: AT,
            lifted_at: null,
          },
          {
            hold_id: RET_HOLD_2,
            scope: { kind: 'card' as const, card_id: CARD_2 },
            placed_by: SHIELD.handle,
            placed_at: AT,
            lifted_at: null,
          },
        ],
        clocks: [
          {
            clock_id: RET_CLOCK_1,
            card_id: CARD,
            report_id: RET_REP_1,
            subject_ref: `report:${RET_REP_1}`,
            data_class: 'report_content',
            policy_ref: 'meridian-30d-v1',
            state: 'paused',
            expires_at: DUE,
            shredded: false,
            open_pauses: [
              { pause_id: RET_PAUSE_1, cause: 'discovery', paused_by: DEAN.handle, paused_at: AT, is_worker_pause: false },
              { pause_id: RET_PAUSE_2, cause: 'discovery', paused_by: DEAN.handle, paused_at: AT, is_worker_pause: false },
            ],
          },
          {
            clock_id: RET_CLOCK_2,
            card_id: CARD_2,
            report_id: RET_REP_2,
            subject_ref: `report:${RET_REP_2}`,
            data_class: 'report_content',
            policy_ref: 'meridian-30d-v1',
            state: 'paused',
            expires_at: DUE,
            shredded: false,
            open_pauses: [
              { pause_id: RET_PAUSE_3, cause: 'hold', paused_by: DEAN.handle, paused_at: AT, is_worker_pause: false },
              { pause_id: RET_PAUSE_4, cause: 'hold', paused_by: DEAN.handle, paused_at: AT, is_worker_pause: false },
            ],
          },
        ],
        can_manage_policy: true,
        can_manage_holds: true,
        can_manage_person_holds: who.handle === SHIELD.handle,
      },
    },
    answer: (url: string): Answer => url.endsWith('/end') ? [{ answered: 0 }, 200]
      : url.endsWith('/readmit') ? [{ disposition: 'admitted' }, 200] : [{}, 200],
    posts: [] as Array<{ url: string; body: unknown }>,
  }
  vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
    const url = String(input)
    if (url.endsWith('/session/whoami')) return Promise.resolve(json(w.who))
    if (init?.method === 'POST') {
      w.posts.push({ url, body: JSON.parse(String(init.body)) })
      const [body, status] = w.answer(url)
      return Promise.resolve(json(body, status))
    }
    if (url.endsWith('/escalations')) return Promise.resolve(json({ escalations: w.reads.escalations }))
    if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: w.reads.quarantined }))
    if (url.endsWith('/dispatch')) return Promise.resolve(json(w.reads.dispatch))
    if (url.endsWith('/oncall/roster')) return Promise.resolve(json({ revision: null, primary: null, backup: null }))
    if (url.endsWith('/pages/manual-required')) return Promise.resolve(json({ pages: [], prompt: 'No manual path needed.' }))
    if (url.endsWith('/retention')) return Promise.resolve(json(w.reads.retention))
    if (url.endsWith('/record-requests')) {
      return Promise.resolve(w.who.handle === SHIELD.handle ? json(w.reads.requests)
        : json({ detail: 'this seat holds no shield role' }, 403))
    }
    if (url.endsWith('/queue')) {
      return Promise.resolve(json({ rows: [], total: 0, assist_banner: null,
        backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 } }))
    }
    if (url.endsWith('/notices')) return Promise.resolve(json({ card_id: CARD, notices: w.reads.notices }))
    if (url.endsWith('/holds')) return Promise.resolve(json(w.reads.holds))
    if (url.endsWith('/late-disposition')) {
      return Promise.resolve(json({
        card_id: CARD,
        base: 'active',
        applicable: true,
        holds: w.reads.holds,
        audiences: [],
        work_orders: [{
          wo_id: WO_LINKED,
          state: 'linked',
          created_at: AT,
          local_close_causes: [],
          abandoned: false,
          foreign_provenance: 'unknown',
        }],
        last_inch: [],
        capabilities: {
          finalizer: 'unavailable',
          reporter_return: 'unavailable',
          appeal: 'report_door',
          late_proof: 'not_evaluated',
          acceptance_transfer: 'unavailable',
          same_human_evaluation: 'not_evaluated',
        },
      }))
    }
    if (url.includes('/ledger')) {
      return Promise.resolve(json({ card_id: CARD, entries: [], chain: { entries: 0, breaks: 0,
        first_break: null, at: AT, checked: ['canonical', 'chain'],
        unchecked: ['merkle', 'timestamp', 'coverage'] } }))
    }
    if (url.endsWith('/send-posture/serious-event')) {
      return Promise.resolve(json({
        active: false, campus_wide_active: false, automation_suspended: false,
        episodes: [],
        this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
      }))
    }
    if (url.endsWith('/send-posture')) {
      return Promise.resolve(json({ sends_open: true, frozen_for_campus: false, thrown_by: null,
        reason: null, at: null, last_beat_at: null }))
    }
    return Promise.resolve(json({ detail: `this world serves no ${url}` }, 404))
  })
  return w
}

const RECORD_REQUESTS = 'section[aria-label="Record requests"]'
const RETENTION = 'section.holds[aria-label="Retention and legal holds"]'

/** Mount the shell over the world, and wait until each screen shows the first
 *  row its read serves (and every request, for a shield seat). */
async function open(w: ReturnType<typeof world>) {
  window.history.replaceState({}, '', `/console?card=${CARD}`)
  router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
  const view = render(<RouterProvider router={router} />)
  const r = w.reads
  const articles = r.requests.requests.reduce((n, q) => n + 1 + (q.folded as unknown[]).length, 0)
  await waitFor(() => {
    for (const id of [`walk-${r.escalations[0].task_id}`, `put-${r.quarantined[0].quarantine_id}`,
                      `manual-outcome-${r.dispatch.pages[0].page_id}`,
                      `reseat-${r.dispatch.assignments[r.dispatch.assignments.length - 1].assignment_id}`,
                      `hold-task-${r.holds.open_tasks[r.holds.open_tasks.length - 1].task_id}`,
                      `why-${DRAFT_1}`]) {
      expect(document.querySelector(`[id="${id}"]`), id).toBeTruthy()
    }
    expect(document.querySelector('[id$="-cwa-wo-select"]'), 'cwa-wo-select').toBeTruthy()
    const retentionArticles = r.retention.pending_proposals.length
      + r.retention.legal_holds.length
      + r.retention.clocks.length
    expect(document.querySelectorAll(`${RETENTION} article`)).toHaveLength(retentionArticles)
    if (w.who.handle === SHIELD.handle) {
      expect(document.querySelectorAll(`${RECORD_REQUESTS} article`)).toHaveLength(articles)
    }
  }, { timeout: 10000 })
  return view
}

// ── reading the room ─────────────────────────────────────────────────────

const flat = (s: string | null | undefined) => (s || '').replace(/\s+/g, ' ').trim()
const text = (el: Element | null | undefined) => flat(el ? el.textContent : '')
const bare = (s: string) => s.replace(/\s+/g, '')

/** The roles a control of the room can have. A form control the page shows in
 *  any other role fails the table (`unread` below), so this list cannot hide
 *  one. Groups are read only where they are a control: the confirm step. */
const ROLES = ['button', 'textbox', 'combobox', 'spinbutton', 'group'] as const
type Role = (typeof ROLES)[number]

type Heard = { el: HTMLElement; role: Role; name: string; description: string }

/** Every control under `root` with the name and description the accessibility
 *  tree gives it, read through testing library's own computation. */
function hear(root: HTMLElement): Heard[] {
  const heard = new Map<Element, Heard>()
  for (const role of ROLES) {
    within(root).queryAllByRole(role, {
      name: (name, el) => {
        if (el && (role !== 'group' || el.getAttribute('role') === 'group')) {
          heard.set(el, { el: el as HTMLElement, role, name, description: '' })
        }
        return true
      },
      description: (description, el) => {
        const h = el ? heard.get(el) : undefined
        if (h && h.role === role) h.description = description
        return true
      },
    })
  }
  return [...heard.values()]
}

/** What a control is called with no row reference: its own label as main
 *  computes it. The confirm step's own label is its Confirm button's text. */
function ownLabel(h: Heard): string {
  if (h.role === 'group') return text(h.el.querySelector('button'))
  const by = h.el.getAttribute('aria-labelledby')
  if (by !== null) h.el.removeAttribute('aria-labelledby')
  let own = ''
  within(h.el.parentElement as HTMLElement).queryAllByRole(h.role, {
    name: (name, el) => { if (el === h.el) own = name; return false },
  })
  if (by !== null) h.el.setAttribute('aria-labelledby', by)
  return own
}

/** The weight-note beside a hold: in its own act row, else in its act. */
function weightOf(el: Element): Element | null {
  const row = el.closest('.actrow')
  const inRow = row ? row.querySelector(':scope > .wnote') : null
  if (inRow) return inRow
  const act = el.closest('.escact')
  return act ? act.querySelector('.wnote') : null
}

const kickerIs = (el: Element, words: string) => {
  const row = el.closest('.esc')
  return row !== null && text(row.querySelector(':scope > .esckick')) === words
}

/** THE NAMED EXEMPTIONS: single controls that stay as on main. */
const EXEMPT: Array<[string, (el: Element) => boolean]> = [
  ['the freeze switch', (el) => el.closest('.freezebox') !== null],
  ['the serious-event activate control', (el) => el.closest('.sebox') !== null && el.closest('.seep') === null],
  ['the open appeals failed-read refresh control',
    (el) => el.closest('section.holds[aria-label="Open appeals"]') !== null && el.closest('.esc') === null],
  ['the on-call roster panel-level controls',
    (el) => el.closest('section.holds[aria-label="On-call roster and manual-required pages"]') !== null && el.closest('.esc') === null],
  ['the retention panel-level controls',
    (el) => el.closest('section.holds[aria-label="Retention and legal holds"]') !== null && el.closest('article') === null],
  ['the assign form', (el) => el.closest('section.dispatch') !== null && el.closest('.esc') === null
    && el.closest('.card') !== null
    && el.closest('.card')!.querySelector('[id="assign-card"]') !== null],
  ['the ledger cutoff', (el) => el.closest('form.ledger-cutoff') !== null],
  ["the overlay row's two acts (ruling 267)",
    (el) => kickerIs(el, 'emergency overlay · the hold is live')],
  ['the sign-in', (el) => el.closest('.signin') !== null],
  ["a confirm step's Cancel", (el) => el.closest('.confirmstep') !== null && text(el) === 'Cancel'],
  ["the case room's sign and refuse (issue 493)",
    (el) => el.closest('section.caseroom .theact') !== null],
]

/** The exemptions rendered by the components this change edits (the lane's
 *  ceremony, the holds' release, the confirm step), held to main's shape. */
const UNCHANGED = ['the assign form', "the overlay row's two acts (ruling 267)",
  "a confirm step's Cancel"]

type Kind = {
  kind: string
  rows: (room: Element) => Element[]
  name: (row: Element, el?: Element) => string
  description: (row: Element) => string
  /** decision 1: a kind that leads its name with an identifier */
  leads: boolean
  /** whether the world serves this kind with an act */
  acts: boolean
  /** mounted only for a seat the record-requests read answers */
  shield?: boolean
}

const cards = (room: Element, section: string, heading: RegExp) =>
  [...room.querySelectorAll(`${section} > .card.esccard`)]
    .filter((c) => heading.test(text(c.querySelector(':scope > .escwhat'))))
const escRows = (room: Element, section: string, heading: RegExp) =>
  cards(room, section, heading).flatMap((c) => [...c.querySelectorAll(':scope > .esc')])
const part = (row: Element, selector: string) => text(row.querySelector(`:scope > ${selector}`))
const HOLDS = 'section[aria-label="What holds this card open"]'
const retentionArticles = (room: Element, heading: RegExp) =>
  [...room.querySelectorAll(`${RETENTION} > .card.esccard`)]
    .filter((c) => heading.test(text(c.querySelector(':scope > .escwho'))))
    .flatMap((c) => [...c.querySelectorAll(':scope > article')])

const KINDS: Kind[] = [
  { kind: 'Escalations follow-up', leads: false, acts: true,
    rows: (room) => escRows(room, 'section.escalations', /./),
    name: (row) => part(row, '.escwho'), description: (row) => part(row, '.escmeta') },
  { kind: 'Dispatch page', leads: true, acts: true,
    rows: (room) => escRows(room, 'section.dispatch', /a named answer is owed$/),
    name: (row) => flat(`${part(row, '.escwho')} ${part(row, '.escmeta > .mono:first-child')}`),
    description: (row) => part(row, '.escmeta') },
  { kind: 'Dispatch assignment', leads: true, acts: true,
    rows: (room) => escRows(room, 'section.dispatch', /awaiting acknowledgment$/),
    name: (row) => part(row, '.escwho'), description: (row) => part(row, '.escmeta') },
  { kind: 'Dispatch follow-up', leads: false, acts: false,
    rows: (room) => escRows(room, 'section.dispatch', /follow-ups? open$/),
    name: (row) => part(row, '.escwho'), description: (row) => part(row, '.escmeta') },
  { kind: 'Destroyed row', leads: false, acts: true,
    rows: (room) => escRows(room, 'section.quarantine', /./),
    name: (row) => part(row, '.escwho'), description: (row) => part(row, '.escmeta') },
  { kind: 'Record request', leads: true, acts: true, shield: true,
    rows: (room) => [...room.querySelectorAll(`${RECORD_REQUESTS} article`)],
    name: (row) => part(row, 'p:first-of-type > .mono'),
    description: (row) => part(row, 'p:first-of-type') },
  { kind: 'Flood', leads: true, acts: true, shield: true,
    rows: (room) => [...room.querySelectorAll(`${RECORD_REQUESTS} > div.card`)],
    name: (row) => part(row, 'p'), description: () => '' },
  { kind: 'Holds audience', leads: true, acts: true,
    rows: (room) => escRows(room, HOLDS, /still owed a notice$/),
    name: (row) => part(row, '.escwho'), description: (row) => part(row, '.escmeta') },
  { kind: 'Holds notice', leads: true, acts: true,
    rows: (room) => escRows(room, HOLDS, /in flight$/),
    name: (row) => flat(`${part(row, '.escwho')} ${part(row, '.escmeta > .mono:first-child')}`),
    description: (row) => part(row, '.escmeta') },
  { kind: 'Holds task', leads: true, acts: true,
    rows: (room) => escRows(room, HOLDS, /unanswered$/),
    name: (row) => flat(`${part(row, '.escwho')} ${part(row, '.escmeta > .mono:first-child')}`),
    description: (row) => part(row, '.escmeta') },
  { kind: 'Card work action', leads: false, acts: true,
    rows: (room) => escRows(room, 'section[aria-label="Card work actions"]', /^(?:Card work actions|Work-order closure)$/),
    name: (row) => part(row, '.escwho'), description: (row) => part(row, '.escmeta') },
  { kind: 'Retention proposal', leads: true, acts: true,
    rows: (room) => retentionArticles(room, /^Pending schedule proposals/),
    name: (row) => part(row, '.escwho'), description: (row) => part(row, '.escmeta') },
  { kind: 'Retention legal hold', leads: true, acts: true,
    rows: (room) => retentionArticles(room, /^Active legal holds$/),
    name: (row) => part(row, '.escwho'), description: (row) => part(row, '.escmeta') },
  { kind: 'Retention clock', leads: true, acts: true,
    rows: (room) => retentionArticles(room, /^Retention clocks/),
    name: (row, el) => {
      const pause = el ? el.closest('.esc') : null
      const pauseRef = pause ? part(pause, '.escmeta') : ''
      return pauseRef ? flat(`${part(row, '.escwho')} ${pauseRef}`) : part(row, '.escwho')
    },
    description: (row) => part(row, '.escmeta') },
]

/** `refs`: each id the control references, with the row its element was in
 *  when the control was read (`undefined`: no element has that id). */
type Entry = Heard & { label: string; exempt: string | null; row: Element | null; kind: Kind | null
  refs: Array<[string, Element | null | undefined]>
  /** as main has it: no `aria-labelledby`; a hold has no id of its own and
   *  is described by its weight-note alone; any other control has no
   *  `aria-describedby` */
  asOnMain: boolean
  /** a box named by itself or by an element holding it: testing library's
   *  computation then falls back to the box's own label, where a browser
   *  reads the typed value (so this is checked on the references) */
  selfNamed: boolean }

type Room = { rows: Map<Element, Kind> }

function rowsOf(room: Element): Room {
  const rows = new Map<Element, Kind>()
  for (const k of KINDS) for (const r of k.rows(room)) rows.set(r, k)
  return { rows }
}

/** The innermost row an element is in, or null. */
function rowOf(room: Room, el: Element | null): Element | null {
  for (let at = el; at; at = at.parentElement) if (room.rows.has(at)) return at
  return null
}

function entries(room: Room, heard: Heard[]): Entry[] {
  return heard.map((h) => {
    const exempt = EXEMPT.find(([, is]) => is(h.el))
    const row = rowOf(room, h.el)
    return { ...h, label: ownLabel(h), exempt: exempt ? exempt[0] : null, row,
             kind: row ? room.rows.get(row)! : null,
             refs: refs(h.el).map((id): [string, Element | null | undefined] => {
               const target = document.getElementById(id)
               return [id, target === null ? undefined : rowOf(room, target)]
             }),
             selfNamed: (h.el.getAttribute('aria-labelledby') || '').split(/\s+/)
               .map((id) => (id === '' ? null : document.getElementById(id)))
               .some((t) => t !== null && t.contains(h.el)),
             asOnMain: !h.el.hasAttribute('aria-labelledby') && (h.el.classList.contains('signhold')
               ? !h.el.hasAttribute('id') && refs(h.el).length === 1
                 && document.getElementById(refs(h.el)[0])!.classList.contains('wnote')
               : !h.el.hasAttribute('aria-describedby')) }
  })
}

const what = (e: Heard) => `${e.role} "${e.name}"`
const refs = (el: Element) => ['aria-labelledby', 'aria-describedby']
  .flatMap((a) => (el.getAttribute(a) || '').split(/\s+/)).filter((id) => id.length > 0)

/** Every id in the document that appears more than once. */
function repeatedIds(): string[] {
  const seen = new Map<string, number>()
  for (const el of document.querySelectorAll('[id]')) seen.set(el.id, (seen.get(el.id) || 0) + 1)
  return [...seen].filter(([, n]) => n > 1).map(([id]) => id)
}

/** Every form control on the page that the table did not read. */
function unread(heard: Heard[]): string[] {
  const read = new Set<Element>(heard.map((h) => h.el))
  return [...document.body.querySelectorAll('button, input, select, textarea')]
    .filter((el) => !read.has(el) && !el.closest('[hidden], [aria-hidden="true"]'))
    .map((el) => el.outerHTML.slice(0, 120))
}

/** Each rule of the table, over the entries collected; the failures, in words. */
function judge(all: Entry[], { shield, min = 2 }: { shield: boolean; min?: number }): string[] {
  const failures: string[] = []
  for (const e of all) {
    for (const never of NEVER_HEARD) {
      if (`${e.name} ${e.description}`.toLowerCase().includes(never.toLowerCase())) {
        failures.push(`${what(e)}: carries "${never}"`)
      }
    }
    // the exemptions this change's own components render stay as on main
    if (e.exempt !== null && UNCHANGED.includes(e.exempt) && !e.asOnMain) {
      failures.push(`${e.exempt}: ${what(e)} no longer reads as on main`)
    }
    if (e.exempt !== null) continue
    if (e.row === null || e.kind === null) {
      failures.push(`${what(e)}: neither named by a row nor exempt`)
      continue
    }
    const k = e.kind
    if (e.role !== 'button' && e.role !== 'group' && e.selfNamed) {
      failures.push(`${k.kind}: ${what(e)} is in its own aria-labelledby, so her words would name it`)
    }
    const name = flat(`${k.name(e.row, e.el)} ${e.label}`)
    if (e.name !== name) failures.push(`${k.kind}: ${what(e)} is not "${name}"`)
    const weight = e.el.classList.contains('signhold') ? weightOf(e.el) : null
    if (e.el.classList.contains('signhold') && weight === null) {
      failures.push(`${k.kind}: ${what(e)} has no weight-note beside it`)
    }
    // Compared without whitespace: the shell's sheet makes a weight-note's
    // `.wmeta` a block, which the computation reads with a space before it.
    const description = flat([k.description(e.row), text(weight)].filter((s) => s !== '').join(' '))
    if (bare(e.description) !== bare(description)) {
      failures.push(`${k.kind}: ${what(e)} is described "${e.description}", not "${description}"`)
    }
    for (const [id, inRow] of e.refs) {
      if (inRow === undefined) failures.push(`${k.kind}: ${what(e)} references ${id}, which is nowhere`)
      else if (inRow !== e.row) {
        failures.push(`${k.kind}: ${what(e)} references ${id}, outside its own row`)
      }
    }
  }
  for (const id of repeatedIds()) failures.push(`the id ${id} repeats in the document`)
  const named = all.filter((e) => e.exempt === null && e.row !== null)
  for (const [i, a] of named.entries()) {
    for (const b of named.slice(i + 1)) {
      if (a.row === b.row || text(a.row) === text(b.row)) continue
      if (a.name === b.name && a.description === b.description) {
        failures.push(`${what(a)}: shares its name and description with a row that reads otherwise`)
      }
      if (a.kind === b.kind && a.kind!.leads && a.name === b.name) {
        failures.push(`${a.kind!.kind}: ${what(a)} shares its name with a row that reads otherwise`)
      }
    }
  }
  for (const k of KINDS) {
    const rows = k.rows(document.body)
    const demanded = k.shield ? shield : true
    if (!demanded) {
      if (rows.length > 0) failures.push(`${k.kind}: mounted for a seat its read refuses`)
      continue
    }
    if (rows.length < min) failures.push(`${k.kind}: the world serves ${min}, the room shows ${rows.length}`)
    for (const r of rows) {
      const n = named.filter((e) => e.row === r).length
      if (k.acts && n === 0) failures.push(`${k.kind}: a row with an act yields no control`)
      if (!k.acts && n > 0) failures.push(`${k.kind}: a row with no act yields ${n} controls`)
    }
  }
  return failures
}

/** Choose what readies every act the table opens a confirm step for, and the
 *  Reached box on both pages. */
function ready() {
  for (const s of document.querySelectorAll(`${RECORD_REQUESTS} select`)) {
    const value = [...(s as HTMLSelectElement).options].map((o) => o.value).filter(Boolean)[0]
    fireEvent.change(s, { target: { value } })
  }
  for (const s of document.querySelectorAll('select[id^="manual-outcome-"]')) {
    fireEvent.change(s, { target: { value: 'reached' } })
  }
}

/** The whole table: the room as it stands, then each confirm step opened with
 *  Enter and read while it is open. */
function table({ shield, min = 2, steps = true }: { shield: boolean; min?: number; steps?: boolean }) {
  const room = rowsOf(document.body)
  const heard = hear(document.body)
  const all = entries(room, heard)
  const failures = unread(heard).map((el) => `a control the table does not read: ${el}`)
  if (steps) {
    for (const hold of document.querySelectorAll<HTMLButtonElement>(`${RECORD_REQUESTS} .signhold`)) {
      if (hold.disabled) { failures.push(`${text(hold)}: not ready, so its step was not read`); continue }
      act(() => { hold.focus() })
      fireEvent.keyDown(hold, { key: 'Enter' })
      const step = hold.closest('.actrow')!.querySelector<HTMLElement>('.confirmstep')
      if (step === null) { failures.push(`${text(hold)}: Enter opened no confirm step`); continue }
      const opened = hear(step.parentElement as HTMLElement)
        .filter((h) => h.el === step || step.contains(h.el))
      all.push(...entries(room, opened))
      failures.push(...repeatedIds().map((id) => `with a step open, the id ${id} repeats`))
      fireEvent.keyDown(step, { key: 'Escape' })
    }
  }
  return { all, failures: [...failures, ...judge(all, { shield, min })] }
}

/** A text box's name is the same before and after she types. */
function typedNamesHold(all: Entry[]): string[] {
  const failures: string[] = []
  for (const e of all.filter((x) => x.role === 'textbox' && x.exempt === null)) {
    fireEvent.change(e.el, { target: { value: 'typed-zq words of hers' } })
    const after = hear(e.el.parentElement as HTMLElement).find((h) => h.el === e.el)
    if (!after || after.name !== e.name) {
      failures.push(`${what(e)}: is named "${after ? after.name : ''}" once she types`)
    }
  }
  return failures
}

beforeEach(() => { vi.setSystemTime(NOW) })
afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
  window.history.replaceState({}, '', '/')
})

describe('issue 1090: every control in a row is named by the row it acts on', () => {
  it('the table: each control the room shows is named and described by its own row, '
     + 'or is a named exemption', async () => {
    const w = world()
    await open(w)
    ready()
    const { all, failures } = table({ shield: true })
    expect(failures).toEqual([])
    expect(typedNamesHold(all)).toEqual([])
    // the table read the acts it claims to: each kind with an act, on two rows
    const kinds = new Set(all.filter((e) => e.kind !== null).map((e) => e.kind!.kind))
    expect([...kinds].sort()).toEqual(KINDS.filter((k) => k.acts).map((k) => k.kind).sort())
    // every row <input>, <select>, and <button> in Retention (including 2 open pauses on the same clock)
    // must carry a distinct, row-scoped accessible name
    const retentionRowControls = all.filter(
      (e) => e.exempt === null && e.el.closest(`${RETENTION} article`) !== null,
    )
    expect(retentionRowControls.length).toBeGreaterThanOrEqual(24)
    expect(new Set(retentionRowControls.map((e) => e.name)).size).toBe(retentionRowControls.length)
    expect(all.filter((e) => e.role === 'group')).toHaveLength(12)
    expect(w.posts).toEqual([])
  }, 60000)

  it('a seat the record-requests read refuses: its controls are not demanded, and '
     + 'every other screen is still read', async () => {
    const w = world(DEAN)
    await open(w)
    for (const id of [PAGE_1, PAGE_2]) {
      fireEvent.change(document.querySelector(`[id="manual-outcome-${id}"]`)!,
        { target: { value: 'reached' } })
    }
    expect(document.querySelector(RECORD_REQUESTS)).toBeNull()
    const { all, failures } = table({ shield: false })
    expect(failures).toEqual([])
    const kinds = new Set(all.filter((e) => e.kind !== null).map((e) => e.kind!.kind))
    expect([...kinds].sort()).toEqual(
      KINDS.filter((k) => k.acts && !k.shield).map((k) => k.kind).sort())
  }, 60000)

  it('a row keeps its own ids when an earlier row leaves: the first row of every list '
     + 'dropped at once, each control that stands keeps its id and its references', async () => {
    // A control is matched across the two readings by its role, name and
    // description; a pair that reads alike (the twins) is not matched. The
    // second reading is a fresh mount, so React's own `useId` ids (on main
    // already: a record request's weight-notes, the ledger cutoff), which a
    // mounted row keeps, are read as one class; every other id must be equal.
    const useId = (v: string | null) => (v || '').split(/\s+/)
      .map((t) => (/^_r_/.test(t) ? '<useId>' : t)).join(' ')
    const wiring = (all: Entry[]) => {
      const by = new Map<string, Array<{ kind: string | null; wired: string; what: string }>>()
      for (const e of all) {
        const k = `${e.role}|${e.name}|${e.description}`
        by.set(k, [...(by.get(k) || []), { kind: e.kind && e.kind.kind, what: what(e),
          wired: ['id', 'aria-labelledby', 'aria-describedby']
            .map((a) => `${a}=${useId(e.el.getAttribute(a))}`).join(' ') }])
      }
      return new Map([...by].filter(([, es]) => es.length === 1).map(([k, [e]]) => [k, e]))
    }
    const w = world()
    await open(w)
    ready()
    const before = table({ shield: true })
    expect(before.failures).toEqual([])
    const was = wiring(before.all)
    cleanup()
    const r = w.reads
    const firsts = new Set([r.dispatch.assignments.find((a) => a.assignee_ref === SHIELD.handle)!,
      r.dispatch.assignments.find((a) => a.assignee_ref !== SHIELD.handle)!])
    w.reads = { ...r,
      escalations: r.escalations.slice(1), quarantined: r.quarantined.slice(1),
      dispatch: { pages: r.dispatch.pages.slice(1), follow_ups: r.dispatch.follow_ups.slice(1),
                  assignments: r.dispatch.assignments.filter((a) => !firsts.has(a)) },
      requests: { ...r.requests, requests: r.requests.requests.slice(1),
                  floods: r.requests.floods.slice(1) },
      holds: { ...r.holds, unserved: r.holds.unserved.slice(1),
               in_flight: r.holds.in_flight.slice(1), open_tasks: r.holds.open_tasks.slice(1) },
      retention: {
        ...r.retention,
        pending_proposals: r.retention.pending_proposals.slice(1),
        legal_holds: r.retention.legal_holds.slice(1),
        clocks: r.retention.clocks.slice(1).map((c) => ({ ...c, open_pauses: c.open_pauses.slice(1) })),
      } }
    await open(w)
    ready()
    const after = table({ shield: true, min: 1 })
    expect(after.failures).toEqual([])
    const moved: string[] = []
    const matched = new Set<string>()
    for (const [k, now] of wiring(after.all)) {
      const then = was.get(k)
      if (then === undefined) continue
      if (now.kind !== null) matched.add(now.kind)
      if (then.wired !== now.wired) moved.push(`${now.what}: was ${then.wired}, now ${now.wired}`)
    }
    expect(moved).toEqual([])
    // the comparison read a standing row of every kind with an act
    expect([...matched].sort()).toEqual(KINDS.filter((k) => k.acts).map((k) => k.kind).sort())
    expect(w.posts).toEqual([])
  }, 60000)

  it("two cards' holds in one document: no id repeats, and each control's references "
     + 'resolve inside its own row', async () => {
    const holdsOf = (card: string, notice: string, task: string): CardHolds => ({
      ...cardHolds(), card_id: card,
      in_flight: [{ notice_id: notice, audience_idx: 2, state: 'notice_active' }],
      open_tasks: [{ task_id: task, kind: 'waiting_card', opened_at: AT }] })
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      const body = url.endsWith(`/cards/${CARD}/holds`) ? holdsOf(CARD, LIVE_1, TASK_1)
        : url.endsWith(`/cards/${CARD_2}/holds`) ? holdsOf(CARD_2, LIVE_2, TASK_2) : null
      return Promise.resolve(body ? json(body) : json({ detail: `this world serves no ${url}` }, 404))
    })
    render(<main className="console"><Holds cardId={CARD} seat={SHIELD} /><Holds cardId={CARD_2} seat={SHIELD} /></main>)
    await waitFor(() => {
      for (const id of [`hold-task-${TASK_1}`, `hold-task-${TASK_2}`]) {
        expect(document.querySelector(`[id="${id}"]`), id).toBeTruthy()
      }
    }, { timeout: 10000 })
    const audiences = [...document.querySelectorAll(`${HOLDS} .esc`)]
      .filter((row) => /^audience /.test(part(row, '.escwho')))
    expect(audiences).toHaveLength(4)
    expect(repeatedIds()).toEqual([])
    const astray: string[] = []
    let read = 0
    for (const row of document.querySelectorAll(`${HOLDS} .esc`)) {
      if (kickerIs(row, 'emergency overlay · the hold is live')) continue
      for (const el of row.querySelectorAll('button, input, select, textarea')) {
        const ids = refs(el)
        if (ids.length > 0) read += 1
        for (const id of ids) {
          const target = document.getElementById(id)
          if (target === null || target.closest('.esc') !== row) astray.push(`${text(el)} ${el.id}: ${id}`)
        }
      }
    }
    expect(astray).toEqual([])
    // both cards' audiences, notices and clocks were read: two controls each
    expect(read).toBe(2 * (2 + 1 + 1) * 2)
  }, 60000)
})

// ── each act, found on the SECOND row by that row's identity alone ───────

type Step = [Role, string, string]   // role, the row's identity, a part of the label
type Act = {
  name: string
  /** the boxes to fill, found by the row's identity and their label */
  fill: Array<[Step, string]>
  hold: Step
  /** on RecordRequests: complete it by Enter then Confirm, not by a hold */
  confirm?: boolean
  route: string
  body: unknown
  /** the world after the act lands: the acted row is gone */
  drop: (w: ReturnType<typeof world>) => void
}

/** The one control whose name carries `identity` and `label` (and is not the
 *  bulk close when the plain close is meant). */
function control([role, identity, label]: Step): HTMLElement {
  return screen.getByRole(role, {
    name: (n) => n.includes(identity) && n.includes(label)
      && (label !== 'Hold to close the flood' || !n.includes('and answer')),
  })
}

const REQUEST_2 = 'r2bbbbbb'
const FLOOD_2_REF = 'f2dddddd'
const dropRequest = (w: ReturnType<typeof world>) => {
  w.reads.requests = { ...w.reads.requests,
    requests: w.reads.requests.requests.filter((r) => r.request_id !== REQ_2) }
}
const dropFlood = (w: ReturnType<typeof world>) => {
  w.reads.requests = { ...w.reads.requests,
    floods: w.reads.requests.floods.filter((f) => f.flood_id !== FLOOD_2) }
}
const dropPage = (w: ReturnType<typeof world>) => {
  w.reads.dispatch = { ...w.reads.dispatch, pages: w.reads.dispatch.pages.filter((p) => p.page_id !== PAGE_2) }
}
const dropAssignment = (id: string) => (w: ReturnType<typeof world>) => {
  w.reads.dispatch = { ...w.reads.dispatch,
    assignments: w.reads.dispatch.assignments.filter((a) => a.assignment_id !== id) }
}

const ACTS: Act[] = [
  { name: 'the last inch close',
    fill: [[['textbox', 'esc-row-two', 'How you reached them'], 'walked to the second room']],
    hold: ['button', 'esc-row-two', 'Hold to close the last inch'],
    route: `/api/console/escalations/${ESC_2}/resolve`, body: { reason: 'walked to the second room' },
    drop: (w) => { w.reads.escalations = w.reads.escalations.filter((e) => e.task_id !== ESC_2) } },
  { name: 'the page acknowledgement', fill: [],
    hold: ['button', TASK_2, 'Hold to acknowledge the page'],
    route: `/api/console/pages/${PAGE_2}/acknowledge`, body: {}, drop: dropPage },
  { name: 'the manual path',
    fill: [[['combobox', TASK_2, 'Outcome of manual path'], 'reached'],
           [['textbox', TASK_2, 'Reached reference'], 'desk-log-17']],
    hold: ['button', TASK_2, 'Hold to record manual path'],
    route: `/api/console/pages/${PAGE_2}/manual-fallback`,
    body: { outcome: 'reached', reached_ref: 'desk-log-17' }, drop: dropPage },
  { name: 'the assignment acknowledgement', fill: [],
    hold: ['button', CARD_2, 'Hold to acknowledge the assignment'],
    route: `/api/console/assignments/${MINE_2}/acknowledge`, body: {}, drop: dropAssignment(MINE_2) },
  { name: 'the on-behalf close',
    fill: [[['textbox', CARD_4, 'Why you are closing this for'], 'the day seat is off shift']],
    hold: ['button', CARD_4, 'Hold to close on their behalf'],
    route: `/api/console/assignments/${THEIRS_2}/acknowledge-on-behalf`,
    body: { reason: 'the day seat is off shift' }, drop: dropAssignment(THEIRS_2) },
  { name: 'the reassignment',
    fill: [[['textbox', CARD_4, 'The seat that takes it now'], 'facilities-night'],
           [['spinbutton', CARD_4, 'Minutes allowed to acknowledge'], '45'],
           [['textbox', CARD_4, 'Why this passes to another seat'], 'the day seat went home']],
    hold: ['button', CARD_4, 'Hold to reassign'],
    route: `/api/console/assignments/${THEIRS_2}/reassign`,
    body: { assignee_ref: 'facilities-night', ack_minutes: 45, reason: 'the day seat went home' },
    drop: dropAssignment(THEIRS_2) },
  { name: 'the re-admission',
    fill: [[['textbox', 'row: KeyError', 'Why this should not have been destroyed'], 'a real report']],
    hold: ['button', 'row: KeyError', 'Hold to put it back'],
    route: `/api/console/quarantine/${Q_2}/readmit`, body: { reason: 'a real report' },
    drop: (w) => { w.reads.quarantined = w.reads.quarantined.filter((q) => q.quarantine_id !== Q_2) } },
  ...([false, true] as const).flatMap((confirm): Act[] => [
    { name: `the answer, ${confirm ? 'confirmed' : 'held'}`, confirm,
      fill: [[['combobox', REQUEST_2, 'Answer'], 'not_proved']],
      hold: ['button', REQUEST_2, 'Hold to record this answer'],
      route: `/api/console/record-requests/${REQ_2}/answer`, body: { answer_class: 'not_proved' },
      drop: dropRequest },
    { name: `the pass, ${confirm ? 'confirmed' : 'held'}`, confirm,
      fill: [[['combobox', REQUEST_2, 'Reason to pass'], 'may_concern_me']],
      hold: ['button', REQUEST_2, 'Hold to pass to the backup'],
      route: `/api/console/record-requests/${REQ_2}/pass`, body: { reason: 'may_concern_me' },
      drop: dropRequest },
    { name: `closing the flood, ${confirm ? 'confirmed' : 'held'}`, confirm, fill: [],
      hold: ['button', FLOOD_2_REF, 'Hold to close the flood'],
      route: `/api/console/record-requests/floods/${FLOOD_2}/end`,
      body: { answer_all_not_a_record_request: false }, drop: dropFlood },
    { name: `the bulk answer, ${confirm ? 'confirmed' : 'held'}`, confirm, fill: [],
      hold: ['button', FLOOD_2_REF, 'Hold to close the flood and answer'],
      route: `/api/console/record-requests/floods/${FLOOD_2}/end`,
      body: { answer_all_not_a_record_request: true }, drop: dropFlood },
  ]),
  { name: 'the discharge',
    fill: [[['textbox', 'audience 1', 'Why these people are no longer owed'], 'they moved out']],
    hold: ['button', 'audience 1', 'Hold to discharge the obligation'],
    route: `/api/console/cards/${CARD}/audiences/1/discharge`, body: { reason: 'they moved out' },
    drop: (w) => { w.reads.holds = { ...w.reads.holds,
      unserved: w.reads.holds.unserved.filter((a) => a.audience_idx !== 1) } } },
  { name: 'the notice resolve',
    fill: [[['textbox', LIVE_2, 'Why the matter is over'], 'the water is back on']],
    hold: ['button', LIVE_2, 'Hold to resolve the notice'],
    route: `/api/console/notices/${LIVE_2}/resolve`, body: { reason: 'the water is back on' },
    drop: (w) => { w.reads.holds = { ...w.reads.holds,
      in_flight: w.reads.holds.in_flight.filter((n) => n.notice_id !== LIVE_2) } } },
  { name: 'the clock answer',
    fill: [[['textbox', TASK_2, 'What you did about the silence'], 'called the hall office']],
    hold: ['button', TASK_2, 'Hold to answer the clock'],
    route: `/api/console/stale/${TASK_2}/resolve`, body: { reason: 'called the hall office' },
    drop: (w) => { w.reads.holds = { ...w.reads.holds,
      open_tasks: w.reads.holds.open_tasks.filter((t) => t.task_id !== TASK_2) } } },
]

const settle = () => act(async () => { await vi.advanceTimersByTimeAsync(0) })

/** Complete one act on the second row: fill its boxes, then a Space hold, or
 *  Enter and Confirm on a step that must name the same row. */
async function complete(a: Act) {
  for (const [step, value] of a.fill) fireEvent.change(control(step), { target: { value } })
  const hold = control(a.hold)
  vi.useFakeTimers({ now: NOW })
  act(() => { hold.focus() })
  if (a.confirm) {
    fireEvent.keyDown(hold, { key: 'Enter' })
    const step = screen.getByRole('group', { name: (n) => n.includes(a.hold[1]) })
    fireEvent.click(within(step).getByRole('button',
      { name: (n) => n.includes(a.hold[1]) && n.includes(' Confirm: ') }))
  } else {
    fireEvent.keyDown(hold, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.keyUp(hold, { key: ' ' })
  }
  await settle()
  await settle()
  vi.useRealTimers()
  vi.setSystemTime(NOW)
}

describe('issue 1090: each act, found by the second row\'s identity alone, lands on that row', () => {
  it.each(ACTS.map((a) => [a.name, a] as const))(
    '%s: the request goes to the second row\'s own route with the body as typed, and nothing '
    + 'else is sent; the re-read without that row leaves the other row named by itself', async (_n, a) => {
      const w = world()
      await open(w)
      w.answer = (url) => {
        a.drop(w)
        return url.endsWith('/end') ? [{ answered: 0 }, 200]
          : url.endsWith('/readmit') ? [{ disposition: 'admitted' }, 200] : [{}, 200]
      }
      await complete(a)
      expect(w.posts).toEqual([{ url: a.route, body: a.body }])
      // the re-read dropped the row acted on: what stands is still named by itself
      await waitFor(() => expect(() => control(a.hold)).toThrow())
      await waitFor(() => expect(document.querySelectorAll(`[id="walk-${ESC_1}"]`)).toHaveLength(1))
      const { failures } = table({ shield: true, min: 1, steps: false })
      expect(failures).toEqual([])
    }, 60000)
})

describe('issue 1090: a refused act leaves its row standing, still named by itself', () => {
  it('every act on the second rows refused: each row stays and the table still holds', async () => {
    const w = world()
    await open(w)
    w.answer = () => [{ detail: COLLEAGUE }, 409]
    const held = ACTS.filter((a) => !a.confirm)
    for (const a of held) await complete(a)
    expect(w.posts.map((p) => p.url)).toEqual(held.map((a) => a.route))
    // each refusal is said beside its own row (RecordRequests says it once, for the panel)
    await waitFor(() => expect(document.querySelectorAll('.refused')).toHaveLength(
      held.filter((a) => !a.route.includes('/record-requests/')).length))
    for (const a of held) expect(() => control(a.hold), a.name).not.toThrow()
    ready()
    const { failures } = table({ shield: true })
    expect(failures).toEqual([])
  }, 60000)
})
