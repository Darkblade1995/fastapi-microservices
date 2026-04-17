# Proyecto Microservicios — FastAPI

Sistema de microservicios profesional construido con FastAPI, PostgreSQL, RabbitMQ y Docker.

## Arquitectura

Cliente
│
▼
API Gateway (puerto 8000) ── verifica JWT
│
├──► Item Service (puerto 8001) ──► items_db (PostgreSQL)
│
└──► User Service (puerto 8002) ──► users_db (PostgreSQL)
│
└──► RabbitMQ ──► Item Service Consumer

## Servicios

### API Gateway
Punto de entrada único del sistema. Verifica el token JWT en cada request antes de redirigirla al servicio correspondiente. Las únicas rutas públicas son `/users/login` y `POST /users` (registro).

### Item Service
Gestiona el CRUD completo de items. Implementa soft delete — los registros nunca se eliminan físicamente, solo se marcan como inactivos. Escucha la cola `user.deleted` de RabbitMQ y desactiva automáticamente los items de cualquier usuario eliminado.

### User Service
Gestiona el CRUD completo de usuarios. Las contraseñas se hashean con bcrypt antes de guardarse — nunca se almacenan en texto plano. Expone el endpoint `/users/login` que genera tokens JWT firmados.

## Tecnologías

- **FastAPI** — framework web asíncrono
- **SQLAlchemy** — ORM para PostgreSQL
- **Pydantic** — validación de datos y schemas
- **bcrypt** — hashing de contraseñas
- **JWT** — autenticación stateless con python-jose
- **RabbitMQ** — mensajería asíncrona entre servicios
- **Docker + Docker Compose** — contenedorización y orquestación
- **PostgreSQL** — base de datos relacional

## Patrones implementados

- **Database-per-service** — cada microservicio tiene su propia base de datos independiente
- **Soft delete** — los registros se desactivan en lugar de eliminarse físicamente
- **API Gateway** — punto de entrada único con autenticación centralizada
- **Event-driven architecture** — comunicación asíncrona vía RabbitMQ
- **Retry loop** — el consumer reintenta la conexión automáticamente si RabbitMQ no está disponible
- **Healthchecks** — arranque ordenado de contenedores con verificación de dependencias
- **Configuración por entorno** — credenciales via variables de entorno, nunca hardcodeadas

## Requisitos

- Docker Desktop
- Docker Compose

## Instalación y ejecución

```bash
# Clona el repositorio
git clone https://github.com/tu-usuario/proyectomicroservicios.git
cd proyectomicroservicios

# Levanta todos los servicios
docker-compose up --build
```

## URLs disponibles

| Servicio | URL |
|---|---|
| API Gateway | http://localhost:8000/docs |
| Item Service | http://localhost:8001/docs |
| User Service | http://localhost:8002/docs |
| RabbitMQ Management | http://localhost:15672 |

## Uso de la API

### 1. Registrar un usuario
```bash
POST http://localhost:8000/users
{
  "name": "Fernando Agamez",
  "email": "fernando@gmail.com",
  "password": "karoll123"
}
```

### 2. Hacer login y obtener token
```bash
POST http://localhost:8002/users/login
form-data:
  username: fernando@gmail.com
  password: karoll123
```

### 3. Usar el token en requests protegidas
```bash
GET http://localhost:8000/items
Headers:
  Authorization: Bearer <token>
```

### 4. Crear un item
```bash
POST http://localhost:8000/items
Headers:
  Authorization: Bearer <token>
{
  "name": "Laptop Gamer",
  "description": "RTX 4090, 32GB RAM",
  "price": 2500.99
}
```

## Variables de entorno

Cada servicio lee su configuración de variables de entorno definidas en `docker-compose.yml`:

| Variable | Descripción |
|---|---|
| DATABASE_URL | URL de conexión a PostgreSQL |
| RABBITMQ_URL | URL de conexión a RabbitMQ |
| SECRET_KEY | Clave para firmar tokens JWT |

## Estructura del proyecto
proyectomicroservicios/
├── api-gateway/
│   ├── app/
│   │   ├── main.py
│   │   └── routes.py
│   ├── Dockerfile
│   └── requirements.txt
├── item-service/
│   ├── app/
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── crud.py
│   │   ├── database.py
│   │   ├── consumer.py
│   │   └── routes/
│   │       └── items.py
│   ├── Dockerfile
│   └── requirements.txt
├── user-service/
│   ├── app/
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── crud.py
│   │   ├── database.py
│   │   ├── auth.py
│   │   ├── messaging.py
│   │   └── routes/
│   │       └── users.py
│   ├── Dockerfile
│   └── requirements.txt
└── docker-compose.yml

## Autor

Luis Fernando Agamez Atehortua
Software Engineer