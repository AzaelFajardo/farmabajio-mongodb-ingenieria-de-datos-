# FarmaBajio - Ingenieria de Datos I

Repositorio del tercer examen parcial de Ingenieria de Datos I
Caso FarmaBajio una cadena de farmacias con tres sucursales

El proyecto implementa modelado de datos en MongoDB replicacion y sharding con Docker
Todo el contenido esta en ASCII y sin caracteres especiales

## Arquitectura

```mermaid
flowchart LR
    C[Cliente] --> M[fb-mongos 27217]
    M --> K[fb-cfg 27219]
    M --> S1[fb-shard1 27221]
    M --> S2[fb-shard2 27222]
    S1 --> V[(ventas)]
    S2 --> V
```

## Requisitos

- Docker Desktop con al menos 6 GB de RAM
- Docker Compose v2 o superior
- Git
- Python 3.12 con pymongo

```powershell
py -3.12 -m pip install pymongo
```

## Estructura del repositorio

```
docker/     Archivos compose de cada laboratorio
mongosh/    Scripts de inicializacion y consultas
scripts/    Seeds benchmarks y automatizacion en Python
results/    Salidas reales de los comandos
docs/       Respuestas locales usadas para el reporte
report/     Reporte Word y capturas
```

## Puertos locales

| Laboratorio | Servicio | Puerto local |
|---|---|---|
| Standalone | mongo | 27027 |
| Replica set | fb-rs1 | 27117 |
| Replica set | fb-rs2 | 27118 |
| Replica set | fb-rs3 | 27119 |
| Sharding | fb-mongos | 27217 |
| Sharding | fb-cfg | 27219 |
| Sharding | fb-shard1 | 27221 |
| Sharding | fb-shard2 | 27222 |

El puerto 27017 esta ocupado por otro proyecto de la maquina
Por eso cada laboratorio usa un puerto distinto

## Seccion II MongoDB local

Modelado de recetas con validador jsonSchema 10000 registros e indice por paciente

```powershell
docker compose -f docker/standalone/docker-compose.yml up -d
docker exec fb-standalone mongosh --quiet --file /scripts/02_recetas_setup.js
py -3.12 scripts/01_seed_recetas.py --reset --count 10000
py -3.12 scripts/03_validacion_demo.py
py -3.12 scripts/02_benchmark_indice.py --queries 1000
```

Para apagar el laboratorio

```powershell
docker compose -f docker/standalone/docker-compose.yml down
```

## Seccion III Replica set

Tres nodos con eleccion de primario y failover cronometrado

```powershell
docker compose -f docker/replica-set/docker-compose.yml up -d
docker exec fb-rs1 mongosh --quiet --file /scripts/03_rs_init.js
docker exec fb-rs1 mongosh --quiet --file /scripts/03_rs_datos.js
docker exec fb-rs2 mongosh --quiet --file /scripts/03_rs_read_secondary.js
powershell -ExecutionPolicy Bypass -File scripts/03_replica_demo.ps1
```

Para apagar el laboratorio

```powershell
docker compose -f docker/replica-set/docker-compose.yml down
```

## Seccion IV Sharding

Cluster con config server dos shards y mongos

El cluster se levanta en dos etapas para que el config server y los shards esten listos antes de mongos

```powershell
docker compose -f docker/sharding/docker-compose.yml up -d cfg shard1 shard2
docker exec fb-cfg mongosh --quiet --port 27019 --file /scripts/04_cfg_init.js
docker exec fb-shard1 mongosh --quiet --port 27018 --file /scripts/04_shard1_init.js
docker exec fb-shard2 mongosh --quiet --port 27018 --file /scripts/04_shard2_init.js
docker compose -f docker/sharding/docker-compose.yml up -d mongos
docker exec fb-mongos mongosh --quiet --file /scripts/04_sharding_init.js
py -3.12 scripts/04_seed_ventas.py --reset --count 50000
py -3.12 scripts/04_consultas_sharding.py
```

Para apagar el laboratorio

```powershell
docker compose -f docker/sharding/docker-compose.yml down
```

## Resultados

| Prueba | Resultado |
|---|---|
| Recetas cargadas | 10000 |
| Validador | rechaza recetas sin paciente y sin medicamentos con codigo 121 |
| Documentos examinados antes del indice | 10000 con COLLSCAN |
| Documentos examinados despues del indice | 14 con IXSCAN |
| Tiempo de 1000 consultas antes | 4097.76 ms |
| Tiempo de 1000 consultas despues | 819.36 ms |
| Failover del replica set | 2.57 segundos |
| Ventas cargadas | 50000 |
| Distribucion shard1 | 25349 documentos |
| Distribucion shard2 | 24651 documentos |
| Consulta por folio | 1 shard |
| Consulta por sucursal | 2 shards |

La evidencia completa esta en `results/`
El detalle de cada archivo esta en `results/README.md`

## Problemas comunes

- El puerto 27017 esta ocupado usa los puertos de la tabla
- En el config server y los shards hay que pasar `--port` a mongosh
- Mongos debe arrancar despues de iniciar el config server
- Si el reparto de shards sale desigual espera al balanceador y vuelve a consultar
- Para borrar tambien los volumenes usa `docker compose down -v`

## Documentacion

Las respuestas y justificaciones se mantienen en local y se usan para redactar el reporte final
El repositorio publica solo el codigo los scripts y los resultados

## Autor

Angel Azael Fajardo Espino
ID 446917
Ingenieria en Sistemas Computacionales
Universidad Autonoma de Aguascalientes
