import uuid
from typing import Dict
from app.domain.atm_context import ATMContext
from app.infrastructure.account_repository import AccountRepository

class SessionManager:
    def __init__(self, account_repo: AccountRepository):
        self.sessions: Dict[str, ATMContext] = {}
        self.account_repo = account_repo

    def create_session(self) -> str:
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = ATMContext(self.account_repo)
        return session_id

    def get_session(self, session_id: str) -> ATMContext:
        return self.sessions[session_id]
