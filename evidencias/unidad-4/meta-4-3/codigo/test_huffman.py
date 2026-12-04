"""Pruebas automaticas del compresor Huffman.

Ejecutar con:  py -m unittest -v test_huffman.py
"""

import contextlib
import io
import os
import random
import tempfile
import unittest

import huffman
import main


def ejecutar(argumentos):
    # Ejecuta main.py sin imprimir en la salida de las pruebas
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return main.main(argumentos)


def ida_y_vuelta(datos):
    return huffman.descomprimir_bytes(huffman.comprimir_bytes(datos))


class PruebasFrecuenciasYArbol(unittest.TestCase):
    def test_frecuencias(self):
        self.assertEqual(huffman.contar_frecuencias(b"AAAAABBC"),
                         {ord("A"): 5, ord("B"): 2, ord("C"): 1})

    def test_frecuencias_vacio(self):
        self.assertEqual(huffman.contar_frecuencias(b""), {})

    def test_frecuencia_raiz_igual_al_total(self):
        datos = b"ABRACADABRA"
        raiz = huffman.construir_arbol(huffman.contar_frecuencias(datos))
        self.assertEqual(raiz.frecuencia, len(datos))

    def test_combinaciones_prueba_escritorio(self):
        pasos = []
        huffman.construir_arbol(huffman.contar_frecuencias(b"ABRACADABRA"), pasos)
        frec = [(a.frecuencia, b.frecuencia, p.frecuencia) for a, b, p in pasos]
        self.assertEqual(frec, [(1, 1, 2), (2, 2, 4), (2, 4, 6), (5, 6, 11)])

    def test_codigos_prueba_escritorio(self):
        raiz = huffman.construir_arbol(huffman.contar_frecuencias(b"ABRACADABRA"))
        codigos = {chr(s): c for s, c in huffman.generar_codigos(raiz).items()}
        self.assertEqual(codigos, {"A": "0", "C": "100", "D": "101", "B": "110", "R": "111"})

    def test_desempate_determinista(self):
        # Todos los simbolos con la misma frecuencia
        datos = bytes(range(10)) * 3
        resultados = set()
        for _ in range(5):
            raiz = huffman.construir_arbol(huffman.contar_frecuencias(datos))
            resultados.add(tuple(sorted(huffman.generar_codigos(raiz).items())))
        self.assertEqual(len(resultados), 1)

    def test_desempate_no_depende_del_orden_del_diccionario(self):
        f1 = {65: 3, 66: 3, 67: 3, 68: 1}
        f2 = {68: 1, 67: 3, 66: 3, 65: 3}
        c1 = huffman.generar_codigos(huffman.construir_arbol(f1))
        c2 = huffman.generar_codigos(huffman.construir_arbol(f2))
        self.assertEqual(c1, c2)

    def test_codigos_libres_de_prefijo(self):
        datos = "la casa de la sierra está cerca del río".encode("utf-8")
        codigos = list(huffman.generar_codigos(
            huffman.construir_arbol(huffman.contar_frecuencias(datos))).values())
        for i, a in enumerate(codigos):
            for j, b in enumerate(codigos):
                if i != j:
                    self.assertFalse(b.startswith(a), f"{a} es prefijo de {b}")

    def test_mas_frecuente_no_tiene_codigo_mas_largo(self):
        datos = b"a" * 50 + b"b" * 20 + b"c" * 5 + b"d" * 2 + b"e"
        frec = huffman.contar_frecuencias(datos)
        codigos = huffman.generar_codigos(huffman.construir_arbol(frec))
        por_frecuencia = sorted(frec, key=lambda s: -frec[s])
        longitudes = [len(codigos[s]) for s in por_frecuencia]
        self.assertEqual(longitudes, sorted(longitudes))

    def test_bits_igual_a_suma_de_nodos_internos(self):
        # Propiedad del arbol: suma(f * longitud) = suma de frecuencias internas
        datos = b"ABRACADABRA" * 7 + b"XYZ"
        frec = huffman.contar_frecuencias(datos)
        pasos = []
        raiz = huffman.construir_arbol(frec, pasos)
        codigos = huffman.generar_codigos(raiz)
        self.assertEqual(huffman.bits_codificados(frec, codigos),
                         sum(p.frecuencia for _, _, p in pasos))


class PruebasCodificacion(unittest.TestCase):
    def test_codificar_bits(self):
        datos = b"ABRACADABRA"
        raiz = huffman.construir_arbol(huffman.contar_frecuencias(datos))
        codificado, bits = huffman.codificar(datos, huffman.generar_codigos(raiz))
        self.assertEqual(bits, 23)
        self.assertEqual(codificado, bytes([0x6E, 0x8A, 0xDC]))

    def test_decodificar(self):
        datos = b"ABRACADABRA"
        raiz = huffman.construir_arbol(huffman.contar_frecuencias(datos))
        self.assertEqual(huffman.decodificar(bytes([0x6E, 0x8A, 0xDC]), raiz, 11), datos)


class PruebasIdaYVuelta(unittest.TestCase):
    def comprobar(self, datos):
        recuperado = ida_y_vuelta(datos)
        self.assertEqual(datos, recuperado)
        return recuperado

    def test_vacio(self):
        contenido = huffman.comprimir_bytes(b"")
        self.assertEqual(len(contenido), huffman.CABECERA.size)
        self.assertEqual(huffman.descomprimir_bytes(contenido), b"")

    def test_un_byte(self):
        self.comprobar(b"Z")

    def test_un_solo_simbolo(self):
        datos = b"A" * 1000
        contenido = huffman.comprimir_bytes(datos)
        # 14 de cabecera + 5 de tabla + 125 bytes (1000 bits)
        self.assertEqual(len(contenido), 14 + 5 + 125)
        self.comprobar(datos)

    def test_dos_simbolos(self):
        self.comprobar(b"ABABABBBA")

    def test_texto_normal(self):
        self.comprobar(b"Los arboles de Huffman asignan codigos cortos a los simbolos frecuentes.")

    def test_utf8(self):
        texto = "Compresión de árboles: año, niño, acción, ¿qué?, ¡sí! — 你好, 25 €"
        datos = texto.encode("utf-8")
        recuperado = self.comprobar(datos)
        self.assertEqual(recuperado.decode("utf-8"), texto)

    def test_repetitivo(self):
        datos = b"a" * 9000 + b"b" * 900 + b"c" * 100
        contenido = huffman.comprimir_bytes(datos)
        self.assertLess(len(contenido), len(datos) // 4)
        self.comprobar(datos)

    def test_iguales_frecuencias(self):
        self.comprobar(bytes(range(256)) * 4)

    def test_todos_los_bytes_aleatorios(self):
        datos = random.Random(42).randbytes(5000)
        self.comprobar(datos)

    def test_varios_textos_aleatorios(self):
        rng = random.Random(7)
        for _ in range(30):
            n = rng.randint(1, 400)
            datos = bytes(rng.choice(b"abcde \n") for _ in range(n))
            self.comprobar(datos)


class PruebasFormatoInvalido(unittest.TestCase):
    def setUp(self):
        self.valido = huffman.comprimir_bytes(b"ABRACADABRA")

    def test_firma_incorrecta(self):
        with self.assertRaises(huffman.FormatoInvalidoError):
            huffman.descomprimir_bytes(b"XXXX" + self.valido[4:])

    def test_demasiado_corto(self):
        with self.assertRaises(huffman.FormatoInvalidoError):
            huffman.descomprimir_bytes(b"HUF")

    def test_tabla_incompleta(self):
        with self.assertRaises(huffman.FormatoInvalidoError):
            huffman.descomprimir_bytes(self.valido[:20])

    def test_datos_truncados(self):
        with self.assertRaises(huffman.FormatoInvalidoError):
            huffman.descomprimir_bytes(self.valido[:-1])

    def test_datos_sobrantes(self):
        with self.assertRaises(huffman.FormatoInvalidoError):
            huffman.descomprimir_bytes(self.valido + b"\x00")

    def test_tamano_alterado(self):
        alterado = bytearray(self.valido)
        alterado[4] += 1
        with self.assertRaises(huffman.FormatoInvalidoError):
            huffman.descomprimir_bytes(bytes(alterado))

    def test_texto_plano_como_huff(self):
        with self.assertRaises(huffman.FormatoInvalidoError):
            huffman.descomprimir_bytes("esto no es un archivo comprimido".encode())


class PruebasArchivos(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def ruta(self, nombre):
        return os.path.join(self.dir, nombre)

    def test_archivo_ida_y_vuelta(self):
        datos = ("Registro de prueba con acentos: compresión, decodificación.\n" * 200).encode("utf-8")
        with open(self.ruta("a.txt"), "wb") as f:
            f.write(datos)
        m = huffman.comprimir_archivo(self.ruta("a.txt"), self.ruta("a.huff"))
        self.assertEqual(m["tamano_comprimido"], os.path.getsize(self.ruta("a.huff")))
        huffman.descomprimir_archivo(self.ruta("a.huff"), self.ruta("r.txt"))
        with open(self.ruta("r.txt"), "rb") as f:
            self.assertEqual(f.read(), datos)

    def test_archivo_vacio(self):
        open(self.ruta("v.txt"), "wb").close()
        self.assertEqual(ejecutar(["comprimir", self.ruta("v.txt"), self.ruta("v.huff")]), 0)
        self.assertEqual(ejecutar(["descomprimir", self.ruta("v.huff"), self.ruta("v2.txt")]), 0)
        self.assertEqual(os.path.getsize(self.ruta("v2.txt")), 0)

    def test_archivo_inexistente(self):
        codigo = ejecutar(["comprimir", self.ruta("no_existe.txt"), self.ruta("x.huff")])
        self.assertEqual(codigo, 1)

    def test_huff_invalido_por_consola(self):
        with open(self.ruta("malo.huff"), "wb") as f:
            f.write(b"no es huffman")
        codigo = ejecutar(["descomprimir", self.ruta("malo.huff"), self.ruta("x.txt")])
        self.assertEqual(codigo, 2)
        self.assertFalse(os.path.exists(self.ruta("x.txt")))

    def test_verificar(self):
        for nombre, contenido in (("a", b"123"), ("b", b"123"), ("c", b"124")):
            with open(self.ruta(nombre), "wb") as f:
                f.write(contenido)
        self.assertEqual(ejecutar(["verificar", self.ruta("a"), self.ruta("b")]), 0)
        self.assertEqual(ejecutar(["verificar", self.ruta("a"), self.ruta("c")]), 1)


if __name__ == "__main__":
    unittest.main()
