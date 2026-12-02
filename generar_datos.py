"""Genera datos ficticios reproducibles. Python 3.10+, sin dependencias."""
import csv
import random
from pathlib import Path
from datetime import date, timedelta

BASE = Path(__file__).resolve().parent
DATOS = BASE / 'DATOS'
MUNICIPIOS = ['Querétaro', 'Tequisquiapan', 'Colón', 'Ezequiel Montes', 'Jalpan de Serra', 'Cadereyta de Montes', 'San Juan del Río', 'Amealco de Bonfil']
TIPOS = ['Hotel', 'Cabaña', 'Villa', 'Departamento', 'Casa rural']
CANALES = ['Web directa', 'Agencia en línea', 'Teléfono']


def guardar(nombre, columnas, filas):
    with (DATOS / nombre).open('w', encoding='utf-8', newline='') as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(columnas)
        escritor.writerows(filas)


def main():
    rng = random.Random(2026)
    DATOS.mkdir(exist_ok=True)
    alojamientos = []
    for i in range(120):
        municipio = MUNICIPIOS[i % len(MUNICIPIOS)]
        tipo = rng.choice(TIPOS)
        capacidad = rng.choice([2, 4, 6, 8])
        tarifa = rng.randrange(650, 3001, 50)
        alojamientos.append((i + 1, f'Alojamiento {i + 1:03d}', municipio, tipo, capacidad, tarifa))
    guardar('alojamientos.csv', ['alojamiento_id', 'nombre', 'municipio', 'tipo', 'capacidad', 'tarifa_base_mxn'], alojamientos)
    inicio = date(2024, 1, 1)
    dias = (date(2026, 1, 1) - inicio).days
    pesos_dias = [1.6 if (inicio + timedelta(days=i)).month in (4, 7, 8, 12) else 1.0 for i in range(dias)]
    fechas = rng.choices(range(dias), weights=pesos_dias, k=100_000)
    filas = []
    for i, dia in enumerate(fechas, 1):
        a = rng.choice(alojamientos)
        entrada = inicio + timedelta(days=dia)
        noches = rng.choices([1, 2, 3, 4, 5, 6, 7], [24, 35, 18, 10, 7, 4, 2])[0]
        anticipacion = rng.randint(0, 90)
        canal = rng.choices(CANALES, [50, 35, 15])[0]
        p_cancel = {'Web directa': .10, 'Agencia en línea': .19, 'Teléfono': .07}[canal]
        u = rng.random()
        estado = 'Cancelada' if u < p_cancel else ('No presentada' if u < p_cancel + .025 else 'Completada')
        factor = (1.18 if entrada.month in (4, 7, 8, 12) else 1) * (1.12 if entrada.weekday() >= 4 else 1)
        tarifa = round(a[5] * factor, 2)
        filas.append((i, a[0], entrada - timedelta(days=anticipacion), entrada, noches, rng.randint(1, a[4]), canal, estado, tarifa))
    guardar('reservaciones.csv', ['reservacion_id', 'alojamiento_id', 'fecha_reserva', 'fecha_entrada', 'noches', 'huespedes', 'canal', 'estado', 'tarifa_noche_mxn'], filas)
    print(f'Generadas {len(filas):,} reservaciones y {len(alojamientos)} alojamientos en {DATOS}')


if __name__ == '__main__':
    main()
