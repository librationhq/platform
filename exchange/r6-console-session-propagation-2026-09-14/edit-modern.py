from pathlib import Path
p=Path(__file__).parent/'candidate/web/src/console'
def edit(name,changes):
 q=p/name;s=q.read_text()
 for a,b in changes:
  assert a in s,(name,a[:100]);s=s.replace(a,b)
 q.write_text(s)
edit('ConsoleShell.tsx',[
("useEffect, useRef", "useEffect, useLayoutEffect, useRef"),
("  const revoke = (expected: number) => {\n    if (expected !== generation.current) return", "  const revoke = useCallback((expected: number) => {\n    if (expected !== generation.current) return false"),
("    setSeat({ at: 'error', generation: next })\n  }", "    setSeat({ at: 'error', generation: next })\n    return true\n  }, [])"),
("  const { seat, refresh, revoke } = useSeat()\n", "  const { seat, refresh, revoke } = useSeat()\n  const shell = useRef<HTMLElement>(null), recovery = useRef<HTMLButtonElement>(null)\n  const removedFocus = useRef<Element | null>(null)\n  const onUnauthorized = useCallback(() => {\n    const prior = shell.current?.contains(document.activeElement) ? document.activeElement : null\n    if (revoke(seat.generation)) removedFocus.current = prior\n  }, [revoke, seat.generation])\n  useLayoutEffect(() => {\n    const prior = removedFocus.current; removedFocus.current = null\n    // Child recovery wins. Only the exact removed control can ask the Shell\n    // to recover otherwise-lost focus; unrelated surviving focus stays put.\n    if (seat.at === 'error' && prior && !prior.isConnected && document.activeElement === document.body) recovery.current?.focus()\n  }, [seat])\n"),
('<main className="console">','<main className="console" ref={shell}>'),
("<Escalations seat={seat.at === 'in' ? seat.who : null} />", "<Escalations seat={seat.at === 'in' ? seat.who : null} sessionVersion={seat.generation} onUnauthorized={onUnauthorized} />"),
("<Quarantine seat={seat.at === 'in' ? seat.who : null} />", "<Quarantine seat={seat.at === 'in' ? seat.who : null} sessionVersion={seat.generation} onUnauthorized={onUnauthorized} />"),
("<Dispatch seat={seat.at === 'in' ? seat.who : null} />", "<Dispatch seat={seat.at === 'in' ? seat.who : null} sessionVersion={seat.generation} onUnauthorized={onUnauthorized} />"),
('<button type="button" className="ghost" onClick={refresh}>Reload operator session', '<button ref={recovery} type="button" className="ghost" onClick={refresh}>Reload operator session'),
("cardId={card}\n              seat={seat.at === 'in' ? seat.who : null}", "cardId={card}\n              seat={seat.at === 'in' ? seat.who : null} sessionVersion={seat.generation} onUnauthorized={onUnauthorized}"),
("<Holds cardId={card} seat={seat.at === 'in' ? seat.who : null} />", "<Holds cardId={card} seat={seat.at === 'in' ? seat.who : null} sessionVersion={seat.generation} onUnauthorized={onUnauthorized} />"),
("<Ledger cardId={card} seat={seat.at === 'in' ? seat.who : null} />", "<Ledger cardId={card} seat={seat.at === 'in' ? seat.who : null} sessionVersion={seat.generation} onUnauthorized={onUnauthorized} />"),
('onUnauthorized={() => revoke(seat.generation)}', 'onUnauthorized={onUnauthorized}')])
edit('Dispatch.tsx',[
("import { ReviewConfirm }", "import {validSeat, GUARDED_ADMISSION} from './consoleSession'\nimport type {SessionBoundary} from './consoleSession'\nimport { ReviewConfirm }"),
("readonly number: number; readonly revoked", "readonly number: number; readonly version: number; readonly revoked"),
("export function Dispatch({ seat = null }: { seat?: Seat | null } = {}) {\n  const identity", "export function Dispatch({ seat: suppliedSeat = null, sessionVersion = 0, onUnauthorized }: { seat?: Seat | null } & SessionBoundary = {}) {\n  const seat = validSeat(suppliedSeat) ? suppliedSeat : null\n  const identity"),
("{ identity, number: 0, revoked: false }", "{ identity, number: 0, version: sessionVersion, revoked: false }"),
("visitRef.current.identity !== identity)", "visitRef.current.identity !== identity || visitRef.current.version !== sessionVersion)"),
("{ identity, number: visitRef.current.number + 1, revoked: false }", "{ identity, number: visitRef.current.number + 1, version: sessionVersion, revoked: false }"),
("setRead({ visit: revoked, state: 'failed', data: null, error: sessionUnavailable })", "setRead({ visit: revoked, state: 'failed', data: null, error: sessionUnavailable })\n    onUnauthorized?.()"),
("    if (visit.revoked) return\n    let live", "    if (visit.revoked || !seat) return\n    let live"),
("  if (visit.revoked) return <section", "  if (visit.revoked || !seat) return <section"),
("{` — ${sessionUnavailable}`}</p>", "{` — ${visit.revoked ? sessionUnavailable : GUARDED_ADMISSION}`}</p>")])
edit('CaseRoom.tsx',[
("import { Entry }", "import type {SessionBoundary} from './consoleSession'\nimport { Entry }"),
("type Visit = { identity: string; cardId: string; revoked", "type Visit = { identity: string; cardId: string; version: number; revoked"),
("export function CaseRoom({ cardId, seat: suppliedSeat = null }: { cardId: string; seat?: Seat | null })", "export function CaseRoom({ cardId, seat: suppliedSeat = null, sessionVersion = 0, onUnauthorized }: { cardId: string; seat?: Seat | null } & SessionBoundary)"),
("{ identity, cardId, revoked: false }", "{ identity, cardId, version: sessionVersion, revoked: false }"),
("visitRef.current.cardId !== cardId)", "visitRef.current.cardId !== cardId || visitRef.current.version !== sessionVersion)"),
("  const sessionStatus = useRef<HTMLParagraphElement>(null)", "  const sessionStatus = useRef<HTMLParagraphElement>(null)\n  const surface = useRef<HTMLElement>(null), removedFocus = useRef<Element | null>(null)"),
("    const revoked = { ...origin, revoked: true }", "    removedFocus.current = surface.current?.contains(document.activeElement) ? document.activeElement : null\n    const revoked = { ...origin, revoked: true }"),
("setRead({ visit: revoked, data: null, error: null, state: 'failed' })", "setRead({ visit: revoked, data: null, error: null, state: 'failed' })\n    onUnauthorized?.()"),
("  useLayoutEffect(() => { if (visit.revoked) sessionStatus.current?.focus() }, [visit])", "  useLayoutEffect(() => {\n    const prior = removedFocus.current; removedFocus.current = null\n    if (visit.revoked && prior && !prior.isConnected && document.activeElement === document.body) sessionStatus.current?.focus()\n  }, [visit])"),
('<section className="caseroom">','<section className="caseroom" ref={surface}>')])
edit('Escalations.tsx',[
("import { ReviewConfirm }", "import {validSeat, GUARDED_ADMISSION} from './consoleSession'\nimport type {SessionBoundary} from './consoleSession'\nimport { ReviewConfirm }"),
("export function Escalations({ seat = null }: { seat?: Seat | null } = {}) {\n  const identity = JSON.stringify(seat ? actorValues(seat) : null)", "export function Escalations({ seat: suppliedSeat = null, sessionVersion = 0, onUnauthorized }: { seat?: Seat | null } & SessionBoundary = {}) {\n  const seat = validSeat(suppliedSeat) ? suppliedSeat : null\n  const identity = JSON.stringify([seat ? actorValues(seat) : null, sessionVersion])"),
("  const onSessionRefused = useCallback((focus = true) => {", "  const liveScope = useRef(scope), alive = useRef(true)\n  liveScope.current = scope\n  const surface = useRef<HTMLElement>(null), removedFocus = useRef<Element | null>(null)\n  useEffect(() => {alive.current = true; return () => {alive.current = false}}, [])\n  const onSessionRefused = useCallback((_focus = true) => {\n    if (!alive.current || liveScope.current !== scope) return\n    liveScope.current = {}\n    removedFocus.current = surface.current?.contains(document.activeElement) ? document.activeElement : null"),
("revoked:true, refused:SESSION_REQUIRED, focusRefusal:focus", "revoked:true, refused:SESSION_REQUIRED, focusRefusal:true"),
("  }, [scope])\n  const attempts", "    onUnauthorized?.()\n  }, [scope, onUnauthorized])\n  const attempts"),
("    if (lane.focusRefusal) refusalNode.current?.focus()", "    const prior = removedFocus.current; removedFocus.current = null\n    if (lane.focusRefusal && prior && !prior.isConnected && document.activeElement === document.body) refusalNode.current?.focus()"),
("    if (lane.revoked) return\n    let live", "    if (lane.revoked || !seat) return\n    let live"),
("  if (!data && !refused && !completion", "  if (!seat) return <section className=\"escalations\" ref={surface} aria-label=\"Unreached — the last inch\"><p className=\"escrefused\" role=\"status\"><b>the last inch could not be read from this seat</b>{` — ${GUARDED_ADMISSION}`}</p></section>\n\n  if (!data && !refused && !completion"),
('<section className="escalations" aria-label=', '<section ref={surface} className="escalations" aria-label=')])
