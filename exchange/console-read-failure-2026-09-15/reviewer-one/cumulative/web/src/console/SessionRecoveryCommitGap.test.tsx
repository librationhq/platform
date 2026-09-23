import {act, cleanup, fireEvent, render, screen, waitFor} from '@testing-library/react'
import {afterEach, expect, it, vi} from 'vitest'
import {ConsoleShell} from './ConsoleShell'
import {ACTOR, deferred, posture, response} from './freezeFixtures'

afterEach(() => { cleanup(); vi.restoreAllMocks() })
for (const kind of ['reload', 'signin', 'retired'] as const) {
  for (const move of ['removed-outside', 'surviving-outside', 'inside'] as const) {
    it(`${kind} respects ${move} focus between parsing and terminal commit`, async () => {
      const body = deferred<unknown>()
      const held = response(null, kind === 'retired' ? 410 : 200)
      const decode = vi.spyOn(held, 'json').mockImplementation(() => body.promise)
      let reads = 0, logins = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (url.endsWith('/whoami')) return ++reads === 1
          ? response(null, kind === 'reload' ? 500 : 401) : held
        if (url.endsWith('/login')) { logins++; return kind === 'retired' ? held : response({}) }
        if (init?.method) throw Error('Unexpected consequential request')
        if (url.endsWith('/send-posture')) return response(posture())
        if (url.endsWith('/queue')) return response({rows: [], total: 0})
        if (url.endsWith('/dispatch')) return response({pages: [], assignments: []})
        if (url.endsWith('/escalations')) return response({escalations: []})
        if (url.endsWith('/quarantine')) return response({quarantined: []})
        throw Error(url)
      })
      render(<ConsoleShell />)
      let origin: HTMLElement
      if (kind === 'reload') origin = await screen.findByRole('button', {name: 'Reload operator session'})
      else {
        fireEvent.change(await screen.findByLabelText('Operator handle'), {target: {value: 'fictional@example.edu'}})
        fireEvent.change(screen.getByLabelText('Password'), {target: {value: 'fictional-password'}})
        origin = screen.getByRole('button', {name: 'Sign in'})
      }
      origin.focus(); fireEvent.click(origin)
      await waitFor(() => expect(decode).toHaveBeenCalledTimes(1))
      const inside = kind === 'reload' ? origin : screen.getByLabelText('Password')
      const outside = document.createElement('input')
      outside.setAttribute('aria-label', 'Independent temporary outside focus')
      document.body.appendChild(outside)
      try {
        await act(async () => {
          body.resolve(kind === 'retired' ? {detail: 'Fictional password route retired.'} : ACTOR)
          await Promise.resolve(); await Promise.resolve()
          expect(origin.isConnected).toBe(true)
          if (move === 'inside') inside.focus()
          else outside.focus()
          if (move === 'removed-outside') { outside.remove(); expect(document.activeElement).toBe(document.body) }
        })
        const destination = kind === 'retired'
          ? await screen.findByRole('link', {name: 'Sign in with your campus account'})
          : await screen.findByText(ACTOR.seat)
        expect(document.activeElement).toBe(move === 'removed-outside' ? document.body
          : move === 'surviving-outside' ? outside : destination)
        expect(logins).toBe(kind === 'reload' ? 0 : 1)
        expect(reads).toBe(kind === 'retired' ? 1 : 2)
      } finally { outside.remove() }
    })
  }
}
