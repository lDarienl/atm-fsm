from typing import Optional
from app.domain.models import Account
from app.domain.states.base import ATMState
from app.domain.states.no_card import NoCardState
from app.infrastructure.account_repository import AccountRepository

class ATMContext:
    def __init__(self, account_repo: AccountRepository):
        self.state: ATMState = NoCardState()
        self.action: str = "INIT"
        self.current_account: Optional[Account] = None
        self.current_operation: Optional[str] = None
        self.selected_service: Optional[dict] = None  # Para pago de servicios
        self.account_repo = account_repo

    def set_state(self, new_state: ATMState, action: str):
        self.state = new_state
        self.action = action

    def insert_card(self, card_number: str):
        return self.state.insert_card(self, card_number)

    def enter_pin(self, pin: str):
        return self.state.enter_pin(self, pin)

    def select_operation(self, operation: str):
        return self.state.select_operation(self, operation)

    def perform_operation(self, data: dict):
        return self.state.perform_operation(self, data)

    def cancel(self):
        return self.state.cancel(self)
