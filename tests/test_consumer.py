import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient
import sys
import os


# Agregar carpeta raíz al path

sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )
)

from api.main import app


# Configuración MongoDB de prueba

MONGO_URL = "mongodb://admin:password123@localhost:27017/"

mongo_client: MongoClient = MongoClient(MONGO_URL)

db_test = mongo_client["reposteria_test"]

coleccion_test = db_test["productos"]


# Cliente de pruebas FastAPI

client_app = TestClient(app)


# Limpiar colección antes/después de tests

@pytest.fixture(autouse=True)
def limpiar_db():
    coleccion_test.delete_many({})
    yield
    coleccion_test.delete_many({})


# TEST: Crear producto

def test_post_producto():

    response = client_app.post("/productos", json={
        "item": "Volcán de Chocolate",
        "precio": 12000,
        "categoria": "Postre caliente",
        "stock": 10
    })

    assert response.status_code == 200

    data = response.json()

    assert "_id" in data


# TEST: Obtener productos

def test_get_productos():

    coleccion_test.insert_one({
        "item": "Mini Donas",
        "precio": 8000,
        "categoria": "Donas",
        "stock": 20
    })

    response = client_app.get("/productos")

    assert response.status_code == 200

    assert len(response.json()) == 1

    assert response.json()[0]["item"] == "Mini Donas"


# TEST: Actualizar producto

def test_put_producto():

    result = coleccion_test.insert_one({
        "item": "Brownie",
        "precio": 7000,
        "categoria": "Chocolate",
        "stock": 15
    })

    id_producto = str(result.inserted_id)

    response = client_app.put(
        f"/productos/{id_producto}",
        json={
            "item": "Brownie Premium",
            "precio": 9000,
            "categoria": "Chocolate",
            "stock": 12
        }
    )

    assert response.status_code == 200

    assert response.json()["updated"] == 1


# TEST: Eliminar producto

def test_delete_producto():

    result = coleccion_test.insert_one({
        "item": "Alfajor",
        "precio": 5000,
        "categoria": "Galleta rellena",
        "stock": 25
    })

    id_producto = str(result.inserted_id)

    response = client_app.delete(
        f"/productos/{id_producto}"
    )

    assert response.status_code == 200

    assert response.json()["deleted"] == 1


# TEST EXTRA: Insertar varios productos

def test_varios_postres():

    productos = [
        {
            "item": "Postre Shot Oreo",
            "precio": 10000,
            "categoria": "Postre Shot",
            "stock": 8
        },
        {
            "item": "Cheesecake Fresa",
            "precio": 14000,
            "categoria": "Cheesecake",
            "stock": 5
        },
        {
            "item": "Mini Brownies",
            "precio": 6000,
            "categoria": "Chocolate",
            "stock": 18
        }
    ]

    coleccion_test.insert_many(productos)

    response = client_app.get("/productos")

    assert response.status_code == 200

    assert len(response.json()) == 3