import {useEffect, useState} from 'react'
import {createRoot} from 'react-dom/client'
import {CaseRoom} from '@candidate/CaseRoom'
import type {Seat} from '@candidate/CaseRoom'
import '@candidate/console-tokens.css'
import '@candidate/console-shell.css'

type Subjects = Record<string,{card_id:string;notice_id:string}>
function Fixture() {
  const [seat,setSeat] = useState<Seat|null>(null)
  const [subjects,setSubjects] = useState<Subjects>({})
  const [selected,setSelected] = useState('approval')
  const [status,setStatus] = useState('Fictional fixture: no witnessed identity yet.')
  const [evidence,setEvidence] = useState('')
  useEffect(() => {
    fetch('/fixture/subjects').then(r=>r.json()).then(setSubjects)
      .catch(()=>setStatus('Fixture subjects unavailable.'))
  },[])
  async function login() {
    setSeat(null)
    const result = await fetch('/api/console/session/login',{
      method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({handle:'dean-rivera',password:'meridian-sandbox'}),
    })
    if (!result.ok) {setStatus(`Sandbox sign-in failed (${result.status}).`);return}
    const who = await fetch('/api/console/session/whoami',{cache:'no-store'})
    if (!who.ok) {setStatus(`Identity read failed (${who.status}).`);return}
    setSeat(await who.json())
    setStatus('Identity read from the actual sandbox cookie and directory.')
  }
  async function expire() {
    const result = await fetch('/api/console/session/logout',{method:'POST'})
    setStatus(`Sandbox logout returned ${result.status}; stale UI identity deliberately retained for the 401 witness.`)
  }
  async function inspect() {
    const result = await fetch('/fixture/evidence',{cache:'no-store'})
    setEvidence(JSON.stringify(await result.json(),null,2))
  }
  async function change() {
    const result = await fetch('/fixture/change-notice',{method:'POST'})
    setStatus(JSON.stringify(await result.json()))
  }
  return <>
    <aside style={{padding:12,background:'#fff',color:'#111'}}>
      <strong>Fictional notice → actual local API → disposable PostgreSQL</strong>
      <p>Seeded fictional subjects only. No external sending worker is running.</p>
      <button onClick={login}>Sign in as fictional Dean Rivera</button>
      <button onClick={expire}>Invalidate actual cookie; keep stale label</button>
      <button onClick={change}>Change fictional approval notice owner</button>
      <button onClick={inspect}>Read fictional database evidence</button>
      <p>{status}</p>
      <nav aria-label="Fictional case selectors">
        {Object.keys(subjects).map(name=><button key={name} onClick={()=>setSelected(name)}>{name}</button>)}
      </nav>
      <p>Selected fixture: {selected}</p>
      <pre style={{whiteSpace:'pre-wrap',overflowWrap:'anywhere'}}>{evidence}</pre>
    </aside>
    <main className="console">{subjects[selected]
      && <CaseRoom cardId={subjects[selected].card_id} seat={seat}/>}</main>
  </>
}
createRoot(document.getElementById('root')!).render(<Fixture/> )
