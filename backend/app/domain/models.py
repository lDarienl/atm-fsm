from dataclasses import dataclass, field
from datetime import datetime
from typing import List

@dataclass
class Transaction:
    """Representa una transacción en la cuenta"""
    transaction_type: str  # "WITHDRAW", "DEPOSIT", "PAY_SERVICE", "CHANGE_PIN", etc.
    amount: int
    timestamp: str
    description: str
    service_id: str | None = None  # Para pagos de servicios (agua, luz, gas)
    service_account: str | None = None  # Número de cuenta del servicio

@dataclass
class Account:
    card_number: str  # Número de tarjeta (ej: "1234-5678")
    account_number: str  # Número de cuenta (ej: "ACC-001234")
    pin: str
    balance: int
    blocked: bool = False
    failed_attempts: int = 0
    transactions: List[Transaction] = field(default_factory=list)  # Historial de transacciones

    def add_transaction(self, transaction_type: str, amount: int, description: str, 
                       service_id: str | None = None, service_account: str | None = None):
        """Agrega una transacción al historial"""
        transaction = Transaction(
            transaction_type=transaction_type,
            amount=amount,
            timestamp=datetime.now().isoformat(),
            description=description,
            service_id=service_id,
            service_account=service_account
        )
        self.transactions.append(transaction)
        # Mantener solo los últimos 20 movimientos
        if len(self.transactions) > 20:
            self.transactions = self.transactions[-20:]

    def withdraw(self, amount: int, description: str = "Retiro"):
        if amount <= 0:
            raise ValueError("El monto debe ser mayor a cero")
        if amount > self.balance:
            raise ValueError("Fondos insuficientes")
        self.balance -= amount
        self.add_transaction("WITHDRAW", amount, description)

    def deposit(self, amount: int, description: str = "Consignación"):
        if amount <= 0:
            raise ValueError("El monto debe ser mayor a cero")
        self.balance += amount
        self.add_transaction("DEPOSIT", amount, description)

    def pay_service(self, amount: int, service_id: str, service_account: str, service_name: str):
        """Paga un servicio público"""
        self.withdraw(amount, f"Pago de servicio: {service_name}")
        # Actualizar la última transacción para incluir info del servicio
        if self.transactions:
            self.transactions[-1].service_id = service_id
            self.transactions[-1].service_account = service_account

    def change_pin(self, old_pin: str, new_pin: str):
        """Cambia el PIN de la cuenta"""
        if self.pin != old_pin:
            raise ValueError("PIN actual incorrecto")
        if len(new_pin) != 4 or not new_pin.isdigit():
            raise ValueError("El nuevo PIN debe tener 4 dígitos numéricos")
        self.pin = new_pin
        self.failed_attempts = 0  # Resetear intentos fallidos al cambiar PIN
    
    def check_pin(self, pin: str):
        if pin == self.pin:
            return True
        else:
            return False
        
    def check_balance(self):
        return self.balance