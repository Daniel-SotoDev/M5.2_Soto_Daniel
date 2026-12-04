import argparse
import sys
import time

import huffman

TEXTO_ESCRITORIO = "ABRACADABRA"


def cmd_comprimir(args):
    inicio = time.perf_counter()
    m = huffman.comprimir_archivo(args.entrada, args.salida)
    ms = (time.perf_counter() - inicio) * 1000
    print(f"Archivo original:      {args.entrada}")
    print(f"Archivo comprimido:    {args.salida}")
    print(f"Tamano original:       {m['tamano_original']:,} bytes")
    print(f"Simbolos distintos:    {m['simbolos_distintos']}")
    print(f"Bits del mensaje:      {m['bits_codificados']:,} bits "
          f"({m['bits_por_simbolo']:.3f} bits por byte)")
    print(f"Cabecera + tabla:      {m['bytes_metadatos']:,} bytes")
    print(f"Datos codificados:     {m['bytes_datos']:,} bytes")
    print(f"Tamano comprimido:     {m['tamano_comprimido']:,} bytes")
    if m["tamano_original"]:
        print(f"Bytes ahorrados:       {m['bytes_ahorrados']:,}")
        print(f"Reduccion:             {m['reduccion_porcentaje']:.2f} %")
        if m["bytes_ahorrados"] < 0:
            print("Aviso: el archivo comprimido es mayor que el original.")
    print(f"Tiempo:                {ms:.2f} ms")
    return 0


def cmd_descomprimir(args):
    inicio = time.perf_counter()
    datos = huffman.descomprimir_archivo(args.entrada, args.salida)
    ms = (time.perf_counter() - inicio) * 1000
    print(f"Archivo comprimido:    {args.entrada}")
    print(f"Archivo recuperado:    {args.salida}")
    print(f"Bytes recuperados:     {len(datos):,}")
    print(f"Tiempo:                {ms:.2f} ms")
    return 0


def cmd_verificar(args):
    with open(args.archivo1, "rb") as f:
        a = f.read()
    with open(args.archivo2, "rb") as f:
        b = f.read()
    print(f"{args.archivo1}: {len(a):,} bytes")
    print(f"{args.archivo2}: {len(b):,} bytes")
    if a == b:
        print("Resultado: los archivos son identicos byte por byte.")
        return 0
    diferencia = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    print(f"Resultado: los archivos son distintos (primera diferencia en el byte {diferencia}).")
    return 1


def cmd_escritorio(args):
    """Muestra cada etapa del algoritmo para un texto corto."""
    datos = args.texto.encode("utf-8")
    frecuencias = huffman.contar_frecuencias(datos)
    pasos = []
    raiz = huffman.construir_arbol(frecuencias, pasos)
    codigos = huffman.generar_codigos(raiz)
    codificado, total_bits = huffman.codificar(datos, codigos)
    simbolo = huffman.describir_simbolo

    def nombre(nodo):
        if nodo.es_hoja():
            return f"{simbolo(nodo.simbolo)}({nodo.frecuencia})"
        return f"N{nodo.orden - 255}({nodo.frecuencia})"

    print(f"Texto: {args.texto!r} ({len(datos)} bytes)")
    print("\nFrecuencias (orden de la cola inicial):")
    for s in sorted(frecuencias, key=lambda x: (frecuencias[x], x)):
        print(f"  {simbolo(s):>8}  byte {s:3d}  frecuencia {frecuencias[s]}")

    print("\nCombinaciones:")
    for i, (izq, der, padre) in enumerate(pasos, 1):
        print(f"  Paso {i}: {nombre(izq)} + {nombre(der)} -> {nombre(padre)}")

    print("\nCodigos:")
    for s in sorted(codigos, key=lambda x: (len(codigos[x]), codigos[x])):
        print(f"  {simbolo(s):>8}  frecuencia {frecuencias[s]}  codigo {codigos[s]:<6} "
              f"bits {frecuencias[s] * len(codigos[s])}")

    bits = "".join(codigos[b] for b in datos)
    print(f"\nMensaje codificado: {bits}")
    print(f"Bits originales:    {len(datos) * 8} ({len(datos)} bytes x 8)")
    print(f"Bits codificados:   {total_bits}")
    print(f"Bytes empaquetados: {codificado.hex(' ').upper()} "
          f"({len(codificado)} bytes, {len(codificado) * 8 - total_bits} bit(s) de relleno)")

    recuperado = huffman.decodificar(codificado, raiz, len(datos))
    print(f"Decodificado:       {recuperado.decode('utf-8')!r}")
    print(f"Original == recuperado: {recuperado == datos}")

    contenido = huffman.comprimir_bytes(datos)
    m = huffman.metricas(datos, contenido)
    print(f"Archivo .huff completo: {m['tamano_comprimido']} bytes "
          f"(cabecera y tabla {m['bytes_metadatos']}, datos {m['bytes_datos']})")
    return 0


def crear_parser():
    parser = argparse.ArgumentParser(description="Compresor de archivos con codigos de Huffman")
    sub = parser.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("comprimir", help="comprime un archivo")
    p.add_argument("entrada")
    p.add_argument("salida")
    p.set_defaults(funcion=cmd_comprimir)

    p = sub.add_parser("descomprimir", help="recupera un archivo .huff")
    p.add_argument("entrada")
    p.add_argument("salida")
    p.set_defaults(funcion=cmd_descomprimir)

    p = sub.add_parser("verificar", help="compara dos archivos byte por byte")
    p.add_argument("archivo1")
    p.add_argument("archivo2")
    p.set_defaults(funcion=cmd_verificar)

    p = sub.add_parser("escritorio", help="muestra la prueba de escritorio de un texto")
    p.add_argument("texto", nargs="?", default=TEXTO_ESCRITORIO)
    p.set_defaults(funcion=cmd_escritorio)
    return parser


def main(argv=None):
    args = crear_parser().parse_args(argv)
    try:
        return args.funcion(args)
    except FileNotFoundError as e:
        print(f"Error: no se encontro el archivo '{e.filename}'.", file=sys.stderr)
        return 1
    except huffman.FormatoInvalidoError as e:
        print(f"Error: archivo comprimido invalido ({e}).", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"Error de lectura o escritura: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
