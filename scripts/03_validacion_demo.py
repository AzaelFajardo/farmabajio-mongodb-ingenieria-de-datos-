import argparse
from datetime import datetime

from pymongo import MongoClient
from pymongo.errors import OperationFailure, PyMongoError, WriteError


def receta_base():
    return {
        "folio": "REC-DEMO-0001",
        "paciente": {
            "nombre": "Maria Garcia Lopez",
            "edad": 34,
            "sexo": "F",
        },
        "medico": {
            "nombre": "Dr. Garcia",
            "cedula": "CED-1001",
        },
        "fecha": datetime(2026, 12, 8, 10, 30),
        "sucursal": "Aguascalientes",
        "medicamentos": [
            {
                "nombre": "Paracetamol",
                "dosis": "500 mg",
                "cantidad": 20,
                "indicaciones": "cada 8 horas",
            }
        ],
    }


def casos():
    completo = receta_base()

    sin_paciente = receta_base()
    sin_paciente["folio"] = "REC-DEMO-0002"
    del sin_paciente["paciente"]

    sin_medicamentos = receta_base()
    sin_medicamentos["folio"] = "REC-DEMO-0003"
    del sin_medicamentos["medicamentos"]

    medicamentos_vacios = receta_base()
    medicamentos_vacios["folio"] = "REC-DEMO-0004"
    medicamentos_vacios["medicamentos"] = []

    return [
        ("receta sin paciente", sin_paciente),
        ("receta sin medicamentos", sin_medicamentos),
        ("receta con arreglo de medicamentos vacio", medicamentos_vacios),
        ("receta completa", completo),
    ]


def parse_args():
    parser = argparse.ArgumentParser(description="Demuestra el validador de recetas")
    parser.add_argument("--uri", default="mongodb://localhost:27027")
    parser.add_argument("--db", default="farmabajio")
    return parser.parse_args()


def main():
    args = parse_args()
    client = MongoClient(args.uri, serverSelectionTimeoutMS=5000)

    try:
        client.admin.command("ping")
        db = client[args.db]
        if "recetas" not in db.list_collection_names():
            print("La coleccion recetas no existe ejecuta primero 02_recetas_setup.js")
            return 1
        coll = db["recetas"]
    except PyMongoError as exc:
        print("No se pudo conectar a MongoDB")
        print(exc)
        return 1

    for nombre, doc in casos():
        try:
            coll.insert_one(doc)
        except (WriteError, OperationFailure) as exc:
            print("[RECHAZO] {}".format(nombre))
            print("  codigo: {}".format(getattr(exc, "code", "n/a")))
            detalle = getattr(exc, "details", None)
            if detalle:
                print("  detalle: {}".format(detalle.get("errmsg", detalle)))
            else:
                print("  detalle: {}".format(exc))
        else:
            print("[ACEPTO] {}".format(nombre))
            print("  folio: {}".format(doc["folio"]))
            coll.delete_one({"folio": doc["folio"]})
        print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
