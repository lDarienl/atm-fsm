"""Servicios públicos disponibles para pago"""

SERVICES = {
    "1": {
        "id": "1",
        "name": "Agua",
        "account_number": "SERV-AGUA-001",
        "description": "Servicio de Agua"
    },
    "2": {
        "id": "2",
        "name": "Luz",
        "account_number": "SERV-LUZ-001",
        "description": "Servicio de Luz"
    },
    "3": {
        "id": "3",
        "name": "Gas",
        "account_number": "SERV-GAS-001",
        "description": "Servicio de Gas"
    }
}

def get_service(service_id: str):
    """Obtiene información de un servicio por su ID"""
    return SERVICES.get(service_id)

def list_services():
    """Lista todos los servicios disponibles"""
    return list(SERVICES.values())

