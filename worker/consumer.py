from pymongo import MongoClient
from bson import ObjectId
import pika
import json
import time
import os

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

RABBITMQ_PASSWORD = os.getenv(
    "RABBITMQ_PASSWORD",
    "password123"
)


def get_coleccion():

    mongo = MongoClient(MONGO_URL)

    db = mongo["reposteria"]

    return db["productos"]


def callback(ch, method, properties, body):

    try:

        data = json.loads(body)

        coleccion = get_coleccion()

        accion = data.pop("accion", "insert")

        if accion == "insert":

            print(f"[INSERT] Insertando producto: {data}")

            coleccion.insert_one(data)

        elif accion == "update":

            doc_id = data.pop("id")

            print(f"[UPDATE] Actualizando producto {doc_id}")

            result = coleccion.update_one(
                {"_id": ObjectId(doc_id)},
                {"$set": data}
            )

            if result.matched_count == 0:
                print(f"[WARN] Producto no encontrado")

        else:
            print(f"[WARN] Acción desconocida")

        ch.basic_ack(
            delivery_tag=method.delivery_tag
        )

    except Exception as e:

        print(f"[ERROR] {e}")

        ch.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=False
        )


def start_consumer():

    while True:

        try:

            credentials = pika.PlainCredentials(
                RABBITMQ_USER,
                RABBITMQ_PASSWORD
            )

            connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=RABBITMQ_HOST,
                    credentials=credentials,
                    heartbeat=600,
                    blocked_connection_timeout=300,
                )
            )

            break

        except pika.exceptions.AMQPConnectionError:

            print("[INFO] Esperando RabbitMQ...")

            time.sleep(5)

    channel = connection.channel()

    channel.queue_declare(
        queue="productos",
        durable=True
    )

    channel.basic_qos(prefetch_count=1)

    channel.basic_consume(
        queue="productos",
        on_message_callback=callback,
        auto_ack=False,
    )

    print("[INFO] Worker listo...")

    channel.start_consuming()


if __name__ == "__main__":
    start_consumer()