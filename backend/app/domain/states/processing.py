from app.domain.states.base import ATMState
from app.domain.services import get_service, list_services

class ProcessingState(ATMState):
    name = "PROCESSING_TRANSACTION"

    def perform_operation(self, context, data: dict):
        account = context.current_account
        if not account:
            from app.domain.states.no_card import NoCardState
            context.set_state(NoCardState(), "ERROR")
            return self._response(context, "No hay cuenta activa.")

        op = getattr(context, "current_operation", None)
        if not op:
            return self._response(context, "No hay operación seleccionada.")

        try:
            if op == "BALANCE":
                message = "Consulta de saldo exitosa."
            elif op == "GET_TRANSACTIONS":
                # Retornar últimos movimientos
                transactions = account.transactions[-10:] if account.transactions else []
                transactions_data = [
                    {
                        "type": t.transaction_type,
                        "amount": t.amount,
                        "timestamp": t.timestamp,
                        "description": t.description,
                        "serviceId": t.service_id,
                        "serviceAccount": t.service_account
                    }
                    for t in transactions
                ]
                message = f"Últimos {len(transactions_data)} movimientos."
                from app.domain.states.authenticated import AuthenticatedState
                context.set_state(AuthenticatedState(), "END_OPERATION")
                return self._response(
                    context,
                    message,
                    extra={
                        "balance": account.balance,
                        "transactions": transactions_data,
                        "totalTransactions": len(account.transactions)
                    }
                )
            elif op == "BLOCK_ACCOUNT":
                account.blocked = True
                account.add_transaction("BLOCK_ACCOUNT", 0, "Cuenta bloqueada")
                message = "Cuenta bloqueada."
            elif op == "BLOCK_CARD":
                account.blocked = True
                account.add_transaction("BLOCK_CARD", 0, "Tarjeta bloqueada por seguridad")
                message = "Tarjeta bloqueada por seguridad."
            elif op == "CHANGE_PIN":
                old_pin = data.get("oldPin")
                new_pin = data.get("newPin")
                if not old_pin or not new_pin:
                    return self._response(context, "Se requiere PIN actual y nuevo PIN.")
                account.change_pin(old_pin, new_pin)
                account.add_transaction("CHANGE_PIN", 0, "Cambio de PIN")
                message = "PIN cambiado exitosamente."
            elif op == "PAY_SERVICE":
                # Para pago de servicios, primero se debe seleccionar el servicio
                service_id = data.get("serviceId")
                if not service_id:
                    # Si no hay servicio seleccionado, retornar lista de servicios
                    services = list_services()
                    from app.domain.states.authenticated import AuthenticatedState
                    context.set_state(AuthenticatedState(), "SELECT_SERVICE")
                    return self._response(
                        context,
                        "Seleccione el servicio a pagar:",
                        extra={
                            "services": services,
                            "requiresServiceSelection": True
                        }
                    )
                
                # Validar servicio
                service = get_service(service_id)
                if not service:
                    return self._response(context, "Servicio no válido.")
                
                # Verificar monto
                amount = data.get("amount")
                if amount is None:
                    return self._response(context, "Ingrese el monto a pagar.")
                
                amount = int(amount)
                if amount <= 0:
                    return self._response(context, "El monto debe ser mayor a cero.")
                
                # Realizar pago
                account.pay_service(
                    amount, 
                    service_id, 
                    service["account_number"], 
                    service["name"]
                )
                message = f"Pago de {service['name']} exitoso. Cuenta: {service['account_number']}"
            else:
                # Operaciones que requieren monto
                amount = data.get("amount")
                if amount is None:
                    return self._response(context, "Monto requerido para esta operación.")
                
                amount = int(amount)
                if amount <= 0:
                    return self._response(context, "El monto debe ser mayor a cero.")
                
                if op == "WITHDRAW":
                    account.withdraw(amount, "Retiro de cajero")
                    message = "Retiro exitoso."
                elif op == "DEPOSIT":
                    account.deposit(amount, "Consignación")
                    message = "Consignación exitosa."
                else:
                    return self._response(context, "Operación desconocida.")

            context.account_repo.update(account)
        except ValueError as e:
            message = str(e)

        from app.domain.states.authenticated import AuthenticatedState
        context.set_state(AuthenticatedState(), "END_OPERATION")
        return self._response(
            context,
            message,
            extra={"balance": account.balance}
        )
