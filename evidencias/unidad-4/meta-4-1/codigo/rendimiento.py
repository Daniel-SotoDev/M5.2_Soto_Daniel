import csv
import gc
import platform
import random
import statistics
import time

from grafo import Grafo

SEMILLA = 42
TAMANOS = [10, 100, 1000, 10000]
ARISTAS_POR_VERTICE = 3          # E aproximado = 3V (grafo disperso)
PESO_MIN, PESO_MAX = 1, 100      # pesos enteros no negativos
REPETICIONES = {10: 200, 100: 200, 1000: 50, 10000: 15}
ARCHIVO_CSV = "resultados_rendimiento.csv"


def generar_grafo_conexo(num_vertices, num_aristas, rng):
    """Arbol aleatorio (garantiza conexidad) mas aristas extra al azar."""
    g = Grafo()
    nombres = [f"V{i}" for i in range(num_vertices)]
    for nombre in nombres:
        g.agregar_vertice(nombre)
    # Cada vertice nuevo se une a uno anterior: V - 1 aristas
    for i in range(1, num_vertices):
        j = rng.randrange(i)
        g.agregar_arista(nombres[i], nombres[j], rng.randint(PESO_MIN, PESO_MAX))
    # Aristas extra sin duplicados ni lazos
    while g.numero_aristas() < num_aristas:
        u, v = rng.sample(nombres, 2)
        if not g.existe_arista(u, v):
            g.agregar_arista(u, v, rng.randint(PESO_MIN, PESO_MAX))
    return g


def medir(funcion, argumento, repeticiones):
    """Tiempos en ns de varias ejecuciones (con una de calentamiento)."""
    funcion(argumento)
    tiempos = []
    gc_activo = gc.isenabled()
    gc.disable()  # evita pausas del recolector durante la medicion
    try:
        for _ in range(repeticiones):
            inicio = time.perf_counter_ns()
            funcion(argumento)
            tiempos.append(time.perf_counter_ns() - inicio)
    finally:
        if gc_activo:
            gc.enable()
    return tiempos


def formato(ns):
    if ns < 1_000:
        return f"{ns:.0f} ns"
    if ns < 1_000_000:
        return f"{ns / 1_000:.2f} us"
    return f"{ns / 1_000_000:.2f} ms"


def main():
    rng = random.Random(SEMILLA)
    print(f"Python {platform.python_version()} | {platform.machine()}")
    print(f"Semilla: {SEMILLA} | E objetivo = {ARISTAS_POR_VERTICE}V | "
          f"pesos enteros en [{PESO_MIN}, {PESO_MAX}]\n")

    filas = []
    for n in TAMANOS:
        m = min(ARISTAS_POR_VERTICE * n, n * (n - 1) // 2)
        g = generar_grafo_conexo(n, m, rng)
        origen = "V0"
        reps = REPETICIONES[n]

        # Comprobacion: los tres algoritmos deben alcanzar todos los vertices
        assert len(g.bfs(origen)) == n
        assert len(g.dfs(origen)) == n
        assert len(g.dijkstra(origen)[0]) == n

        algoritmos = [
            ("BFS", g.bfs),
            ("DFS", g.dfs),
            ("Dijkstra", g.dijkstra),
        ]
        print(f"V = {n:>6}, E = {g.numero_aristas():>6}, repeticiones = {reps}")
        for nombre, funcion in algoritmos:
            tiempos = medir(funcion, origen, reps)
            mediana = statistics.median(tiempos)
            promedio = statistics.mean(tiempos)
            v_mas_e = n + g.numero_aristas()
            filas.append({
                "vertices": n,
                "aristas": g.numero_aristas(),
                "algoritmo": nombre,
                "repeticiones": reps,
                "mediana_ns": int(mediana),
                "promedio_ns": int(promedio),
                "minimo_ns": min(tiempos),
                "maximo_ns": max(tiempos),
                "mediana_ns_por_V_mas_E": round(mediana / v_mas_e, 2),
            })
            print(f"   {nombre:<9} mediana {formato(mediana):>10} | "
                  f"promedio {formato(promedio):>10} | "
                  f"ns/(V+E) {mediana / v_mas_e:7.2f}")
        print()

    with open(ARCHIVO_CSV, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)
    print(f"Resultados guardados en {ARCHIVO_CSV}")


if __name__ == "__main__":
    main()
