*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,hashlib,json
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');base='fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56';rel='web/src/console/Ledger.test.tsx';p=w/rel
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
assert git('rev-parse','HEAD').strip()==base and not git('status','--porcelain')
old=p.read_bytes();assert old==subprocess.check_output(['git','-C',str(w),'show',base+':'+rel])
addition=r'''

// PR77: fictional frontend contract witnesses. SQL/auth remain the unchanged
// backend's separately measured contract; these fixtures prove UI behavior.
import { act, fireEvent } from '@testing-library/react'

const CUTOFF_INPUT = '2026-08-13T01:43:03.123456+05:30'
const CUTOFF_UTC = '2026-08-12T20:13:03.123456+00:00'
const READ_STARTED = '2026-09-28T17:00:00+00:00'
const OUTSIDE_THIS_READ = [
  'commit-time visibility', 'pending or unsealed facts',
  'graph or membership history', 'past or current card state',
  'externally authenticated event time',
]

function cutoffAnswer() {
  const current = cleanLedger()
  return {
    card_id: CARD, recorded_before: CUTOFF_UTC, observed_at: READ_STARTED,
    basis: 'stored sealed-event recorded_at', selection: 'matching sealed entries',
    entries: current.entries.slice(0, 1),
    chain_at_read: { ...current.chain, at: READ_STARTED },
    chain_scope: 'tenant chain at read time; not a historical prefix proof',
    not_established: [...OUTSIDE_THIS_READ],
  }
}

function ledgerResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status, headers: { 'Content-Type': 'application/json' },
  })
}

function deferredLedgerResponse() {
  let resolve!: (response: Response) => void
  const promise = new Promise<Response>((yes) => { resolve = yes })
  return { promise, resolve }
}

async function cutoffView() {
  const request = vi.spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(ledgerResponse(cleanLedger()))
  const view = render(<main className="console"><Ledger cardId={CARD} seat={SEAT} /></main>)
  await waitFor(() => expect(view.container.querySelectorAll('.lentry')).toHaveLength(2))
  // The predecessor reaches an ordinary successful current read before its
  // first missing-control failure. This is not a missing-import witness.
  await screen.findByLabelText('Recorded on or before')
  return { ...view, request }
}

function applyCutoff(value = CUTOFF_INPUT) {
  fireEvent.change(screen.getByLabelText('Recorded on or before'), { target: { value } })
  fireEvent.click(screen.getByRole('button', { name: 'Apply cutoff' }))
}

describe('PR77 bounded as-recorded Ledger', () => {
  it('keeps the exact offset and microseconds and displays the returned limits', async () => {
    const { container, request } = await cutoffView()
    request.mockResolvedValueOnce(ledgerResponse(cutoffAnswer()))
    applyCutoff()
    await screen.findByText(CUTOFF_UTC)
    expect(String(request.mock.calls[1][0])).toBe(
      `/api/console/cards/${CARD}/ledger/as-recorded?recorded_before=${encodeURIComponent(CUTOFF_INPUT)}`,
    )
    expect(screen.getByText(READ_STARTED)).toBeTruthy()
    expect(screen.getByText('stored sealed-event recorded_at')).toBeTruthy()
    expect(screen.getByText('tenant chain at read time; not a historical prefix proof')).toBeTruthy()
    for (const limit of OUTSIDE_THIS_READ) expect(screen.getByText(limit)).toBeTruthy()
    expect(container.querySelectorAll('.lentry')).toHaveLength(1)
    expect(container.textContent).toContain(E1)
    expect(container.textContent).not.toContain(E2)
    expect(container.querySelector('.lhead')!.textContent).toContain('41 entries')
    expect(container.querySelector('a.sealbtn')).toBeNull()
    expect(screen.getByLabelText(cleanLedger().entries[0].recorded_at)).toBeTruthy()
  })

  it('shows a cutoff-empty selection without saying nothing was ever sealed', async () => {
    const { container, request } = await cutoffView()
    const answer = cutoffAnswer()
    answer.entries = []
    answer.recorded_before = '2026-08-12T19:00:00+00:00'
    answer.selection = 'no matching sealed entries'
    request.mockResolvedValueOnce(ledgerResponse(answer))
    applyCutoff('2026-08-12T19:00:00Z')
    await screen.findByText('no matching sealed entries')
    expect(container.textContent).not.toContain('Nothing is sealed under this card yet')
    expect(container.querySelectorAll('.lentry')).toHaveLength(0)
    for (const limit of OUTSIDE_THIS_READ) expect(screen.getByText(limit)).toBeTruthy()
    expect(container.querySelector('.lhead')!.textContent).toContain('41 entries')
  })

  it('keeps draft edits separate and clears old rows during an applied read', async () => {
    const { container, request } = await cutoffView()
    request.mockResolvedValueOnce(ledgerResponse(cutoffAnswer()))
    applyCutoff()
    await screen.findByText(CUTOFF_UTC)
    fireEvent.change(screen.getByLabelText('Recorded on or before'), {
      target: { value: '2026-08-12T19:00:00Z' },
    })
    expect(screen.getByText(CUTOFF_UTC)).toBeTruthy()
    expect(request).toHaveBeenCalledTimes(2)
    const pending = deferredLedgerResponse()
    request.mockReturnValueOnce(pending.promise)
    fireEvent.click(screen.getByRole('button', { name: 'Apply cutoff' }))
    expect(container.querySelectorAll('.lentry')).toHaveLength(0)
    expect(screen.queryByText(CUTOFF_UTC)).toBeNull()
    expect(screen.getByRole('button', { name: 'Return to current ledger' })).toBeTruthy()
    expect(container.querySelector('[role="progressbar"]')).toBeNull()
  })

  it.each(['', '2026-08-12T20:13:03', '2026-08-12']) (
    'refuses an incomplete or naive cutoff without another request: %s', async (value) => {
      const { request } = await cutoffView()
      applyCutoff(value)
      const input = screen.getByLabelText('Recorded on or before')
      expect(input.getAttribute('aria-invalid')).toBe('true')
      const error = screen.getByText('Enter a full ISO date and time with seconds and Z or a numeric offset.')
      expect(input.getAttribute('aria-describedby')!.split(' ')).toContain(error.id)
      expect(request).toHaveBeenCalledTimes(1)
    },
  )

  it.each(['success', 'failure'])('ignores a superseded cutoff %s', async (kind) => {
    const { container, request } = await cutoffView()
    const old = deferredLedgerResponse()
    request.mockReturnValueOnce(old.promise)
    applyCutoff('2026-08-12T19:00:00Z')
    const answer = cutoffAnswer()
    request.mockResolvedValueOnce(ledgerResponse(answer))
    applyCutoff()
    await screen.findByText(CUTOFF_UTC)
    const stale = { ...answer, recorded_before: '2026-08-12T19:00:00+00:00', entries: [] }
    await act(async () => old.resolve(kind === 'success'
      ? ledgerResponse(stale) : ledgerResponse({ detail: 'obsolete refusal' }, 404)))
    expect(screen.getByText(CUTOFF_UTC)).toBeTruthy()
    expect(container.querySelectorAll('.lentry')).toHaveLength(1)
    expect(container.textContent).not.toContain('obsolete refusal')
  })

  it('returns to current mode and cannot be repopulated by the pending cutoff', async () => {
    const { container, request } = await cutoffView()
    const old = deferredLedgerResponse()
    request.mockReturnValueOnce(old.promise)
    applyCutoff()
    request.mockResolvedValueOnce(ledgerResponse(cleanLedger()))
    fireEvent.click(screen.getByRole('button', { name: 'Return to current ledger' }))
    await waitFor(() => expect(container.querySelectorAll('.lentry')).toHaveLength(2))
    expect(String(request.mock.calls[2][0])).toBe(`/api/console/cards/${CARD}/ledger`)
    expect((screen.getByLabelText('Recorded on or before') as HTMLInputElement).value).toBe('')
    await act(async () => old.resolve(ledgerResponse(cutoffAnswer())))
    expect(screen.queryByText(CUTOFF_UTC)).toBeNull()
    expect(container.querySelectorAll('.lentry')).toHaveLength(2)
    expect(container.querySelector('a.sealbtn')!.getAttribute('href')).toBe(`/api/console/cards/${CARD}/export`)
  })

  it.each(['card', 'seat'])('resets scoped data on a %s change and ignores its old response', async (kind) => {
    const { container, request, rerender } = await cutoffView()
    const old = deferredLedgerResponse()
    request.mockReturnValueOnce(old.promise)
    applyCutoff()
    const replacement = deferredLedgerResponse()
    request.mockReturnValueOnce(replacement.promise)
    const other = '11111111-2222-4333-8444-666666666666'
    rerender(<main className="console"><Ledger cardId={kind === 'card' ? other : CARD}
      seat={kind === 'seat' ? null : SEAT} /></main>)
    expect(container.textContent).not.toContain(E1)
    expect(container.textContent).not.toContain(E2)
    await act(async () => old.resolve(ledgerResponse(cutoffAnswer())))
    expect(container.textContent).not.toContain(E1)
    const current = cleanLedger()
    current.card_id = kind === 'card' ? other : CARD
    current.entries = []
    await act(async () => replacement.resolve(kind === 'card'
      ? ledgerResponse(current) : ledgerResponse({ detail: 'session required' }, 401)))
    await screen.findByLabelText('Recorded on or before')
    expect((screen.getByLabelText('Recorded on or before') as HTMLInputElement).value).toBe('')
    expect(screen.queryByText(CUTOFF_UTC)).toBeNull()
    if (kind === 'seat') {
      expect(container.querySelector('a.sealbtn')).toBeNull()
      expect(screen.getByText(/session required/)).toBeTruthy()
    } else {
      expect(container.querySelector('a.sealbtn')!.getAttribute('href'))
        .toBe(`/api/console/cards/${other}/export`)
    }
  })

  it.each(['null', 'shape', 'foreign', 'limits'])('refuses a malformed cutoff success: %s', async (kind) => {
    const { container, request } = await cutoffView()
    const answer = cutoffAnswer()
    const body = kind === 'null' ? null : kind === 'shape' ? { card_id: CARD }
      : kind === 'foreign' ? { ...answer, card_id: '11111111-2222-4333-8444-666666666666' }
      : { ...answer, not_established: undefined }
    request.mockResolvedValueOnce(ledgerResponse(body))
    applyCutoff()
    await screen.findByText(kind === 'null' ? /answered with no record/ : /answered with an invalid record/)
    expect(container.querySelectorAll('.lentry')).toHaveLength(0)
    expect(container.querySelector('.breakage')).toBeNull()
    expect(screen.queryByText(CUTOFF_UTC)).toBeNull()
  })

  it.each([401, 404, 422])('keeps server refusal %s quiet without current fallback', async (status) => {
    const { container, request } = await cutoffView()
    request.mockResolvedValueOnce(ledgerResponse({ detail: 'the requested read is unavailable' }, status))
    applyCutoff()
    await screen.findByText(/the requested read is unavailable/)
    expect(request).toHaveBeenCalledTimes(2)
    expect(container.querySelectorAll('.lentry')).toHaveLength(0)
    expect(container.querySelector('.breakage')).toBeNull()
    expect(screen.getByRole('button', { name: 'Return to current ledger' })).toBeTruthy()
  })

  it('retains the guarded detail fallback for cutoff reads', async () => {
    const { container, request } = await cutoffView()
    request.mockResolvedValueOnce(ledgerResponse({ detail: [{ message: 'fixture' }] }, 422))
    applyCutoff()
    await screen.findByText(/the read failed \(422\)/)
    expect(container.textContent).not.toContain('[object Object]')
  })

  it('submits through the labelled form and recovers a network refusal by reset', async () => {
    const { container, request } = await cutoffView()
    request.mockRejectedValueOnce(new TypeError('Network unavailable'))
    const input = screen.getByLabelText('Recorded on or before')
    fireEvent.change(input, { target: { value: CUTOFF_INPUT } })
    fireEvent.submit(input.closest('form')!)
    await screen.findByText(/Network unavailable/)
    expect(container.querySelector('.breakage')).toBeNull()
    expect(container.querySelectorAll('.lentry')).toHaveLength(0)
    request.mockResolvedValueOnce(ledgerResponse(cleanLedger()))
    fireEvent.click(screen.getByRole('button', { name: 'Return to current ledger' }))
    await waitFor(() => expect(container.querySelectorAll('.lentry')).toHaveLength(2))
    expect(screen.queryByText(/Network unavailable/)).toBeNull()
  })

  it('retains a current tenant-tail break and complete limits in a cutoff view', async () => {
    const { container, request } = await cutoffView()
    const answer = cutoffAnswer()
    answer.chain_at_read = { ...answer.chain_at_read, breaks: 1, first_break: 'seq 41: later tail break' }
    request.mockResolvedValueOnce(ledgerResponse(answer))
    applyCutoff()
    await screen.findByText(CUTOFF_UTC)
    expect(container.querySelector('.breakage')!.textContent).toContain('seq 41')
    expect(container.querySelector('.lhead')!.textContent).toContain('41 entries')
    expect(container.querySelector('.lhead .sealchip')).toBeNull()
    for (const limit of OUTSIDE_THIS_READ) expect(screen.getByText(limit)).toBeTruthy()
    const result = await axe.run(container, { rules: { 'color-contrast': { enabled: false } } })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
    if (result.incomplete.length) console.log('PR77 axe incomplete (not passes):', result.incomplete.map((r) => r.id))
  })
})
'''
assert 'PR77 bounded as-recorded Ledger' not in old.decode();p.write_bytes(old+addition.encode())
(w/'ARCHITECTURE_MAP.md').write_bytes(subprocess.check_output(['python3','-B',str(w/'tools/archmap.py')],cwd=w))
assert p.read_bytes().startswith(old)
assert set(git('diff','--name-only').splitlines()) <= {rel,'ARCHITECTURE_MAP.md'}
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
record={'base':base,'old_test_bytes':len(old),'old_test_sha256':hashlib.sha256(old).hexdigest(),'old_test_exact_prefix':True,'new_test_bytes':p.stat().st_size,'new_test_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'numstat':git('diff','--numstat'),'runtime':'UNRUN; witness source only; no product change'}
(s/'ledger-cutoff-witness-source.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record))
