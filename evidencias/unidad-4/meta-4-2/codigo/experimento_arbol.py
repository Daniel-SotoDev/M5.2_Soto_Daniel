import csv
import random
import statistics
import sys
import time
import tracemalloc

from arbol_bst import ArbolBinarioBusqueda, Nodo

TAMANOS = [100, 1_000, 10_000]
REPETICIONES = 101          # mediciones independientes por busqueda
LLAMADAS_POR_MEDICION = 50  # busquedas seguidas dentro de cada medicion
REPETICIONES_CONSTRUCCION = 5
CALENTAMIENTO = 500         # busquedas previas que no se miden
SEMILLA = 42
ARCHIVO_CSV = "resultados_arbol.csv"


def orden_equilibrado(claves):
    """Ordena las claves de modo que cada mediana se inserte antes que sus mitades.

    Se usa una pila en lugar de recursion para mantener el codigo estable.
    """
    resultado = []
    pila = [(0, len(claves) - 1)]
    while pila:
        inicio, fin = pila.pop()
        if inicio > fin:
            continue
        medio = (inicio + fin) // 2
        resultado.append(claves[medio])
        pila.append((medio + 1, fin))
        pila.append((inicio, medio - 1))
    return resultado


def generar_ordenes(n):
    claves = [2 * i for i in range(1, n + 1)]
    aleatorio = claves[:]
    random.Random(SEMILLA).shuffle(aleatorio)
    return {
        "equilibrado": orden_equilibrado(claves),
        "aleatorio": aleatorio,
        "degenerado": claves[:],
    }


def construir(orden):
    arbol = ArbolBinarioBusqueda()
    for valor in orden:
        arbol.insertar(valor)
    return arbol


def nodo_mas_profundo(arbol):
    """Ultimo nodo del recorrido por niveles: esta en el nivel mas bajo."""
    return arbol.por_niveles()[-1]


def medir_busqueda(arbol, objetivo):
    """Devuelve una lista de tiempos en ns por busqueda individual."""
    buscar = arbol.buscar
    rango = range(LLAMADAS_POR_MEDICION)
    # Calentamiento: estas llamadas no se miden
    for _ in range(CALENTAMIENTO):
        buscar(objetivo)
    tiempos = []
    for _ in range(REPETICIONES):
        inicio = time.perf_counter_ns()
        for _ in rango:
            buscar(objetivo)
        fin = time.perf_counter_ns()
        tiempos.append((fin - inicio) / LLAMADAS_POR_MEDICION)
    return tiempos


def medir_construccion(orden):
    tiempos = []
    for _ in range(REPETICIONES_CONSTRUCCION):
        inicio = time.perf_counter_ns()
        construir(orden)
        tiempos.append(time.perf_counter_ns() - inicio)
    return tiempos


def prueba_recursion():
    """Muestra el efecto del limite de recursion en un arbol degenerado."""
    limite = sys.getrecursionlimit()
    print(f"\nLimite de recursion de Python: {limite}")
    for n in (500, 1_000, 2_000):
        arbol = construir(generar_ordenes(n)["degenerado"])
        try:
            arbol.inorden()
            recursivo = "correcto"
        except RecursionError:
            recursivo = "RecursionError"
        iterativo = arbol.inorden_iterativo() == sorted(arbol.inorden_iterativo())
        print(f"  degenerado n={n:>5}, altura={arbol.altura():>5}: "
              f"inorden recursivo -> {recursivo}; "
              f"inorden iterativo ordenado -> {iterativo}")


def memoria_asignada(crear, n):
    """Bytes asignados por tracemalloc al crear n objetos y mantenerlos vivos."""
    tracemalloc.start()
    inicio, _ = tracemalloc.get_traced_memory()
    objetos = [crear(i) for i in range(n)]
    fin, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    del objetos
    return fin - inicio


def prueba_memoria():
    """Memoria de los nodos: tamano directo y memoria asignada."""

    class NodoSinSlots:
        def __init__(self, valor):
            self.valor = valor
            self.izquierdo = None
            self.derecho = None

    n = 10_000
    print("\nMemoria por nodo:")
    print(f"  sys.getsizeof(Nodo con __slots__): {sys.getsizeof(Nodo(10))} bytes "
          f"(tamano directo, sin contar la clave)")
    print(f"  sys.getsizeof(entero 20000)      : {sys.getsizeof(20000)} bytes")
    con = memoria_asignada(Nodo, n)
    sin = memoria_asignada(NodoSinSlots, n)
    print(f"  tracemalloc, {n} Nodo con __slots__ : {con:,} bytes "
          f"({con / n:.1f} por nodo, incluye la lista que los guarda)")
    print(f"  tracemalloc, {n} Nodo sin __slots__ : {sin:,} bytes "
          f"({sin / n:.1f} por nodo, incluye la lista que los guarda)")

    claves = [2 * i for i in range(1, n + 1)]
    orden = orden_equilibrado(claves)
    tracemalloc.start()
    inicio, _ = tracemalloc.get_traced_memory()
    arbol = construir(orden)
    fin, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"  tracemalloc, BST de {n} nodos (claves ya creadas): "
          f"{fin - inicio:,} bytes ({(fin - inicio) / len(arbol):.1f} por nodo)")


def main():
    print(f"Python {sys.version.split()[0]}")
    print(f"Repeticiones por busqueda: {REPETICIONES} x {LLAMADAS_POR_MEDICION} llamadas")
    filas = []
    for n in TAMANOS:
        for escenario, orden in generar_ordenes(n).items():
            arbol = construir(orden)
            assert arbol.inorden_iterativo() == sorted(orden)
            altura = arbol.altura()

            t_cons = medir_construccion(orden)
            filas.append({
                "tamano": n, "escenario": escenario, "altura": altura,
                "operacion": "construccion", "objetivo": "n inserciones",
                "valor": "", "resultado": "", "comparaciones": "",
                "repeticiones": REPETICIONES_CONSTRUCCION,
                "mediana_ns": round(statistics.median(t_cons)),
                "promedio_ns": round(statistics.mean(t_cons)),
                "minimo_ns": round(min(t_cons)),
                "maximo_ns": round(max(t_cons)),
            })
            print(f"\nn={n}, escenario={escenario}, altura={altura}, "
                  f"construccion mediana={statistics.median(t_cons) / 1e6:.2f} ms")

            profundo = nodo_mas_profundo(arbol)
            objetivos = [
                ("raiz", arbol.raiz.valor),
                ("profundo", profundo),
                ("inexistente", profundo + 1),
            ]
            for nombre, valor in objetivos:
                encontrado, ruta = arbol.ruta_busqueda(valor)
                tiempos = medir_busqueda(arbol, valor)
                fila = {
                    "tamano": n, "escenario": escenario, "altura": altura,
                    "operacion": "busqueda", "objetivo": nombre,
                    "valor": valor, "resultado": encontrado,
                    "comparaciones": len(ruta),
                    "repeticiones": REPETICIONES,
                    "mediana_ns": round(statistics.median(tiempos), 1),
                    "promedio_ns": round(statistics.mean(tiempos), 1),
                    "minimo_ns": round(min(tiempos), 1),
                    "maximo_ns": round(max(tiempos), 1),
                }
                filas.append(fila)
                print(f"  {nombre:<11} valor={valor:<6} encontrado={str(encontrado):<5} "
                      f"comparaciones={len(ruta):<6} mediana={fila['mediana_ns']:>10} ns "
                      f"promedio={fila['promedio_ns']:>10} ns")

    with open(ARCHIVO_CSV, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)
    print(f"\nResultados guardados en {ARCHIVO_CSV}")

    prueba_recursion()
    prueba_memoria()


if __name__ == "__main__":
    main()
