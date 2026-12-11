# FarmaBajio - Ingenieria de Datos I

Repositorio del examen tercer parcial de la materia Ingenieria de Datos I
Caso FarmaBajio una cadena de farmacias con tres sucursales

El proyecto implementa modelado de datos en MongoDB replicacion y sharding con Docker

## Estado del proyecto

Fases 0 a 4 implementadas

## Requisitos

- Docker Desktop con al menos 6 GB de RAM
- Docker Compose v2 o superior
- Git
- Python 3.12 con pip

## Estructura del repositorio

```
docs/       Respuestas locales usadas para el reporte
docker/     Archivos compose por laboratorio
mongosh/    Scripts de inicializacion y consultas
scripts/    Seeds y automatizacion en Python
results/    Salidas de comandos y metricas
report/     Reporte Word PDF y capturas
```

## Laboratorios

| Carpeta | Laboratorio | Seccion |
|---|---|---|
| docker/standalone | MongoDB local | II |
| docker/replica-set | Replica set de 3 nodos | III |
| docker/sharding | Cluster con 2 shards | IV |

## Como ejecutar

### Dependencias de Python

```powershell
py -3.12 -m pip install pymongo
```

### Seccion II MongoDB local

El puerto local 27027 se usa porque el 27017 esta ocupado por otro proyecto de la maquina

```powershell
docker compose -f docker/standalone/docker-compose.yml up -d
docker exec fb-standalone mongosh --quiet --file /scripts/02_recetas_setup.js
py -3.12 scripts/01_seed_recetas.py --reset --count 10000
py -3.12 scripts/03_validacion_demo.py
py -3.12 scripts/02_benchmark_indice.py --queries 1000
```

Los resultados quedan en `results/`

Para apagar el laboratorio

```powershell
docker compose -f docker/standalone/docker-compose.yml down
```

### Seccion III Replica set

Los puertos locales 27117 27118 y 27119 se usan para no chocar con el 27017 de otro proyecto

```powershell
docker compose -f docker/replica-set/docker-compose.yml up -d
docker exec fb-rs1 mongosh --quiet --file /scripts/03_rs_init.js
docker exec fb-rs1 mongosh --quiet --file /scripts/03_rs_datos.js
docker exec fb-rs2 mongosh --quiet --file /scripts/03_rs_read_secondary.js
powershell -ExecutionPolicy Bypass -File scripts/03_replica_demo.ps1
```

El failover detiene el primario y lo vuelve a encender
Los resultados quedan en `results/failover.txt`

Para apagar el laboratorio

```powershell
docker compose -f docker/replica-set/docker-compose.yml down
```

### Seccion IV Sharding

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

Los resultados quedan en `results/`

Para apagar el laboratorio

```powershell
docker compose -f docker/sharding/docker-compose.yml down
```

## Documentacion

Las respuestas y justificaciones se mantienen en local y se usan para redactar el reporte final
El repositorio publica solo el codigo los scripts y los resultados

## Autor

Azael Fajardo
