import argparse
import json
from pathlib import Path

from bson.json_util import dumps
from pymongo import MongoClient
from pymongo.errors import PyMongoError


def parse_args():
    parser = argparse.ArgumentParser(description="Compara consultas en el cluster shardeado")
    parser.add_argument("--uri", default="mongodb://localhost:27217")
    parser.add_argument("--db", default="farmabajio")
    parser.add_argument("--out-dir", default="results")
    return parser.parse_args()


def explain(coll, filtro):
    return coll.database.command(
        "explain",
        {"find": coll.name, "filter": filtro},
        verbosity="executionStats",
    )


def shards_in_explain(explain_doc):
    nombres = set()

    stats = explain_doc.get("executionStats", {})
    stages = stats.get("executionStages", {})
    shards = stages.get("shards")
    if isinstance(shards, dict):
        nombres.update(shards.keys())
    elif isinstance(shards, list):
        nombres.update(item.get("shardName") for item in shards if item.get("shardName"))

    plan = explain_doc.get("queryPlanner", {}).get("winningPlan", {})
    plan_shards = plan.get("shards")
    if isinstance(plan_shards, dict):
        nombres.update(plan_shards.keys())
    elif isinstance(plan_shards, list):
        nombres.update(item.get("shardName") for item in plan_shards if item.get("shardName"))

    return sorted(n for n in nombres if n)


def distribucion(client):
    stats = client["farmabajio"].command("collStats", "ventas")
    shards = stats.get("shards", {})
    return {
        nombre: {
            "documentos": info.get("count", info.get("numObjects", 0)),
            "tamano": info.get("size", 0),
        }
        for nombre, info in shards.items()
    }


def main():
    args = parse_args()
    client = MongoClient(args.uri, serverSelectionTimeoutMS=5000)

    try:
        client.admin.command("ping")
        db = client[args.db]
        coll = db["ventas"]
        total = coll.count_documents({})
    except PyMongoError as exc:
        print("No se pudo conectar al cluster")
        print(exc)
        return 1

    if total == 0:
        print("La coleccion ventas esta vacia ejecuta primero el seed")
        return 1

    venta = coll.find_one({}, {"_id": 0, "folio": 1, "sucursal": 1})
    if not venta:
        print("No se encontro una venta de muestra")
        return 1

    folio = venta["folio"]
    sucursal = venta["sucursal"]

    explain_folio = explain(coll, {"folio": folio})
    explain_sucursal = explain(coll, {"sucursal": sucursal})

    shards_folio = shards_in_explain(explain_folio)
    shards_sucursal = shards_in_explain(explain_sucursal)

    reparto = distribucion(client)

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "sharding_explain_folio.json").write_text(
        dumps(explain_folio, indent=2),
        encoding="utf-8",
    )
    (out / "sharding_explain_sucursal.json").write_text(
        dumps(explain_sucursal, indent=2),
        encoding="utf-8",
    )

    resumen = {
        "documentos": total,
        "folio_consultado": folio,
        "sucursal_consultada": sucursal,
        "shards_por_folio": shards_folio,
        "shards_por_sucursal": shards_sucursal,
        "distribucion": reparto,
    }
    (out / "sharding_consultas.json").write_text(
        json.dumps(resumen, indent=2),
        encoding="utf-8",
    )

    print("Documentos en ventas: {}".format(total))
    print("Consulta por folio {}: {} shard(s) {}".format(
        folio,
        len(shards_folio),
        " ".join(shards_folio),
    ))
    print("Consulta por sucursal {}: {} shard(s) {}".format(
        sucursal,
        len(shards_sucursal),
        " ".join(shards_sucursal),
    ))
    print("Distribucion por shard")
    for nombre, info in sorted(reparto.items()):
        print("  {} documentos={} tamano={}".format(
            nombre,
            info["documentos"],
            info["tamano"],
        ))
    print("Resultados guardados en {}".format(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
