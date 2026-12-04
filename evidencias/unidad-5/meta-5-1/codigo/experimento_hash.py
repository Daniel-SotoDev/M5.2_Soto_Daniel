import csv
import platform
import random
import statistics
import time

from tabla_hash import Producto, TablaHash, busqueda_secuencial

SEMILLA = 42
TAMANOS = [100, 1000, 10000]
CONSULTAS = 500        # busquedas por medicion
REPETICIONES = 21
REP_INSERCION = 7
CSV_BUSQUEDA = "resultados_hash.csv"
CSV_INSERCION = "resultados_insercion.csv"


def crear_productos(codigos):
    return [Producto(c, f"Producto {c}", "Simulado", round(10 + c % 900 / 10, 2)) for c in codigos]


def preparar(n, rng):
    # Escenario A: codigos sin patron, la tabla crece sola
    codigos_a = rng.sample(range(100000, 1000000), n)
    productos_a = crear_productos(codigos_a)
    tabla_a = TablaHash()
    for p in productos_a:
        tabla_a.insertar(p)
    existentes_a = rng.choices(codigos_a, k=CONSULTAS)
    inexistentes_a = []
    while len(inexistentes_a) < CONSULTAS:
        c = rng.randrange(100000, 1000000)
        if not tabla_a.contiene(c):
            inexistentes_a.append(c)

    # Escenario B: misma capacidad que A, pero todas las claves en una cubeta
    capacidad = tabla_a.capacidad
    codigos_b = [7 + i * capacidad for i in range(n)]
    tabla_b = TablaHash(capacidad=capacidad, redimensionar=False)
    for p in crear_productos(codigos_b):
        tabla_b.insertar(p)
    existentes_b = rng.choices(codigos_b, k=CONSULTAS)
    inexistentes_b = [7 + (n + j) * capacidad for j in range(CONSULTAS)]

    return [
        {"escenario": "A_favorable", "estructura": tabla_a, "tabla": tabla_a,
         "consultas": {"existente": existentes_a, "inexistente": inexistentes_a}},
        {"escenario": "B_colisiones", "estructura": tabla_b, "tabla": tabla_b,
         "consultas": {"existente": existentes_b, "inexistente": inexistentes_b}},
        {"escenario": "Lista_secuencial", "estructura": productos_a, "tabla": tabla_a,
         "consultas": {"existente": existentes_a, "inexistente": inexistentes_a}},
    ]


def comparaciones_promedio(caso, consultas):
    if caso["escenario"] == "Lista_secuencial":
        lista = caso["estructura"]
        total = 0
        for c in consultas:
            for i, p in enumerate(lista, 1):
                if p.codigo == c:
                    total += i
                    break
            else:
                total += len(lista)
        return total / len(consultas)
    tabla = caso["estructura"]
    return sum(tabla.buscar_con_comparaciones(c)[1] for c in consultas) / len(consultas)


def tiempo_por_busqueda(caso, consultas):
    estructura = caso["estructura"]
    if caso["escenario"] == "Lista_secuencial":
        inicio = time.perf_counter_ns()
        for c in consultas:
            busqueda_secuencial(estructura, c)
        fin = time.perf_counter_ns()
    else:
        buscar = estructura.buscar
        inicio = time.perf_counter_ns()
        for c in consultas:
            buscar(c)
        fin = time.perf_counter_ns()
    return (fin - inicio) / len(consultas)


def medir_insercion(n, rng):
    """Construccion desde capacidad 10 contra una tabla ya dimensionada."""
    codigos = rng.sample(range(100000, 1000000), n)
    productos = crear_productos(codigos)
    final = TablaHash()
    for p in productos:
        final.insertar(p)
    tiempos = {"con_redimensionamiento": [], "capacidad_previa": []}
    for _ in range(REP_INSERCION):
        for modo in tiempos:
            if modo == "con_redimensionamiento":
                tabla = TablaHash()
            else:
                tabla = TablaHash(capacidad=final.capacidad)
            inicio = time.perf_counter_ns()
            for p in productos:
                tabla.insertar(p)
            tiempos[modo].append(time.perf_counter_ns() - inicio)
    filas = []
    for modo, valores in tiempos.items():
        filas.append({
            "registros": n, "modo": modo,
            "capacidad_final": final.capacidad,
            "redimensionamientos": len(final.historial) if modo == "con_redimensionamiento" else 0,
            "repeticiones": REP_INSERCION,
            "tiempo_total_mediana_ms": round(statistics.median(valores) / 1e6, 3),
            "tiempo_por_insercion_mediana_ns": round(statistics.median(valores) / n, 1),
            "tiempo_por_insercion_promedio_ns": round(statistics.mean(valores) / n, 1),
        })
    return filas


def main():
    print(f"Python {platform.python_version()} - {platform.system()} {platform.release()}")
    print(f"Semilla {SEMILLA}, {CONSULTAS} busquedas por medicion, {REPETICIONES} repeticiones\n")
    rng = random.Random(SEMILLA)

    filas = []
    for n in TAMANOS:
        casos = preparar(n, rng)
        tiempos = {(c["escenario"], t): [] for c in casos for t in ("existente", "inexistente")}
        for caso in casos:           # calentamiento
            for tipo, consultas in caso["consultas"].items():
                tiempo_por_busqueda(caso, consultas)
        # Casos intercalados en cada repeticion
        for _ in range(REPETICIONES):
            for caso in casos:
                for tipo, consultas in caso["consultas"].items():
                    tiempos[(caso["escenario"], tipo)].append(tiempo_por_busqueda(caso, consultas))
        for caso in casos:
            tabla = caso["tabla"]
            es_lista = caso["escenario"] == "Lista_secuencial"
            for tipo, consultas in caso["consultas"].items():
                valores = tiempos[(caso["escenario"], tipo)]
                fila = {
                    "escenario": caso["escenario"],
                    "registros": n,
                    "capacidad": "" if es_lista else tabla.capacidad,
                    "factor_carga": "" if es_lista else round(tabla.factor_carga(), 4),
                    "colisiones": "" if es_lista else tabla.contar_colisiones(),
                    "cubeta_mas_larga": "" if es_lista else tabla.cubeta_mas_larga(),
                    "cubetas_vacias": "" if es_lista else tabla.cubetas_vacias(),
                    "redimensionamientos": "" if es_lista else len(tabla.historial),
                    "tipo_busqueda": tipo,
                    "comparaciones_promedio": round(comparaciones_promedio(caso, consultas), 2),
                    "repeticiones": REPETICIONES,
                    "tiempo_mediana_ns": round(statistics.median(valores), 1),
                    "tiempo_promedio_ns": round(statistics.mean(valores), 1),
                }
                filas.append(fila)
                print(f"{fila['escenario']:<17} n={n:>6,}  cap={str(fila['capacidad']):>6}  "
                      f"alfa={str(fila['factor_carga']):>6}  colisiones={str(fila['colisiones']):>5}  "
                      f"{tipo:<11}  comparaciones={fila['comparaciones_promedio']:>9,.2f}  "
                      f"mediana={fila['tiempo_mediana_ns']:>12,.1f} ns  promedio={fila['tiempo_promedio_ns']:>12,.1f} ns")
        print()

    with open(CSV_BUSQUEDA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)

    print("Insercion (mediana de 7 repeticiones):")
    filas_ins = []
    for n in TAMANOS:
        for fila in medir_insercion(n, rng):
            filas_ins.append(fila)
            print(f"  n={n:>6,}  {fila['modo']:<23} capacidad final={fila['capacidad_final']:>6}  "
                  f"redimensionamientos={fila['redimensionamientos']:>2}  "
                  f"total={fila['tiempo_total_mediana_ms']:>8.3f} ms  "
                  f"por insercion={fila['tiempo_por_insercion_mediana_ns']:>8.1f} ns")
    with open(CSV_INSERCION, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas_ins[0]))
        w.writeheader()
        w.writerows(filas_ins)
    print(f"\nResultados guardados en {CSV_BUSQUEDA} y {CSV_INSERCION}")


if __name__ == "__main__":
    main()
