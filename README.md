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

## Reparto sugerido (cada integrante realiza sus propios cambios y commits)
- Franco: revisar/adaptar generador, RDD, esquemas, control de integridad y joins. Verificar datos y explicar resultados.
- Diego: revisar/adaptar indicadores, rankings, Spark SQL, Parquet y streaming. Preparar interpretación y evidencias.
- Ambos: revisar el notebook final y defender su trabajo. No hacer commits en nombre de otra persona. Confirmar que las salidas reales estén guardadas en el notebook.

## Entrega
Incluir notebook ejecutado y README. Añadir el enlace real del repositorio al principio del notebook y exportar a PDF desde Jupyter (o imprimir la exportación HTML como PDF). El PDF se sube a Classroom; llevar una ejecución funcional a clase.
