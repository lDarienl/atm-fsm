from app.domain.states.base import ATMState

class BlockedAccountState(ATMState):
    name = "ACCOUNT_BLOCKED"

    def insert_card(self, context, card_number: str):
        # Siempre mostrar que está bloqueada
        return self._response(context, "La cuenta está bloqueada, contacte a su banco.")
