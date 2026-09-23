import {describe,expect,it} from 'vitest'
import {isActionRefusal} from './actionResponse'
const valid={loc:['body','items',0,'reason'],msg:'Field required',type:'missing'}
describe('finite application refusal envelopes',()=>{
  it.each([401,403,404,409,422])('admits a visible declared application %s refusal',status=>expect(isActionRefusal(status,{detail:'The reviewed state changed.'})).toBe(true))
  it('admits actual 422 issues and optional Pydantic metadata without rendering or changing it',()=>{
    const body={detail:[valid,{loc:['body','reason'],msg:'Value error, visible reason required',type:'value_error',input:'',ctx:{error:{}},url:'https://errors.pydantic.dev/2/v/value_error'}]}
    const before=JSON.stringify(body);expect(isActionRefusal(422,body)).toBe(true);expect(JSON.stringify(body)).toBe(before)
  })
  it.each([200,400,401,403,404,409,418,500])('never accepts validation arrays at %s',status=>expect(isActionRefusal(status,{detail:[valid]})).toBe(false))
  it.each([null,{},[],{detail:null},{detail:[]},{detail:[{}]},{detail:[null]},{detail:['error']},{detail:[valid,{}]},{detail:''},{detail:' \u200b\u200d '}])('keeps malformed or invisible body %j unknown',body=>expect(isActionRefusal(422,body)).toBe(false))
  it.each([{loc:[]},{loc:['']},{loc:[' \u200b']},{loc:[-1]},{loc:[0.5]},{loc:[true]},{loc:[{}]},{loc:'body'},{msg:''},{msg:[]},{type:'\u200b'},{type:null}])('rejects malformed issue fields %j',change=>expect(isActionRefusal(422,{detail:[{...valid,...change}]})).toBe(false))
  it.each([200,400,418,500])('does not turn visible text at %s into a declared refusal',status=>expect(isActionRefusal(status,{detail:'Not a known application refusal.'})).toBe(false))
})
