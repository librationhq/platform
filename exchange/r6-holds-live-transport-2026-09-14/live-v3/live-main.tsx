import {useState} from 'react'
import {createRoot} from 'react-dom/client'
import {ConsoleShell} from '@candidate/ConsoleShell'
function FixtureControls() {
  const [result,setResult]=useState('No fixture command sent.')
  async function request(path:string,post=false) {
    try {const r=await fetch(path,post?{method:'POST'}:undefined);setResult(JSON.stringify({status:r.status,body:await r.json()},null,2))}
    catch {setResult('Fixture command response unavailable.')}
  }
  return <section aria-label="Fictional test controls" style={{padding:24,borderTop:'1px solid #999'}}>
    <h2>Fictional test controls</h2><p>Root test harness outside the product. No provider or real campus is connected.</p>
    <label>Outside focus control <input aria-label="Outside focus control"/></label>
    <button onClick={()=>request('/fixture/fail-read',true)}>Fixture: fail next holds read</button>{' '}
    <button onClick={()=>request('/fixture/drop-next-result',true)}>Fixture: lose next discharge result</button>{' '}
    <button onClick={()=>request('/fixture/resolve-other-task',true)}>Fixture: resolve other task</button>{' '}
    <button onClick={()=>request('/fixture/change-queued-membership',true)}>Fixture: change queued membership</button>{' '}
    <button onClick={()=>request('/fixture/remove-negative-on-read',true)}>Fixture: remove negative on next read</button>{' '}
    <button onClick={()=>request('/fixture/defer-preparation/409',true)}>Fixture: defer refusal preparation</button>{' '}
    <button onClick={()=>request('/fixture/defer-preparation/malformed200',true)}>Fixture: defer malformed preparation</button>{' '}
    <button onClick={()=>request('/fixture/release-preparation',true)}>Fixture: release old preparation</button>{' '}
    <button onClick={()=>request('/fixture/evidence')}>Read actual fixture evidence</button>{' '}
    <button onClick={()=>request('/api/console/session/logout',true)}>Fixture: expire session</button>
    <pre aria-label="Fixture evidence" style={{whiteSpace:'pre-wrap',overflowWrap:'anywhere'}}>{result}</pre>
  </section>
}
createRoot(document.getElementById('root')!).render(<><ConsoleShell/><FixtureControls/></>)
