import argparse
import random
import sys
from datetime import datetime, timedelta
from time import sleep

from pymongo import MongoClient
from pymongo.errors import PyMongoError

NOMBRES = [
    "Maria", "Jose", "Luis", "Ana", "Carlos", "Sofia",
    "Jorge", "Elena", "Miguel", "Laura", "Pedro", "Lucia"
]

APELLIDOS = [
    "Garcia", "Lopez", "Martinez", "Hernandez",
    "Perez", "Gonzalez", "Ramirez", "Torres"
]

SUCURSALES = ["Aguascalientes", "Zacatecas", "Jalisco"]


def build_venta(rng, numero):
    nombre = "{} {} {}".format(
        rng.choice(NOMBRES),
        rng.choice(APELLIDOS),
        rng.choice(APELLIDOS),
    )
    fecha = datetime(2025, 1, 1) + timedelta(
        days=rng.randint(0, 700),
        seconds=rng.randint(0, 86399),
    )
    return {
        "folio": "V-{:06d}".format(numero),
        "sucursal": rng.choice(SUCURSALES),
        "fecha": fecha,
        "cliente": nombre,
        "total": round(rng.uniform(20.0, 2500.0), 2),
    }


def distribucion(client):
    stats = client["farmabajio"].command("collStats", "ventas")
    shards = stats.get("shards", {})
    return {
        nombre: info.get("count", info.get("numObjects", 0))
        for nombre, info in shards.items()
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Genera ventas de prueba en el cluster")
    parser.add_argument("--uri", default="mongodb://localhost:27217")
    parser.add_argument("--db", default="farmabajio")
    parser.add_argument("--count", type=int, default=50000)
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
        print("No se pudo conectar al mongos")
        print(exc)
        return 1

    coll = client[args.db]["ventas"]
    actual = coll.count_documents({})

    if actual > 0 and not args.reset:
        print("La coleccion ventas ya tiene {} documentos".format(actual))
        print("Usa --reset para borrarlos y volver a generar")
        return 1

    if actual > 0:
        coll.delete_many({})
        print("Coleccion ventas limpiada")

    rng = random.Random(args.seed)
    insertados = 0

    for inicio in range(0, args.count, args.batch):
        fin = min(inicio + args.batch, args.count)
        docs = [build_venta(rng, i + 1) for i in range(inicio, fin)]
        coll.insert_many(docs, ordered=False)
        insertados += len(docs)
        print("Insertadas {}/{}".format(insertados, args.count))

    print("Total en ventas: {}".format(coll.count_documents({})))

    print("Esperando distribucion entre shards")
    for _ in range(120):
        reparto = distribucion(client)
        if len(reparto) >= 2 and min(reparto.values()) > 0:
            break
        sleep(1)

    print("Distribucion por shard")
    for nombre, cantidad in sorted(distribucion(client).items()):
        print("  {} {}".format(nombre, cantidad))

    return 0


if __name__ == "__main__":
    sys.exit(main())
