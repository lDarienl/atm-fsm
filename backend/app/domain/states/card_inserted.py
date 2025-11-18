from app.domain.states.base import ATMState

class CardInsertedState(ATMState):
    name = "CARD_INSERTED"

    def enter_pin(self, context, pin: str):
        account = context.current_account
        if not account:
            from app.domain.states.no_card import NoCardState
            context.set_state(NoCardState(), "ERROR")
            return self._response(context, "No hay tarjeta activa.")

        if account.pin != pin:
            account.failed_attempts += 1
            if account.failed_attempts >= 3:
                account.blocked = True
                context.account_repo.update(account)
                from app.domain.states.blocked import BlockedAccountState
                context.set_state(BlockedAccountState(), "PIN_FAIL")
                return self._response(context, "Cuenta bloqueada por PIN incorrecto.")
            context.account_repo.update(account)
            return self._response(context, "PIN incorrecto.")

        # PIN correcto
        account.failed_attempts = 0
        context.account_repo.update(account)
        from app.domain.states.authenticated import AuthenticatedState
        context.set_state(AuthenticatedState(), "PIN_OK")
        return self._response(
            context,
            "Autenticación exitosa.",
            extra={"balance": account.balance}
        )
