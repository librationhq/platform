// Issue 2369 — CaseRoom SignPanel must NEVER arm Hold-to-Sign ("N phones will
// ring") over any of the 5 guaranteed-409 unapprovable notice states, while
// keeping Hold-to-Refuse and honest notice status cleanly accessible, and
// continuing to arm normally on approvable drafts.
import { render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom } from './CaseRoom'
import type { CardNotice, CardNotices, Seat } from './CaseRoom'

const CARD = '11111111-2222-4333-8444-555555552369'
const N1 = 'aaaaaaaa-0000-4000-8000-000000002369'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

function baseDraft(over: Partial<CardNotice> = {}): CardNotice {
  return {
    notice_id: N1,
    state: 'draft',
    owner_ref: 'ops-lead',
    urgency: 'urgent',
    harm_correction: false,
    expiry: '2026-08-14T20:00:00.000Z',
    approval: null,
    recipient_count: 143,
    deliveries: [],
    confession: null,
    words: {
      source: 'notice_columns',
      body: 'Campus notice about Cadwell Commons. Someone is being harmed by '
        + 'this today. Open the link in this message for what is known. '
        + '— Meridian Ridge College',
      refusal: null,
      instruction: null,
    },
    approvable: true,
    unapprovable_reason: null,
    ...over,
  }
}

async function mountCase(n: CardNotice, seat: Seat | null = SEAT) {
  const payload: CardNotices = { card_id: CARD, notices: [n] }
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(payload), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  const view = render(
    <main className="console"><CaseRoom cardId={CARD} seat={seat} /></main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector('.casenote')).toBeTruthy())
  return view
}

afterEach(() => {
  vi.restoreAllMocks()
})

describe('Issue 2369 — SignPanel never arms over the 5 guaranteed-409 states', () => {
  const UNAPPROVABLE_STATES: Array<[string, Partial<CardNotice>]> = [
    ['1a. harm_correction=true draft (wire approvable=false)', {
      harm_correction: true,
      approvable: false,
      unapprovable_reason: 'harm_correction',
    }],
    ['1b. harm_correction=true draft (legacy mock omitting approvable)', {
      harm_correction: true,
      approvable: undefined,
      unapprovable_reason: undefined,
    }],
    ['2. OFF_SPAN card resting draft', {
      approvable: false,
      unapprovable_reason: 'card_off_span',
    }],
    ['3. (active, protect_complete) resting draft', {
      approvable: false,
      unapprovable_reason: 'protect_complete',
    }],
    ['4. reopened_for_correction ordinary draft', {
      approvable: false,
      unapprovable_reason: 'reopened_ordinary_draft',
    }],
    ['5. discharged audience slot resting draft', {
      approvable: false,
      unapprovable_reason: 'audience_discharged',
    }],
  ]

  for (const state of ['draft', 'pending_approval'] as const) {
    it.each(UNAPPROVABLE_STATES)(
      `does NOT arm Hold-to-Sign on %s (${state}) while keeping RefusePanel accessible`,
      async (_label, over) => {
        const { container } = await mountCase(baseDraft({ state, ...over }))

        // SignPanel must NOT mount or arm Hold-to-Sign / "phones will ring".
        expect(container.querySelector('.theact:not(.refuseact)')).toBeNull()
        expect(container.textContent).not.toContain('phones will ring')
        expect(container.textContent).not.toContain('phone will ring')
        expect(container.textContent).not.toContain('Hold to sign')
        expect(container.textContent).not.toContain('Approve this notice')

        // Honest notice status + RefusePanel remain cleanly accessible.
        expect(container.querySelector('.casenote > .notekick')).toBeTruthy()
        expect(container.textContent).toContain('no human has signed this notice')
        expect(container.querySelector('.refuseact .signhold')).toBeTruthy()
        expect(container.textContent).toContain('Hold to refuse')
      },
    )
  }

  it('keeps no_sealed_assessment and unwordable diagnostics without arming Hold-to-Sign', async () => {
    const noAssessment = await mountCase(baseDraft({
      recipient_count: null,
      approvable: false,
      unapprovable_reason: 'no_sealed_assessment',
    }))
    expect(noAssessment.container.querySelector('.theact:not(.refuseact) .signhold')).toBeNull()
    expect(noAssessment.container.textContent).toContain('cannot be stated')
    expect(noAssessment.container.textContent).not.toContain('phones will ring')
    noAssessment.unmount()

    const refusal = 'template BUILD_AUTHORED refused'
    const unwordable = await mountCase(baseDraft({
      words: { source: 'notice_columns', body: null, refusal, instruction: null },
      approvable: false,
      unapprovable_reason: 'unwordable',
    }))
    expect(unwordable.container.querySelector('.theact:not(.refuseact) .signhold')).toBeNull()
    expect(unwordable.container.textContent).toContain(refusal)
    expect(unwordable.container.textContent).not.toContain('phones will ring')
    expect(unwordable.container.querySelector('.refuseact .signhold')).toBeTruthy()
  })

  it('never arms "0 phones will ring" when recipient_count is 0', async () => {
    for (const over of [
      { recipient_count: 0, approvable: false, unapprovable_reason: 'no_recipients' },
      { recipient_count: 0, approvable: undefined, unapprovable_reason: undefined },
    ]) {
      const { container, unmount } = await mountCase(baseDraft(over))
      expect(container.querySelector('.theact:not(.refuseact)')).toBeNull()
      expect(container.textContent).not.toContain('0 phones will ring')
      expect(container.querySelector('.refuseact .signhold')).toBeTruthy()
      unmount()
    }
  })

  it('does not mount SignPanel on a prior-approval draft (Leg a stale body, Leg b missing body, or unwordable signed body)', async () => {
    const priorApproval = {
      approver_ref: 'dean-okonkwo',
      reason: 'prior seal',
      approved_at: '2026-08-14T14:00:00.000Z',
    }
    const cases: Array<Partial<CardNotice>> = [
      {
        approvable: false,
        unapprovable_reason: 'unwordable',
        recipient_count: 143,
        words: {
          source: 'signed_artifact',
          body: 'Prior signed body.',
          refusal: null,
          instruction: null,
        },
      },
      {
        approvable: false,
        unapprovable_reason: 'prior_approval',
        approval: priorApproval,
        recipient_count: 143,
        words: {
          source: 'signed_artifact',
          body: 'Prior signed body.',
          refusal: null,
          instruction: 'Use the Hargrove Hall entrance.',
        },
      },
      {
        approvable: false,
        unapprovable_reason: 'prior_approval',
        approval: priorApproval,
        recipient_count: 143,
        words: {
          source: 'signed_artifact',
          body: null,
          refusal: `notice '${N1}' carries an approval with no signed words`,
          instruction: null,
        },
      },
    ]
    for (const over of cases) {
      for (const state of ['draft', 'pending_approval'] as const) {
        const { container, unmount } = await mountCase(baseDraft({ state, ...over }))
        expect(container.querySelector('.theact:not(.refuseact)')).toBeNull()
        expect(container.textContent).not.toContain('phones will ring')
        expect(container.textContent).not.toContain('Hold to sign')
        expect(container.querySelector('.refuseact .signhold')).toBeTruthy()
        unmount()
      }
    }
  })

  it('arms SignPanel normally on an approvable ordinary draft and pending_approval', async () => {
    for (const state of ['draft', 'pending_approval'] as const) {
      const { container, unmount } = await mountCase(baseDraft({
        state,
        harm_correction: false,
        approvable: true,
        unapprovable_reason: null,
      }))
      expect(container.querySelector('.theact:not(.refuseact) .signhold')).toBeTruthy()
      expect(container.textContent).toContain('143 phones will ring')
      expect(container.textContent).toContain('Hold to sign')
      expect(container.querySelector('.refuseact .signhold')).toBeTruthy()
      unmount()
    }
  })

  it('has zero axe accessibility violations on an unapprovable resting draft', async () => {
    const { container } = await mountCase(baseDraft({
      harm_correction: true,
      approvable: false,
      unapprovable_reason: 'harm_correction',
    }))
    const result = await axe.run(container, {
      resultTypes: ['violations', 'incomplete'],
    })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})
