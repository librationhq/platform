"""Authenticated closed Holds command transport; no body-only fallback."""
from fastapi import APIRouter,Depends,Request
from fastapi.responses import JSONResponse
from packages.spine.api.console_api import _conn
from packages.spine.api.session import require_operator,WitnessedOperator
from packages.spine.api import report_surface,holds_surface,session
from packages.spine.triage import holds_admission
from packages.spine.triage import commands as tc
from packages.spine.triage.holds_commands import OwnedHoldsService,parse_request
from packages.spine.triage.holds_commands import OwnedReservationHoldsService
from packages.spine.triage.holds_reservations import RESERVED_ROUTES,parse_reserved_request

router=APIRouter(prefix='/api/console/holds-command')
HEADERS={'Cache-Control':'no-store','Referrer-Policy':'no-referrer'}
ERRORS={401:('AUTH_REQUIRED','Sign in required.'),404:('COMMAND_UNAVAILABLE','Command unavailable.'),
 'mismatch':('BINDING_MISMATCH','Command does not match its prepared intent.'),
 'not-final':('COMMAND_NOT_FINAL','Command result is not final.'),
 422:('INVALID_COMMAND_INPUT','Invalid command input.'),
 503:('COMMAND_OUTCOME_UNKNOWN','Command outcome unavailable. Recover before deciding again.')}

def error(status,kind=None):
    code,detail=ERRORS[kind if kind is not None else status]
    return JSONResponse(status_code=status,content={'code':code,'detail':detail},headers=HEADERS)

async def _perform(route,request,operator):
    if request.query_params:return error(422)
    try:
        data=bytearray()
        async for chunk in request.stream():
            if len(data)+len(chunk)>16384:raise tc.InvalidInput()
            data.extend(chunk)
        if route in RESERVED_ROUTES:body=parse_reserved_request(route,bytes(data))
        else:body=parse_request(route,bytes(data))
    except Exception:return error(422)
    service=getattr(request.app.state,'holds_command_service',None)
    # F1 (founder, 2026-10-25): not-started states read the seated 404, not the 503.
    # ponytail: reuses "Command unavailable."; a dedicated sentence is the founder's to seat later.
    if isinstance(service,OwnedHoldsService) and service.family=='holds':
        if route not in tc.ROUTES:return error(404)
    elif type(service) is OwnedReservationHoldsService and service.family=='holds':
        # Function scope, as the service itself reads it: one owned route set, no module import.
        from packages.spine.triage.command_admission_installation import _HOLDS_REQUEST_OPERATIONS
        if route not in _HOLDS_REQUEST_OPERATIONS:return error(404)
    else:return error(404)
    try:
        # getlist, then tuple: absence/empty/duplicate/mixed remain distinct.
        # Selection never verifies outside the command owner's transaction.
        context=holds_admission.select_transport_context(
            fictional_headers=tuple(request.headers.getlist(report_surface.HEADER)),
            operator_headers=tuple(request.headers.getlist(holds_surface.HEADER)),
            cookie=request.cookies.get(session.SESSION_COOKIE),operator_id=operator.operator_id)
    except holds_admission.AdmissionUnavailable:return error(404)
    except Exception:return error(503)
    try:
        from starlette.concurrency import run_in_threadpool
        def transact():
            with _conn() as conn:
                return service.handle(conn,tenant_id=operator.tenant_id,operator_id=operator.operator_id,
                    route=route,body=body,scope_context=context)
        result=await run_in_threadpool(transact)
        return JSONResponse(status_code=200,content=result,headers=HEADERS)
    except tc.CommandUnavailable:return error(404)
    except tc.BindingMismatch:return error(409,'mismatch')
    except tc.CommandNotFinal:return error(409,'not-final')
    except tc.InvalidInput:return error(422)
    except tc.ServiceUnavailable as failure:
        # Only the RAW readiness refusal is not-started; a wrapped failure is a fresh
        # ServiceUnavailable carrying cleanup evidence and stays the 503.
        from packages.spine.triage.command_admission_postgres import UnsupportedReadyCatalog
        return error(404 if type(failure) is UnsupportedReadyCatalog else 503)
    except Exception:return error(503)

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
@router.post('/reserve')
async def reserve(request:Request,operator:WitnessedOperator=Depends(require_operator)):
    return await _perform('reserve',request,operator)
@router.post('/prepare-reserved')
async def prepare_reserved(request:Request,operator:WitnessedOperator=Depends(require_operator)):
    return await _perform('prepare-reserved',request,operator)
@router.post('/close-reserved')
async def close_reserved(request:Request,operator:WitnessedOperator=Depends(require_operator)):
    return await _perform('close-reserved',request,operator)

ENDPOINTS=(prepare,execute,recover,discover,cancel,acknowledge,reserve,prepare_reserved,close_reserved)
PATHS=frozenset('/api/console/holds-command/'+route for route in tc.ROUTES+RESERVED_ROUTES)
