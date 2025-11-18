from app.domain.states.base import ATMState

class NoCardState(ATMState):
    name = "NO_CARD"

    def insert_card(self, context, card_number: str):
        account = context.account_repo.get_by_number(card_number)
        if not account:
            return self._response(context, "Cuenta no encontrada.")
        if account.blocked:
            context.current_account = account
            from app.domain.states.blocked import BlockedAccountState
            context.set_state(BlockedAccountState(), "INSERT_CARD")
            return self._response(context, "La cuenta está bloqueada.")

        context.current_account = account
        from app.domain.states.card_inserted import CardInsertedState
        context.set_state(CardInsertedState(), "INSERT_CARD")
        return self._response(context, "Tarjeta insertada, ingrese PIN.")
