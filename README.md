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

## Reparto sugerido (cada integrante realiza sus propios cambios y commits)
- Franco: revisar/adaptar generador, RDD, esquemas, control de integridad y joins. Verificar datos y explicar resultados.
- Diego: revisar/adaptar indicadores, rankings, Spark SQL, Parquet y streaming. Preparar interpretación y evidencias.
- Ambos: revisar el notebook final y defender su trabajo. No hacer commits en nombre de otra persona. Confirmar que las salidas reales estén guardadas en el notebook.

## Entrega
Incluir notebook ejecutado y README. Añadir el enlace real del repositorio al principio del notebook y exportar a PDF desde Jupyter (o imprimir la exportación HTML como PDF). El PDF se sube a Classroom; llevar una ejecución funcional a clase.
