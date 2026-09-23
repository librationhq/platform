import {useState} from 'react'
import {createRoot} from 'react-dom/client'
import {ConsoleShell} from '@candidate/ConsoleShell'

function FixtureControls() {
  const [result, setResult] = useState('No fixture command sent.')
  async function request(path: string, body?: object) {
    try {
      const response = await fetch(path, body ? {method: 'POST',
        headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)} : undefined)
      setResult(JSON.stringify({status: response.status, body: await response.json()}, null, 2))
    } catch { setResult('Fixture command response unavailable.') }
  }
  return <section aria-label="Fictional test controls" style={{padding: 24, borderTop: '1px solid #999'}}>
    <h2>Fictional test controls</h2>
    <p>Root test harness, outside the product. No provider or real campus is connected.</p>
    <button onClick={() => request('/fixture/fail-posture', {})}>Fixture: fail next posture read</button>{' '}
    <button onClick={() => request('/fixture/evidence')}>Read actual fixture evidence</button>{' '}
    <button onClick={() => request('/fixture/global-state', {frozen: false})}>Fixture: lift global stop</button>{' '}
    <button onClick={() => request('/fixture/global-state', {frozen: true})}>Fixture: set global stop</button>{' '}
    <button onClick={() => request('/api/console/session/logout', {})}>Fixture: expire session</button>
    <pre aria-label="Fixture evidence" style={{whiteSpace: 'pre-wrap', overflowWrap: 'anywhere'}}>{result}</pre>
  </section>
}
createRoot(document.getElementById('root')!).render(<><ConsoleShell/><FixtureControls/></>)
