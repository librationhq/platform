import { afterEach, expect, it, vi } from '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/node_modules/vitest/dist/index.js'
import { cleanup, fireEvent, render, waitFor } from '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/node_modules/@testing-library/react/dist/index.js'
import { CaseRoom, HOLD_MS } from '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/src/console/CaseRoom'
afterEach(() => { cleanup(); vi.restoreAllMocks() })
const first = {handle: 'ops-lead', display_name: 'Operations lead'}
const second = {handle: 'dean-rivera', display_name: 'Dean Rivera'}
const json = (body: unknown) => new Response(JSON.stringify(body), {status: 200})
const notice = (id = 'notice-review') => ({notice_id: id, state: 'draft', owner_ref: 'ops-lead', urgency: 'urgent', harm_correction: false, expiry: null, approval: null, recipient_count: 3, deliveries: [], confession: null, words: {source: 'notice_columns', body: 'Old public text.', instruction: null, refusal: null}})
const review = (actor: string, id = 'notice-review') => ({format: 'notice-approval-review/v1', notice_id: id, approver_ref: actor, state: 'draft', owner_ref: 'ops-lead', urgency: 'urgent', harm_correction: false, expiry: null, commitment: (actor === first.handle ? 'a' : 'b').repeat(64), view: {rendered_body: 'Use the accessible entrance.', instruction: null, recipient_count: 7, criteria_version: 'review/v1'}})

it('operator replacement cancels a pending hold and clears the reason', async () => {
  let actor = first.handle
  const posts: RequestInit[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, init) => {
    if (String(url).endsWith('/approval-review')) return json(review(actor))
    if (String(url).endsWith('/approve')) {posts.push(init!); return json({})}
    return json({card_id: 'card-review', notices: [notice()]})
  })
  const view = render(<CaseRoom cardId="card-review" seat={first}/>)
  await waitFor(() => expect(view.container.querySelector('.draftwell')).toBeTruthy())
  const panel = () => view.container.querySelector('.theact:not(.refuseact)')!
  fireEvent.change(panel().querySelector('input')!, {target: {value: 'Reviewed first.'}})
  fireEvent.pointerDown(panel().querySelector('button')!)
  actor = second.handle
  view.rerender(<CaseRoom cardId="card-review" seat={second}/>)
  await waitFor(() => expect(panel().textContent).toContain(second.display_name))
  await new Promise(resolve => setTimeout(resolve, HOLD_MS + 100))
  expect(posts).toHaveLength(0)
  expect((panel().querySelector('input') as HTMLInputElement).value).toBe('')
  expect((panel().querySelector('button') as HTMLButtonElement).disabled).toBe(true)
})

it('notice replacement cancels a pending hold and clears the reason', async () => {
  let next = false
  const posts: RequestInit[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, init) => {
    if (String(url).endsWith('/approval-review')) return json(review(first.handle, next ? 'notice-next' : 'notice-review'))
    if (String(url).endsWith('/approve')) {posts.push(init!); return json({})}
    return json({card_id: next ? 'card-next' : 'card-review', notices: [notice(next ? 'notice-next' : 'notice-review')]})
  })
  const view = render(<CaseRoom cardId="card-review" seat={first}/>)
  await waitFor(() => expect(view.container.querySelector('.draftwell')).toBeTruthy())
  const panel = () => view.container.querySelector('.theact:not(.refuseact)')!
  fireEvent.change(panel().querySelector('input')!, {target: {value: 'Reviewed first.'}})
  fireEvent.pointerDown(panel().querySelector('button')!)
  next = true
  view.rerender(<CaseRoom cardId="card-next" seat={first}/>)
  await waitFor(() => expect(panel().querySelector('#why-notice-next')).toBeTruthy())
  await new Promise(resolve => setTimeout(resolve, HOLD_MS + 100))
  expect(posts).toHaveLength(0)
  expect((panel().querySelector('input') as HTMLInputElement).value).toBe('')
  expect((panel().querySelector('button') as HTMLButtonElement).disabled).toBe(true)
})


it('states the audience-evidence limitation uniformly while leaving exact safe content visible', async () => {
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (url) => {
    if (String(url).endsWith('/approval-review')) return json(review(first.handle))
    return json({card_id: 'card-review', notices: [notice()]})
  })
  const view = render(<CaseRoom cardId="card-review" seat={first}/>)
  await waitFor(() => expect(view.container.querySelector('.draftwell')?.textContent)
    .toContain('Use the accessible entrance.'))
  expect(view.container.textContent).toContain('Restricted audience evidence is not available in this view.')
  expect(view.container.textContent).toContain('Criteria: review/v1')
  expect(view.container.textContent).not.toContain('declared dependency')
  expect(view.container.textContent).not.toContain('additional support need')
})
