import json
import random
from pathlib import Path
from typing import Dict, Optional
from app.domain.models import Account

DATA_PATH = Path(__file__).resolve().parents[2] / "app" / "data" / "accounts.json"

class AccountRepository:
    def __init__(self, data_path: Path = DATA_PATH):
        self.data_path = data_path
        self._accounts: Dict[str, Account] = {}  # Clave: card_number
        self._accounts_by_account_number: Dict[str, Account] = {}  # Clave: account_number
        self._load()

    def _load(self):
        if not self.data_path.exists():
            self._accounts = {}
            self._accounts_by_account_number = {}
            return
        with open(self.data_path, "r", encoding="utf-8") as f:
            raw_accounts = json.load(f)
        
        # Compatibilidad con formato antiguo (number -> card_number)
        from app.domain.models import Transaction
        
        for a in raw_accounts:
            if "card_number" not in a:
                a["card_number"] = a.get("number", "")
            if "account_number" not in a:
                a["account_number"] = a.get("number", "")  # Mantener compatibilidad
            
            # Convertir transacciones si existen
            if "transactions" in a and a["transactions"]:
                transactions = []
                for t in a["transactions"]:
                    if isinstance(t, dict):
                        transactions.append(Transaction(**t))
                    else:
                        transactions.append(t)
                a["transactions"] = transactions
            else:
                a["transactions"] = []
            
            account = Account(**a)
            self._accounts[account.card_number] = account
            self._accounts_by_account_number[account.account_number] = account

    def _save(self):
        # Serializar cuentas con transacciones
        data = []
        for acc in self._accounts.values():
            acc_dict = {
                "card_number": acc.card_number,
                "account_number": acc.account_number,
                "pin": acc.pin,
                "balance": acc.balance,
                "blocked": acc.blocked,
                "failed_attempts": acc.failed_attempts,
                "transactions": [
                    {
                        "transaction_type": t.transaction_type,
                        "amount": t.amount,
                        "timestamp": t.timestamp,
                        "description": t.description,
                        "service_id": t.service_id,
                        "service_account": t.service_account
                    }
                    for t in acc.transactions
                ]
            }
            data.append(acc_dict)
        
        with open(self.data_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get_by_card_number(self, card_number: str) -> Optional[Account]:
        """Busca cuenta por número de tarjeta"""
        return self._accounts.get(card_number)
    
    def get_by_account_number(self, account_number: str) -> Optional[Account]:
        """Busca cuenta por número de cuenta"""
        return self._accounts_by_account_number.get(account_number)
    
    def get_by_number(self, number: str) -> Optional[Account]:
        """Busca por número de tarjeta o número de cuenta (compatibilidad)"""
        account = self._accounts.get(number)
        if account:
            return account
        return self._accounts_by_account_number.get(number)

    def _generate_card_number(self) -> str:
        """Genera un número de tarjeta único en formato XXXX-XXXX"""
        while True:
            part1 = f"{random.randint(1000, 9999)}"
            part2 = f"{random.randint(1000, 9999)}"
            card_number = f"{part1}-{part2}"
            if card_number not in self._accounts:
                return card_number
    
    def _generate_account_number(self) -> str:
        """Genera un número de cuenta único en formato ACC-XXXXXX"""
        while True:
            number = f"{random.randint(100000, 999999)}"
            account_number = f"ACC-{number}"
            if account_number not in self._accounts_by_account_number:
                return account_number

    def create_account(self, pin: str, initial_balance: int = 0) -> Account:
        """Crea una nueva cuenta con números generados automáticamente"""
        card_number = self._generate_card_number()
        account_number = self._generate_account_number()
        
        account = Account(
            card_number=card_number,
            account_number=account_number,
            pin=pin,
            balance=initial_balance,
            blocked=False,
            failed_attempts=0
        )
        
        self._accounts[account.card_number] = account
        self._accounts_by_account_number[account.account_number] = account
        self._save()
        return account

    def update(self, account: Account):
        self._accounts[account.card_number] = account
        self._accounts_by_account_number[account.account_number] = account
        self._save()

    def all_accounts(self):
        return list(self._accounts.values())
