import {useState} from 'react'
import {createRoot} from 'react-dom/client'
import {ConsoleShell} from '@candidate/ConsoleShell'
function Witness(){
 const [mounted,setMounted]=useState(true),[result,setResult]=useState('No fixture command sent.')
 async function logout(){const r=await fetch('/api/console/session/logout',{method:'POST'});setResult(JSON.stringify({status:r.status,body:await r.json()}))}
 return <>{mounted&&<ConsoleShell/>}<section aria-label="Fictional test controls" style={{padding:24,borderTop:'1px solid #999'}}>
 <h2>Fictional test controls</h2><p>Root test harness outside the product. No provider or real campus is connected.</p>
 <label>Outside focus control <input aria-label="Outside focus control"/></label>
 <button onClick={logout}>Fixture: clear browser session</button>
 <button onClick={()=>setMounted(v=>!v)}>Fixture: {mounted?'unmount':'mount'} console</button>
 <pre aria-label="Fixture evidence">{result}</pre></section></>
}
createRoot(document.getElementById('root')!).render(<Witness/>)
