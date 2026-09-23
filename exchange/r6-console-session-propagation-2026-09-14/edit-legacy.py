from pathlib import Path
p=Path(__file__).parent/'candidate/web/src/console'
def edit(name,changes):
 q=p/name;s=q.read_text()
 for a,b in changes:
  assert a in s,(name,a[:100]);s=s.replace(a,b)
 q.write_text(s)
edit('Holds.tsx',[
("import { useCallback, useEffect, useRef, useState }", "import { createContext, useContext, useCallback, useEffect, useRef, useState }"),
("import { hasVisibleCharacter }", "import {GUARDED_ADMISSION, useGuardedSession} from './consoleSession'\nimport type {Seat, SessionBoundary} from './consoleSession'\nexport type {Seat} from './consoleSession'\nconst SessionRefusal = createContext<(() => void) | undefined>(undefined)\n\nimport { hasVisibleCharacter }"),
("export type Seat = { handle: string; display_name: string }", "// A full witnessed seat comes from the Shell; a display label is not admission."),
("async function post(url: string, body: unknown, fallback: string)", "async function post(url: string, body: unknown, fallback: string, onUnauthorized?: () => void)"),
("  if (!r.ok) {\n    const parsed", "  if (r.status === 401) onUnauthorized?.()\n  if (!r.ok) {\n    const parsed"),
("  const ready = hasVisibleCharacter(reason) && !sending", "  const ready = hasVisibleCharacter(reason) && !sending\n  const onUnauthorized = useContext(SessionRefusal)"),
("await post(url, { reason }, 'the act was refused')", "await post(url, { reason }, 'the act was refused', onUnauthorized)"),
("  { cardId, seat = null }: { cardId: string; seat?: Seat | null },", "  { cardId, seat: suppliedSeat = null, sessionVersion = 0, onUnauthorized }: { cardId: string; seat?: Seat | null } & SessionBoundary,"),
("  const [data, setData] = useState<CardHolds | null>(null)", "  const {seat, visit, current, revoke} = useGuardedSession(suppliedSeat, sessionVersion, onUnauthorized)\n  const [stored, setData] = useState<CardHolds | null>(null)\n  const readVisit = useRef(visit)\n  const data = seat && readVisit.current === visit ? stored : null"),
("const onActed = useCallback(() => setActed((n) => n + 1), [])", "const onActed = useCallback(() => {if (current()) setActed((n) => n + 1)}, [current])"),
("  useEffect(() => {\n    let live", "  useEffect(() => {\n    if (!seat) return\n    let live"),
("    setData(null)\n    setRefused(null)", "    readVisit.current = visit\n    setData(null)\n    setRefused(null)"),
("      .then(async (r) => {\n        if (r.ok)", "      .then(async (r) => {\n        if (!live || !current()) return\n        if (r.status === 401) revoke()\n        if (r.ok)"),
("        if (!live) return", "        if (!live || !current()) return"),
("{ if (live) setRefused(err.message) }", "{ if (live && current()) setRefused(err.message) }"),
("  }, [cardId, acted])", "  }, [cardId, acted, visit, current, revoke])"),
("  if (!data && !refused) return null", "  if (!seat) return <section className=\"holds\" aria-label=\"What holds this card open\"><p className=\"escrefused\" role=\"status\"><b>what holds this card open could not be read</b>{` — ${GUARDED_ADMISSION}`}</p></section>\n  if (!data && (!refused || readVisit.current !== visit)) return null"),
('    <section className="holds" aria-label="What holds this card open">', '    <SessionRefusal.Provider value={revoke}><section className="holds" aria-label="What holds this card open">'),
('      {refused && (', '      {readVisit.current === visit && refused && ('),
('    </section>\n  )\n}', '    </section></SessionRefusal.Provider>\n  )\n}')])
edit('Quarantine.tsx',[
("import { useCallback, useEffect, useRef, useState }", "import { createContext, useContext, useCallback, useEffect, useRef, useState }"),
("import { hasVisibleCharacter }", "import {GUARDED_ADMISSION, useGuardedSession} from './consoleSession'\nimport type {Seat, SessionBoundary} from './consoleSession'\nexport type {Seat} from './consoleSession'\nconst SessionRefusal = createContext<(() => void) | undefined>(undefined)\n\nimport { hasVisibleCharacter }"),
("export type Seat = { handle: string; display_name: string }", "// A full witnessed seat comes from the Shell; a display label is not admission."),
("  const ready = hasVisibleCharacter(reason) && !sending", "  const ready = hasVisibleCharacter(reason) && !sending\n  const onUnauthorized = useContext(SessionRefusal)"),
("      if (!r.ok) {", "      if (r.status === 401) onUnauthorized?.()\n      if (!r.ok) {"),
("// A guarded read belongs to one seated identity visit. Changing that identity\n// discards the old component and its requests before any of its data can paint.\nexport function Quarantine({ seat = null }: { seat?: Seat | null } = {}) {\n  if (!seat) return <section className=\"quarantine\" aria-label=\"Destroyed — what the machine could not process\">\n    <p className=\"escrefused\" role=\"status\"><b>what the machine destroyed could not be read from this seat</b>\n      {' — a verified operator identity is required to read this record'}</p>\n  </section>\n  return <QuarantineVisit key={JSON.stringify(seat)} seat={seat}/>\n}\n\nfunction QuarantineVisit({ seat }: { seat: Seat }) {\n  const [data, setData] = useState<OpenQuarantine | null>(null)", "// The parent survives session changes; the guarded read and legacy callbacks\n// belong to an exact visit. This does not qualify legacy re-admission recovery.\nexport function Quarantine({ seat: suppliedSeat = null, sessionVersion = 0, onUnauthorized }: { seat?: Seat | null } & SessionBoundary = {}) {\n  const {seat, visit, current, revoke} = useGuardedSession(suppliedSeat, sessionVersion, onUnauthorized)\n  const [stored, setData] = useState<OpenQuarantine | null>(null)\n  const readVisit = useRef(visit)\n  const data = seat && readVisit.current === visit ? stored : null"),
("  const onReadmitted = useCallback((disposition: string) => {\n    setQueued", "  const onReadmitted = useCallback((disposition: string) => {\n    if (!current()) return\n    setQueued"),
("  }, [])\n\n  useEffect(() => {\n    let live", "  }, [current])\n\n  useEffect(() => {\n    if (!seat) return\n    let live"),
("    setData(null)\n    setRefused(null)", "    readVisit.current = visit\n    setData(null)\n    setRefused(null)\n    setQueued(false)"),
("      .then(async (r) => {\n        if (r.ok)", "      .then(async (r) => {\n        if (!live || !current()) return\n        if (r.status === 401) revoke()\n        if (r.ok)"),
("        if (!live) return", "        if (!live || !current()) return"),
("{ if (live) setRefused(err.message) }", "{ if (live && current()) setRefused(err.message) }"),
("  }, [done])", "  }, [done, visit, current, revoke])"),
("  if (!data && !refused) return null", "  if (!seat) return <section className=\"quarantine\" aria-label=\"Destroyed — what the machine could not process\"><p className=\"escrefused\" role=\"status\"><b>what the machine destroyed could not be read from this seat</b>{` — ${GUARDED_ADMISSION}`}</p></section>\n  if (!data && (!refused || readVisit.current !== visit)) return null"),
('    <section className="quarantine" aria-label="Destroyed — what the machine could not process">', '    <SessionRefusal.Provider value={revoke}><section className="quarantine" aria-label="Destroyed — what the machine could not process">'),
('      {refused && (', '      {readVisit.current === visit && refused && ('),
('      {queued && (', '      {readVisit.current === visit && queued && ('),
('    </section>\n  )\n}', '    </section></SessionRefusal.Provider>\n  )\n}')])
edit('Ledger.tsx',[
("import { useEffect, useState }", "import { useEffect, useRef, useState }"),
("import { sentence }", "import {GUARDED_ADMISSION, useGuardedSession} from './consoleSession'\nimport type {Seat, SessionBoundary} from './consoleSession'\nexport type {Seat} from './consoleSession'\n\nimport { sentence }"),
("export type Seat = { handle: string; display_name: string }", "// The ledger route is guarded (2026-08-27); historical public-read comments\n// below are not the current admission contract."),
("  { cardId, seat = null }: { cardId: string; seat?: Seat | null },", "  { cardId, seat: suppliedSeat = null, sessionVersion = 0, onUnauthorized }: { cardId: string; seat?: Seat | null } & SessionBoundary,"),
("  const [led, setLed] = useState<CardLedger | null>(null)", "  const {seat, visit, current, revoke} = useGuardedSession(suppliedSeat, sessionVersion, onUnauthorized)\n  const [stored, setLed] = useState<CardLedger | null>(null)\n  const readVisit = useRef(visit)\n  const led = seat && readVisit.current === visit ? stored : null"),
("  useEffect(() => {\n    let live", "  useEffect(() => {\n    if (!seat) return\n    let live"),
("    setLed(null)", "    readVisit.current = visit\n    setLed(null)"),
("      .then(async (r) => {\n        if (r.ok)", "      .then(async (r) => {\n        if (!live || !current()) return\n        if (r.status === 401) {revoke(); return}\n        if (r.ok)"),
("        if (!live) return", "        if (!live || !current()) return"),
("{ if (live) setRefused(e.message) }", "{ if (live && current()) setRefused(e.message) }"),
("  }, [cardId])", "  }, [cardId, visit, current, revoke])"),
("  if (!led && !refused) return null", "  if (!seat) return <section className=\"ledgrid\"><div className=\"who\" role=\"status\"><b>✕ no ledger</b>{` — ${GUARDED_ADMISSION}`}</div></section>\n  if (!led && (!refused || readVisit.current !== visit)) return null"),
('      {refused && (', '      {readVisit.current === visit && refused && (')])
