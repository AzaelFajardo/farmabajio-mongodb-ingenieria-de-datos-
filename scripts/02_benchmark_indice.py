import argparse
import json
import random
import time
from pathlib import Path

from bson.json_util import dumps
from pymongo import MongoClient
from pymongo.errors import OperationFailure, PyMongoError

INDEX_NAME = "idx_paciente_nombre"


def parse_args():
    parser = argparse.ArgumentParser(description="Mide el efecto del indice por paciente")
    parser.add_argument("--uri", default="mongodb://localhost:27027")
    parser.add_argument("--db", default="farmabajio")
    parser.add_argument("--queries", type=int, default=1000)
    parser.add_argument("--muestras", type=int, default=5)
    parser.add_argument("--out-dir", default="results")
    return parser.parse_args()


def get_names(coll, size):
    pipeline = [
        {"$sample": {"size": size}},
        {"$project": {"_id": 0, "paciente.nombre": 1}},
    ]
    return [item["paciente"]["nombre"] for item in coll.aggregate(pipeline)]


def explain_query(coll, nombre):
    return coll.database.command(
        "explain",
        {"find": coll.name, "filter": {"paciente.nombre": nombre}},
        verbosity="executionStats",
    )


def collect_stages(plan):
    stages = []
    if isinstance(plan, dict):
        if "stage" in plan:
            stages.append(plan["stage"])
        for value in plan.values():
            stages.extend(collect_stages(value))
    elif isinstance(plan, list):
        for value in plan:
            stages.extend(collect_stages(value))
    return stages


def summarize(explain_doc):
    stats = explain_doc["executionStats"]
    stages = collect_stages(explain_doc["queryPlanner"]["winningPlan"])
    return {
        "stages": stages,
        "nReturned": stats["nReturned"],
        "executionTimeMillis": stats["executionTimeMillis"],
        "totalKeysExamined": stats["totalKeysExamined"],
        "totalDocsExamined": stats["totalDocsExamined"],
    }


def timed_queries(coll, nombres, total):
    rng = random.Random(7)
    inicio = time.perf_counter()
    for _ in range(total):
        coll.count_documents({"paciente.nombre": rng.choice(nombres)})
    return (time.perf_counter() - inicio) * 1000


def main():
    args = parse_args()
    client = MongoClient(args.uri, serverSelectionTimeoutMS=5000)

    try:
        client.admin.command("ping")
        coll = client[args.db]["recetas"]
        total = coll.count_documents({})
    except PyMongoError as exc:
        print("No se pudo conectar o consultar la base")
        print(exc)
        return 1

    if total == 0:
        print("La coleccion recetas esta vacia ejecuta primero el seed")
        return 1

    try:
        coll.drop_index(INDEX_NAME)
        print("Indice anterior eliminado para medir el antes")
    except OperationFailure:
        print("No existia indice por paciente")

    nombres = get_names(coll, args.muestras)
    if not nombres:
        print("No se pudieron obtener nombres de muestra")
        return 1

    print("Documentos en recetas: {}".format(total))
    print("Nombres usados en la prueba: {}".format(" ".join(nombres)))
    print("Consultas cronometradas: {}".format(args.queries))

    antes_explain = explain_query(coll, nombres[0])
    antes = summarize(antes_explain)
    antes_ms = timed_queries(coll, nombres, args.queries)

    coll.create_index([("paciente.nombre", 1)], name=INDEX_NAME)
    print("Indice {} creado".format(INDEX_NAME))

    despues_explain = explain_query(coll, nombres[0])
    despues = summarize(despues_explain)
    despues_ms = timed_queries(coll, nombres, args.queries)

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "explain_antes.json").write_text(dumps(antes_explain, indent=2), encoding="utf-8")
    (out / "explain_despues.json").write_text(dumps(despues_explain, indent=2), encoding="utf-8")

    resumen = {
        "documentos": total,
        "consultas_cronometradas": args.queries,
        "antes": {
            "etapas": antes["stages"],
            "nReturned": antes["nReturned"],
            "docsExamined": antes["totalDocsExamined"],
            "keysExamined": antes["totalKeysExamined"],
            "ms_total": round(antes_ms, 2),
            "ms_promedio": round(antes_ms / args.queries, 4),
        },
        "despues": {
            "etapas": despues["stages"],
            "nReturned": despues["nReturned"],
            "docsExamined": despues["totalDocsExamined"],
            "keysExamined": despues["totalKeysExamined"],
            "ms_total": round(despues_ms, 2),
            "ms_promedio": round(despues_ms / args.queries, 4),
        },
    }
    (out / "benchmark_resumen.json").write_text(
        json.dumps(resumen, indent=2),
        encoding="utf-8",
    )

    print("Antes  etapas={} docs={} keys={} ms_total={:.2f}".format(
        " - ".join(antes["stages"]),
        antes["totalDocsExamined"],
        antes["totalKeysExamined"],
        antes_ms,
    ))
    print("Despues etapas={} docs={} keys={} ms_total={:.2f}".format(
        " - ".join(despues["stages"]),
        despues["totalDocsExamined"],
        despues["totalKeysExamined"],
        despues_ms,
    ))
    print("Resumen guardado en {}".format(out / "benchmark_resumen.json"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
