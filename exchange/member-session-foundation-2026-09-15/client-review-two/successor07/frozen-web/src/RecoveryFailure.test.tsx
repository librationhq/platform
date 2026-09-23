import { expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'
it('keeps repeated failed logout explicit and recoverable without restoring a draft or declaring anonymity', async () => {
  const tenant='10000000-0000-4000-8000-000000000001'
  const member={tenant_id:tenant,member_id:'20000000-0000-4000-8000-000000000001',
    session_id:'30000000-0000-4000-8000-000000000001',display_name:'Fictional Member'}
  let logoutAttempts=0
  const response=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status})
  const transport=vi.fn<typeof fetch>().mockImplementation(async(url)=>{
    if(url==='/api/member/session/logout'){
      logoutAttempts++
      return logoutAttempts<3?response({},503):response({logged_out:true})
    }
    if(url==='/api/member/session/context')return response({tenant_id:tenant,member:logoutAttempts>=3?null:member})
    throw new Error('Unexpected fictional request')
  })
  const owner=createMemberReporting(transport)
  render(<MemberReport owner={owner}/>)
  try{
    await screen.findByText('Signed in as Fictional Member.')
    const old=owner.getSnapshot().submission!
    fireEvent.change(screen.getByLabelText('What is happening, and where?'),{target:{value:'Fictional private draft'}})
    for(let attempt=1;attempt<=2;attempt++){
      fireEvent.click(screen.getByRole('button',{name:'Sign out'}))
      await screen.findByText('Sign-out was not confirmed. Check your session before continuing.')
      expect(logoutAttempts).toBe(attempt)
      expect(screen.queryByLabelText('What is happening, and where?')).toBeNull()
      expect(screen.queryByText('Reporting without a verified member session.')).toBeNull()
      expect(old.getSnapshot()).toMatchObject({text:'',receipt:null,request:null})
      expect(screen.getByRole('button',{name:'Sign out'})).toBeTruthy()
    }
    expect(transport.mock.calls.filter(([url])=>url==='/api/member/session/context')).toHaveLength(1)
    fireEvent.click(screen.getByRole('button',{name:'Sign out'}))
    await screen.findByText('Reporting without a verified member session.')
    expect(transport.mock.calls.filter(([url])=>url==='/api/member/session/context')).toHaveLength(2)
    expect(owner.getSnapshot().submission).not.toBe(old)
  }finally{owner.dispose();cleanup()}
})
