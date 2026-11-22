import { act, cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { admitted, at, deferred, response } from './FrontDoor.fixture'
import { router } from './router'

const why = 'What is wrong with how this was handled?'
const what = 'What is happening, and where?'
const heading = 'If someone may be in danger, call 911 now'
const statusLink = "Your report's status"
const names = ['ramp', 'sink', 'stairs'] as const
type Name = (typeof names)[number]
const ids = {
  ramp: '10000000-0000-4000-8000-000000000031',
  sink: '10000000-0000-4000-8000-000000000032',
  stairs: '10000000-0000-4000-8000-000000000033',
}
const receipt = (name: Name) => 'fictional-receipt-' + name
const ordinary = (name: Name) => admitted({
  report_id: ids[name], card_id: ids[name].replace('10000000', '20000000'),
  receipt: receipt(name), render_token: 'fictional-render-' + name,
})
const queued = (emergency: boolean) => ({
  disposition: 'queued', emergency_redirect: emergency, words: null,
  mark: null, card_id: null, report_id: null, receipt: null, render_token: null,
})
const admittedEmergency = (name: Name) => ({
  disposition: 'appealed', emergency_redirect: true, report_id: ids[name],
  words: 'A fictional reviewer will read this.', mark: null, receipt: null,
})

afterEach(() => { cleanup(); vi.restoreAllMocks() })

async function setup() {
  const posts: ReturnType<typeof deferred>[] = []
  const submissions: { appeal?: { receipt: string }; content_text: string }[] = []
  const confirmations: { path: string; token: string; reply: ReturnType<typeof deferred> }[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (path, init) => {
    if (path === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
    if (path === '/api/reports' && init?.method === 'POST') {
      const reply = deferred()
      posts.push(reply)
      submissions.push(JSON.parse(String(init.body)))
      return reply.promise
    }
    if (String(path).endsWith('/deflection-rendered') && init?.method === 'POST') {
      const reply = deferred()
      confirmations.push({ path: String(path), token: JSON.parse(String(init.body)).render_token, reply })
      return reply.promise
    }
    throw Error('Unexpected fictional request: ' + String(path))
  })
  await at('/', true)
  return { posts, submissions, confirmations }
}

function send(name: Name, appeal = false) {
  const text = appeal ? why : what
  const words = 'Fictional ' + name + (appeal ? ' review.' : ' report.')
  fireEvent.change(screen.getByLabelText(text), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: appeal ? 'Say this is wrong' : 'Send report' }))
}

async function release(wait: ReturnType<typeof deferred>, value: unknown) {
  await act(async () => { wait.resolve(response(value)) })
}

it.each(['admitted', 'queued', 'lost'] as const)('keeps the emergency phone link focused when the outstanding ordinary report is %s', async outcome => {
  const { posts, confirmations } = await setup()
  send('ramp')
  await release(posts[0], ordinary('ramp'))
  send('ramp', true)
  send('sink')
  await release(posts[1], admittedEmergency('ramp'))
  const warning = screen.getByRole('region', { name: heading })
  const phone = within(warning).getAllByRole('link', { name: '911' })[0]
  phone.focus()
  expect(document.activeElement).toBe(phone)
  await release(confirmations[0].reply, { sealed: true, already_sealed: false })
  if (outcome === 'admitted') await release(posts[2], ordinary('sink'))
  else if (outcome === 'queued') await release(posts[2], queued(false))
  else await act(async () => { posts[2].reject(Error('fictional lost reply')) })
  expect(within(warning).getByRole('link', { name: statusLink }).getAttribute('href')).toBe('/r/' + receipt('ramp'))
  expect(phone.isConnected).toBe(true)
  expect({
    destination: document.activeElement?.getAttribute('href'),
    id: document.activeElement?.id,
  }).toEqual({ destination: 'tel:911', id: '' })
})

// OPEN on base 0dbee0fa: remove .fails when web/src/ReportPage.tsx
// displays the ordinary queued disposition from packages/spine/api/app.py.
it.fails('gives the receipt holder the waiting outcome when the current ordinary appeal queues', async () => {
  const { posts, confirmations, submissions } = await setup()
  send('ramp')
  await release(posts[0], ordinary('ramp'))
  send('sink')
  await release(posts[1], ordinary('sink'))
  send('sink', true)
  await release(posts[2], queued(false))
  expect(submissions.filter(s => s.appeal).map(s => s.appeal!.receipt)).toEqual([receipt('sink')])
  expect(screen.queryByLabelText(why)).toBeNull()
  expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe('/r/' + receipt('sink'))
  expect(confirmations).toHaveLength(0)
  expect(screen.getByRole('status').textContent).toMatch(/waiting in line/i)
})

it('keeps two simultaneous emergency appeal replies and a render retry on their own receipts', async () => {
  const { posts, confirmations, submissions } = await setup()
  send('ramp')
  await release(posts[0], ordinary('ramp'))
  send('ramp', true)
  send('sink')
  await release(posts[2], ordinary('sink'))
  send('sink', true)
  send('stairs')
  await release(posts[4], ordinary('stairs'))
  const draft = screen.getByLabelText(why)
  fireEvent.change(draft, { target: { value: 'Current fictional stairs appeal draft.' } })
  draft.focus()
  await release(posts[3], admittedEmergency('sink'))
  await release(posts[1], queued(true))
  expect(document.activeElement).toBe(draft)
  expect(screen.getByLabelText<HTMLTextAreaElement>(why).value).toBe('Current fictional stairs appeal draft.')
  const warnings = screen.getAllByRole('region', { name: heading })
  expect(warnings.map(w => within(w).getByRole('link', { name: statusLink }).getAttribute('href'))).toEqual(['/r/' + receipt('sink'), '/r/' + receipt('ramp')])
  expect(warnings[1].textContent).toContain('still waiting in line')
  expect(submissions.filter(s => s.appeal).map(s => s.appeal!.receipt)).toEqual([receipt('ramp'), receipt('sink')])
  expect(confirmations).toHaveLength(1)
  await act(async () => { confirmations[0].reply.reject(Error('fictional lost render response')) })
  fireEvent.click(within(warnings[0]).getByRole('button', { name: 'Try recording this guidance again' }))
  expect(confirmations).toHaveLength(2)
  expect(confirmations.map(s => [s.path, s.token])).toEqual(Array(2).fill(['/api/reports/' + ids.sink + '/deflection-rendered', 'fictional-render-sink']))
  await release(confirmations[1].reply, { sealed: true, already_sealed: true })
  expect(warnings[0].textContent).toContain('This guidance was recorded.')
  expect(warnings[1].textContent).not.toContain('This guidance was recorded.')
})

it('does not render or confirm departed appeals after the member returns to a fresh reporting form', async () => {
  const { posts, confirmations } = await setup()
  send('ramp')
  await release(posts[0], ordinary('ramp'))
  send('ramp', true)
  send('sink')
  await release(posts[2], ordinary('sink'))
  send('sink', true)
  await act(async () => { await router.navigate({ to: '/emergency-help' }) })
  await act(async () => { await router.navigate({ to: '/' }) })
  send('stairs')
  await release(posts[4], ordinary('stairs'))
  await release(posts[3], admittedEmergency('sink'))
  await release(posts[1], queued(true))
  expect(confirmations).toHaveLength(0)
  expect(screen.queryByRole('region', { name: heading })).toBeNull()
  expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe('/r/' + receipt('stairs'))
  expect(screen.getByLabelText<HTMLTextAreaElement>(why).value).toBe('')
})
