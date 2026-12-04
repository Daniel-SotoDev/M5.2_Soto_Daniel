import csv
import platform
import random
import statistics
import sys
import time

from bubble_sort import bubble_sort
from selection_sort import selection_sort
from insertion_sort import insertion_sort

ALGORITMOS = [
    ("Bubble Sort", bubble_sort),
    ("Selection Sort", selection_sort),
    ("Insertion Sort", insertion_sort),
]
TAMANOS = [100, 500, 1000, 2000, 5000, 10000]
TAMANO_CASOS_ESPECIALES = 2000
REPETICIONES = 3
LIMITE_SEGUNDOS = 30.0
ARCHIVO_CSV = "resultados_ordenamientos.csv"


def probar_casos_especiales():
    # Verifica los algoritmos con casos limite
    casos = {
        "lista vacia": [],
        "un elemento": [7],
        "ya ordenada": [1, 2, 3, 4, 5, 6],
        "orden inverso": [6, 5, 4, 3, 2, 1],
        "repetidos": [4, 1, 4, 2, 1, 4, 3],
        "aleatoria": [random.randint(-50, 50) for _ in range(30)],
    }
    print("Pruebas de correccion")
    todo_correcto = True
    for nombre_caso, datos in casos.items():
        for nombre, funcion in ALGORITMOS:
            resultado = funcion(datos[:])
            correcto = resultado == sorted(datos)
            todo_correcto = todo_correcto and correcto
            estado = "OK" if correcto else "ERROR"
            print(f"  {nombre_caso:<14} {nombre:<15} {estado}")
    print()
    return todo_correcto


def medir(funcion, datos_base):
    # Mide el tiempo de ejecucion con una copia independiente
    copia = datos_base[:]
    inicio = time.perf_counter()
    resultado = funcion(copia)
    fin = time.perf_counter()
    duracion = fin - inicio
    correcto = resultado == sorted(datos_base)
    return duracion, correcto


def ejecutar_prueba(prueba, tipo, n, datos_base, descartados, filas):
    # Ejecuta los tres algoritmos con la misma lista base
    for nombre, funcion in ALGORITMOS:
        if nombre in descartados:
            print(f"  {nombre:<15} n={n:>6}  descartado por tiempo excesivo")
            filas.append([prueba, tipo, n, nombre, "", "", "", "descartado"])
            continue
        tiempos = []
        correcto = True
        for _ in range(REPETICIONES):
            duracion, ok = medir(funcion, datos_base)
            tiempos.append(duracion)
            correcto = correcto and ok
            if not ok or duracion > LIMITE_SEGUNDOS:
                break
        mediana_ms = statistics.median(tiempos) * 1000
        estado = "correcto" if correcto else "INCORRECTO"
        print(f"  {nombre:<15} n={n:>6}  mediana={mediana_ms:>12.3f} ms"
              f"  ejecuciones={len(tiempos)}  {estado}")
        filas.append([prueba, tipo, n, nombre, len(tiempos),
                      f"{mediana_ms:.3f}",
                      ";".join(f"{t * 1000:.3f}" for t in tiempos), estado])
        if not correcto:
            raise SystemExit(f"Error: {nombre} no ordeno correctamente")
        if max(tiempos) > LIMITE_SEGUNDOS:
            descartados.add(nombre)


def main():
    random.seed(42)
    print("Python", sys.version.split()[0], "-", platform.platform())
    print("Repeticiones por prueba:", REPETICIONES, "(se reporta la mediana)")
    print()

    if not probar_casos_especiales():
        raise SystemExit("Error en las pruebas de correccion")

    filas = []

    # Compara el orden inicial con el mismo tamano
    n = TAMANO_CASOS_ESPECIALES
    listas = [
        ("aleatorio", [random.randint(0, 100000) for _ in range(n)]),
        ("ordenado", list(range(n))),
        ("inverso", list(range(n, 0, -1))),
    ]
    for tipo, datos_base in listas:
        print(f"Orden inicial: {tipo} (n={n})")
        ejecutar_prueba("orden_inicial", tipo, n, datos_base, set(), filas)
        print()

    # Ejecuta las pruebas con datos aleatorios
    print("Datos aleatorios con diferentes tamanos")
    descartados = set()
    for n in TAMANOS:
        # Genera una sola lista base por tamano
        datos_base = [random.randint(0, 100000) for _ in range(n)]
        ejecutar_prueba("tamanos", "aleatorio", n, datos_base, descartados, filas)
    print()

    with open(ARCHIVO_CSV, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["prueba", "tipo_datos", "n", "algoritmo", "ejecuciones",
                           "mediana_ms", "tiempos_ms", "estado"])
        escritor.writerows(filas)
    print("Resultados guardados en", ARCHIVO_CSV)


if __name__ == "__main__":
    main()
