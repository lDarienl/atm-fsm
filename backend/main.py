from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.atm_routes import router as atm_router

app = FastAPI(title="ATM FSM")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # para el parcial vale con permitir todo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(atm_router)

@app.get("/")
def root():
    return {"message": "ATM FSM backend activo"}
