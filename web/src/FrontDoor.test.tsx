// FD1 DOM/focus mechanisms only. Browser, AT, served deep links and F03 remain owed.
import { act, render, screen, waitFor, within } from '@testing-library/react'
import { expect, it, vi } from 'vitest'
import { router } from './router'
import { admitted, at, banners, CARD, closedFetch, deferred, dispose, type Entry, lineContract, REPORT, response, submit } from './FrontDoor.fixture'

for (const path of ['/', '/emergency-help', '/no-such-fd1-component-page']) {
  it(`FD-C ownership: actual standalone router ${path}`, async () => {
    const f = closedFetch()
    try {
      const view = await at(path)
      expect(banners()).toHaveLength(1)
      lineContract(banners()[0].querySelector('.safety-line'))
      if (path === '/emergency-help') expect(view.getByRole('heading', { level: 1 }).textContent).toBe('If someone may be in danger')
      if (path.includes('no-such')) expect(view.getByRole('heading', { level: 1 }).textContent).toBe('That page does not exist')
    } finally { await dispose(f) }
  })
}

it('FD-C standalone default error supplies native protection without router context', async () => {
  const f = closedFetch()
  try {
    const ErrorPage = router.options.defaultErrorComponent!
    // This is the actual existing default error component, not a copied Stranded.
    expect(() => render(<ErrorPage error={new Error('FD1 standalone error witness')} reset={() => {}} />)).not.toThrow()
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('Something went wrong here')
    expect(banners()).toHaveLength(1)
    lineContract(banners()[0].querySelector('.safety-line'))
  } finally { await dispose(f) }
})

it('FD-C returned true raises live result guidance and repeats completion focus once', async () => {
  const out = admitted({ safety_line_elevated: true })
  const f = closedFetch({ posts: [out, out] })
  try {
    const view = await at('/', true)
    await waitFor(() => expect(screen.queryByRole('region', { name: 'If someone may be in danger' })).toBeNull(), { timeout: 2000 })
    const status = view.container.querySelector<HTMLElement>('#report-status')!
    expect(status.getAttribute('role')).toBe('status')
    expect(status.getAttribute('aria-live')).toBe('polite')
    const focus = vi.spyOn(status, 'focus')
    await submit(view.container)
    await waitFor(() => expect(status.textContent).toContain('Received.'), { timeout: 2000 })
    expect.soft(status.textContent).toContain('If someone may be in danger')
    expect.soft(status.textContent).toContain('911')
    expect.soft(status.textContent).toContain('555-0199')
    expect.soft(status.textContent).not.toMatch(/provider|breaker/i)
    // Focus is the passive effect AFTER the commit that shows the text
    // (measured: 72 of 72 runs saw the text with focus not yet called), so
    // await the focus itself, then count exactly; never the text alone.
    await waitFor(() => expect(document.activeElement).toBe(status), { timeout: 2000 })
    expect.soft(focus).toHaveBeenCalledTimes(1)
    const firstNodes = [...status.children]
    const before = status.textContent
    // Move focus away: the same result must still be a second completion.
    view.getByRole('textbox').focus()
    await submit(view.container)
    await waitFor(() => expect(f.count('POST', '/api/reports')).toBe(2), { timeout: 2000 })
    await waitFor(() => expect(status.textContent).toContain('Received.'), { timeout: 2000 })
    expect.soft(status.textContent).toBe(before)
    expect.soft([...status.children].some((node) => !firstNodes.includes(node))).toBe(true)
    await waitFor(() => expect(document.activeElement).toBe(status), { timeout: 2000 })
    expect.soft(focus).toHaveBeenCalledTimes(2)
    expect.soft(status.isConnected).toBe(true)
    focus.mockRestore()
  } finally { await dispose(f) }
})

it('FD-C late initial false cannot undo a returned true latch', async () => {
  const held = deferred()
  const f = closedFetch({ posture: held, posts: [admitted({ safety_line_elevated: true })], ignoreAbort: true })
  try {
    const view = await at('/', true)
    await submit(view.container)
    await waitFor(() => expect(view.container.querySelector('#report-status')?.textContent).toContain('Received.'), { timeout: 2000 })
    await act(async () => { held.resolve(response({ elevate_safety_line: false })) })
    expect.soft(screen.queryByRole('region', { name: 'If someone may be in danger' })).not.toBeNull()
    expect.soft(view.container.querySelector('#report-status')?.textContent).toContain('911')
    expect.soft(f.count('POST', '/api/reports')).toBe(1)
    expect.soft(f.entries.filter((e) => e.path === '/api/intake/safety-posture').some((e) => e.events.includes('abort'))).toBe(true)
  } finally { await dispose(f) }
})

const returnedFields = [false, undefined, 'true', 1, null, [true]]
for (const value of returnedFields) {
  it(`FD-C initial true stays raised after returned ${JSON.stringify(value) ?? 'absent'}`, async () => {
    const f = closedFetch({ posture: { elevate_safety_line: true }, posts: [admitted(value === undefined ? {} : { safety_line_elevated: value })] })
    try {
      const view = await at('/')
      await submit(view.container)
      await waitFor(() => expect(view.container.querySelector('#report-status')?.textContent).toContain('Received.'), { timeout: 2000 })
      expect(screen.getByRole('region', { name: 'If someone may be in danger' }).textContent).toContain('911')
      expect(f.count('POST', '/api/reports')).toBe(1)
    } finally { await dispose(f) }
  })
}

for (const value of [undefined, false, 'true', 1, null, [true]]) {
  it(`FD-C initial false is not raised by returned ${JSON.stringify(value) ?? 'absent'}`, async () => {
    const f = closedFetch({ posts: [admitted(value === undefined ? {} : { safety_line_elevated: value })] })
    try {
      const view = await at('/')
      await waitFor(() => expect(screen.queryByRole('region', { name: 'If someone may be in danger' })).toBeNull(), { timeout: 2000 })
      await submit(view.container)
      await waitFor(() => expect(view.container.querySelector('#report-status')?.textContent).toContain('Received.'), { timeout: 2000 })
      expect(screen.queryByRole('region', { name: 'If someone may be in danger' })).toBeNull()
      expect(view.container.querySelector('#report-status')?.textContent).not.toContain('If someone may be in danger')
    } finally { await dispose(f) }
  })
}

it('FD-C StrictMode retired false cannot lower an active true posture', async () => {
  const slots: { entry: Entry; held: ReturnType<typeof deferred> }[] = []
  const f = closedFetch({ posture: (entry: Entry) => {
    const held = deferred(); slots.push({ entry, held }); return held
  }, ignoreAbort: true })
  try {
    await at('/', true)
    const active = slots.filter(({ entry }) => !entry.signal?.aborted)
    const retired = slots.filter(({ entry }) => entry.signal?.aborted)
    expect(active.length).toBeGreaterThan(0)
    expect(retired.length, 'StrictMode replay must actually be observed').toBeGreaterThan(0)
    await act(async () => { for (const { held } of active) held.resolve(response({ elevate_safety_line: true })) })
    expect(screen.getByRole('region', { name: 'If someone may be in danger' }).textContent).toContain('911')
    await act(async () => { for (const { held } of retired) held.resolve(response({ elevate_safety_line: false })) })
    expect(screen.getByRole('region', { name: 'If someone may be in danger' }).textContent).toContain('911')
    expect(retired.every(({ entry }) => entry.events.includes('abort'))).toBe(true)
  } finally { await dispose(f) }
})

it('FD-C a focused guidance link survives initial false until focus leaves', async () => {
  const held = deferred(), f = closedFetch({ posture: held })
  try {
    const view = await at('/')
    const link = within(screen.getByRole('region', { name: 'If someone may be in danger' })).getByRole('link', { name: 'Is this an emergency?' })
    await act(async () => { link.focus() })
    await act(async () => { held.resolve(response({ elevate_safety_line: false })) })
    expect(document.activeElement).toBe(link)
    expect(link.isConnected).toBe(true)
    await act(async () => { view.getByRole('textbox').focus() })
    expect(screen.queryByRole('region', { name: 'If someone may be in danger' })).toBeNull()
  } finally { await dispose(f) }
})

it('FD-C departed posture replies are ignored with recorded client abort', async () => {
  const held = deferred(), f = closedFetch({ posture: held, ignoreAbort: true })
  try {
    await at('/', true)
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    const main = screen.getByRole('main'), before = main.innerHTML
    const reads = f.entries.filter((e) => e.path === '/api/intake/safety-posture')
    expect(reads.length).toBeGreaterThan(0)
    expect(reads.every((e) => e.signal?.aborted && e.events.includes('abort'))).toBe(true)
    await act(async () => { held.resolve(response({ elevate_safety_line: false })) })
    expect(main.innerHTML).toBe(before)
    expect(screen.queryByRole('textbox')).toBeNull()
  } finally { await dispose(f) }
})

it('FD-C departed submission aborts locally and late response cannot replace help', async () => {
  const held = deferred(), f = closedFetch({ posts: [held], ignoreAbort: true })
  try {
    const view = await at('/')
    await submit(view.container)
    const post = f.entries.find((e) => e.path === '/api/reports')!
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    const main = screen.getByRole('main'), before = main.innerHTML
    const back = within(main).getByRole('link', { name: /back to reporting/i }); back.focus()
    expect.soft(post.signal, 'submission owns a client AbortController').not.toBeNull()
    expect.soft(post.signal?.aborted).toBe(true)
    expect.soft(post.events).toContain('abort')
    await act(async () => { held.resolve(response(admitted({ safety_line_elevated: true }))) })
    expect.soft(main.innerHTML).toBe(before)
    expect.soft(document.activeElement).toBe(back)
    expect.soft(document.querySelector('#report-status')).toBeNull()
    // No assertion claims that this client abort cancelled server receipt.
  } finally { await dispose(f) }
})

for (const queued of [false, true]) {
  it(`FD-C StrictMode deflection focuses guidance and seals ${queued ? 'zero for queued null ID' : 'once for a report'}`, async () => {
    const out = admitted({ disposition: queued ? 'queued' : 'admitted', card_id: queued ? null : CARD, report_id: queued ? null : REPORT, receipt: queued ? null : 'fictional-page-receipt', render_token: queued ? null : 'fictional-page-render-capability', emergency_redirect: true, safety_line_elevated: true })
    const f = closedFetch({ posts: [out] })
    try {
      const view = await at('/', true)
      await submit(view.container)
      await waitFor(() => expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('If someone may be in danger, call 911 now'), { timeout: 2000 })
      const heading = screen.getByRole('heading', { level: 1 })
      // The focus and the seal are passive effects after the commit that
      // shows the heading: await the focus, then count the seal exactly.
      await waitFor(() => expect(document.activeElement).toBe(heading), { timeout: 2000 })
      expect.soft(heading.getAttribute('tabindex')).toBe('-1')
      expect.soft(document.querySelector('#report-status')).toBeNull()
      expect.soft(f.count('POST', '/api/reports')).toBe(1)
      expect.soft(f.count('POST', `/api/reports/${REPORT}/deflection-rendered`)).toBe(queued ? 0 : 1)
      expect.soft(banners()).toHaveLength(1)
    } finally { await dispose(f) }
  })
}

for (const [name, posture] of [
  ['null', null], ['missing', {}], ['string false', { elevate_safety_line: 'false' }],
  ['zero', { elevate_safety_line: 0 }], ['array', [false]],
  ['HTTP 503', new Response('{}', { status: 503 })], ['invalid JSON', new Response('{')],
] as const) {
  it(`FD-C initial uncertainty keeps usable guidance: ${name}`, async () => {
    const f = closedFetch({ posture })
    try {
      const view = await at('/')
      await act(async () => { await Promise.resolve(); await Promise.resolve() })
      expect(screen.getByRole('region', { name: 'If someone may be in danger' }).textContent).toContain('911')
      expect((view.getByRole('textbox') as HTMLTextAreaElement).disabled).toBe(false)
    } finally { await dispose(f) }
  })
}
