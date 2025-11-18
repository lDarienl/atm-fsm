from pydantic import BaseModel

class StartSessionRequest(BaseModel):
    cardNumber: str

class SessionIdRequest(BaseModel):
    sessionId: str

class PinRequest(SessionIdRequest):
    pin: str

class OperationRequest(SessionIdRequest):
    operation: str

class PerformOperationRequest(SessionIdRequest):
    amount: int | None = None
    oldPin: str | None = None  # Para cambio de PIN
    newPin: str | None = None  # Para cambio de PIN
    serviceId: str | None = None  # Para pago de servicios (1=Agua, 2=Luz, 3=Gas)

class CreateAccountRequest(BaseModel):
    pin: str
    initialBalance: int = 0
