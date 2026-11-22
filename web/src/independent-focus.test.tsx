import { act, cleanup, fireEvent, screen, waitFor, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { admitted, at, calm, deferred, response, submit } from './FrontDoor.fixture'
import { router } from './router'

afterEach(() => { cleanup(); vi.restoreAllMocks() })

const appealWords = 'The fictional ramp is still closed.'
const accepted = 'Your fictional contest has been recorded.'
const receiptA = 'fictional-review-first-report'
const receiptB = 'fictional-review-second-report'

async function appealFixture() {
  const pending = deferred()
  const calls: string[] = []
  let reports = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const path = String(input)
    if (path === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
    if (path === '/api/reports' && init?.method === 'POST') {
      const body = JSON.parse(String(init.body))
      if (body.appeal) {
        calls.push(body.appeal.receipt)
        return pending.promise
      }
      reports += 1
      return response(reports === 1 ? admitted({ receipt: receiptA }) : admitted({
        receipt: receiptB,
        report_id: '10000000-0000-4000-8000-000000000033',
        card_id: '10000000-0000-4000-8000-000000000034',
      }))
    }
    throw Error('Unexpected fictional request ' + path)
  })
  const view = await at()
  await submit(view.container)
  const why = await screen.findByLabelText('What is wrong with how this was handled?')
  fireEvent.change(why, { target: { value: appealWords } })
  const button = screen.getByRole('button', { name: 'Say this is wrong' })
  button.focus()
  fireEvent.click(button)
  await waitFor(() => expect(button.isConnected).toBe(false))
  return { ...view, button, pending, calls }
}

it.each([true, false])('a late ordinary appeal preserves chosen focus and its receipt (delivered: %s)', async ok => {
  const { calls, pending, button } = await appealFixture()
  const status = screen.getByRole('status')
  expect(document.activeElement).toBe(status)
  expect(button.isConnected).toBe(false)
  // A second ordinary activation targets a detached control and cannot submit a second appeal.
  button.click()
  const receipt = screen.getByRole('link', { name: "Your report's status" })
  expect(receipt.getAttribute('href')).toBe('/r/' + receiptA)
  receipt.focus()
  await act(async () => {
    if (ok) pending.resolve(response({ words: accepted }))
    else pending.reject(Error('fictional connection ended'))
  })
  expect(document.activeElement).toBe(receipt)
  expect(calls).toEqual([receiptA])
  if (ok) expect(status.textContent).toContain(accepted)
  else {
    expect(screen.getByLabelText<HTMLTextAreaElement>('What is wrong with how this was handled?').value).toBe(appealWords)
    expect(screen.getByRole('button', {name:'Say this is wrong'})).toHaveProperty('disabled', false)
  }
})

// OPEN on main. Remove the expected-failure mark when web/src/ReportPage.tsx
// binds appeal state and in-flight replies to the receipt that initiated them.
it.fails('an older appeal response stays with the receipt that was contested', async () => {
  const { pending, calls } = await appealFixture()
  const other = screen.getByLabelText('What is happening, and where?')
  fireEvent.change(other, {target:{value:'Fictional sink needs maintenance.'}})
  fireEvent.click(screen.getByRole('button', {name:'Send report'}))
  const newReceipt = await screen.findByRole('link', {name:"Your report's status"})
  expect(newReceipt.getAttribute('href')).toBe('/r/' + receiptB)
  await act(async () => { pending.resolve(response({words:accepted})) })
  expect(calls).toEqual([receiptA])
  expect(screen.getByRole('link', {name:"Your report's status"}).getAttribute('href')).toBe('/r/' + receiptB)
  expect.soft(screen.getByRole('status').textContent).not.toContain(accepted)
  expect.soft(screen.queryByRole('button', {name:'Say this is wrong'})).not.toBeNull()
})

it('a late retirement after keyboard navigation leaves the new page alone', async () => {
  const pending = deferred()
  const calls: string[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async input => {
    const path = String(input)
    calls.push(path)
    if (path==='/api/console/session/login') return pending.promise
    if (path==='/api/console/session/whoami') return new Response(null,{status:401})
    if (path in calm) return response(calm[path as keyof typeof calm])
    if (path==='/api/intake/safety-posture') return response({elevate_safety_line:false})
    throw Error('Unexpected fictional request ' + path)
  })
  await at('/console')
  const panel = within(await screen.findByRole('region',{name:'Operator sign-in'}))
  const handle = panel.getByLabelText('Operator handle')
  fireEvent.change(handle,{target:{value:'fictional-operator'}})
  fireEvent.change(panel.getByLabelText('Password'),{target:{value:'fictional-local-fixture'}})
  handle.focus()
  const submitButton = panel.getByRole('button',{name:'Sign in'}) as HTMLButtonElement
  fireEvent.submit(submitButton.form!)
  expect(submitButton.disabled).toBe(true)
  submitButton.click()
  await act(async () => { await router.navigate({to:'/'}) })
  const text = await screen.findByLabelText('What is happening, and where?')
  text.focus()
  await act(async () => { pending.resolve(Response.json({}, {status:410})) })
  expect(document.activeElement).toBe(text)
  expect(screen.queryByRole('link',{name:'Sign in with your campus account'})).toBeNull()
  expect(calls.filter(x=>x.endsWith('/login'))).toHaveLength(1)
  expect(calls.some(x=>x.includes('/oidc/'))).toBe(false)
})