from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from app.domain.atm_context import ATMContext

class ATMState(ABC):
    name: str = "BASE"

    def _response(self, context: "ATMContext", message: str, extra: Optional[Dict[str, Any]] = None):
        data = {
            "state": context.state.name,  # Usar el estado actual del contexto, no self.name
            "action": context.action,
            "accountNumber": context.current_account.account_number if context.current_account else None,
            "cardNumber": context.current_account.card_number if context.current_account else None,
            "message": message,
        }
        if extra:
            data.update(extra)
        return data

    # Métodos que puede intentar llamar el front
    def insert_card(self, context: "ATMContext", card_number: str):
        raise NotImplementedError("Acción no permitida en este estado")

    def enter_pin(self, context: "ATMContext", pin: str):
        raise NotImplementedError("Acción no permitida en este estado")

    def select_operation(self, context: "ATMContext", operation: str):
        raise NotImplementedError("Acción no permitida en este estado")

    def perform_operation(self, context: "ATMContext", data: Dict[str, Any]):
        raise NotImplementedError("Acción no permitida en este estado")

    def cancel(self, context: "ATMContext"):
        # Por defecto: volver a NO_CARD
        from app.domain.states.no_card import NoCardState
        context.current_account = None
        context.set_state(NoCardState(), "CANCEL")
        return self._response(context, "Operación cancelada, retire su tarjeta.")
