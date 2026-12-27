// THE ROUTE TREE, SPLIT OUT SO A TEST CAN ASSERT THE REAL ONE.
// `main.tsx` mounts at import time, so a render test could only
// have rebuilt an equivalent router — a copy that happens to
// agree, which is exactly what §IX.10 forbids. The artifact is
// here; the mount stays there.
import { useEffect, useRef, useState } from 'react'
import {
  Outlet,
  createRootRoute,
  createRoute,
  createRouter,
  lazyRouteComponent,
  useRouter,
} from '@tanstack/react-router'
import './tokens.css'
import { ReportPage } from './ReportPage'
import { EmergencyHelp } from './EmergencyHelp'
import { SafetyFrame } from './SafetyLine'
import { SeatMemoryScope } from './console/session'

const ROUTE_TITLES: Record<string, string> = {
  '/': 'Report a campus issue · Libration (dev)',
  '/emergency-help': 'Emergency help · Libration (dev)',
  '/console': 'Operator console · Libration (dev)',
}

function titleForPath(pathname: string): string {
  return ROUTE_TITLES[pathname] ?? 'Page not found · Libration (dev)'
}

// Tracks the last committed route key per router.history instance so state
// survives root 404/error unmounts within one session while staying isolated
// across tests that install a fresh memory history (and StrictMode remounts).
const transitionByHistory = new WeakMap<object, { key: string | null }>()

function applyRouteEffects(
  historyKey: object,
  routeKey: string,
  title: string,
  fallback = false,
) {
  document.title = title
  let state = transitionByHistory.get(historyKey)
  if (!state) {
    state = { key: null }
    transitionByHistory.set(historyKey, state)
  }
  if (state.key === null) {
    state.key = routeKey
    return
  }
  if (state.key === routeKey) return
  state.key = routeKey

  const active = document.activeElement
  // Never pull focus away from the standing emergency banner (911, Campus Safety,
  // or the standing "Is this an emergency?" link).
  if (
    active instanceof Element
    && active.closest('#standing-safety, [role="note"][aria-label="Emergency guidance"]')
  ) {
    return
  }

  const scope = document.getElementById('root') ?? document.body
  const target = fallback
    ? (scope.querySelector<HTMLElement>('main[data-standing-safety-fallback] h1')
      ?? scope.querySelector<HTMLElement>('main[data-standing-safety-fallback]'))
    : (scope.querySelector<HTMLElement>('main h1')
      ?? scope.querySelector<HTMLElement>('main'))
  if (!target) return
  if (!target.hasAttribute('tabindex')) {
    target.setAttribute('tabindex', '-1')
    target.addEventListener(
      'blur',
      () => {
        if (target.getAttribute('tabindex') === '-1') {
          target.removeAttribute('tabindex')
        }
      },
      { once: true },
    )
  }
  target.focus({ preventScroll: false })
}

function RouteEffects() {
  const appRouter = useRouter({ warn: false })
  useEffect(() => {
    if (!appRouter) return
    let active = true
    // Record the initial route immediately on mount so the first client-side
    // navigation is never mistaken for the initial load if initial load settles
    // without emitting onRendered.
    let tracker = transitionByHistory.get(appRouter.history)
    if (!tracker) {
      tracker = { key: null }
      transitionByHistory.set(appRouter.history, tracker)
    }
    const initScope = document.getElementById('root') ?? document.body
    const initNotFound = appRouter.state.matches.some((m) => m.globalNotFound)
    const initHasFallback = initScope.querySelector('main[data-standing-safety-fallback]') !== null
    if (tracker.key === null && !(initHasFallback && !initNotFound)) {
      tracker.key = initNotFound ? '__not_found__' : appRouter.state.location.pathname
      document.title = initNotFound
        ? 'Page not found · Libration (dev)'
        : titleForPath(appRouter.state.location.pathname)
    }
    const sync = () => {
      if (!active) return
      const state = appRouter.state
      const scope = document.getElementById('root') ?? document.body
      const ready = state.status === 'idle'
        && !state.isLoading
        && (!state.resolvedLocation || state.resolvedLocation.pathname === state.location.pathname)
      const globalNotFound = state.matches.some((m) => m.globalNotFound)
      const hasFallbackDom = scope.querySelector('main[data-standing-safety-fallback]') !== null
      // A render error draws Stranded without globalNotFound; yield entirely to Stranded's effect.
      if (hasFallbackDom && !globalNotFound) return
      if (!ready) {
        document.title = titleForPath(state.location.pathname)
        return
      }
      const pathname = (state.resolvedLocation ?? state.location).pathname
      const routeKey = globalNotFound ? '__not_found__' : pathname
      const title = globalNotFound ? 'Page not found · Libration (dev)' : titleForPath(pathname)
      applyRouteEffects(appRouter.history, routeKey, title, globalNotFound)
    }
    sync()
    // onRendered fires in Match's own useLayoutEffect after the new route DOM commits.
    const offRendered = appRouter.subscribe('onRendered', sync)
    // onResolved precedes TanStack's idle/resolvedLocation store batch; re-check next microtask.
    const offResolved = appRouter.subscribe('onResolved', () => {
      queueMicrotask(() => { if (active) sync() })
    })
    return () => {
      active = false
      offRendered()
      offResolved()
    }
  }, [appRouter])
  return null
}

const DID_NOT_LOAD = 'The console didn’t load.'
const TRYING = 'Trying to load the console again…'
const STILL = 'The console still didn’t load.'

// The console's own code did not arrive. A press asks for the page first and reloads only when it can be had: with the
// server away the browser would put its own error page where the 911 line and the button stand. One question at a time,
// with 10 s for the answer and 10 s for the reload. Whatever the operator begins elsewhere ends the question, and what
// begins on a phone number or a link stops the reload too: neither may take the page from under a finger or a key.
function ConsoleAgain() {
  const button = useRef<HTMLButtonElement>(null)
  const ask = useRef(() => {})
  // Empty for a tenth of a second: a screen reader reads out what changes in a region that already stands there.
  const [words, say] = useState('\u00a0')
  useEffect(() => {
    let end: ((words: string) => void) | undefined
    // Our own reload, until it is stopped. In WebKit and Firefox `window.stop()` also stops a page that the operator has asked
    // the browser itself for (its address, Back). The browser announces every page before it goes there, ours as well: the
    // clock stops only an announced reload with nothing announced after it. Safari on a phone may announce nothing.
    let reload: 'asked' | 'announced' | undefined
    const stop = () => {
      if (reload) window.stop()
      reload = undefined
    }
    const announced = () => {
      if (reload === 'asked') {
        reload = 'announced'
        return
      }
      reload = undefined
      end?.(DID_NOT_LOAD)
    }
    // What is down now on a phone number or a link, and by what kind of hand. A new press of the same kind on the button
    // shows that the old one is over, also when the browser never told us.
    const held = new Map<unknown, string>()
    const forget = (kind: string) => { held.forEach((other, id) => { if (other === kind) held.delete(id) }) }
    const begins = (event: Event) => {
      const path = event.composedPath()
      const own = path.includes(button.current!) // a translated page puts elements of its own into the button
      const { type, pointerId, pointerType, isPrimary, button: which } = event as PointerEvent
      const { key, repeat, metaKey, ctrlKey, altKey } = event as KeyboardEvent
      const pointer = type === 'pointerdown'
      const kind = pointer ? pointerType : 'key'
      if (own && (pointer ? isPrimary : type === 'keydown' && !repeat)) forget(kind)
      if (own) return
      const link = path.some((one) => one instanceof HTMLAnchorElement)
      // Not what calls nobody and may never be reported as let go: a key with Command, the button that opens a menu.
      if (link && (pointer || (type === 'keydown' && key === 'Enter')) && !(which || metaKey || ctrlKey || altKey)) held.set(pointer ? pointerId : key, kind)
      if (reload && !link && type !== 'popstate') return
      stop()
      end?.(DID_NOT_LOAD)
    }
    const lets = (event: Event) => {
      if (event.target === window) held.clear() // the window itself lost the focus
      else if (event.type !== 'blur') held.delete(event.type === 'keyup' ? (event as KeyboardEvent).key : (event as PointerEvent).pointerId)
    }
    ask.current = () => {
      if (end) return
      if (held.size) {
        forget('key') // a dialog that the key opened may have swallowed its end; the next press must not be refused for it
        return
      }
      stop() // beside a reload that is never answered WebKit lets no question out
      const question = new AbortController()
      const over = (outcome: string) => {
        if (end !== over) return
        end = undefined
        clearTimeout(limit)
        question.abort()
        say(outcome)
      }
      const failed = () => {
        if (end === over && reload === 'announced') stop()
        over(STILL)
      }
      let limit = setTimeout(failed, 10_000)
      end = over
      say(TRYING)
      fetch(window.location.href, { cache: 'no-store', signal: question.signal }).then((page) => {
        if (!page.ok) throw new Error('The page cannot be had')
        if (end !== over) return
        clearTimeout(limit)
        limit = setTimeout(failed, 10_000)
        reload = 'asked'
        window.location.reload()
      }).catch(() => { setTimeout(failed, 500) }) // offline it fails at once, and nobody would see or hear that it was tried
    }
    const starts = ['pointerdown', 'mousedown', 'touchstart', 'keydown', 'focusin', 'click', 'popstate']
    const ends = ['pointerup', 'pointercancel', 'keyup', 'blur']
    starts.forEach((type) => { window.addEventListener(type, begins, true) })
    ends.forEach((type) => { window.addEventListener(type, lets, true) })
    window.addEventListener('beforeunload', announced)
    const first = setTimeout(() => { if (!end) say(DID_NOT_LOAD) }, 100)
    return () => {
      clearTimeout(first)
      stop()
      end?.(DID_NOT_LOAD)
      starts.forEach((type) => { window.removeEventListener(type, begins, true) })
      ends.forEach((type) => { window.removeEventListener(type, lets, true) })
      window.removeEventListener('beforeunload', announced)
    }
  }, [])
  // The three texts lie unseen in the place of the one that is said, so the tallest of them always keeps the room: with
  // larger text one takes a line more, and the button and the link below would move away from under the hand.
  const place = { gridArea: '1 / 1' }
  return (
    <>
      <p style={{ display: 'grid' }}>
        {[DID_NOT_LOAD, TRYING, STILL].map((text) => (
          <span key={text} aria-hidden="true" style={{ ...place, visibility: 'hidden' }}>{text}</span>
        ))}
        <span role="status" style={place}>{words}</span>
      </p>
      <p><button ref={button} type="button" onClick={() => { ask.current() }}>Try loading the console again</button></p>
    </>
  )
}

// The permanent document banner survives startup and route failures. A frame
// supplies one native banner when this actual router is rendered standalone.
function Stranded({ missing = false, consoleMissing = false }: { missing?: boolean; consoleMissing?: boolean }) {
  // Default error/not-found components can be rendered standalone without a RouterProvider.
  const appRouter = useRouter({ warn: false })
  useEffect(() => {
    const title = missing
      ? 'Page not found · Libration (dev)'
      : 'Something went wrong · Libration (dev)'
    if (!appRouter) {
      document.title = title
      return
    }
    applyRouteEffects(
      appRouter.history,
      missing ? '__not_found__' : '__error__',
      title,
      true,
    )
  }, [appRouter, missing])
  return (
    <SafetyFrame>
      {/* PR284: render failure need not change a loader match's status. */}
      <main data-standing-safety-fallback>
        <h1>{missing ? 'That page does not exist' : 'Something went wrong here'}</h1>
        {missing && (
          <p>
            The page you asked for is not here — but the numbers above are,
            and a person answers them.
          </p>
        )}
        {consoleMissing && <ConsoleAgain />}
        <a href="/">Go to the report form</a>
      </main>
    </SafetyFrame>
  )
}

const rootRoute = createRootRoute({
  component: () => <SafetyFrame><RouteEffects /><SeatMemoryScope><Outlet /></SeatMemoryScope></SafetyFrame>,
  notFoundComponent: () => <Stranded missing />,
  errorComponent: () => <Stranded />,
})

const indexRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/',
  component: ReportPage,
})

const emergencyRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/emergency-help',
  component: EmergencyHelp,
})

// The console is its own download, made when /console is opened: a member's page
// does not carry it. When it does not arrive the operator gets a button at once,
// and only a press on it asks the network again. The scope that keeps unsent
// words, `SeatMemoryScope`, stays in the page itself.
let consoleMissing = false
// A console without its style sheet is still a console that can be worked in, so only its script is waited for in vain.
window.addEventListener('vite:preloadError', (event) => {
  if ((event as Event & { payload?: Error }).payload?.message.startsWith('Unable to preload CSS')) event.preventDefault()
})
const ConsoleShell = lazyRouteComponent(
  () => import('./console/ConsoleShell').catch((cause: unknown) => {
    consoleMissing = true
    // In words of our own: for the browser's own the router reloads the page without being asked, and when that
    // reload fails, an error page stands where the 911 line stood.
    throw new Error('The console did not arrive', { cause })
  }),
  'ConsoleShell',
)

// PILOT ARC A · phase 1B — the operator console's shell. A CHILD of the
// root, deliberately: the root component is what renders the standing
// safety line, and DESIGN.md §6 names that exact render ("router.tsx:51,
// 66") as the console's own first permanent strip. A sibling tree, or a
// route that replaced the root's component, would take the line away from
// the surface whose law requires it above everything.
const consoleRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/console',
  component: ConsoleShell,
  errorComponent: () => <Stranded consoleMissing={consoleMissing} />,
})

const router = createRouter({
  routeTree: rootRoute.addChildren([indexRoute, emergencyRoute, consoleRoute]),
  // Child failures retain the same native fallback and inherited ownership.
  defaultNotFoundComponent: () => <Stranded missing />,
  defaultErrorComponent: () => <Stranded />,
})

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router
  }
}

export { router }
