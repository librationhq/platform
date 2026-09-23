import React, {useState} from 'react'
import {createRoot} from 'react-dom/client'
import {Escalations} from '@candidate/Escalations'
import '@candidate/console-tokens.css'
import '@candidate/console-shell.css'

function Fixture() {
  const [seat, setSeat] = useState(null)
  const [status, setStatus] = useState('Signed out of the fictional local fixture.')
  const [evidence, setEvidence] = useState('')
  async function login() {
    const result = await fetch('/api/console/session/login', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify({handle:'dean-rivera', password:'meridian-sandbox'}),
    })
    if (!result.ok) { setStatus(`Fictional sign-in failed (${result.status}).`); return }
    const who = await fetch('/api/console/session/whoami')
    if (!who.ok) { setStatus(`Fictional identity read failed (${who.status}).`); return }
    setSeat(await who.json())
    setStatus('Signed in through the actual sandbox login and directory.')
  }
  async function changeOwner() {
    const result = await fetch('/fixture/change-owner', {method:'POST'})
    setStatus(JSON.stringify(await result.json()))
  }
  async function readEvidence() {
    const result = await fetch('/fixture/evidence', {cache:'no-store'})
    setEvidence(JSON.stringify(await result.json(), null, 2))
  }
  return <>
    <aside style={{padding:12, background:'#fff', color:'#111'}}>
      <strong>Fictional browser → actual API → disposable PostgreSQL</strong>
      <p>Known sandbox identity only. No external provider or real person is involved.</p>
      <button onClick={login}>Sign in as fictional Dean Rivera</button>
      <button onClick={changeOwner}>Change fictional second notice owner</button>
      <button onClick={readEvidence}>Read fictional database evidence</button>
      <p role="status">{status}</p>
      <pre style={{whiteSpace:'pre-wrap',overflowWrap:'anywhere'}}>{evidence}</pre>
    </aside>
    <main className="console"><Escalations key={seat ? 'signed-in' : 'signed-out'} seat={seat} /></main>
  </>
}
createRoot(document.getElementById('root')!).render(<Fixture />)
