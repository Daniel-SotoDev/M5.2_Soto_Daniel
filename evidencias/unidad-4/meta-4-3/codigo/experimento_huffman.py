"""Experimento de rendimiento del compresor Huffman.

Genera datos reproducibles (semilla 42) para tres escenarios y tres tamanos,
escribe los archivos en datos_experimento/, los comprime, los descomprime,
verifica que sean identicos y guarda los resultados en CSV.

Ejecutar con:  py experimento_huffman.py
"""

import csv
import os
import platform
import random
import statistics
import sys
import time
import tracemalloc

import huffman

SEMILLA = 42
TAMANOS = [10 * 1024, 100 * 1024, 1024 * 1024]
REPETICIONES = {10 * 1024: 31, 100 * 1024: 11, 1024 * 1024: 7}
CARPETA = "datos_experimento"
CSV_RESULTADOS = "resultados_huffman.csv"
CSV_FASES = "resultados_fases.csv"

# Texto propio para el escenario B
ORACIONES = [
    "El sistema guarda reportes de texto que se consultan varias veces por semana.",
    "Cada archivo contiene nombres de procesos, fechas, cantidades y observaciones breves.",
    "Para ahorrar espacio, la información se comprime antes de guardarla en el servidor.",
    "La compresión sin pérdida permite recuperar exactamente el contenido original.",
    "Un código de longitud variable asigna menos bits a los símbolos más comunes.",
    "Las vocales, los espacios y algunas consonantes aparecen con mucha frecuencia.",
    "Los signos de puntuación y las letras acentuadas son menos frecuentes.",
    "El árbol de Huffman se construye a partir de la tabla de frecuencias.",
    "Después de decodificar, el programa compara el resultado con el archivo inicial.",
    "Si ambos coinciden byte por byte, la compresión se considera correcta.",
]


def generar_repetitivo(n, rng):
    # Pocos simbolos y uno de ellos domina
    simbolos = b"abcdefgh"
    pesos = [60, 20, 8, 5, 3, 2, 1, 1]
    return bytes(rng.choices(simbolos, weights=pesos, k=n))


def generar_texto(n, rng):
    partes = []
    total = 0
    while total < n:
        bloque = ORACIONES[:]
        rng.shuffle(bloque)
        parrafo = (" ".join(bloque) + "\n").encode("utf-8")
        partes.append(parrafo)
        total += len(parrafo)
    datos = b"".join(partes)[:n]
    # Si el corte deja un caracter UTF-8 incompleto, se cambia por espacios
    try:
        datos.decode("utf-8")
    except UnicodeDecodeError as e:
        datos = datos[:e.start] + b" " * (n - e.start)
    return datos


def generar_uniforme(n, rng):
    # Los 256 valores de byte con la misma probabilidad
    return rng.randbytes(n)


ESCENARIOS = [
    ("A_repetitivo", "txt", generar_repetitivo),
    ("B_texto", "txt", generar_texto),
    ("C_uniforme", "bin", generar_uniforme),
]


def pico_memoria(funcion, argumento):
    tracemalloc.start()
    funcion(argumento)
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return pico


def medir_fases(datos, repeticiones=5):
    """Tiempo de cada etapa por separado (mediana en ms)."""
    fases = {"conteo": [], "arbol": [], "codigos": [], "codificacion": [], "decodificacion": []}
    for _ in range(repeticiones):
        t0 = time.perf_counter_ns()
        frec = huffman.contar_frecuencias(datos)
        t1 = time.perf_counter_ns()
        raiz = huffman.construir_arbol(frec)
        t2 = time.perf_counter_ns()
        codigos = huffman.generar_codigos(raiz)
        t3 = time.perf_counter_ns()
        codificado, _ = huffman.codificar(datos, codigos)
        t4 = time.perf_counter_ns()
        recuperado = huffman.decodificar(codificado, raiz, len(datos))
        t5 = time.perf_counter_ns()
        assert recuperado == datos
        for clave, valor in zip(fases, (t1 - t0, t2 - t1, t3 - t2, t4 - t3, t5 - t4)):
            fases[clave].append(valor)
    return {clave: statistics.median(v) / 1e6 for clave, v in fases.items()}


def ms(ns):
    return round(ns / 1e6, 3)


def preparar(nombre, extension, generador, n):
    """Genera el archivo, lo comprime y descomprime en disco y lo verifica."""
    datos = generador(n, random.Random(SEMILLA))
    etiqueta = f"{nombre}_{n // 1024}KB"
    ruta_original = os.path.join(CARPETA, f"{etiqueta}.{extension}")
    ruta_huff = os.path.join(CARPETA, f"{etiqueta}.huff")
    ruta_recuperado = os.path.join(CARPETA, f"{etiqueta}_recuperado.{extension}")
    with open(ruta_original, "wb") as f:
        f.write(datos)

    m = huffman.comprimir_archivo(ruta_original, ruta_huff)
    huffman.descomprimir_archivo(ruta_huff, ruta_recuperado)
    with open(ruta_original, "rb") as f:
        original = f.read()
    with open(ruta_recuperado, "rb") as f:
        recuperado = f.read()
    with open(ruta_huff, "rb") as f:
        contenido = f.read()
    return {
        "nombre": nombre, "etiqueta": etiqueta, "datos": datos, "contenido": contenido,
        "metricas": m, "identico": original == recuperado,
        "tamano_original": os.path.getsize(ruta_original),
        "tamano_huff": os.path.getsize(ruta_huff),
        "t_comp": [], "t_desc": [],
    }


def main():
    print(f"Python {platform.python_version()} - {platform.system()} {platform.release()}")
    print(f"Semilla: {SEMILLA}\n")
    os.makedirs(CARPETA, exist_ok=True)

    casos = {}
    for n in TAMANOS:
        grupo = [preparar(nombre, ext, gen, n) for nombre, ext, gen in ESCENARIOS]
        for caso in grupo:   # calentamiento
            huffman.descomprimir_bytes(huffman.comprimir_bytes(caso["datos"]))
        # Escenarios intercalados: una carga momentanea del equipo afecta a todos
        for _ in range(REPETICIONES[n]):
            for caso in grupo:
                inicio = time.perf_counter_ns()
                contenido = huffman.comprimir_bytes(caso["datos"])
                medio = time.perf_counter_ns()
                salida = huffman.descomprimir_bytes(contenido)
                fin = time.perf_counter_ns()
                caso["t_comp"].append(medio - inicio)
                caso["t_desc"].append(fin - medio)
                if salida != caso["datos"] or contenido != caso["contenido"]:
                    caso["identico"] = False
        for caso in grupo:
            caso["mem_comp"] = pico_memoria(huffman.comprimir_bytes, caso["datos"])
            caso["mem_desc"] = pico_memoria(huffman.descomprimir_bytes, caso["contenido"])
            casos[(caso["nombre"], n)] = caso

    filas = []
    for nombre, _, _ in ESCENARIOS:
        for n in TAMANOS:
            c = casos[(nombre, n)]
            m = c["metricas"]
            fila = {
                "escenario": nombre,
                "tamano_original": c["tamano_original"],
                "simbolos_distintos": m["simbolos_distintos"],
                "bits_originales": m["bits_originales"],
                "bits_codificados": m["bits_codificados"],
                "bits_por_simbolo": round(m["bits_por_simbolo"], 4),
                "bytes_datos": m["bytes_datos"],
                "bytes_metadatos": m["bytes_metadatos"],
                "tamano_comprimido": c["tamano_huff"],
                "bytes_ahorrados": c["tamano_original"] - c["tamano_huff"],
                "reduccion_porcentaje": round((1 - c["tamano_huff"] / c["tamano_original"]) * 100, 2),
                "repeticiones": REPETICIONES[n],
                "tiempo_compresion_ms": ms(statistics.median(c["t_comp"])),
                "tiempo_compresion_promedio_ms": ms(statistics.mean(c["t_comp"])),
                "tiempo_descompresion_ms": ms(statistics.median(c["t_desc"])),
                "tiempo_descompresion_promedio_ms": ms(statistics.mean(c["t_desc"])),
                "memoria_pico_compresion_kb": round(c["mem_comp"] / 1024, 1),
                "memoria_pico_descompresion_kb": round(c["mem_desc"] / 1024, 1),
                "verificacion": "IDENTICO" if c["identico"] else "DIFERENTE",
            }
            filas.append(fila)
            print(f"{c['etiqueta']:<22} original {fila['tamano_original']:>9,} B  "
                  f"comprimido {fila['tamano_comprimido']:>9,} B  "
                  f"reduccion {fila['reduccion_porcentaje']:>7.2f} %  k={m['simbolos_distintos']:<3}  "
                  f"bits/byte {m['bits_por_simbolo']:.3f}  "
                  f"comp {fila['tiempo_compresion_ms']:>9.3f} ms  desc {fila['tiempo_descompresion_ms']:>9.3f} ms  "
                  f"{fila['verificacion']}")

    filas_fases = []
    for _ in range(5):
        for nombre, _, _ in ESCENARIOS:
            casos[(nombre, TAMANOS[-1])].setdefault("fases", []).append(
                medir_fases(casos[(nombre, TAMANOS[-1])]["datos"], 1))
    for nombre, _, _ in ESCENARIOS:
        lista = casos[(nombre, TAMANOS[-1])]["fases"]
        filas_fases.append({"escenario": nombre, "tamano_original": TAMANOS[-1],
                            **{f"{k}_ms": round(statistics.median(f[k] for f in lista), 3)
                               for k in lista[0]}})

    with open(CSV_RESULTADOS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    with open(CSV_FASES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas_fases[0]))
        w.writeheader()
        w.writerows(filas_fases)

    print("\nTiempo por etapa con 1 MB (mediana de 5 repeticiones intercaladas, ms):")
    for fila in filas_fases:
        print(f"  {fila['escenario']:<14} conteo {fila['conteo_ms']:>8.3f}  arbol {fila['arbol_ms']:>6.3f}  "
              f"codigos {fila['codigos_ms']:>6.3f}  codificacion {fila['codificacion_ms']:>8.3f}  "
              f"decodificacion {fila['decodificacion_ms']:>9.3f}")

    print("\nMemoria pico con tracemalloc (KB):")
    for fila in filas:
        print(f"  {fila['escenario']:<14} {fila['tamano_original']:>9,} B  "
              f"compresion {fila['memoria_pico_compresion_kb']:>9,.1f}  "
              f"descompresion {fila['memoria_pico_descompresion_kb']:>9,.1f}")

    correctos = sum(f["verificacion"] == "IDENTICO" for f in filas)
    print(f"\nVerificacion: {correctos} de {len(filas)} archivos recuperados identicos")
    print(f"Resultados guardados en {CSV_RESULTADOS} y {CSV_FASES}")
    return 0 if correctos == len(filas) else 1


if __name__ == "__main__":
    sys.exit(main())
