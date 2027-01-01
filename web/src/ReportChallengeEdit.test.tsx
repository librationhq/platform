import { act, cleanup, fireEvent, screen } from '@testing-library/react'
import { computeAccessibleDescription, isInaccessible } from 'dom-accessibility-api'
import { afterEach, expect, it, vi } from 'vitest'
import { admitted, at, REPORT, response, WORDS } from './FrontDoor.fixture'

afterEach(() => { cleanup(); vi.restoreAllMocks() })

const receipt = 'fictional-ramp-receipt'
const question = 'What is wrong with how this was handled?'
const link = () => screen.getByRole('link', { name: "Your report's status" })
const submit = () => screen.getByRole<HTMLButtonElement>('button', { name: 'Say this is wrong' })

async function openChallenge() {
  const posts: string[] = []
  let unexpected = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    if (input === '/api/intake/safety-posture' && (init?.method ?? 'GET') === 'GET' && !init?.body) {
      return response({ elevate_safety_line: false })
    }
    if (input !== '/api/reports' || init?.method !== 'POST') {
      unexpected++
      return new Response(null, { status: 404 })
    }
    posts.push(String(init.body))
    return posts.length === 1
      ? response(admitted({ receipt }))
      : response({ disposition: 'appealed', report_id: REPORT, words: 'Fictional ramp reviewed.' })
  })

  await at('/')
  const report = screen.getByLabelText('What is happening, and where?')
  fireEvent.change(report, { target: { value: WORDS } })
  await act(async () => { fireEvent.click(screen.getByRole('button', { name: 'Send report' })) })
  expect(posts.length).toBe(1)
  expect(JSON.parse(posts[0])).toEqual({ content_text: WORDS })
  expect(link().getAttribute('href')).toBe('/r/' + receipt)
  const field = screen.getByLabelText<HTMLTextAreaElement>(question)
  return { field, report, posts, unexpected: () => unexpected }
}

it.each([
  { edit: 'an ordinary input', silent: false },
  { edit: 'a silent edit caught at submit, then input restoring the previous value', silent: true },
])('keeps the location and sends only the corrected challenge after $edit', async ({ silent }) => {
  const { field, report, posts, unexpected } = await openChallenge()
  const left = 'a'.repeat(9_999)
  const right = 'b'.repeat(9_988) + ' East wing.'
  const original = left + 'XX' + right
  const corrected = left + '🚧🚧' + right
  expect(original.length).toBe(20_000)
  expect(Array.from(corrected).length).toBe(20_000)
  field.focus()
  fireEvent.change(field, { target: { value: original } })
  expect(field.value === original).toBe(true)

  // setRangeText bypasses native clipping. Check the ceiling in force before the edit.
  const ceiling = field.hasAttribute('maxlength') ? field.maxLength : Infinity
  field.setSelectionRange(left.length, left.length + 2)
  field.setRangeText('🚧🚧')
  fireEvent.input(field)
  expect(field.value === corrected).toBe(true)
  expect(ceiling >= corrected.length).toBe(true)
  expect(submit().disabled).toBe(false)

  function expectDraft(value: string, caret: number) {
    expect(screen.queryByLabelText(question) === field).toBe(true)
    expect(field.value === value).toBe(true)
    expect(document.activeElement === field).toBe(true)
    expect([field.selectionStart, field.selectionEnd]).toEqual([caret, caret])
    expect(link().getAttribute('href')).toBe('/r/' + receipt)
    expect(unexpected()).toBe(0)
    expect(posts.length).toBe(1)
  }

  field.setRangeText('!', left.length, left.length, 'end')
  if (!silent) fireEvent.input(field)
  expect(submit().disabled).toBe(!silent)
  expect(posts.length).toBe(1)
  await act(async () => { field.form!.requestSubmit() })
  expectDraft(left + '!🚧🚧' + right, left.length + 1)
  expect(field.getAttribute('aria-invalid')).toBe('true')
  expect(submit().disabled).toBe(true)
  const removal = /\bremove 1 character\b/i
  expect(computeAccessibleDescription(field)).toMatch(removal)
  const message = screen.getByText(removal)
  expect(isInaccessible(message)).toBe(false)
  const feedback = ['aria-describedby', 'aria-errormessage']
    .flatMap(name => field.getAttribute(name)?.split(/\s+/) ?? [])
    .map(id => document.getElementById(id))
  expect(feedback.some(node => node && !isInaccessible(node) && node.contains(message))).toBe(true)

  // The silent insertion never delivered input. This deletion returns to the
  // exact value the browser last reported, without assigning field.value.
  field.setRangeText('', left.length, left.length + 1, 'end')
  fireEvent.input(field)
  function expectCorrected() {
    expectDraft(corrected, left.length)
    expect(field.getAttribute('aria-invalid')).not.toBe('true')
    expect(computeAccessibleDescription(field)).not.toMatch(/\bremove\b/i)
    expect(screen.queryByText(removal)).toBeNull()
    expect(submit().disabled).toBe(false)
  }
  expectCorrected()
  if (silent) {
    // Moving the receipt out of the current status witnesses a separate render.
    expect(link().closest('[role="status"]')).not.toBeNull()
    fireEvent.change(report, { target: { value: WORDS + ' East wing.' } })
    expect(link().closest('[role="status"]')).toBeNull()
    expectCorrected()
  }

  await act(async () => { fireEvent.click(submit()) })
  expect(unexpected()).toBe(0)
  expect(posts.length).toBe(2)
  const { content_text, ...rest } = JSON.parse(posts[1])
  expect(content_text === corrected).toBe(true)
  expect(rest).toEqual({ appeal: { receipt } })
  expect(link().getAttribute('href')).toBe('/r/' + receipt)
})
