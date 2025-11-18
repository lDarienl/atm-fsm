from fastapi import APIRouter, HTTPException
from app.infrastructure.account_repository import AccountRepository
from app.infrastructure.session_manager import SessionManager
from app.schemas.atm_schemas import (
    StartSessionRequest,
    PinRequest,
    OperationRequest,
    PerformOperationRequest,
    SessionIdRequest,
    CreateAccountRequest,
)

router = APIRouter(prefix="/atm", tags=["ATM"])

account_repo = AccountRepository()
session_manager = SessionManager(account_repo)

def get_context_or_404(session_id: str):
    """Helper para obtener contexto o lanzar 404"""
    try:
        return session_manager.get_session(session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")

@router.post("/session/start")
def start_session(body: StartSessionRequest):
    """Inicia una nueva sesión e inserta la tarjeta"""
    session_id = session_manager.create_session()
    context = session_manager.get_session(session_id)
    resp = context.insert_card(body.cardNumber)
    return {"sessionId": session_id, **resp}

@router.post("/session/pin")
def send_pin(body: PinRequest):
    """Ingresa el PIN de la tarjeta"""
    context = get_context_or_404(body.sessionId)
    resp = context.enter_pin(body.pin)
    return {"sessionId": body.sessionId, **resp}

@router.post("/session/operation")
def select_operation(body: OperationRequest):
    """Selecciona una operación a realizar"""
    context = get_context_or_404(body.sessionId)
    resp = context.select_operation(body.operation)
    return {"sessionId": body.sessionId, **resp}

@router.post("/session/operation/execute")
def execute_operation(body: PerformOperationRequest):
    """Ejecuta la operación seleccionada"""
    context = get_context_or_404(body.sessionId)
    resp = context.perform_operation({
        "amount": body.amount,
        "oldPin": body.oldPin,
        "newPin": body.newPin,
        "serviceId": body.serviceId
    })
    return {"sessionId": body.sessionId, **resp}

@router.post("/session/cancel")
def cancel_operation(body: SessionIdRequest):
    """Cancela la operación actual y vuelve al estado inicial"""
    context = get_context_or_404(body.sessionId)
    resp = context.cancel()
    return {"sessionId": body.sessionId, **resp}

@router.get("/session/{session_id}/status")
def get_session_status(session_id: str):
    """Obtiene el estado actual de la sesión"""
    context = get_context_or_404(session_id)
    return {
        "sessionId": session_id,
        "state": context.state.name,
        "action": context.action,
        "accountNumber": context.current_account.account_number if context.current_account else None,
        "cardNumber": context.current_account.card_number if context.current_account else None,
        "currentOperation": context.current_operation,
    }

@router.post("/session/end")
def end_session(body: SessionIdRequest):
    """Finaliza la sesión y retira la tarjeta"""
    context = get_context_or_404(body.sessionId)
    resp = context.cancel()  # Cancelar también finaliza la sesión
    # Opcional: eliminar la sesión del manager
    # session_manager.sessions.pop(body.sessionId, None)
    return {"sessionId": body.sessionId, **resp, "message": "Sesión finalizada. Retire su tarjeta."}

@router.post("/account/create")
def create_account(body: CreateAccountRequest):
    """Crea una nueva cuenta con números generados automáticamente"""
    if len(body.pin) != 4 or not body.pin.isdigit():
        raise HTTPException(status_code=400, detail="El PIN debe tener 4 dígitos numéricos")
    
    if body.initialBalance < 0:
        raise HTTPException(status_code=400, detail="El saldo inicial no puede ser negativo")
    
    account = account_repo.create_account(body.pin, body.initialBalance)
    return {
        "message": "Cuenta creada exitosamente",
        "cardNumber": account.card_number,
        "accountNumber": account.account_number,
        "balance": account.balance
    }
