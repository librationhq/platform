import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional layout member' }
const label = 'What is happening, and where?'
const warning = 'Signing in or out clears this tab’s current report. A submitted report may already have been received.'
const answer = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
const context = (identity: typeof member | null = null) => answer({ tenant_id: tenant, member: identity })
const owners: ReturnType<typeof createMemberReporting>[] = []
afterEach(() => { cleanup(); owners.splice(0).forEach((owner) => owner.dispose()); vi.restoreAllMocks() })

function mount(transport: typeof fetch) {
  const owner = createMemberReporting(transport)
  owners.push(owner)
  render(<MemberReport owner={owner} />)
  return owner
}
function disclosure() {
  const summary = screen.getByText('Sign in', { selector: 'summary' })
  return { summary, details: summary.closest('details')! }
}
async function toggle() {
  const { summary, details } = disclosure()
  const wasOpen = details.open
  fireEvent.click(summary)
  await waitFor(() => expect(details.open).toBe(!wasOpen))
}

it('keeps one report landmark and heading through checking, with a native closed optional sign-in', async () => {
  let finish!: (value: Response) => void
  mount(vi.fn<typeof fetch>(() => new Promise((resolve) => { finish = resolve })))
  const main = screen.getByRole('main')
  const heading = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
  expect(main.contains(heading)).toBe(true)
  expect(screen.getByText('Checking your session…')).toBeTruthy()
  expect(screen.queryByText('Reporting without a verified member session.')).toBeNull()
  expect(screen.queryByRole('textbox', { name: label })).toBeNull()
  expect(disclosure().details.open).toBe(false)
  expect(screen.getByText('Sign-in is optional for reporting.')).toBeTruthy()
  await act(async () => { finish(context()) })
  const input = await screen.findByRole('textbox', { name: label })
  expect(screen.getAllByRole('main')).toEqual([main])
  expect(screen.getAllByRole('heading', { level: 1 })).toEqual([heading])
  expect(disclosure().summary.compareDocumentPosition(input) & Node.DOCUMENT_POSITION_FOLLOWING).not.toBe(0)
  expect(document.activeElement).toBe(document.body)
  // jsdom's role query exposes descendants of closed native details. Check the
  // actual disclosure structure; native tab/AT exclusion needs browser review.
  const handle = screen.getByLabelText('Member handle')
  expect(handle.closest('details')).toBe(disclosure().details)
  expect(disclosure().details.open).toBe(false)
  expect(handle.hasAttribute('tabindex')).toBe(false)
})

it('opening and closing sign-in preserves the exact draft owner and unverified submission scope', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context()).mockResolvedValueOnce(answer({
    receipt_id: '40000000-0000-4000-8000-000000000001', receipt_generation: 'r3-intake-receipt/v1',
    disposition: 'queued', admission_state: 'pending', card_id: null, report_id: null, emergency_redirect: false,
  }))
  const owner = mount(transport)
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  fireEvent.change(input, { target: { value: 'The fictional ramp needs repair.' } })
  const held = owner.getSnapshot().submission
  const scope = owner.getSnapshot().context
  await toggle()
  await toggle()
  expect(owner.getSnapshot().submission).toBe(held)
  expect(owner.getSnapshot().context).toBe(scope)
  expect(input.value).toBe('The fictional ramp needs repair.')
  expect(transport).toHaveBeenCalledTimes(1)
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText('Received.')
  expect(transport.mock.calls.map(([url]) => url)).toEqual(['/api/member/session/context', '/api/reports'])
  expect(new Headers(transport.mock.calls[1][1]?.headers).get('X-Libration-Report-Scope')).toBe(tenant + '/unverified')
  expect(JSON.parse(String(transport.mock.calls[1][1]?.body))).toMatchObject({
    reporter_ref: null, content_text: 'The fictional ramp needs repair.', affirmative_emergency_request: false,
  })
})

it('closing the native disclosure clears its password without signing in or discarding the draft', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValue(context())
  const owner = mount(transport)
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  fireEvent.change(input, { target: { value: 'A fictional retained draft.' } })
  await toggle()
  fireEvent.change(screen.getByLabelText('Member handle'), { target: { value: 'fictional-handle' } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-password' } })
  await toggle()
  await waitFor(() => expect((screen.getByLabelText('Password') as HTMLInputElement).value).toBe(''))
  await toggle()
  expect((screen.getByLabelText('Password') as HTMLInputElement).value).toBe('')
  expect((screen.getByLabelText('Member handle') as HTMLInputElement).value).toBe('fictional-handle')
  expect(owner.getSnapshot().submission?.getSnapshot().text).toBe(input.value)
  expect(transport).toHaveBeenCalledTimes(1)
})

it('a chosen disclosure cancels saved editing focus even when same-scope return removes it', async () => {
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context(member))
    .mockImplementationOnce(() => new Promise((resolve) => { finish = resolve }))
  const owner = mount(transport)
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  fireEvent.change(input, { target: { value: 'The fictional rail needs repair.' } })
  const held = owner.getSnapshot().submission
  input.focus()
  input.setSelectionRange(4, 14, 'backward')
  fireEvent(window, new Event('focus'))
  const chosen = disclosure().summary
  chosen.focus()
  expect(document.activeElement).toBe(chosen)
  await act(async () => { finish(context(member)) })
  const returned = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  expect(chosen.isConnected).toBe(false)
  expect(owner.getSnapshot().submission).toBe(held)
  expect(returned.value).toBe('The fictional rail needs repair.')
  expect(document.activeElement).toBe(document.body)
  expect(document.activeElement).not.toBe(returned)
})

it('clears a password on close even when native toggle notifications coalesce with a quick reopen', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValue(context())
  mount(transport)
  await screen.findByRole('textbox', { name: label })
  await toggle()
  const password = screen.getByLabelText('Password') as HTMLInputElement
  fireEvent.change(password, { target: { value: 'fictional-password' } })
  const { summary, details } = disclosure()
  // Native details mutates immediately; the toggle notification is queued and
  // may report only the final open state when these activations occur together.
  fireEvent.click(summary)
  expect(details.open).toBe(false)
  fireEvent.click(summary)
  expect(details.open).toBe(true)
  await waitFor(() => expect(password.value).toBe(''))
  expect(transport).toHaveBeenCalledTimes(1)
})

it('keeps sign-in errors, recovery and clearing warning outside a collapsed credential panel', async () => {
  let fail!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockImplementationOnce(() => new Promise((resolve) => { fail = resolve }))
  mount(transport)
  await screen.findByRole('textbox', { name: label })
  await toggle()
  fireEvent.change(screen.getByLabelText('Member handle'), { target: { value: 'fictional-handle' } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-password' } })
  const signIn = screen.getByRole('button', { name: 'Sign in' })
  expect(screen.getByText(warning).compareDocumentPosition(signIn) & Node.DOCUMENT_POSITION_FOLLOWING).not.toBe(0)
  fireEvent.click(signIn)
  expect(screen.getByText('Checking sign-in…')).toBeTruthy()
  expect((screen.getByLabelText('Password') as HTMLInputElement).disabled).toBe(true)
  await act(async () => { fail(answer({}, 503)) })
  const error = await screen.findByText('Sign-in was not confirmed. Check your session before continuing.')
  expect(disclosure().details.open).toBe(true)
  await toggle()
  expect(disclosure().details.contains(error)).toBe(false)
  expect(screen.getByRole('button', { name: 'Check session' })).toBeTruthy()
  const signOut = screen.getByRole('button', { name: 'Sign out' })
  const visibleWarning = screen.getAllByText(warning).find((node) => !disclosure().details.contains(node))!
  expect(visibleWarning.compareDocumentPosition(signOut) & Node.DOCUMENT_POSITION_FOLLOWING).not.toBe(0)
  expect(screen.queryByRole('textbox', { name: label })).toBeNull()
})

it('keeps the native checkbox and its unchanged clickable label in the separate report form', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValue(context())
  const owner = mount(transport)
  const input = await screen.findByRole('textbox', { name: label })
  const checkbox = screen.getByRole('checkbox', { name: 'I am asking for emergency help with this report.' }) as HTMLInputElement
  const groupedLabel = checkbox.closest('label')!
  expect(checkbox.type).toBe('checkbox')
  expect(groupedLabel.querySelector('span')?.textContent).toBe('I am asking for emergency help with this report.')
  expect(checkbox.form).toBe(input.closest('form'))
  expect(screen.getByRole('form', { name: 'Report a campus issue' })).toBe(checkbox.form)
  await toggle()
  expect(screen.getByRole('form', { name: 'Member sign-in' })).not.toBe(checkbox.form)
  expect(document.querySelector('form form')).toBeNull()
  fireEvent.click(groupedLabel)
  expect(checkbox.checked).toBe(true)
  expect(owner.getSnapshot().submission?.getSnapshot().affirmative).toBe(true)
  expect(transport).toHaveBeenCalledTimes(1)
  expect(screen.getByRole('heading', { name: 'If someone may be in danger, call 911 now' })).toBeTruthy()
})
