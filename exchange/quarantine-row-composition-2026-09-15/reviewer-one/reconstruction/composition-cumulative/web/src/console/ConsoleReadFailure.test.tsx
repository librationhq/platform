import {cleanup, render} from '@testing-library/react'
import {afterEach, expect, it, vi} from 'vitest'
import {Dispatch} from './Dispatch'
import {Escalations} from './Escalations'
import {Quarantine} from './Quarantine'

const SEAT={operator_id:'aaaaaaaa-0000-4000-8000-000000000001',tenant_id:'bbbbbbbb-0000-4000-8000-000000000001',handle:'dean-rivera',display_name:'Dean Rivera',seat:'Example Campus · Dean Rivera'}
afterEach(()=>{cleanup();vi.restoreAllMocks()})
const cases=[
  ['dispatch',Dispatch,{pages:[],assignments:[]}],
  ['escalations',Escalations,{escalations:[]}],
  ['quarantine',Quarantine,{quarantined:[]}],
] as const

for(const [name,View,empty] of cases){
  for(const kind of ['malformed','undecodable'] as const){
    it(`${name} rejects ${kind} evidence without absence or decoder-body claims`,async()=>{
      const fetch=vi.spyOn(globalThis,'fetch').mockResolvedValue(new Response(
        kind==='malformed'?JSON.stringify({data:'PRIVATE-RESPONSE-BODY'}):'PRIVATE-RESPONSE-BODY { not json',
        {status:200,headers:{'Content-Type':'application/json'}},
      ))
      const ui=render(<View seat={SEAT}/>)
      expect((await ui.findByRole('status')).textContent).toContain('the response could not be verified')
      expect(ui.container.textContent).not.toContain('no record')
      expect(ui.container.textContent).not.toContain('PRIVATE-')
      expect(ui.container.textContent).not.toMatch(/Nothing waits|No one is unreached|destroyed nothing/)
      // Quarantine now offers an explicit guarded reread, never an action.
      expect(ui.queryAllByRole('button').map(button=>button.textContent))
        .toEqual(name==='quarantine'?['Reload quarantine']:[])
      expect(fetch).toHaveBeenCalledTimes(1)
      expect(fetch.mock.calls[0][1]?.method??'GET').toBe('GET')
    })
  }
  it(`${name} keeps a valid empty list distinct from failed validation`,async()=>{
    vi.spyOn(globalThis,'fetch').mockResolvedValue(new Response(JSON.stringify(empty),{status:200}))
    const ui=render(<View seat={SEAT}/>)
    await ui.findByText(/Nothing waits|No one is unreached|destroyed nothing/)
    expect(ui.queryByRole('status')).toBeNull()
    expect(ui.container.textContent).not.toContain('could not be verified')
  })
}
