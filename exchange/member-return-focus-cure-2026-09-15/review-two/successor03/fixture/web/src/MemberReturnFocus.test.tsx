import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'
import type { MemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional Member' }
const label = 'What is happening, and where?'
const draft = 'The fictional north ramp has a broken rail.'
const range = { start: 15, end: 25, direction: 'backward' as const }
const owners: MemberReporting[] = []
const answer = (value: unknown) => new Response(JSON.stringify(value), { status: 200 })

afterEach(() => {
  cleanup()
  owners.splice(0).forEach((owner) => owner.dispose())
  vi.restoreAllMocks()
})

function fixture() {
  let finish!: (value: Response) => void
  const fetcher = vi.fn<typeof fetch>().mockResolvedValueOnce(answer({ tenant_id: tenant, member }))
    .mockImplementationOnce(() => new Promise<Response>((resolve) => { finish = resolve }))
  const owner = createMemberReporting(fetcher)
  owners.push(owner)
  render(<MemberReport owner={owner} />)
  return { owner, fetcher, finish: (next: typeof member) => finish(answer({ tenant_id: tenant, member: next })) }
}

async function editing() {
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  fireEvent.change(input, { target: { value: draft } })
  input.focus()
  input.setSelectionRange(range.start, range.end, range.direction)
  expect(document.activeElement).toBe(input)
  expect([input.selectionStart, input.selectionEnd, input.selectionDirection])
    .toEqual([range.start, range.end, range.direction])
  return input
}

function observation(input: HTMLTextAreaElement, previous: HTMLTextAreaElement) {
  return { activeTag: document.activeElement?.tagName, activeId: document.activeElement?.id,
    activeIsReturnedTextarea: document.activeElement === input,
    activeIsOldTextarea: document.activeElement === previous,
    reusedTextarea: input === previous, oldTextareaConnected: previous.isConnected,
    text: input.value, selection: [input.selectionStart, input.selectionEnd, input.selectionDirection] }
}

it('restores the editing position after window return confirms the same scope', async () => {
  const f = fixture()
  const before = await editing()
  const submission = f.owner.getSnapshot().submission
  fireEvent(window, new Event('focus'))
  expect(f.owner.getSnapshot().status).toBe('checking')
  expect(screen.queryByRole('textbox', { name: label })).toBeNull()
  await act(async () => { f.finish(member) })
  const returned = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  console.log('FOCUS_OBSERVATION same-scope ' + JSON.stringify(observation(returned, before)))
  expect(f.fetcher).toHaveBeenCalledTimes(2)
  expect(f.owner.getSnapshot().submission).toBe(submission)
  expect(returned.value).toBe(draft)
  expect.soft(document.activeElement === returned, 'Editing focus should return to the confirmed-scope textarea').toBe(true)
  expect.soft([returned.selectionStart, returned.selectionEnd, returned.selectionDirection],
    'The selected editing range and direction should survive same-scope revalidation')
    .toEqual([range.start, range.end, range.direction])
})

it('does not restore a previous scope draft or focus reference after a visibility return changes scope', async () => {
  let visible: DocumentVisibilityState = 'visible'
  vi.spyOn(document, 'visibilityState', 'get').mockImplementation(() => visible)
  const f = fixture()
  const before = await editing()
  const oldSubmission = f.owner.getSnapshot().submission!
  visible = 'hidden'
  fireEvent(document, new Event('visibilitychange'))
  expect(screen.queryByRole('textbox', { name: label })).toBeNull()
  visible = 'visible'
  fireEvent(document, new Event('visibilitychange'))
  expect(f.owner.getSnapshot().status).toBe('checking')
  const next = { ...member, member_id: '20000000-0000-4000-8000-000000000002',
    session_id: '30000000-0000-4000-8000-000000000002', display_name: 'Different Fictional Member' }
  await act(async () => { f.finish(next) })
  const returned = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  console.log('FOCUS_OBSERVATION changed-scope ' + JSON.stringify(observation(returned, before)))
  expect(f.fetcher).toHaveBeenCalledTimes(2)
  expect(f.owner.getSnapshot().submission).not.toBe(oldSubmission)
  expect(returned.value).toBe('')
  expect(screen.queryByDisplayValue(draft)).toBeNull()
  expect(document.activeElement).not.toBe(before)
  oldSubmission.edit('An old owner must not restore its report', false)
  expect(oldSubmission.getSnapshot().text).toBe('')
  expect(returned.value).toBe('')
})
