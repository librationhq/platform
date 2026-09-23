import {useState} from 'react'
import {createRoot} from 'react-dom/client'
import {Dispatch} from '@candidate/Dispatch'
import type {Seat} from '@candidate/Dispatch'
import '@candidate/console-tokens.css'
import '@candidate/console-shell.css'

function Fixture() {
  const [seat, setSeat] = useState<Seat | null>(null)
  const [status, setStatus] = useState('Fictional fixture: no witnessed identity yet.')
  const [evidence, setEvidence] = useState('')
  async function login(handle:string) {
    setSeat(null)
    const result = await fetch('/api/console/session/login', {
      method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({handle,password:'meridian-sandbox'}),
    })
    if (!result.ok) {setStatus(`Sandbox sign-in failed (${result.status}).`);return}
    const who = await fetch('/api/console/session/whoami',{cache:'no-store'})
    if (!who.ok) {setStatus(`Identity read failed (${who.status}).`);return}
    setSeat(await who.json())
    setStatus('Identity read from the actual sandbox cookie and directory.')
  }
  async function logout(keepLabel=false) {
    const result = await fetch('/api/console/session/logout',{method:'POST'})
    if (!keepLabel) setSeat(null)
    setStatus(`Actual sandbox logout returned ${result.status}; ${keepLabel ? 'stale UI identity deliberately retained for the 401 witness' : 'UI identity cleared'}.`)
  }
  async function readEvidence() {
    const result = await fetch('/fixture/evidence',{cache:'no-store'})
    setEvidence(JSON.stringify(await result.json(),null,2))
  }
  async function changePage() {
    const result = await fetch('/fixture/change-page',{method:'POST'})
    setStatus(JSON.stringify(await result.json()))
  }
  return <>
    <aside style={{padding:12,background:'#fff',color:'#111'}}>
      <strong>Fictional Dispatch → actual local API → disposable PostgreSQL</strong>
      <p>Only seeded fictional identities and subjects. No external dispatch.</p>
      <button onClick={() => login('dean-rivera')}>Sign in as fictional Dean Rivera</button>
      <button onClick={() => login('facilities-day')}>Sign in as fictional facilities-day</button>
      <button onClick={() => logout()}>Sign out and clear identity</button>
      <button onClick={() => logout(true)}>Invalidate actual cookie; keep stale label</button>
      <button onClick={changePage}>Change fictional second page contact</button>
      <button onClick={readEvidence}>Read fictional database evidence</button>
      <p role="status">{status}</p>
      <pre style={{whiteSpace:'pre-wrap',overflowWrap:'anywhere'}}>{evidence}</pre>
    </aside>
    <main className="console"><Dispatch seat={seat}/></main>
  </>
}
createRoot(document.getElementById('root')!).render(<Fixture/> )
