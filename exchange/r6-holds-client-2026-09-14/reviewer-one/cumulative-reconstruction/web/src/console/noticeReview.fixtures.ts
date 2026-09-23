import { vi } from 'vitest'
import type { CardNotice, CardNotices } from './CaseRoom'
import type { Seat, ApprovalActionReview, RefusalReview, NoticeTerms } from './noticeReview'

export const CARD = '11111111-2222-4333-8444-555555555555'
export const CARD2 = '11111111-2222-4333-8444-555555555556'
export const N1 = 'aaaaaaaa-0000-4000-8000-000000000001'
export const N2 = 'aaaaaaaa-0000-4000-8000-000000000002'
export const SEAT: Seat = { operator_id: 'bbbbbbbb-0000-4000-8000-000000000001',
  tenant_id: 'cccccccc-0000-4000-8000-000000000001', handle: 'operator-example',
  display_name: 'Example Operator', seat: 'approver' }
export const OTHER: Seat = { ...SEAT, operator_id: 'bbbbbbbb-0000-4000-8000-000000000002',
  handle: 'alternate-example', display_name: 'Alternate Example' }
export function notice(over: Partial<CardNotice> = {}): CardNotice {
  return { notice_id: N1, state: 'draft', owner_ref: 'facilities-example', urgency: 'urgent',
    harm_correction: false, expiry: '2026-09-15T10:00:00Z', approval: null,
    recipient_count: 3, deliveries: [], confession: null,
    words: { source: 'notice_columns', body: 'Public draft words.', refusal: null, instruction: 'Use the north entrance.' }, ...over }
}
export const notices = (list = [notice()], card_id = CARD): CardNotices => ({ card_id, notices: list })
export function terms(n = notice(), actor = SEAT, card = CARD): NoticeTerms {
  return { tenant_id: actor.tenant_id, notice_id: n.notice_id, card_id: card,
    harm_correction: n.harm_correction, audience_idx: 2, state: n.state,
    owner_ref: n.owner_ref, urgency: n.urgency, expiry: n.expiry,
    correction_event_id: null, safety_adjacent: false }
}
export function approval(reason = 'An approval reason.', n = notice(), actor = SEAT, card = CARD): ApprovalActionReview {
  return { format: 'notice-approval-action-review/v1', actor: { ...actor }, reason,
    commitment: 'b'.repeat(64), approval: { format: 'notice-approval-review/v1',
      ...terms(n, actor, card), approver_ref: actor.handle, commitment: 'a'.repeat(64),
      view: { snapshot_id: 'dddddddd-0000-4000-8000-000000000001', recipient_count: 7,
        criteria_version: 'fixture-criteria/v1', template_release: 'fixture-templates/v1',
        template_id: 'ordinary.urgent', template_slots: { instruction: 'Use the north entrance.' },
        instruction: 'Use the north entrance.', rendered_body: 'Reviewed notice words.', link_rule: 'fixture-link/v1' } } }
}
export function refusal(reason = 'A refusal reason.', n = notice(), actor = SEAT, card = CARD): RefusalReview {
  return { format: 'notice-refusal-review/v1', actor: { ...actor }, reason,
    // Default fixtures use ordinary ASCII spaces only; specific Unicode tests
    // supply recorded_reason independently. This is not a Python-strip clone.
    recorded_reason: reason.replace(/^ +| +$/g, ''), commitment: 'c'.repeat(64),
    notice: terms(n, actor, card), words: { ...n.words, source: 'notice_columns' } }
}
export function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
}
export function deferred<T>() {
  let resolve!: (value: T) => void, reject!: (reason?: unknown) => void
  const promise = new Promise<T>((a, b) => { resolve = a; reject = b })
  return { promise, resolve, reject }
}
type Call = { url: string; init?: RequestInit }
export function wire(initial = notices()) {
  const state = { read: initial, actor: { ...SEAT } }
  const calls: Call[] = []
  const control: { hook?: (url: string, init?: RequestInit) => Response | Promise<Response> | undefined } = {}
  vi.spyOn(globalThis, 'fetch').mockImplementation((async (input, init) => {
    const url = String(input)
    calls.push({ url, init })
    const custom = control.hook?.(url, init)
    if (custom) return await custom
    if (!init?.method) return json(state.read)
    const reason = JSON.parse(String(init.body)).reason
    const id = url.split('/')[4]
    const n = state.read.notices.find(n => n.notice_id === id) ?? notice({ notice_id: id })
    if (url.endsWith('/approval-review')) return json(approval(reason, n, state.actor, state.read.card_id))
    if (url.endsWith('/reject-review')) return json(refusal(reason, n, state.actor, state.read.card_id))
    if (url.endsWith('/approve')) return json({ approval_id: 'ffffffff-0000-4000-8000-000000000001', state: 'approved', approved_by: state.actor.handle })
    if (url.endsWith('/reject')) return json({ notice_id: id, state: 'rejected', held_rows_withdrawn: 0, rejected_by: state.actor.handle })
    throw new Error(`Unexpected fictional route ${url}`)
  }) as typeof fetch)
  return { state, calls, control, finals: () => calls.filter(c => /\/(approve|reject)$/.test(c.url)),
    preparations: () => calls.filter(c => /\/(approval-review|reject-review)$/.test(c.url)) }
}

// Generated once by v4/derive-reason-contract.py using the exact recorded Python3.12 runtime.
export const PYTHON_REASON_BASIS = {
  "runtime": "/private/tmp/libration-r6-py312-olh27u7l/bin/python",
  "python_version": "3.12.14 (main, Aug 12 2026, 13:57:54) [Clang 21.0.0 (clang-2100.1.1.101)]",
  "unicode_version": "15.0.0",
  "source": "/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/packages/spine/api/console_api.py",
  "source_sha256": "bf25e61fff33a614443d194f0e06a13506a3f69133b2df0de255e21e0b2183fe",
  "selected_predicate": "_CONTROL + _a_reason_is_one_plain_line; visible criterion measured on constructed reasons",
  "python_space_codepoints": [
    "U+0009",
    "U+000A",
    "U+000B",
    "U+000C",
    "U+000D",
    "U+001C",
    "U+001D",
    "U+001E",
    "U+001F",
    "U+0020",
    "U+0085",
    "U+00A0",
    "U+1680",
    "U+2000",
    "U+2001",
    "U+2002",
    "U+2003",
    "U+2004",
    "U+2005",
    "U+2006",
    "U+2007",
    "U+2008",
    "U+2009",
    "U+200A",
    "U+2028",
    "U+2029",
    "U+202F",
    "U+205F",
    "U+3000"
  ],
  "admitted_strip_codepoints": [
    "U+0020",
    "U+00A0",
    "U+1680",
    "U+2000",
    "U+2001",
    "U+2002",
    "U+2003",
    "U+2004",
    "U+2005",
    "U+2006",
    "U+2007",
    "U+2008",
    "U+2009",
    "U+200A",
    "U+202F",
    "U+205F",
    "U+3000"
  ],
  "forbidden_control_count": 76,
  "case_count": 115,
  "admitted_case_count": 39
} as const
export const PYTHON_REASON_CASES = [
  {
    "name": "edge-U+0020",
    "raw": " A visible reason. ",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+0020",
    "raw": "A visible reason.",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+00A0",
    "raw": "\u00a0A visible reason.\u00a0",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+00A0",
    "raw": "A\u00a0visible reason.",
    "recorded": "A\u00a0visible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+1680",
    "raw": "\u1680A visible reason.\u1680",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+1680",
    "raw": "A\u1680visible reason.",
    "recorded": "A\u1680visible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+2000",
    "raw": "\u2000A visible reason.\u2000",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+2000",
    "raw": "A\u2000visible reason.",
    "recorded": "A\u2000visible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+2001",
    "raw": "\u2001A visible reason.\u2001",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+2001",
    "raw": "A\u2001visible reason.",
    "recorded": "A\u2001visible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+2002",
    "raw": "\u2002A visible reason.\u2002",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+2002",
    "raw": "A\u2002visible reason.",
    "recorded": "A\u2002visible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+2003",
    "raw": "\u2003A visible reason.\u2003",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+2003",
    "raw": "A\u2003visible reason.",
    "recorded": "A\u2003visible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+2004",
    "raw": "\u2004A visible reason.\u2004",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+2004",
    "raw": "A\u2004visible reason.",
    "recorded": "A\u2004visible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+2005",
    "raw": "\u2005A visible reason.\u2005",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+2005",
    "raw": "A\u2005visible reason.",
    "recorded": "A\u2005visible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+2006",
    "raw": "\u2006A visible reason.\u2006",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+2006",
    "raw": "A\u2006visible reason.",
    "recorded": "A\u2006visible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+2007",
    "raw": "\u2007A visible reason.\u2007",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+2007",
    "raw": "A\u2007visible reason.",
    "recorded": "A\u2007visible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+2008",
    "raw": "\u2008A visible reason.\u2008",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+2008",
    "raw": "A\u2008visible reason.",
    "recorded": "A\u2008visible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+2009",
    "raw": "\u2009A visible reason.\u2009",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+2009",
    "raw": "A\u2009visible reason.",
    "recorded": "A\u2009visible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+200A",
    "raw": "\u200aA visible reason.\u200a",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+200A",
    "raw": "A\u200avisible reason.",
    "recorded": "A\u200avisible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+202F",
    "raw": "\u202fA visible reason.\u202f",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+202F",
    "raw": "A\u202fvisible reason.",
    "recorded": "A\u202fvisible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+205F",
    "raw": "\u205fA visible reason.\u205f",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+205F",
    "raw": "A\u205fvisible reason.",
    "recorded": "A\u205fvisible reason.",
    "admitted": true
  },
  {
    "name": "edge-U+3000",
    "raw": "\u3000A visible reason.\u3000",
    "recorded": "A visible reason.",
    "admitted": true
  },
  {
    "name": "internal-U+3000",
    "raw": "A\u3000visible reason.",
    "recorded": "A\u3000visible reason.",
    "admitted": true
  },
  {
    "name": "forbidden-U+0000",
    "raw": "\u0000A visible reason.\u0000",
    "recorded": "\u0000A visible reason.\u0000",
    "admitted": false
  },
  {
    "name": "forbidden-U+0001",
    "raw": "\u0001A visible reason.\u0001",
    "recorded": "\u0001A visible reason.\u0001",
    "admitted": false
  },
  {
    "name": "forbidden-U+0002",
    "raw": "\u0002A visible reason.\u0002",
    "recorded": "\u0002A visible reason.\u0002",
    "admitted": false
  },
  {
    "name": "forbidden-U+0003",
    "raw": "\u0003A visible reason.\u0003",
    "recorded": "\u0003A visible reason.\u0003",
    "admitted": false
  },
  {
    "name": "forbidden-U+0004",
    "raw": "\u0004A visible reason.\u0004",
    "recorded": "\u0004A visible reason.\u0004",
    "admitted": false
  },
  {
    "name": "forbidden-U+0005",
    "raw": "\u0005A visible reason.\u0005",
    "recorded": "\u0005A visible reason.\u0005",
    "admitted": false
  },
  {
    "name": "forbidden-U+0006",
    "raw": "\u0006A visible reason.\u0006",
    "recorded": "\u0006A visible reason.\u0006",
    "admitted": false
  },
  {
    "name": "forbidden-U+0007",
    "raw": "\u0007A visible reason.\u0007",
    "recorded": "\u0007A visible reason.\u0007",
    "admitted": false
  },
  {
    "name": "forbidden-U+0008",
    "raw": "\bA visible reason.\b",
    "recorded": "\bA visible reason.\b",
    "admitted": false
  },
  {
    "name": "forbidden-U+0009",
    "raw": "\tA visible reason.\t",
    "recorded": "A visible reason.",
    "admitted": false
  },
  {
    "name": "forbidden-U+000A",
    "raw": "\nA visible reason.\n",
    "recorded": "A visible reason.",
    "admitted": false
  },
  {
    "name": "forbidden-U+000B",
    "raw": "\u000bA visible reason.\u000b",
    "recorded": "A visible reason.",
    "admitted": false
  },
  {
    "name": "forbidden-U+000C",
    "raw": "\fA visible reason.\f",
    "recorded": "A visible reason.",
    "admitted": false
  },
  {
    "name": "forbidden-U+000D",
    "raw": "\rA visible reason.\r",
    "recorded": "A visible reason.",
    "admitted": false
  },
  {
    "name": "forbidden-U+000E",
    "raw": "\u000eA visible reason.\u000e",
    "recorded": "\u000eA visible reason.\u000e",
    "admitted": false
  },
  {
    "name": "forbidden-U+000F",
    "raw": "\u000fA visible reason.\u000f",
    "recorded": "\u000fA visible reason.\u000f",
    "admitted": false
  },
  {
    "name": "forbidden-U+0010",
    "raw": "\u0010A visible reason.\u0010",
    "recorded": "\u0010A visible reason.\u0010",
    "admitted": false
  },
  {
    "name": "forbidden-U+0011",
    "raw": "\u0011A visible reason.\u0011",
    "recorded": "\u0011A visible reason.\u0011",
    "admitted": false
  },
  {
    "name": "forbidden-U+0012",
    "raw": "\u0012A visible reason.\u0012",
    "recorded": "\u0012A visible reason.\u0012",
    "admitted": false
  },
  {
    "name": "forbidden-U+0013",
    "raw": "\u0013A visible reason.\u0013",
    "recorded": "\u0013A visible reason.\u0013",
    "admitted": false
  },
  {
    "name": "forbidden-U+0014",
    "raw": "\u0014A visible reason.\u0014",
    "recorded": "\u0014A visible reason.\u0014",
    "admitted": false
  },
  {
    "name": "forbidden-U+0015",
    "raw": "\u0015A visible reason.\u0015",
    "recorded": "\u0015A visible reason.\u0015",
    "admitted": false
  },
  {
    "name": "forbidden-U+0016",
    "raw": "\u0016A visible reason.\u0016",
    "recorded": "\u0016A visible reason.\u0016",
    "admitted": false
  },
  {
    "name": "forbidden-U+0017",
    "raw": "\u0017A visible reason.\u0017",
    "recorded": "\u0017A visible reason.\u0017",
    "admitted": false
  },
  {
    "name": "forbidden-U+0018",
    "raw": "\u0018A visible reason.\u0018",
    "recorded": "\u0018A visible reason.\u0018",
    "admitted": false
  },
  {
    "name": "forbidden-U+0019",
    "raw": "\u0019A visible reason.\u0019",
    "recorded": "\u0019A visible reason.\u0019",
    "admitted": false
  },
  {
    "name": "forbidden-U+001A",
    "raw": "\u001aA visible reason.\u001a",
    "recorded": "\u001aA visible reason.\u001a",
    "admitted": false
  },
  {
    "name": "forbidden-U+001B",
    "raw": "\u001bA visible reason.\u001b",
    "recorded": "\u001bA visible reason.\u001b",
    "admitted": false
  },
  {
    "name": "forbidden-U+001C",
    "raw": "\u001cA visible reason.\u001c",
    "recorded": "A visible reason.",
    "admitted": false
  },
  {
    "name": "forbidden-U+001D",
    "raw": "\u001dA visible reason.\u001d",
    "recorded": "A visible reason.",
    "admitted": false
  },
  {
    "name": "forbidden-U+001E",
    "raw": "\u001eA visible reason.\u001e",
    "recorded": "A visible reason.",
    "admitted": false
  },
  {
    "name": "forbidden-U+001F",
    "raw": "\u001fA visible reason.\u001f",
    "recorded": "A visible reason.",
    "admitted": false
  },
  {
    "name": "forbidden-U+007F",
    "raw": "\u007fA visible reason.\u007f",
    "recorded": "\u007fA visible reason.\u007f",
    "admitted": false
  },
  {
    "name": "forbidden-U+0080",
    "raw": "\u0080A visible reason.\u0080",
    "recorded": "\u0080A visible reason.\u0080",
    "admitted": false
  },
  {
    "name": "forbidden-U+0081",
    "raw": "\u0081A visible reason.\u0081",
    "recorded": "\u0081A visible reason.\u0081",
    "admitted": false
  },
  {
    "name": "forbidden-U+0082",
    "raw": "\u0082A visible reason.\u0082",
    "recorded": "\u0082A visible reason.\u0082",
    "admitted": false
  },
  {
    "name": "forbidden-U+0083",
    "raw": "\u0083A visible reason.\u0083",
    "recorded": "\u0083A visible reason.\u0083",
    "admitted": false
  },
  {
    "name": "forbidden-U+0084",
    "raw": "\u0084A visible reason.\u0084",
    "recorded": "\u0084A visible reason.\u0084",
    "admitted": false
  },
  {
    "name": "forbidden-U+0085",
    "raw": "\u0085A visible reason.\u0085",
    "recorded": "A visible reason.",
    "admitted": false
  },
  {
    "name": "forbidden-U+0086",
    "raw": "\u0086A visible reason.\u0086",
    "recorded": "\u0086A visible reason.\u0086",
    "admitted": false
  },
  {
    "name": "forbidden-U+0087",
    "raw": "\u0087A visible reason.\u0087",
    "recorded": "\u0087A visible reason.\u0087",
    "admitted": false
  },
  {
    "name": "forbidden-U+0088",
    "raw": "\u0088A visible reason.\u0088",
    "recorded": "\u0088A visible reason.\u0088",
    "admitted": false
  },
  {
    "name": "forbidden-U+0089",
    "raw": "\u0089A visible reason.\u0089",
    "recorded": "\u0089A visible reason.\u0089",
    "admitted": false
  },
  {
    "name": "forbidden-U+008A",
    "raw": "\u008aA visible reason.\u008a",
    "recorded": "\u008aA visible reason.\u008a",
    "admitted": false
  },
  {
    "name": "forbidden-U+008B",
    "raw": "\u008bA visible reason.\u008b",
    "recorded": "\u008bA visible reason.\u008b",
    "admitted": false
  },
  {
    "name": "forbidden-U+008C",
    "raw": "\u008cA visible reason.\u008c",
    "recorded": "\u008cA visible reason.\u008c",
    "admitted": false
  },
  {
    "name": "forbidden-U+008D",
    "raw": "\u008dA visible reason.\u008d",
    "recorded": "\u008dA visible reason.\u008d",
    "admitted": false
  },
  {
    "name": "forbidden-U+008E",
    "raw": "\u008eA visible reason.\u008e",
    "recorded": "\u008eA visible reason.\u008e",
    "admitted": false
  },
  {
    "name": "forbidden-U+008F",
    "raw": "\u008fA visible reason.\u008f",
    "recorded": "\u008fA visible reason.\u008f",
    "admitted": false
  },
  {
    "name": "forbidden-U+0090",
    "raw": "\u0090A visible reason.\u0090",
    "recorded": "\u0090A visible reason.\u0090",
    "admitted": false
  },
  {
    "name": "forbidden-U+0091",
    "raw": "\u0091A visible reason.\u0091",
    "recorded": "\u0091A visible reason.\u0091",
    "admitted": false
  },
  {
    "name": "forbidden-U+0092",
    "raw": "\u0092A visible reason.\u0092",
    "recorded": "\u0092A visible reason.\u0092",
    "admitted": false
  },
  {
    "name": "forbidden-U+0093",
    "raw": "\u0093A visible reason.\u0093",
    "recorded": "\u0093A visible reason.\u0093",
    "admitted": false
  },
  {
    "name": "forbidden-U+0094",
    "raw": "\u0094A visible reason.\u0094",
    "recorded": "\u0094A visible reason.\u0094",
    "admitted": false
  },
  {
    "name": "forbidden-U+0095",
    "raw": "\u0095A visible reason.\u0095",
    "recorded": "\u0095A visible reason.\u0095",
    "admitted": false
  },
  {
    "name": "forbidden-U+0096",
    "raw": "\u0096A visible reason.\u0096",
    "recorded": "\u0096A visible reason.\u0096",
    "admitted": false
  },
  {
    "name": "forbidden-U+0097",
    "raw": "\u0097A visible reason.\u0097",
    "recorded": "\u0097A visible reason.\u0097",
    "admitted": false
  },
  {
    "name": "forbidden-U+0098",
    "raw": "\u0098A visible reason.\u0098",
    "recorded": "\u0098A visible reason.\u0098",
    "admitted": false
  },
  {
    "name": "forbidden-U+0099",
    "raw": "\u0099A visible reason.\u0099",
    "recorded": "\u0099A visible reason.\u0099",
    "admitted": false
  },
  {
    "name": "forbidden-U+009A",
    "raw": "\u009aA visible reason.\u009a",
    "recorded": "\u009aA visible reason.\u009a",
    "admitted": false
  },
  {
    "name": "forbidden-U+009B",
    "raw": "\u009bA visible reason.\u009b",
    "recorded": "\u009bA visible reason.\u009b",
    "admitted": false
  },
  {
    "name": "forbidden-U+009C",
    "raw": "\u009cA visible reason.\u009c",
    "recorded": "\u009cA visible reason.\u009c",
    "admitted": false
  },
  {
    "name": "forbidden-U+009D",
    "raw": "\u009dA visible reason.\u009d",
    "recorded": "\u009dA visible reason.\u009d",
    "admitted": false
  },
  {
    "name": "forbidden-U+009E",
    "raw": "\u009eA visible reason.\u009e",
    "recorded": "\u009eA visible reason.\u009e",
    "admitted": false
  },
  {
    "name": "forbidden-U+009F",
    "raw": "\u009fA visible reason.\u009f",
    "recorded": "\u009fA visible reason.\u009f",
    "admitted": false
  },
  {
    "name": "forbidden-U+2028",
    "raw": "\u2028A visible reason.\u2028",
    "recorded": "A visible reason.",
    "admitted": false
  },
  {
    "name": "forbidden-U+2029",
    "raw": "\u2029A visible reason.\u2029",
    "recorded": "A visible reason.",
    "admitted": false
  },
  {
    "name": "forbidden-U+202A",
    "raw": "\u202aA visible reason.\u202a",
    "recorded": "\u202aA visible reason.\u202a",
    "admitted": false
  },
  {
    "name": "forbidden-U+202B",
    "raw": "\u202bA visible reason.\u202b",
    "recorded": "\u202bA visible reason.\u202b",
    "admitted": false
  },
  {
    "name": "forbidden-U+202C",
    "raw": "\u202cA visible reason.\u202c",
    "recorded": "\u202cA visible reason.\u202c",
    "admitted": false
  },
  {
    "name": "forbidden-U+202D",
    "raw": "\u202dA visible reason.\u202d",
    "recorded": "\u202dA visible reason.\u202d",
    "admitted": false
  },
  {
    "name": "forbidden-U+202E",
    "raw": "\u202eA visible reason.\u202e",
    "recorded": "\u202eA visible reason.\u202e",
    "admitted": false
  },
  {
    "name": "forbidden-U+2066",
    "raw": "\u2066A visible reason.\u2066",
    "recorded": "\u2066A visible reason.\u2066",
    "admitted": false
  },
  {
    "name": "forbidden-U+2067",
    "raw": "\u2067A visible reason.\u2067",
    "recorded": "\u2067A visible reason.\u2067",
    "admitted": false
  },
  {
    "name": "forbidden-U+2068",
    "raw": "\u2068A visible reason.\u2068",
    "recorded": "\u2068A visible reason.\u2068",
    "admitted": false
  },
  {
    "name": "forbidden-U+2069",
    "raw": "\u2069A visible reason.\u2069",
    "recorded": "\u2069A visible reason.\u2069",
    "admitted": false
  },
  {
    "name": "BOM-retained",
    "raw": "\ufeffA visible reason.\ufeff",
    "recorded": "\ufeffA visible reason.\ufeff",
    "admitted": true
  },
  {
    "name": "spaces-around-BOM-retained",
    "raw": " \ufeffA visible reason.\u00a0 ",
    "recorded": "\ufeffA visible reason.",
    "admitted": true
  },
  {
    "name": "BOM-stops-edge-stripping",
    "raw": "\ufeff  A visible reason.  \ufeff",
    "recorded": "\ufeff  A visible reason.  \ufeff",
    "admitted": true
  },
  {
    "name": "zero-width-space-retained",
    "raw": "\u200bA visible reason.\u200b",
    "recorded": "\u200bA visible reason.\u200b",
    "admitted": true
  },
  {
    "name": "all-admitted-edge-spaces",
    "raw": " \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u202f\u205f\u3000A visible reason.\u3000\u205f\u202f\u200a\u2009\u2008\u2007\u2006\u2005\u2004\u2003\u2002\u2001\u2000\u1680\u00a0 ",
    "recorded": "A visible reason.",
    "admitted": true
  }
] as const
