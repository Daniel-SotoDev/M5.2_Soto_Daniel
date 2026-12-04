import random
import unittest

from tabla_hash import Producto, TablaHash, busqueda_secuencial


def producto(codigo, precio=10.0):
    return Producto(codigo, f"Producto {codigo}", "Prueba", precio)


class PruebasOperaciones(unittest.TestCase):
    def setUp(self):
        self.tabla = TablaHash(capacidad=10)
        for codigo in (101, 111, 121, 205):
            self.tabla.insertar(producto(codigo))

    def test_insercion(self):
        self.assertTrue(self.tabla.insertar(producto(318)))
        self.assertEqual(len(self.tabla), 5)
        self.assertEqual(self.tabla.buckets[8][0].codigo, 318)

    def test_busqueda_existente(self):
        encontrado = self.tabla.buscar(111)
        self.assertIsNotNone(encontrado)
        self.assertEqual(encontrado.codigo, 111)

    def test_busqueda_inexistente(self):
        self.assertIsNone(self.tabla.buscar(131))
        self.assertIsNone(self.tabla.buscar(999))
        self.assertFalse(self.tabla.contiene(131))

    def test_busqueda_solo_revisa_su_cubeta(self):
        _, comparaciones = self.tabla.buscar_con_comparaciones(131)
        self.assertEqual(comparaciones, 3)    # solo 101, 111 y 121
        _, comparaciones = self.tabla.buscar_con_comparaciones(205)
        self.assertEqual(comparaciones, 1)

    def test_duplicado_rechazado(self):
        self.assertFalse(self.tabla.insertar(Producto(111, "Otro", "Otra", 1.0)))
        self.assertEqual(len(self.tabla), 4)
        self.assertEqual(self.tabla.buscar(111).nombre, "Producto 111")

    def test_colision(self):
        self.assertEqual([p.codigo for p in self.tabla.buckets[1]], [101, 111, 121])
        self.assertEqual(self.tabla.colisiones, 2)
        self.assertEqual(self.tabla.contar_colisiones(), 2)

    def test_actualizacion(self):
        self.assertTrue(self.tabla.actualizar(121, nombre="Borrador", categoria="Papeleria", precio=7.25))
        p = self.tabla.buscar(121)
        self.assertEqual((p.codigo, p.nombre, p.categoria, p.precio), (121, "Borrador", "Papeleria", 7.25))

    def test_actualizacion_parcial(self):
        self.tabla.actualizar(205, precio=50.0)
        p = self.tabla.buscar(205)
        self.assertEqual((p.nombre, p.precio), ("Producto 205", 50.0))

    def test_actualizar_inexistente(self):
        self.assertFalse(self.tabla.actualizar(999, precio=1.0))

    def test_eliminacion_en_cadena(self):
        self.assertTrue(self.tabla.eliminar(111))
        self.assertEqual([p.codigo for p in self.tabla.buckets[1]], [101, 121])
        self.assertEqual(len(self.tabla), 3)
        self.assertIsNotNone(self.tabla.buscar(101))
        self.assertIsNotNone(self.tabla.buscar(121))
        self.assertIsNone(self.tabla.buscar(111))

    def test_eliminar_inexistente(self):
        self.assertFalse(self.tabla.eliminar(999))
        self.assertFalse(self.tabla.eliminar(131))
        self.assertEqual(len(self.tabla), 4)

    def test_eliminar_y_reinsertar(self):
        self.tabla.eliminar(101)
        self.assertTrue(self.tabla.insertar(producto(101)))
        self.assertEqual([p.codigo for p in self.tabla.buckets[1]], [111, 121, 101])

    def test_codigo_invalido(self):
        with self.assertRaises(TypeError):
            self.tabla.insertar(Producto("101", "x", "y", 1.0))
        with self.assertRaises(ValueError):
            self.tabla.insertar(producto(-5))
        with self.assertRaises(TypeError):
            self.tabla.buscar(True)

    def test_precio_negativo(self):
        with self.assertRaises(ValueError):
            self.tabla.actualizar(101, precio=-1)


class PruebasFactorCargaYRehashing(unittest.TestCase):
    def test_factor_carga(self):
        tabla = TablaHash(capacidad=10)
        self.assertEqual(tabla.factor_carga(), 0.0)
        for codigo in range(1, 6):
            tabla.insertar(producto(codigo))
        self.assertAlmostEqual(tabla.factor_carga(), 0.5)

    def test_sin_redimensionar_en_el_umbral(self):
        tabla = TablaHash(capacidad=4)
        for codigo in range(3):              # 3/4 = 0.75, no lo supera
            tabla.insertar(producto(codigo))
        self.assertEqual(tabla.capacidad, 4)

    def test_redimensionamiento(self):
        tabla = TablaHash(capacidad=10)
        for codigo in range(1, 8):
            tabla.insertar(producto(codigo))
        self.assertEqual(tabla.capacidad, 10)   # 7/10 = 0.70
        tabla.insertar(producto(8))             # 8/10 = 0.80
        self.assertEqual(tabla.capacidad, 20)
        self.assertEqual(tabla.historial, [(10, 20, 8)])
        self.assertAlmostEqual(tabla.factor_carga(), 0.4)

    def test_rehashing_recalcula_indices(self):
        tabla = TablaHash(capacidad=10)
        for codigo in (650, 101, 121, 205, 318, 432, 763, 874):
            tabla.insertar(producto(codigo))
        self.assertEqual(tabla.capacidad, 20)
        for i, cubeta in enumerate(tabla.buckets):
            for p in cubeta:
                self.assertEqual(p.codigo % 20, i)
        self.assertEqual(tabla.buckets[10][0].codigo, 650)   # antes en la cubeta 0

    def test_registros_conservados_despues_del_rehashing(self):
        rng = random.Random(42)
        codigos = rng.sample(range(100000, 999999), 2000)
        tabla = TablaHash(capacidad=10)
        for c in codigos:
            tabla.insertar(Producto(c, f"P{c}", "Prueba", c / 100))
        self.assertEqual(len(tabla), 2000)
        self.assertGreater(len(tabla.historial), 5)
        self.assertLessEqual(tabla.factor_carga(), 0.75)
        for c in codigos:
            p = tabla.buscar(c)
            self.assertIsNotNone(p)
            self.assertEqual(p.precio, c / 100)
        self.assertEqual(sorted(p.codigo for p in tabla), sorted(codigos))

    def test_tabla_fija_no_redimensiona(self):
        tabla = TablaHash(capacidad=10, redimensionar=False)
        for i in range(50):
            tabla.insertar(producto(7 + 10 * i))
        self.assertEqual(tabla.capacidad, 10)
        self.assertEqual(tabla.cubeta_mas_larga(), 50)
        self.assertEqual(tabla.contar_colisiones(), 49)
        self.assertEqual(tabla.buscar_con_comparaciones(497)[1], 50)


class PruebasComparacion(unittest.TestCase):
    def test_busqueda_secuencial_equivalente(self):
        productos = [producto(c) for c in (5, 17, 23, 42)]
        tabla = TablaHash()
        for p in productos:
            tabla.insertar(p)
        for c in (5, 17, 23, 42, 99):
            self.assertIs(busqueda_secuencial(productos, c), tabla.buscar(c))


if __name__ == "__main__":
    unittest.main()
