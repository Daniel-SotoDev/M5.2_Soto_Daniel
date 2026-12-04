"""
Experimento de busqueda secuencial, binaria e interpolada.

A: datos ordenados. B: datos desordenados (binaria e interpolada se miden
como ordenamiento + busqueda). C: datos ordenados no uniformes (i**3).
Salidas: resultados_busquedas.csv y resultados_terminal.txt
"""

import csv
import gc
import os
import platform
import random
import statistics
import sys
import time
from datetime import datetime

from busqueda_secuencial import busqueda_secuencial, busqueda_secuencial_con_conteo
from busqueda_binaria import busqueda_binaria, busqueda_binaria_con_conteo
from busqueda_interpolada import busqueda_interpolada, busqueda_interpolada_con_conteo

SEMILLA = 42
TAMANOS = [1_000, 10_000, 100_000, 500_000, 1_000_000]

ALGORITMOS = {
    "Secuencial": (busqueda_secuencial, busqueda_secuencial_con_conteo),
    "Binaria": (busqueda_binaria, busqueda_binaria_con_conteo),
    "Interpolada": (busqueda_interpolada, busqueda_interpolada_con_conteo),
}

CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_CSV = os.path.join(CARPETA, "resultados_busquedas.csv")
ARCHIVO_TXT = os.path.join(CARPETA, "resultados_terminal.txt")

lineas_salida = []


def mostrar(texto=""):
    """Imprime y guarda la linea."""
    print(texto)
    lineas_salida.append(texto)


def repeticiones_para(n):
    """Repeticiones segun el tamano."""
    if n <= 10_000:
        return 50
    if n <= 100_000:
        return 30
    return 20


def formato_tiempo(ns):
    """Convierte ns a ns, us o ms."""
    if ns < 1_000:
        return f"{ns:.0f} ns"
    if ns < 1_000_000:
        return f"{ns / 1_000:.2f} us"
    return f"{ns / 1_000_000:.2f} ms"


def resumen(tiempos):
    return {
        "mediana": statistics.median(tiempos),
        "promedio": statistics.mean(tiempos),
        "minimo": min(tiempos),
        "maximo": max(tiempos),
    }


def medir(funcion, datos, objetivo, repeticiones):
    """Regresa los tiempos en ns de varias ejecuciones."""
    funcion(datos, objetivo)  # calentamiento (no se mide)
    tiempos = []
    for _ in range(repeticiones):
        inicio = time.perf_counter_ns()
        funcion(datos, objetivo)
        tiempos.append(time.perf_counter_ns() - inicio)
    return tiempos


def medir_ordenamiento_y_busqueda(funcion, datos_desordenados, objetivo, repeticiones):
    """Ordena una copia y busca. Regresa tiempos de orden, busqueda y total."""
    t_orden, t_busq, t_total = [], [], []
    for _ in range(repeticiones):
        inicio = time.perf_counter_ns()
        copia_ordenada = sorted(datos_desordenados)   # nueva lista ordenada
        medio = time.perf_counter_ns()
        funcion(copia_ordenada, objetivo)
        fin = time.perf_counter_ns()
        t_orden.append(medio - inicio)
        t_busq.append(fin - medio)
        t_total.append(fin - inicio)
        del copia_ordenada
    return t_orden, t_busq, t_total


def nombre_procesador():
    """Nombre del procesador sin librerias externas."""
    try:
        if sys.platform == "win32":
            import winreg
            clave = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                   r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            return winreg.QueryValueEx(clave, "ProcessorNameString")[0].strip()
        if os.path.exists("/proc/cpuinfo"):
            with open("/proc/cpuinfo", encoding="utf-8") as f:
                for linea in f:
                    if linea.startswith("model name"):
                        return linea.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "No disponible"


def memoria_ram_gb():
    """Memoria RAM total (solo Windows)."""
    if sys.platform != "win32":
        return "No disponible"
    import ctypes

    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

    estado = MEMORYSTATUSEX()
    estado.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(estado))
    return f"{estado.ullTotalPhys / 1024 ** 3:.1f} GB"


def mostrar_entorno():
    mostrar("=" * 78)
    mostrar("ENTORNO DE EXPERIMENTACION")
    mostrar("=" * 78)
    mostrar(f"Fecha y hora:        {datetime.now():%Y-%m-%d %H:%M:%S}")
    mostrar(f"Sistema operativo:   {platform.system()} {platform.release()} (version {platform.version()})")
    mostrar(f"Plataforma:          {platform.platform()}")
    mostrar(f"Arquitectura:        {platform.machine()} ({platform.architecture()[0]})")
    mostrar(f"Procesador:          {nombre_procesador()}")
    mostrar(f"Nucleos logicos:     {os.cpu_count()}")
    mostrar(f"Memoria RAM:         {memoria_ram_gb()}")
    mostrar(f"Python:              {platform.python_version()} ({platform.python_implementation()})")
    mostrar(f"Reloj perf_counter:  resolucion {time.get_clock_info('perf_counter').resolution} s")
    mostrar(f"Semilla aleatoria:   {SEMILLA}")
    mostrar()


def pruebas_de_correccion():
    """Prueba los tres algoritmos con casos limite."""
    mostrar("PRUEBAS DE CORRECCION")
    casos = [
        ([], 5),                    # lista vacia
        ([7], 7), ([7], 3),         # un solo elemento
        ([4, 4, 4, 4], 4),          # todos repetidos
        ([4, 4, 4, 4], 9),
        ([1, 3, 3, 3, 9], 3),       # repetidos en medio
        ([10, 20, 30], 5),          # menor que el minimo
        ([10, 20, 30], 35),         # mayor que el maximo
        ([10, 20, 30], 25),         # dentro del rango pero inexistente
        ([1, 2, 3, 1000], 3),       # distribucion muy sesgada
    ]
    todo_bien = True
    for datos, objetivo in casos:
        esperado_existe = objetivo in set(datos)   # solo para verificar
        for nombre, (funcion, _) in ALGORITMOS.items():
            indice = funcion(datos, objetivo)
            if esperado_existe:
                correcto = indice != -1 and datos[indice] == objetivo
            else:
                correcto = indice == -1
            todo_bien = todo_bien and correcto
            if not correcto:
                mostrar(f"  ERROR {nombre}: datos={datos} objetivo={objetivo} -> {indice}")
    estado = "todos correctos" if todo_bien else "HAY ERRORES"
    mostrar(f"  {len(casos)} casos limite x 3 algoritmos: {estado}")
    mostrar()
    if not todo_bien:
        sys.exit(1)


def generar_datos(n):
    """Datos ordenados, desordenados (mismos valores) y no uniformes."""
    ordenados = sorted(random.sample(range(10 * n), n))
    desordenados = ordenados[:]
    random.shuffle(desordenados)
    no_uniformes = [i ** 3 for i in range(n)]
    return ordenados, desordenados, no_uniformes


def objetivos_por_posicion(datos, valores_existentes):
    """Objetivos en el 1 %, 50 %, 99 % y un valor inexistente."""
    n = len(datos)
    objetivos = [
        ("Inicio (1 %)", datos[n // 100]),
        ("Centro (50 %)", datos[n // 2]),
        ("Final (99 %)", datos[n - 1 - n // 100]),
    ]
    # Primer valor ausente desde la mitad del rango
    candidato = (min(datos) + max(datos)) // 2
    while candidato in valores_existentes:
        candidato += 1
    objetivos.append(("Inexistente", candidato))
    return objetivos


def verificar(datos, objetivo, indice, existe):
    if existe:
        assert indice != -1 and datos[indice] == objetivo, "resultado incorrecto"
    else:
        assert indice == -1, "reporto un valor inexistente"


def main():
    random.seed(SEMILLA)
    gc.disable()  # sin recolector de basura al medir
    mostrar_entorno()
    pruebas_de_correccion()

    filas_csv = []
    total_pruebas = 0
    inicio_global = time.perf_counter()

    for n in TAMANOS:
        reps = repeticiones_para(n)
        ordenados, desordenados, no_uniformes = generar_datos(n)
        valores = set(ordenados)
        mostrar("=" * 78)
        mostrar(f"n = {n:,} elementos | repeticiones por prueba = {reps}")
        mostrar("=" * 78)

        escenarios = [
            ("A. Ordenados", "Uniforme", ordenados, valores,
             ["Secuencial", "Binaria", "Interpolada"]),
            ("B. Desordenados", "Uniforme", desordenados, valores, ["Secuencial"]),
            ("C. Ordenados", "No uniforme (i^3)", no_uniformes, set(no_uniformes),
             ["Binaria", "Interpolada"]),
        ]

        for escenario, distribucion, datos, existentes, nombres in escenarios:
            mostrar(f"\nEscenario {escenario} - distribucion {distribucion}")
            mostrar(f"  {'Algoritmo':<12}{'Caso':<15}{'Posicion':>9}{'Sondeos':>9}"
                    f"{'Mediana':>13}{'Promedio':>13}{'Minimo':>13}")
            objetivos = objetivos_por_posicion(datos, existentes)
            for nombre in nombres:
                funcion, funcion_conteo = ALGORITMOS[nombre]
                for caso, objetivo in objetivos:
                    existe = objetivo in existentes
                    indice, sondeos = funcion_conteo(datos, objetivo)
                    verificar(datos, objetivo, indice, existe)
                    verificar(datos, objetivo, funcion(datos, objetivo), existe)
                    est = resumen(medir(funcion, datos, objetivo, reps))
                    total_pruebas += 1
                    mostrar(f"  {nombre:<12}{caso:<15}{indice:>9}{sondeos:>9}"
                            f"{formato_tiempo(est['mediana']):>13}"
                            f"{formato_tiempo(est['promedio']):>13}"
                            f"{formato_tiempo(est['minimo']):>13}")
                    filas_csv.append([escenario, distribucion, n, nombre, caso, objetivo,
                                      indice, sondeos, "busqueda", reps,
                                      round(est["mediana"]), round(est["promedio"], 1),
                                      est["minimo"], est["maximo"]])

            # Binaria e interpolada requieren datos ordenados
            if escenario.startswith("B."):
                mostrar("  Binaria e Interpolada: NO aplicables directamente "
                        "(requieren datos ordenados).")
                mostrar("\n  Ordenamiento + busqueda (sorted() sobre una copia y despues la busqueda)")
                mostrar(f"  {'Metodo':<28}{'Caso':<15}{'Ordenamiento':>14}"
                        f"{'Busqueda':>12}{'Total':>12}")
                for nombre in ("Binaria", "Interpolada"):
                    funcion, funcion_conteo = ALGORITMOS[nombre]
                    for caso, objetivo in objetivos:
                        existe = objetivo in existentes
                        copia = sorted(datos)
                        indice, sondeos = funcion_conteo(copia, objetivo)
                        verificar(copia, objetivo, indice, existe)
                        del copia
                        t_ord, t_bus, t_tot = medir_ordenamiento_y_busqueda(
                            funcion, datos, objetivo, reps)
                        total_pruebas += 1
                        e_ord, e_bus, e_tot = resumen(t_ord), resumen(t_bus), resumen(t_tot)
                        metodo = f"Ordenamiento + {nombre.lower()}"
                        mostrar(f"  {metodo:<28}{caso:<15}"
                                f"{formato_tiempo(e_ord['mediana']):>14}"
                                f"{formato_tiempo(e_bus['mediana']):>12}"
                                f"{formato_tiempo(e_tot['mediana']):>12}")
                        for componente, est in (("ordenamiento", e_ord), ("busqueda", e_bus),
                                                ("total", e_tot)):
                            filas_csv.append([escenario, distribucion, n, metodo, caso, objetivo,
                                              indice, sondeos, componente, reps,
                                              round(est["mediana"]), round(est["promedio"], 1),
                                              est["minimo"], est["maximo"]])
        mostrar()

    gc.enable()
    with open(ARCHIVO_CSV, "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["escenario", "distribucion", "tamano", "algoritmo", "caso",
                           "objetivo", "indice_encontrado", "sondeos", "componente",
                           "repeticiones", "mediana_ns", "promedio_ns", "minimo_ns",
                           "maximo_ns"])
        escritor.writerows(filas_csv)

    mostrar(f"Pruebas realizadas (combinaciones medidas): {total_pruebas}")
    mostrar(f"Tiempo total del experimento: {time.perf_counter() - inicio_global:.1f} s")
    mostrar(f"Resultados guardados en: {os.path.basename(ARCHIVO_CSV)}")
    with open(ARCHIVO_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas_salida) + "\n")


if __name__ == "__main__":
    main()
