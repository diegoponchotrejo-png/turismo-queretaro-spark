# Big Data aplicado al turismo en Querétaro

Proyecto académico de PySpark. Equipo: Franco y Diego (completar apellidos si se requieren).

## Objetivo
Analizar demanda, ingresos brutos simulados y cancelaciones por municipio, alojamiento, temporada y canal. Datos 100% sintéticos, reproducibles con semilla 2026; no representan transacciones ni estadísticas reales. Las temporadas y probabilidades son supuestos de simulación, no hallazgos del turismo real.

## Ejecución
1. En una terminal situada en esta carpeta, ejecutar `python generar_datos.py`.
2. Usar un entorno con PySpark (preferentemente el kernel spark-local ya configurado); si se necesita, instalar dependencias con `python -m pip install -r requirements.txt` y configurar una versión de Java compatible con la versión de Spark.
3. Ejecutar `jupyter lab` y abrir `Turismo_Queretaro.ipynb`. Seleccionar el kernel que tenga PySpark. Ejecutar todas las celdas de arriba abajo. El notebook debe estar en la carpeta raíz del proyecto.
4. Revisar resultados y agregar interpretaciones propias. En la sección de streaming se procesan archivos sintéticos de muestra, no pagos ni eventos reales.

No subir DATOS/ ni SALIDAS/ al repositorio. El generador crea los CSV localmente. Los ingresos se definen como tarifa por noche multiplicada por noches únicamente para reservaciones completadas; se excluyen cancelaciones y ausencias (sin penalización), no se incluyen impuestos, comisiones ni costos. Los rankings usan el mes de entrada. Las reservaciones de fines de 2025 pueden terminar en 2026; se atribuye el importe íntegro a la fecha de entrada.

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

## Reparto sugerido (cada integrante realiza sus propios cambios y commits)
- Franco: revisar/adaptar generador, RDD, esquemas, control de integridad y joins. Verificar datos y explicar resultados.
- Diego: revisar/adaptar indicadores, rankings, Spark SQL, Parquet y streaming. Preparar interpretación y evidencias.
- Ambos: revisar el notebook final y defender su trabajo. No hacer commits en nombre de otra persona. Confirmar que las salidas reales estén guardadas en el notebook.

## Entrega
Incluir notebook ejecutado y README. Añadir el enlace real del repositorio al principio del notebook y exportar a PDF desde Jupyter (o imprimir la exportación HTML como PDF). El PDF se sube a Classroom; llevar una ejecución funcional a clase.
