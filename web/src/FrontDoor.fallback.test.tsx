// FD-PF, the failure it names: main.tsx tells the root's fallback frame
// that a standing line is already on the page when none is. With the
// served header present that changes nothing a member sees; with it
// absent (a page served without it, or one a later script removed) the
// frame stays silent and no 911 line is drawn anywhere. The checker pins
// main.tsx's spelling, and four spellings passed every gate (doors 4864 and
// 4877): `value={true}`, `!== null || true`, an aliased provider, and a
// patched `document.getElementById`. So this asks the behaviour instead:
// the actual main, on the served page with the header removed, must let
// the frame draw its own line. One actual main import; like FD-PM and
// FD-PE, this file runs in its own fresh module registry.
import { act, waitFor } from '@testing-library/react'
import { expect, it } from 'vitest'
import { banners, closedFetch, errorLedger, lineContract, observeRoot, staticDocument } from './FrontDoor.fixture'

it('FD-PF: with no served header, actual main lets the frame draw its own standing line', async () => {
  const restoreDocument = staticDocument()
  const fixture = closedFetch()
  const errors = errorLedger()
  const mount = observeRoot()
  try {
    document.getElementById('standing-safety')?.remove()
    expect(document.querySelector('#standing-safety')).toBeNull()
    await act(async () => { await import('./main') })
    await waitFor(() => expect(document.querySelector('#root main')).not.toBeNull(), { timeout: 2000 })
    const drawn = banners()
    expect(drawn, 'exactly one standing banner, the frame\'s own, inside #root').toHaveLength(1)
    expect(drawn[0]?.closest('#root')).not.toBeNull()
    lineContract(drawn[0]?.querySelector('.safety-line') ?? null)
  } finally {
    await mount.unmount()
    try { await fixture.finish(); errors.finish() }
    finally { restoreDocument() }
  }
}, 10000)
