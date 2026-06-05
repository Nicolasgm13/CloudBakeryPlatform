# API de Gestión de Productos de reposteria Colombiana

API desarrollada con **FastAPI** para la gestión de productos de una reposterìa tipica Colombiana. Permite crear, consultar, actualizar y eliminar productos almacenados en **MongoDB**, utilizando una arquitectura distribuida basada en **RabbitMQ** y Workers consumidores.

---

## Características del sistema

- Procesamiento asíncrono
- Contenedores Docker
- Despliegue automatizado en AWS con Terraform
- Análisis estático con mypy
- Manejo de dependencias con uv

---

## Tecnologías utilizadas

- Python 3.11+
- FastAPI
- MongoDB
- RabbitMQ
- Docker / Docker Compose
- uv
- mypy
- PyMongo
- Pydantic
- Terraform / OpenTofu
- AWS EC2
- HAProxy

---

## ¿Qué hace el proyecto?

Administra productos de repostería como: brownies, volcán de chocolate, mini donas, alfajores, postres de shot, tortas y galletas.

La API permite:

- Registrar productos
- Consultar productos
- Actualizar productos
- Eliminar productos

---

## Arquitectura del sistema

```
Cliente
   ↓
FastAPI API
   ↓
RabbitMQ Queue
   ↓
Worker Consumer
   ↓
MongoDB
```

### ¿Por qué usamos RabbitMQ?

RabbitMQ permite desacoplar servicios, manejar procesamiento asíncrono, evitar sobrecargar la API y mejorar la escalabilidad.

> La API **NO** guarda directamente en MongoDB. Primero envía un mensaje a RabbitMQ, luego el Worker Consumer procesa el mensaje y finalmente MongoDB almacena el producto.

---

## Funcionalidades de la API

### `GET /productos`

Obtiene todos los productos registrados.

**Respuesta:**
```json
[
  {
    "_id": "id_generado",
    "item": "Postre de milo",
    "precio": 5000,
    "categoria": "Milo",
    "stock": 15,
    "fecha_creacion": "2026-05-14 03:40:49"
  }
]
```

### `POST /productos`

Crea un nuevo producto.

**Body (JSON):**
```json
{
  "item": "Volcán de Chocolate",
  "precio": 15000,
  "categoria": "Postres",
  "stock": 8
}
```

### `PUT /productos/{id}`

Actualiza un producto existente. Permite modificar: `item`, `precio`, `categoria`, `stock`.

### `DELETE /productos/{id}`

Elimina un producto por su ID.

---

## Instalación y ejecución local con uv

> **¿Qué es uv?** Un gestor moderno de dependencias para Python, similar a pip/pipenv/poetry pero mucho más rápido.

### 1. Clonar el repositorio

```bash
git clone -b master --single-branch https://github.com/Nicolasgm13/CloudBakeryPlatform
```

### 2. Entrar al proyecto

```bash
cd CloudBakeryPlatform
```

### 3. Crear archivo `.env`

Crea un archivo `.env` en la raíz del proyecto con el siguiente contenido:

```env
MONGO_URL=mongodb://admin:password123@mongodb:27017/reposteria?authSource=admin
MONGO_INITDB_ROOT_USERNAME=admin
MONGO_INITDB_ROOT_PASSWORD=password123
MONGO_INITDB_DATABASE=reposteria
RABBITMQ_HOST=rabbitmq
RABBITMQ_USER=admin
RABBITMQ_PASSWORD=password123
SSM_RABBITMQ_PARAM=/message-queue/dev/rabbitmq/public_ip
```

### 4. Instalar dependencias

```bash
uv sync
```

Lee `pyproject.toml` e instala FastAPI, drivers de MongoDB, librerías de RabbitMQ, Pydantic, mypy y todas las dependencias necesarias. También crea el entorno virtual y genera/usa `uv.lock`.

### 5. Ejecutar solo la API

```bash
uv run uvicorn api.main:app --reload
```

Levanta FastAPI localmente sin Docker.

**Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Ejecución completa con Docker

> **¿Por qué usamos Docker?** Permite aislar servicios, evitar problemas de dependencias y ejecutar el proyecto igual en cualquier computador.

Docker Compose levanta: FastAPI, MongoDB, RabbitMQ y Worker Consumer con un solo comando.

### Construir contenedores

```bash
docker compose build
```

### Levantar el sistema completo

```bash
docker compose up
```

### Levantar reconstruyendo imágenes

```bash
docker compose up --build
```

Úsalo cuando cambias código, el Dockerfile o las dependencias.

### Apagar contenedores

```bash
docker compose down
```

### Borrar contenedores y volúmenes

```bash
docker compose down -v
```

Elimina también los volúmenes y borra los datos persistentes de MongoDB.

---

## Verificar que todo funcione

| Servicio | URL / Puerto |
|---|---|
| API FastAPI | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| RabbitMQ Dashboard | http://localhost:15672 (admin / password123) |
| MongoDB | Puerto 27017 |

---

## Análisis estático con mypy

```bash
uv run mypy .
```

Revisa tipos, imports, compatibilidad y posibles errores.

**Resultado esperado:**
```
Success: no issues found
```

---

## Despliegue en AWS con Terraform / OpenTofu

### Obtener subnets y VPC

```bash
aws ec2 describe-subnets --query "Subnets[*].[SubnetId, VpcId, AvailabilityZone]" --output text
```

### Flujo de despliegue

```bash
cd terraform
terraform init
terraform plan -out=project.tfplan
terraform apply project.tfplan
```

Crea: EC2, RabbitMQ server, MongoDB server, Workers, HAProxy y API servers.

### Destruir infraestructura

```bash
terraform destroy
```

### OpenTofu (alternativa open-source)

```bash
tofu init
tofu apply

# Aplicar un recurso específico
tofu apply -target=aws_instance.rabbitmq
```

### Verificar despliegue AWS

| Servicio | URL |
|---|---|
| HAProxy Health Check | http://[IP_HAPROXY]/health |
| Swagger UI | http://[IP_HAPROXY]/docs |
| RabbitMQ Dashboard | http://[IP_RABBITMQ]:15672 |
| MongoDB Compass | mongodb://admin:password123@[IP_MONGO]:27017 |

---

## Estructura del proyecto

```
.
├── api/
│   ├── __init__.py
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
│
├── scripts/
│   ├── install_api.sh
│   ├── install_haproxy.sh
│   ├── install_mongodb.sh
│   ├── install_rabbitmq.sh
│   └── install_worker.sh
│
├── terraform/
│   ├── main.tf
│   ├── outputs.tf
│   ├── providers.tf
│   ├── security_groups.tf
│   └── variables.tf
│
├── tests/
│   └── test_consumer.py
│
├── worker/
│   ├── consumer.py
│   └── get_parameter.py
│
├── .gitignore
├── docker-compose.yml
├── pyproject.toml
├── README.md
└── uv.lock
```

### Descripción de archivos clave

| Archivo | Función |
|---|---|
| `api/main.py` | Define la API REST y endpoints |
| `api/Dockerfile` | Construye la imagen Docker |
| `worker/consumer.py` | Consume mensajes RabbitMQ |
| `worker/get_parameter.py` | Consulta parámetros AWS SSM |
| `docker-compose.yml` | Orquesta todos los contenedores |
| `terraform/` | Infraestructura como código |
| `pyproject.toml` | Dependencias y configuración Python |
| `uv.lock` | Versiones exactas de dependencias |
| `scripts/` | Instalación automática en EC2 |

---

## Autor

Nicolàs Guerrero Maya