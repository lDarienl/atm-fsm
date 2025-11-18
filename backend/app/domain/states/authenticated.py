from app.domain.states.base import ATMState

class AuthenticatedState(ATMState):
    name = "AUTHENTICATED"

    def select_operation(self, context, operation: str):
        # Operaciones disponibles:
        # - BALANCE: Consulta de saldo
        # - WITHDRAW: Retiro
        # - DEPOSIT: Consignación
        # - PAY_SERVICE: Pago de servicios
        # - GET_TRANSACTIONS: Consulta de últimos movimientos
        # - CHANGE_PIN: Cambio de PIN
        # - BLOCK_CARD: Bloqueo de tarjeta (por robo)
        # - BLOCK_ACCOUNT: Bloqueo de cuenta
        valid_ops = {
            "BALANCE", "WITHDRAW", "DEPOSIT", "PAY_SERVICE", 
            "GET_TRANSACTIONS", "CHANGE_PIN", "BLOCK_CARD", "BLOCK_ACCOUNT"
        }
        if operation not in valid_ops:
            return self._response(context, "Operación no válida.")

        context.current_operation = operation
        from app.domain.states.processing import ProcessingState
        context.set_state(ProcessingState(), f"SELECT_{operation}")
        return self._response(context, f"Operación {operation} seleccionada.")
