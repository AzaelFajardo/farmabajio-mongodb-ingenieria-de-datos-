import argparse
import json
import random
import sys
from datetime import datetime, timedelta

from pymongo import MongoClient
from pymongo.errors import PyMongoError

NOMBRES = [
    ("Maria", "F"), ("Jose", "M"), ("Luis", "M"), ("Ana", "F"),
    ("Carlos", "M"), ("Sofia", "F"), ("Jorge", "M"), ("Elena", "F"),
    ("Miguel", "M"), ("Laura", "F"), ("Pedro", "M"), ("Lucia", "F")
]

APELLIDOS = [
    "Garcia", "Lopez", "Martinez", "Hernandez",
    "Perez", "Gonzalez", "Ramirez", "Torres"
]

MEDICOS = [
    ("Dr. Garcia", "CED-1001"),
    ("Dra. Lopez", "CED-1002"),
    ("Dr. Martinez", "CED-1003"),
    ("Dra. Hernandez", "CED-1004"),
    ("Dr. Perez", "CED-1005"),
    ("Dra. Gonzalez", "CED-1006"),
    ("Dr. Ramirez", "CED-1007"),
    ("Dra. Torres", "CED-1008"),
    ("Dr. Salazar", "CED-1009"),
    ("Dra. Flores", "CED-1010"),
]

MEDICAMENTOS = [
    ("Paracetamol", "500 mg", ["cada 8 horas", "cada 12 horas"]),
    ("Ibuprofeno", "400 mg", ["cada 8 horas", "con alimentos"]),
    ("Amoxicilina", "500 mg", ["cada 8 horas", "por 7 dias"]),
    ("Omeprazol", "20 mg", ["una vez al dia", "antes de dormir"]),
    ("Metformina", "850 mg", ["cada 12 horas", "con alimentos"]),
    ("Losartan", "50 mg", ["una vez al dia", "por la manana"]),
    ("Salbutamol", "100 mcg", ["cada 6 horas", "si hay dificultad"]),
    ("Diclofenaco", "50 mg", ["cada 8 horas", "con alimentos"]),
    ("Ceftriaxona", "1 g", ["cada 24 horas", "por 5 dias"]),
    ("Insulina", "10 unidades", ["antes de cada comida", "una vez al dia"]),
]

SUCURSALES = ["Aguascalientes", "Zacatecas", "Jalisco"]


def build_receta(rng, numero):
    nombre_base, sexo = rng.choice(NOMBRES)
    nombre = "{} {} {}".format(
        nombre_base,
        rng.choice(APELLIDOS),
        rng.choice(APELLIDOS),
    )
    medico = rng.choice(MEDICOS)
    fecha = datetime(2024, 1, 1) + timedelta(
        days=rng.randint(0, 1069),
        seconds=rng.randint(0, 86399),
    )
    medicamentos = []
    for nombre_med, dosis, indicaciones in rng.sample(MEDICAMENTOS, rng.randint(1, 4)):
        medicamentos.append({
            "nombre": nombre_med,
            "dosis": dosis,
            "cantidad": rng.choice([1, 10, 20, 30]),
            "indicaciones": rng.choice(indicaciones),
        })
    return {
        "folio": "REC-{:06d}".format(numero),
        "paciente": {
            "nombre": nombre,
            "edad": rng.randint(1, 90),
            "sexo": sexo,
        },
        "medico": {
            "nombre": medico[0],
            "cedula": medico[1],
        },
        "fecha": fecha,
        "sucursal": rng.choice(SUCURSALES),
        "medicamentos": medicamentos,
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Genera recetas de prueba")
    parser.add_argument("--uri", default="mongodb://localhost:27027")
    parser.add_argument("--db", default="farmabajio")
    parser.add_argument("--count", type=int, default=10000)
    parser.add_argument("--batch", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--reset", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()
    client = MongoClient(args.uri, serverSelectionTimeoutMS=5000)
    try:
        client.admin.command("ping")
    except PyMongoError as exc:
        print("No se pudo conectar a MongoDB")
        print(exc)
        return 1

    coll = client[args.db]["recetas"]
    actual = coll.count_documents({})

    if actual > 0 and not args.reset:
        print("La coleccion ya tiene {} documentos".format(actual))
        print("Usa --reset para borrarlos y volver a generar")
        return 1

    if actual > 0:
        coll.delete_many({})
        print("Coleccion limpiada")

    rng = random.Random(args.seed)
    insertados = 0

    for inicio in range(0, args.count, args.batch):
        fin = min(inicio + args.batch, args.count)
        docs = [build_receta(rng, i + 1) for i in range(inicio, fin)]
        coll.insert_many(docs, ordered=False)
        insertados += len(docs)
        print("Insertados {}/{}".format(insertados, args.count))

    print("Total en recetas: {}".format(coll.count_documents({})))
    primera = coll.find_one({}, {"_id": 0})
    print("Ejemplo de receta")
    print(json.dumps(primera, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
