# ATM FSM – Cajero Automático con Máquina de Estados Finitos

Este proyecto implementa un **cajero automático (ATM)** como una **Máquina de Estados Finitos (FSM)** usando **FastAPI (Python)** para el backend.  
El sistema permite simular operaciones típicas de un cajero y está pensado para ser consumido por un frontend web.

## 🧩 Funcionalidades principales

- Inicio de sesión con **tarjeta + PIN**.
- Gestión de **sesiones de cajero** mediante `sessionId`.
- Operaciones disponibles:
  - Consulta de saldo (`BALANCE`)
  - Retiro (`WITHDRAW`)
  - Consignación (`DEPOSIT`)
  - Pago de servicios (`PAY_SERVICE`)
  - Consulta de últimos movimientos (`GET_TRANSACTIONS`)
  - Cambio de PIN (`CHANGE_PIN`)
  - Bloqueo de tarjeta (`BLOCK_CARD`)
  - Bloqueo de cuenta (`BLOCK_ACCOUNT`)
- Creación de cuentas:
  - Generación automática de **número de tarjeta** (`card_number`)
  - Generación de **número de cuenta** (`account_number`)
- Persistencia en archivo JSON (`accounts.json`).
- Diseño orientado a objetos y basado en el **State Pattern**.

---

## 🗂️ Estructura del proyecto

```txt
atm-fsm/
  backend/
    main.py                 # Punto de entrada FastAPI
    requirements.txt        # Dependencias Python

    app/
      __init__.py
      api/
        __init__.py
        atm_routes.py       # Definición de endpoints de la API

      domain/
        __init__.py
        models.py           # Account y Transaction
        atm_context.py      # Contexto de la FSM (ATMContext)
        services.py         # Servicios públicos (Agua, Luz, Gas)
        states/
          __init__.py
          base.py           # Clase abstracta ATMState
          no_card.py        # Estado NO_CARD
          card_inserted.py  # Estado CARD_INSERTED
          authenticated.py  # Estado AUTHENTICATED
          processing.py     # Estado PROCESSING_TRANSACTION
          blocked.py        # Estado ACCOUNT_BLOCKED

      infrastructure/
        __init__.py
        account_repository.py  # Gestión de cuentas y accounts.json
        session_manager.py     # Gestión de sesiones (sessionId -> ATMContext)

      schemas/
        __init__.py
        atm_schemas.py      # Modelos Pydantic para requests/responses

      data/
        accounts.json        # Datos de cuentas iniciales
````

---

## ⚙️ Tecnologías usadas

* **Lenguaje:** Python 3.x
* **Framework web:** FastAPI
* **Servidor ASGI:** Uvicorn
* **Validación de datos:** Pydantic
* **Persistencia:** Archivo JSON (`accounts.json`)
* **Patrones de diseño:**

  * **State Pattern** para la FSM del cajero.
  * Separación por capas: `domain`, `infrastructure`, `api`, `schemas`.

---

## 🚀 Cómo ejecutar el backend

1. Ir a la carpeta del backend:

   ```bash
   cd backend
   ```

2. Crear y activar entorno virtual (Windows):

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Instalar dependencias:

   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Levantar el servidor:

   ```bash
   uvicorn main:app --reload --port 8000
   ```

5. Endpoints disponibles:

   * API base: `http://localhost:8000`
   * Documentación automática (Swagger): `http://localhost:8000/docs`

---

## 🔄 Máquina de Estados (FSM)

Estados principales del cajero:

* `NO_CARD` → Estado inicial, sin tarjeta.
* `CARD_INSERTED` → Tarjeta insertada, esperando PIN.
* `AUTHENTICATED` → PIN correcto, menú de operaciones disponible.
* `PROCESSING_TRANSACTION` → Ejecutando operación.
* `ACCOUNT_BLOCKED` → Cuenta/tarjeta bloqueada.

La clase `ATMContext` mantiene:

* `state`: estado actual (`ATMState`)
* `current_account`: cuenta asociada a la tarjeta
* `current_operation`: operación seleccionada
* `selected_service`: servicio seleccionado para pago (si aplica)

El frontend interactúa siempre con la FSM a través de endpoints REST.

---

## 📡 API – Uso básico

Todas las rutas están bajo el prefijo: `/atm`.

### 1. Crear cuenta

**POST** `/atm/account/create`

```json
{
  "pin": "1234",
  "initialBalance": 100000
}
```

→ Devuelve `cardNumber`, `accountNumber` y balance inicial.

---

### 2. Iniciar sesión (insertar tarjeta)

**POST** `/atm/session/start`

```json
{
  "cardNumber": "1234-5678"
}
```

→ Devuelve `sessionId`, `state`, `action`, `accountNumber`, `cardNumber` y mensaje.

---

### 3. Ingresar PIN

**POST** `/atm/session/pin`

```json
{
  "sessionId": "UUID_SESION",
  "pin": "1111"
}
```

→ Si el PIN es correcto, pasa al estado `AUTHENTICATED`.

---

### 4. Seleccionar operación

**POST** `/atm/session/operation`

```json
{
  "sessionId": "UUID_SESION",
  "operation": "WITHDRAW"
}
```

Operaciones válidas:

* `BALANCE`
* `WITHDRAW`
* `DEPOSIT`
* `PAY_SERVICE`
* `GET_TRANSACTIONS`
* `CHANGE_PIN`
* `BLOCK_CARD`
* `BLOCK_ACCOUNT`

---

### 5. Ejecutar operación

**POST** `/atm/session/operation/execute`

El cuerpo depende de la operación seleccionada:

* **BALANCE**

  ```json
  {
    "sessionId": "UUID_SESION"
  }
  ```

* **WITHDRAW / DEPOSIT**

  ```json
  {
    "sessionId": "UUID_SESION",
    "amount": 50000
  }
  ```

* **CHANGE_PIN**

  ```json
  {
    "sessionId": "UUID_SESION",
    "oldPin": "1111",
    "newPin": "4321"
  }
  ```

* **PAY_SERVICE** – flujo en dos pasos:

  1. Sin `serviceId` → lista servicios:

     ```json
     {
       "sessionId": "UUID_SESION"
     }
     ```

  2. Con `serviceId` y `amount`:

     ```json
     {
       "sessionId": "UUID_SESION",
       "serviceId": "2",
       "amount": 30000
     }
     ```

* **GET_TRANSACTIONS**

  ```json
  {
    "sessionId": "UUID_SESION"
  }
  ```

---

### 6. Cancelar y terminar sesión

* **Cancelar operación / volver a estado inicial**

  **POST** `/atm/session/cancel`

  ```json
  {
    "sessionId": "UUID_SESION"
  }
  ```

* **Finalizar sesión (retirar tarjeta)**

  **POST** `/atm/session/end`

  ```json
  {
    "sessionId": "UUID_SESION"
  }
  ```

---

### 7. Consultar estado de la sesión

**GET** `/atm/session/{sessionId}/status`

→ Devuelve:

* `state`
* `action`
* `accountNumber`
* `cardNumber`
* `currentOperation`

Muy útil para depuración y para mostrar el estado de la FSM en el frontend.

---

## 🖥️ Integración con el frontend

El frontend puede ser cualquier SPA o app web (React, Vue, HTML+JS) que:

1. Mantenga en memoria el `sessionId` activo.

2. Llame a la API en este orden:

   1. `/atm/session/start` → insertar tarjeta
   2. `/atm/session/pin` → autenticar
   3. `/atm/session/operation` → elegir operación
   4. `/atm/session/operation/execute` → ejecutar operación
   5. `/atm/session/status` → mostrar estado y FSM

3. Muestre siempre en pantalla:

   * `state` (estado de la FSM)
   * `action`
   * `message`
   * `balance` (si está disponible)

La idea es que la UI actúe como “cliente tonto” y toda la lógica de negocio y estados viva en el backend.
