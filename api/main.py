from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pymongo import MongoClient
from bson import ObjectId
from bson.errors import InvalidId
from datetime import datetime
import os
import json
import pika

# API:
# http://localhost:8000/docs

# RabbitMQ:
# http://localhost:15672

MONGO_URL = os.getenv(
    "MONGO_URL",
    "mongodb://admin:password123@mongodb:27017/"
)

RABBITMQ_HOST = os.getenv(
    "RABBITMQ_HOST",
    "rabbitmq"
)

RABBITMQ_USER = os.getenv(
    "RABBITMQ_USER",
    "admin"
)

RABBITMQ_PASS = os.getenv(
    "RABBITMQ_PASSWORD",
    "password123"
)

# MongoDB
client = MongoClient(MONGO_URL)

db = client["reposteria"]

coleccion = db["productos"]

# FastAPI
app = FastAPI(
    title="API Repostería Distribuida"
)

# Modelo de datos
class Producto(BaseModel):

    item: str
    precio: float
    categoria: str
    stock: int

# Helpers
def serialize_doc(doc):

    doc["_id"] = str(doc["_id"])

    if "fecha_creacion" in doc:
        doc["fecha_creacion"] = str(doc["fecha_creacion"])

    return doc

# RabbitMQ
def get_rabbit_channel():

    credentials = pika.PlainCredentials(
        RABBITMQ_USER,
        RABBITMQ_PASS
    )

    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            credentials=credentials
        )
    )

    channel = connection.channel()

    channel.queue_declare(
        queue="productos",
        durable=True
    )

    return connection, channel

# Publicar mensajes
def publicar_en_cola(data: dict):

    connection, channel = get_rabbit_channel()

    channel.basic_publish(

        exchange="",

        routing_key="productos",

        body=json.dumps(data, default=str),

        properties=pika.BasicProperties(
            delivery_mode=2
        ),
    )

    connection.close()

# Health check
@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }

# Obtener productos
@app.get("/productos")
def get_productos():

    return [
        serialize_doc(doc)
        for doc in coleccion.find()
    ]

# Crear producto
@app.post("/productos", status_code=202)
def create_producto(producto: Producto):

    data = producto.dict()

    data["fecha_creacion"] = datetime.now()

    data["accion"] = "insert"

    publicar_en_cola(data)

    return {
        "queued": True,
        "mensaje": "Producto enviado a RabbitMQ"
    }

# Actualizar producto
@app.put("/productos/{id}", status_code=202)
def update_producto(id: str, producto: Producto):

    try:

        ObjectId(id)

    except InvalidId:

        raise HTTPException(
            status_code=400,
            detail="ID inválido"
        )

    data = producto.dict()

    data["accion"] = "update"

    data["id"] = id

    publicar_en_cola(data)

    return {
        "queued": True,
        "mensaje": "Actualización enviada a RabbitMQ"
    }

# Eliminar producto
@app.delete("/productos/{id}")
def delete_producto(id: str):

    try:

        object_id = ObjectId(id)

    except InvalidId:

        raise HTTPException(
            status_code=400,
            detail="ID inválido"
        )

    result = coleccion.delete_one({
        "_id": object_id
    })

    if result.deleted_count == 0:

        raise HTTPException(
            status_code=404,
            detail="Producto no encontrado"
        )

    return {
        "deleted": result.deleted_count
    }