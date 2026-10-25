"""Six authenticated POST routes with explicit fictional process ownership.

The global API lifespan opens declared existing stores and supplies an owned
CommandService. Each sync handler holds its ownership through transaction exit;
HTTP cancellation cannot close its handles. No startup genesis/repair/restore,
real custody or whole-HTTP timing guarantee is supplied by this composition.
"""
from fastapi import APIRouter,Depends,Request
from fastapi.responses import JSONResponse
from packages.spine.api.console_api import _conn
from packages.spine.api.session import require_operator,WitnessedOperator
from packages.spine.triage import commands
from packages.spine.api import report_surface, session

router=APIRouter(prefix='/api/console/triage-command')
_HEADERS={'Cache-Control':'no-store','Referrer-Policy':'no-referrer'}


def _reply(status,value):return JSONResponse(status_code=status,content=value,headers=_HEADERS)


async def _perform(route,request,operator):
    if request.query_params:return _reply(422,{'detail':'Invalid command input.'})
    try:
        # Bound accumulation while streaming, rather than await body() first.
        data=bytearray()
        async for chunk in request.stream():
            if len(data)+len(chunk)>commands.SETTINGS['TC-BODY'][1]:raise commands.InvalidInput()
            data.extend(chunk)
        body=commands.parse_request(route,bytes(data))
    except Exception:return _reply(422,{'detail':'Invalid command input.'})
    service=getattr(request.app.state,'triage_command_service',None)
    if not isinstance(service,commands.CommandService) or service.family!="triage":
        return _reply(503,{'detail':str(commands.ServiceUnavailable())})
    try:
        # Sync DB work is dispatched through the same framework threadpool as
        # other synchronous routes, rather than blocking the async loop.
        from starlette.concurrency import run_in_threadpool
        def transact():
            with _conn() as conn:
                return service.handle(conn,tenant_id=operator.tenant_id,
                    operator_id=operator.operator_id,route=route,body=body,
                    scope_context=report_surface.ScopeContext(
                        request.headers.get(report_surface.HEADER),
                        request.cookies.get(session.SESSION_COOKIE), operator.operator_id))
        result=await run_in_threadpool(transact)
        return _reply(200,result)
    except commands.CommandUnavailable:return _reply(404,{'detail':'Command unavailable.'})
    except commands.BindingMismatch:return _reply(409,{'detail':'Command does not match its prepared intent.'})
    except commands.CommandNotFinal:return _reply(409,{'detail':'Command result is not final.'})
    except Exception:return _reply(503,{'detail':'Command outcome unavailable. Recover before deciding again.'})


# The dependency keeps the existing flat 401. Application middleware below adds
# no-store/no-referrer even when dependency/validation fails before a handler.
@router.post('/prepare')
async def prepare(request:Request,operator:WitnessedOperator=Depends(require_operator)):
    return await _perform('prepare',request,operator)
@router.post('/execute')
async def execute(request:Request,operator:WitnessedOperator=Depends(require_operator)):
    return await _perform('execute',request,operator)
@router.post('/recover')
async def recover(request:Request,operator:WitnessedOperator=Depends(require_operator)):
    return await _perform('recover',request,operator)
@router.post('/discover')
async def discover(request:Request,operator:WitnessedOperator=Depends(require_operator)):
    return await _perform('discover',request,operator)
@router.post('/cancel')
async def cancel(request:Request,operator:WitnessedOperator=Depends(require_operator)):
    return await _perform('cancel',request,operator)
@router.post('/acknowledge')
async def acknowledge(request:Request,operator:WitnessedOperator=Depends(require_operator)):
    return await _perform('acknowledge',request,operator)

ENDPOINTS=(prepare,execute,recover,discover,cancel,acknowledge)
PATHS=frozenset('/api/console/triage-command/'+name for name in commands.ROUTES)
