# FarmaBajio - Ingenieria de Datos I

Repositorio del examen tercer parcial de la materia Ingenieria de Datos I
Caso FarmaBajio una cadena de farmacias con tres sucursales

El proyecto implementa modelado de datos en MongoDB replicacion y sharding con Docker

## Estado del proyecto

Fases 0 a 2 implementadas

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

## Documentacion

Las respuestas y justificaciones se mantienen en local y se usan para redactar el reporte final
El repositorio publica solo el codigo los scripts y los resultados

## Autor

Azael Fajardo
