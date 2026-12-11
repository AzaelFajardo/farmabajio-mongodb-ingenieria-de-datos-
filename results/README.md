# Evidencia de resultados

Cada archivo guarda la salida real de un comando ejecutado durante el examen

| Archivo | Seccion | Contenido |
|---|---|---|
| seed_recetas.txt | II | Carga de 10000 recetas y ejemplo de documento |
| validacion_demo.txt | II | Rechazo de recetas incompletas y aceptacion de una receta valida |
| benchmark_consola.txt | II | Comparacion del indice antes y despues |
| benchmark_resumen.json | II | Metricas del benchmark en formato JSON |
| explain_antes.json | II | Explain completo sin indice |
| explain_despues.json | II | Explain completo con indice |
| consulta_paciente.txt | II | Consulta de recetas por paciente |
| rs_init.txt | III | Estado inicial del replica set |
| rs_datos.txt | III | Insercion de recetas en el primario |
| rs_lectura_secundario.txt | III | Lectura de recetas desde un secundario |
| failover.txt | III | Apagado del primario eleccion y reinicio |
| rs_post_failover_primario.txt | III | Escritura en el nuevo primario |
| rs_post_failover_tercero.txt | III | Replicacion de la escritura al tercer nodo |
| sharding_cfg_init.txt | IV | Estado del config server |
| sharding_shard1_init.txt | IV | Estado del shard1 |
| sharding_shard2_init.txt | IV | Estado del shard2 |
| sharding_init.txt | IV | Alta de shards y shard key |
| sharding_status.txt | IV | Shards clave y chunks por shard |
| sharding_seed_ventas.txt | IV | Carga de 50000 ventas y reparto |
| sharding_distribution.txt | IV | Distribucion nativa de MongoDB |
| sharding_consultas.txt | IV | Consulta por folio contra consulta por sucursal |
| sharding_consultas.json | IV | Resumen de consultas y distribucion |
| sharding_explain_folio.json | IV | Explain de la consulta dirigida |
| sharding_explain_sucursal.json | IV | Explain de la consulta scatter gather |
