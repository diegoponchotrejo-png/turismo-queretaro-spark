# Big Data aplicado al turismo en Querétaro

Proyecto 8 de Big Data — Ingeniería en Datos e Inteligencia Artificial, Universidad Politécnica de Querétaro.

**Integrantes:** Franko Ignacio Del Toro Fernández y Diego Alfonso Trejo.

## Objetivo
Analizar demanda, ingresos brutos simulados y cancelaciones por municipio, alojamiento, temporada y canal. Datos 100% sintéticos, reproducibles con semilla 2026; no representan transacciones ni estadísticas reales. Las temporadas y probabilidades son supuestos de simulación, no hallazgos del turismo real.

## Entorno y estructura del proyecto

El notebook contiene las salidas de la ejecución con Spark 4.1.1, PySpark 4.1.1, Python 3.10 y Java 21. El generador crea los CSV localmente y el notebook los genera automáticamente cuando no existen. Los directorios `DATOS/` y `SALIDAS/` están excluidos del control de versiones mediante `.gitignore`. El streaming utiliza eventos sintéticos de muestra, no transacciones reales. Los ingresos se definen como tarifa por noche multiplicada por noches únicamente para reservaciones completadas; se excluyen cancelaciones y ausencias (sin penalización), no se incluyen impuestos, comisiones ni costos. Los rankings usan el mes de entrada. Las reservaciones de fines de 2025 pueden terminar en 2026; se atribuye el importe íntegro a la fecha de entrada.

## Generación del dataset

El archivo `generar_datos.py` construye dos conjuntos de datos sintéticos con Python, utilizando `random.Random(2026)` para reproducir la simulación.

| Archivo | Registros | Contenido |
| --- | ---: | --- |
| `alojamientos.csv` | 120 | Identificador, nombre, municipio, tipo, capacidad y tarifa base. |
| `reservaciones.csv` | 100,000 | Identificador de reservación y alojamiento, fechas, noches, huéspedes, canal, estado y tarifa por noche. |

Los alojamientos se distribuyen de manera uniforme entre ocho municipios (15 por municipio). Las fechas de entrada abarcan 2024 y 2025; abril, julio, agosto y diciembre tienen un peso de selección de 1.6 frente a 1.0 en los demás meses. La anticipación de cada reserva es de 0 a 90 días y la estancia es de 1 a 7 noches.

La tarifa base va de 650 a 3,000 MXN en incrementos de 50 pesos. Se multiplica por 1.18 en los meses de mayor demanda simulada y por 1.12 para entradas de viernes a domingo; ambos factores pueden combinarse. Los canales se seleccionan con pesos de 50, 35 y 15 para web directa, agencia en línea y teléfono, respectivamente. Sus probabilidades de cancelación son 10 %, 19 % y 7 %; la probabilidad de no presentarse es de 2.5 %.

Cada reservación toma el identificador de un alojamiento existente y genera una cantidad de huéspedes que no supera su capacidad. Esto permite relacionar ambos archivos sin duplicar los datos del catálogo. Los parámetros describen únicamente el escenario simulado y no estadísticas reales.

## Integración de datos y validación con Spark

Los CSV se cargan como DataFrames con esquemas explícitos: los identificadores y cantidades son enteros, las fechas son DATE y las tarifas son DECIMAL(12,2). La clave común es `alojamiento_id`, que es única en el catálogo y puede repetirse en las reservaciones (relación de uno a muchos).

Primero se utiliza un LEFT ANTI JOIN para identificar reservaciones sin un alojamiento asociado:

```python
assert r.join(a, "alojamiento_id", "left_anti").count() == 0
```

Después se utiliza un INNER JOIN para incorporar el nombre, municipio, tipo, capacidad y tarifa base del establecimiento:

```python
unido = r.join(a, "alojamiento_id", "inner").cache()
assert unido.count() == n_r
```

El resultado mostrado en el notebook conserva las 100,000 reservaciones. El uso de `cache()` facilita la reutilización del DataFrame en los análisis posteriores.

Antes y después del join se comprueba que no existan valores nulos, identificadores principales duplicados, fechas de entrada anteriores a la reserva, cantidades o tarifas no positivas, referencias inexistentes ni huéspedes por encima de la capacidad. Estas comprobaciones ayudan a evitar pérdidas o multiplicaciones de registros que afectarían los indicadores.

## Conteo de reservaciones mediante RDD

Se transforma cada estado en un par (estado, 1), se agrupan los valores mediante `reduceByKey` y se ordenan los resultados finales. El notebook compara el conteo con una agregación DataFrame y verifica que la suma coincida con las 100,000 reservaciones.

| Estado | Reservaciones |
| --- | ---: |
| Completada | 84,657 |
| Cancelada | 12,889 |
| No presentada | 2,454 |

La salida guardada muestra que se ejecutó la ruta PySpark RDD (`map` y `reduceByKey`). Existe una alternativa JavaRDD en caso de fallos del worker de Python. Los resultados permiten comprobar la consistencia del histórico antes de calcular ingresos y demanda por municipio.

## Resultados e interpretación

| Indicador | Resultado simulado |
| --- | ---: |
| Ingreso bruto total | $472,947,699.48 MXN |
| Tasa de cancelación | 12.89 % |
| Municipio con mayor ingreso | Colón ($71,498,185.24 MXN) |
| Canal con mayor cancelación | Agencia en línea (19.46 %) |
| Mes con mayor demanda | Diciembre de 2024 (5,817 reservaciones) |
| Eventos persistidos en streaming | 300 |

La concentración de reservas en los meses de mayor demanda y la tasa de cancelación superior de las agencias en línea son coherentes con los pesos y probabilidades definidos en el generador. Colón lidera los ingresos dentro de la simulación, pero este resultado no permite afirmar que sea el municipio con mayor ingreso turístico real.

## Alcance del proyecto

El notebook integra RDD, DataFrames, validación de datos, joins, agregaciones, funciones de ventana, Spark SQL, almacenamiento Parquet y Structured Streaming. Los rankings identifican los tres establecimientos con mayores ingresos por municipio y mes. La persistencia en Parquet conserva los 100,000 registros históricos, mientras que el flujo de muestra mantiene 300 identificadores únicos mediante un checkpoint independiente.

## Participación del equipo

- Franko Ignacio Del Toro Fernández: documentación del generador, esquemas, RDD, joins y controles de integridad.
- Diego Alfonso Trejo: indicadores, rankings, Spark SQL, Parquet y streaming.

## Conclusión

El proyecto demuestra cómo integrar y analizar información turística mediante Apache Spark, desde la generación del dataset hasta la obtención de indicadores y el procesamiento de eventos. Los resultados guardados en el notebook corresponden a una simulación reproducible y no a estadísticas oficiales.

**Referencia:** [Documentación de Apache Spark](https://spark.apache.org/docs/).
