# TRANSCRIPCION para el portafolio final (Meta 5.2), no es un archivo original.
# Codigo copiado del anexo del reporte de la Meta 2.1, donde solo aparecia como texto.
# Se transcribio sin cambios de logica y se comprobo que se ejecuta con Python 3.14.0.

import math
import random
import statistics
import time

# Busqueda binaria iterativa
def busqueda_binaria(datos, objetivo):
    izquierda = 0
    derecha = len(datos) - 1

    while izquierda <= derecha:
        medio = (izquierda + derecha) // 2

        if datos[medio] == objetivo:
            return medio

        if datos[medio] < objetivo:
            izquierda = medio + 1
        else:
            derecha = medio - 1

    return -1

# Obtiene minimo y maximo
def min_max_lineal(datos):
    minimo = datos[0]
    maximo = datos[0]

    for i in range(1, len(datos)):
        valor = datos[i]

        if valor < minimo:
            minimo = valor

        if valor > maximo:
            maximo = valor

    return minimo, maximo

# Ordenamiento Merge Sort
def merge_sort(datos):
    if len(datos) <= 1:
        return datos[:]

    medio = len(datos) // 2

    izquierda = merge_sort(datos[:medio])
    derecha = merge_sort(datos[medio:])

    resultado = []

    i = 0
    j = 0

    while i < len(izquierda) and j < len(derecha):

        if izquierda[i] <= derecha[j]:
            resultado.append(izquierda[i])
            i += 1

        else:
            resultado.append(derecha[j])
            j += 1

    resultado.extend(izquierda[i:])
    resultado.extend(derecha[j:])

    return resultado

# Mide tiempo promedio por ejecucion
def medir_tiempo(funcion, argumentos, repeticiones, rondas=5):
    mediciones = []

    for _ in range(rondas):
        inicio = time.perf_counter_ns()

        for _ in range(repeticiones):
            funcion(*argumentos)

        fin = time.perf_counter_ns()

        tiempo_ms = (
            (fin - inicio)
            / repeticiones
            / 1_000_000
        )

        mediciones.append(tiempo_ms)

    return statistics.median(mediciones)

# Ejecuta pruebas de busqueda binaria
def probar_busqueda_binaria(n):
    datos = list(range(n))

    pruebas = [
        ("Centro", (n - 1) // 2),
        ("Ultimo", n - 1),
        ("Ausente", n + 1)
    ]

    print("\nBUSQUEDA BINARIA")
    print(f"Cantidad de datos: {n}")

    for nombre, objetivo in pruebas:

        tiempo = medir_tiempo(
            busqueda_binaria,
            (datos, objetivo),
            5000
        )

        print(
            f"{nombre:<10} "
            f"{tiempo:.6f} ms"
        )

# Ejecuta pruebas de minimo y maximo
def probar_min_max(n, aleatorios):
    pruebas = [
        ("Aleatorio", aleatorios),
        ("Ascendente", sorted(aleatorios)),
        (
            "Descendente",
            sorted(aleatorios, reverse=True)
        )
    ]

    print("\nMINIMO Y MAXIMO LINEAL")
    print(f"Cantidad de datos: {n}")

    repeticiones = 20

    if n >= 50000:
        repeticiones = 10

    for nombre, datos in pruebas:

        tiempo = medir_tiempo(
            min_max_lineal,
            (datos,),
            repeticiones
        )

        print(
            f"{nombre:<12} "
            f"{tiempo:.6f} ms"
        )

# Ejecuta pruebas de Merge Sort
def probar_merge_sort(n, aleatorios):
    pruebas = [
        ("Aleatorio", aleatorios),
        ("Ordenado", sorted(aleatorios)),
        (
            "Inverso",
            sorted(aleatorios, reverse=True)
        )
    ]

    print("\nMERGE SORT")
    print(f"Cantidad de datos: {n}")

    repeticiones = 3

    if n >= 50000:
        repeticiones = 1

    for nombre, datos in pruebas:

        tiempo = medir_tiempo(
            merge_sort,
            (datos,),
            repeticiones
        )

        print(
            f"{nombre:<10} "
            f"{tiempo:.6f} ms"
        )

# Muestra calculos teoricos
def mostrar_calculos(n):
    binaria = math.floor(
        math.log2(n)
    ) + 1

    min_max = 2 * (n - 1)

    merge = n * math.log2(n)

    print("\nCALCULO TEORICO")

    print(
        f"n = {n}"
    )

    print(
        "Busqueda binaria peor caso: "
        f"{binaria} comparaciones aprox."
    )

    print(
        "Minimo/Maximo: "
        f"{min_max} comparaciones"
    )

    print(
        "Merge Sort: "
        f"{merge:.0f} operaciones aprox."
    )

def main():
    random.seed(42)

    tamanos = [
        1000,
        10000,
        50000
    ]

    for n in tamanos:

        aleatorios = [
            random.randrange(
                0,
                n * 10
            )
            for _ in range(n)
        ]

        print(
            "\n================================"
        )

        print(
            f"PRUEBA CON {n} ELEMENTOS"
        )

        print(
            "================================"
        )

        probar_busqueda_binaria(n)

        probar_min_max(
            n,
            aleatorios
        )

        probar_merge_sort(
            n,
            aleatorios
        )

        mostrar_calculos(n)

if __name__ == "__main__":
    main()
