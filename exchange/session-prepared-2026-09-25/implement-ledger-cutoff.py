*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');head='f50ff788f53d5e7f6a6b4d3822edc3cf342ac4f1';p=w/'web/src/console/Ledger.tsx';css=w/'web/src/console/console-shell.css'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
assert git('rev-parse','HEAD').strip()==head and not git('status','--porcelain')
old=p.read_text();old_css=css.read_bytes();test=(w/'web/src/console/Ledger.test.tsx').read_bytes()
assert hashlib.sha256(old.encode()).hexdigest()=='51906daca19e61f3d566a5fe294ccf690542d459e873451998ec7e7175c4ea38'
text=old.replace("import { useEffect, useState } from 'react'", "import { useEffect, useId, useRef, useState, type FormEvent } from 'react'")
anchor='/** 24-hour local clock, no dependency and no locale surprise.'
assert text.count(anchor)==1
helpers=r'''// PR77 adds the existing authenticated stored-time read. Its returned limits
// remain visible; neither a cutoff nor this UI authenticates historical time.
type AsRecordedLedger = {
  card_id: string
  recorded_before: string
  observed_at: string
  basis: string
  selection: string
  entries: LedgerEntry[]
  chain_at_read: ChainCondition
  chain_scope: string
  not_established: string[]
}

type LedgerRead = { kind: 'current'; value: CardLedger }
  | { kind: 'cutoff'; value: AsRecordedLedger }

const CUTOFF_SYNTAX = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})$/
const TIME_LIMITS = [
  'commit-time visibility', 'pending or unsealed facts',
  'graph or membership history', 'past or current card state',
  'externally authenticated event time',
]

function objectRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function stringList(value: unknown): value is string[] {
  return Array.isArray(value) && value.every((item) => typeof item === 'string')
}

function wireClock(value: unknown): value is string {
  // Date is used only to reject an unreadable wire clock, never to transform
  // the submitted cutoff or discard its microseconds.
  return typeof value === 'string' && CUTOFF_SYNTAX.test(value)
    && Number.isFinite(Date.parse(value))
}

function chainRecord(value: unknown): value is ChainCondition {
  return objectRecord(value)
    && typeof value.entries === 'number' && Number.isInteger(value.entries) && value.entries >= 0
    && typeof value.breaks === 'number' && Number.isInteger(value.breaks) && value.breaks >= 0
    && (value.first_break === null || typeof value.first_break === 'string')
    && wireClock(value.at) && stringList(value.checked) && stringList(value.unchecked)
}

function entryRecord(value: unknown): value is LedgerEntry {
  return objectRecord(value)
    && ['event_id', 'literal', 'actor_type', 'actor_ref'].every((key) => typeof value[key] === 'string')
    && typeof value.seq === 'number' && Number.isInteger(value.seq) && value.seq > 0
    && wireClock(value.recorded_at)
}

function checkedLedger(body: unknown, cardId: string, cutoff: boolean): LedgerRead {
  const invalid = () => new Error('the read answered with an invalid record')
  if (!objectRecord(body) || typeof body.card_id !== 'string'
      || body.card_id.toLowerCase() !== cardId.toLowerCase()
      || !Array.isArray(body.entries) || !body.entries.every(entryRecord)) throw invalid()
  if (!cutoff) {
    if (!chainRecord(body.chain)) throw invalid()
    return { kind: 'current', value: body as unknown as CardLedger }
  }
  const limits = body.not_established
  if (!chainRecord(body.chain_at_read) || !wireClock(body.recorded_before)
      || !wireClock(body.observed_at) || body.basis !== 'stored sealed-event recorded_at'
      || body.chain_scope !== 'tenant chain at read time; not a historical prefix proof'
      || body.selection !== (body.entries.length ? 'matching sealed entries' : 'no matching sealed entries')
      || !stringList(limits) || limits.length !== TIME_LIMITS.length
      || !TIME_LIMITS.every((limit) => limits.includes(limit))) throw invalid()
  return { kind: 'cutoff', value: body as unknown as AsRecordedLedger }
}

function AsRecordedDetails({ value }: { value: AsRecordedLedger }) {
  return (
    <div className="ledger-cutoff-result">
      <dl>
        <dt>Cutoff returned by the server</dt>
        <dd className="mono"><time dateTime={value.recorded_before}>{value.recorded_before}</time></dd>
        <dt>Read started</dt>
        <dd className="mono"><time dateTime={value.observed_at}>{value.observed_at}</time></dd>
        <dt>Basis</dt><dd className="mono">{value.basis}</dd>
        <dt>Chain scope</dt><dd className="mono">{value.chain_scope}</dd>
      </dl>
      <p className="mono">{value.selection}</p>
      <div className="who">Not established</div>
      <ul className="mono">{value.not_established.map((limit) => <li key={limit}>{limit}</li>)}</ul>
    </div>
  )
}

'''
text=text.replace(anchor,helpers+anchor)
text=text.replace('function ChainHead({ chain }: { chain: ChainCondition }) {', 'function ChainHead({ chain, exportBelow = true }: { chain: ChainCondition; exportBelow?: boolean }) {')
old_break="""          {' — the record cannot prove itself here. The export below still '}
          {'carries what exists; a skeptic verifying it offline will reach '}
          {'the same conclusion, which is the alarm working.'}"""
new_break="""          {' — the record cannot prove itself here.'}
          {exportBelow && (' The export below still carries what exists; a skeptic '
            + 'verifying it offline will reach the same conclusion, which is the alarm working.')}"""
assert old_break in text;text=text.replace(old_break,new_break)
start=text.index('export function Ledger(');end=text.index('  return (\n    <section className="ledgrid">',start)
new_state=r'''export function Ledger(
  { cardId, seat = null }: { cardId: string; seat?: Seat | null },
) {
  // A changed card or seat starts a new view synchronously, before effects.
  // The server remains the authority; null-seat reads retain incumbent behavior.
  return <LedgerView key={JSON.stringify([cardId, seat?.handle ?? null])} cardId={cardId} seat={seat} />
}

function LedgerView({ cardId, seat }: { cardId: string; seat: Seat | null }) {
  const [read, setRead] = useState<LedgerRead | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  const [settled, setSettled] = useState(false)
  const [draft, setDraft] = useState('')
  const [inputError, setInputError] = useState<string | null>(null)
  const [selection, setSelection] = useState<{ cutoff: string | null }>({ cutoff: null })
  const generation = useRef(0)
  const inputId = useId()
  const helpId = `${inputId}-help`
  const errorId = `${inputId}-error`

  useEffect(() => {
    let live = true
    const request = ++generation.current
    setRead(null)
    setRefused(null)
    const url = selection.cutoff === null
      ? `/api/console/cards/${cardId}/ledger`
      : `/api/console/cards/${cardId}/ledger/as-recorded?recorded_before=${encodeURIComponent(selection.cutoff)}`
    fetch(url)
      .then(async (r) => {
        if (r.ok) return r.json().catch(() => null)
        // One guarded reason reader for both existing authenticated reads.
        const body = await r.json().catch(() => null)
        const detail = typeof body?.detail === 'string' ? body.detail : null
        throw new Error(detail || `the read failed (${r.status})`)
      })
      .then((body) => {
        if (!live || generation.current !== request) return
        if (!body) throw new Error('the read answered with no record')
        setRead(checkedLedger(body, cardId, selection.cutoff !== null))
        setSettled(true)
      })
      .catch((error: unknown) => {
        if (!live || generation.current !== request) return
        setRefused(error instanceof Error ? error.message : 'the read failed')
        setSettled(true)
      })
    return () => { live = false }
  }, [cardId, selection])

  function selectRead(cutoff: string | null) {
    // Invalidate a queued response at the interaction, before effect cleanup.
    generation.current += 1
    setRead(null)
    setRefused(null)
    setInputError(null)
    setSelection({ cutoff }) // a repeated cutoff is an explicit fresh read
  }

  function apply(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const cutoff = draft.trim()
    if (!CUTOFF_SYNTAX.test(cutoff)) {
      setInputError('Enter a full ISO date and time with seconds and Z or a numeric offset.')
      return
    }
    selectRead(cutoff)
  }

  const cutoff = read?.kind === 'cutoff' ? read.value : null
  const led = read?.kind === 'current' ? read.value : cutoff
    ? { card_id: cutoff.card_id, entries: cutoff.entries, chain: cutoff.chain_at_read } : null

  // Preserve the blank initial read. Once it settles, controls remain usable
  // while a later read is pending; its old results have already been cleared.
  if (!settled) return null

'''
text=text[:start]+new_state+text[end:]
needle='    <section className="ledgrid">\n'
form=r'''    <section className="ledgrid">
      <form className="ledger-cutoff" onSubmit={apply} noValidate>
        <label htmlFor={inputId}>Recorded on or before</label>
        <input id={inputId} type="text" value={draft} autoComplete="off" spellCheck={false}
          aria-invalid={inputError ? true : undefined}
          aria-describedby={inputError ? `${helpId} ${errorId}` : helpId}
          onChange={(event) => { setDraft(event.target.value); setInputError(null) }} />
        <p id={helpId} className="who">Use a full ISO date and time with Z or a numeric offset,
          such as 2026-01-15T14:30:00+05:30. Matching includes the cutoff.</p>
        {inputError && <p id={errorId} className="who" role="status">{inputError}</p>}
        <div className="ledger-cutoff-controls">
          <button className="quiet" type="submit">Apply cutoff</button>
          <button className="quiet" type="button" onClick={() => {
            setDraft(''); selectRead(null)
          }}>Return to current ledger</button>
        </div>
      </form>
'''
assert text.count(needle)==1;text=text.replace(needle,form)
text=text.replace('<ChainHead chain={led.chain} />','<ChainHead chain={led.chain} exportBelow={!cutoff} />\n          {cutoff && <AsRecordedDetails value={cutoff} />}')
text=text.replace('{led.entries.length === 0 && (','{!cutoff && led.entries.length === 0 && (')
text=text.replace('<span className="when">{clock(e.recorded_at)}</span>', '<time className="when" dateTime={e.recorded_at} aria-label={e.recorded_at}>{clock(e.recorded_at)}</time>')
assert text.count('          <div className="exportrow">')==1
text=text.replace('          <div className="exportrow">','          {!cutoff && <div className="exportrow">')
assert text.count('          </div>\n        </>')==1
text=text.replace('          </div>\n        </>','          </div>}\n        </>')
p.write_text(text)
css_add=r'''

/* PR77: the existing read's cutoff field and returned machine limits. */
.console .ledger-cutoff {
  display: grid;
  gap: 8px;
  margin: 0 0 18px;
}
.console .ledger-cutoff label { font-size: var(--fs-meta); }
.console .ledger-cutoff input {
  box-sizing: border-box;
  min-width: 0;
  min-height: 44px;
  width: 100%;
  background: var(--sunk);
  color: var(--ink);
  border: 1px solid var(--hair-strong);
  border-radius: var(--r-sm);
  font: var(--fs-note) / 1.5 var(--mono);
  padding: 10px 12px;
}
.console .ledger-cutoff p { margin: 0; overflow-wrap: anywhere; }
.console .ledger-cutoff-controls { display: flex; flex-wrap: wrap; gap: 8px; }
.console .ledger-cutoff-controls button { min-height: 44px; }
.console .ledger-cutoff-result { margin: 16px 0 22px; overflow-wrap: anywhere; }
.console .ledger-cutoff-result dl { margin: 0; }
.console .ledger-cutoff-result dt { font-size: var(--fs-meta); color: var(--ink-soft); }
.console .ledger-cutoff-result dd { margin: 2px 0 10px; font-size: var(--fs-meta); }
.console .ledger-cutoff-result p, .console .ledger-cutoff-result ul { font-size: var(--fs-meta); }
'''
css.write_bytes(old_css+css_add.encode())
(w/'ARCHITECTURE_MAP.md').write_bytes(subprocess.check_output(['python3','-B',str(w/'tools/archmap.py')],cwd=w))
assert (w/'web/src/console/Ledger.test.tsx').read_bytes()==test
assert css.read_bytes().startswith(old_css)
assert set(git('diff','--name-only').splitlines()) <= {'web/src/console/Ledger.tsx','web/src/console/console-shell.css','ARCHITECTURE_MAP.md'}
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
contract=s/'as-recorded-console-contract.md'
with contract.open('a') as f:f.write('\n## Implementation copy clarification\n\nThe additional fixed fallback `the read failed` handles a non-Error rejected request without rendering an arbitrary object. It is routine quiet recovery copy and is included in both final reviewers\' scope. In cutoff mode, the existing broken-chain paragraph omits its current-only export-below suffix because the export row is hidden; its break statement and all wire limitations remain. No new stronger sentence replaces that suffix. The current view retains its existing rendered paragraph.\n')
result={'source_parent':head,'product_numstat':git('diff','--numstat'),'test_sha256_unchanged':hashlib.sha256(test).hexdigest(),'css_old_prefix':True,'runtime':'UNRUN; not committed or independently reviewed'}
(s/'ledger-cutoff-product-draft.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
