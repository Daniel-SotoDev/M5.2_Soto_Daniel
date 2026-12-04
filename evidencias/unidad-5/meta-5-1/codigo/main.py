from tabla_hash import Producto, TablaHash

PRODUCTOS = [
    Producto(101, "Cuaderno profesional", "Papeleria", 45.50),
    Producto(111, "Lapiz HB", "Papeleria", 8.00),
    Producto(121, "Borrador blanco", "Papeleria", 6.50),
    Producto(205, "Memoria USB 32 GB", "Electronica", 129.00),
    Producto(318, "Taza de ceramica", "Hogar", 75.00),
    Producto(432, "Botella de agua", "Hogar", 99.90),
]

NUEVOS = [
    Producto(650, "Mochila escolar", "Accesorios", 349.00),
    Producto(763, "Calculadora cientifica", "Electronica", 289.50),
    Producto(874, "Regla de 30 cm", "Papeleria", 12.00),
]


def estado(tabla):
    return (f"registros={len(tabla)}  capacidad={tabla.capacidad}  "
            f"factor de carga={tabla.factor_carga():.2f}")


def mostrar_busqueda(tabla, codigo):
    indice = tabla.funcion_hash(codigo)
    cubeta = [p.codigo for p in tabla.buckets[indice]]
    producto, comparaciones = tabla.buscar_con_comparaciones(codigo)
    print(f"buscar({codigo}): {codigo} % {tabla.capacidad} = {indice}, cubeta {indice} = {cubeta}")
    if producto:
        print(f"  encontrado tras {comparaciones} comparacion(es): {producto}")
    else:
        print(f"  no existe; se compararon {comparaciones} clave(s) y no se reviso ninguna otra cubeta")


def main():
    verificaciones = []

    def comprobar(descripcion, condicion):
        verificaciones.append(condicion)
        print(f"  [{'OK' if condicion else 'FALLA'}] {descripcion}")

    tabla = TablaHash(capacidad=10)
    print("=== 1. Insercion (capacidad 10, umbral 0.75) ===")
    for paso, p in enumerate(PRODUCTOS, 1):
        indice = tabla.funcion_hash(p.codigo)
        ocupada = bool(tabla.buckets[indice])
        tabla.insertar(p)
        resultado = "colision, se encadena en la cubeta" if ocupada else "se inserta en cubeta vacia"
        print(f"Paso {paso}: {p.codigo} % 10 = {indice} -> {resultado}   ({estado(tabla)})")
    print(f"Colisiones registradas: {tabla.colisiones}")
    print(tabla.representar())
    comprobar("101, 111 y 121 comparten la cubeta 1",
              [p.codigo for p in tabla.buckets[1]] == [101, 111, 121])

    print("\n=== 2. Codigo duplicado ===")
    resultado = tabla.insertar(Producto(205, "Otro producto", "Prueba", 1.0))
    print(f"insertar(205) otra vez -> {resultado}; {estado(tabla)}")
    comprobar("el duplicado se rechaza", resultado is False and len(tabla) == 6)

    print("\n=== 3. Busqueda ===")
    mostrar_busqueda(tabla, 111)
    mostrar_busqueda(tabla, 131)
    mostrar_busqueda(tabla, 318)
    comprobar("buscar(111) requiere 2 comparaciones", tabla.buscar_con_comparaciones(111)[1] == 2)
    comprobar("buscar(131) devuelve None", tabla.buscar(131) is None)
    print(f"contiene(432) = {tabla.contiene(432)}, contiene(999) = {tabla.contiene(999)}")

    print("\n=== 4. Actualizacion ===")
    print(f"antes:   {tabla.buscar(121)}")
    tabla.actualizar(121, precio=7.25, categoria="Papeleria escolar")
    print(f"despues: {tabla.buscar(121)}")
    comprobar("el precio de 121 cambio a 7.25", tabla.buscar(121).precio == 7.25)
    print(f"actualizar(999) -> {tabla.actualizar(999, precio=1.0)}")

    print("\n=== 5. Eliminacion dentro de una cadena ===")
    print(f"eliminar(111) -> {tabla.eliminar(111)}")
    print(f"eliminar(111) otra vez -> {tabla.eliminar(111)}")
    print(f"cubeta 1 = {[p.codigo for p in tabla.buckets[1]]}; {estado(tabla)}")
    mostrar_busqueda(tabla, 121)
    comprobar("la cadena queda 101 -> 121", [p.codigo for p in tabla.buckets[1]] == [101, 121])

    print("\n=== 6. Factor de carga y redimensionamiento ===")
    for p in NUEVOS:
        antes = tabla.capacidad
        tabla.insertar(p)
        alfa = len(tabla) / antes
        aviso = ""
        if tabla.capacidad != antes:
            aviso = f"  -> {len(tabla)}/{antes} = {alfa:.2f} > 0.75: rehashing a capacidad {tabla.capacidad}"
        print(f"insertar({p.codigo}): {estado(tabla)}{aviso}")
    print(f"Historial de redimensionamiento: {tabla.historial}")
    print(tabla.representar())
    print("Ejemplos de rehashing:")
    for codigo in (650, 101, 121, 874):
        print(f"  {codigo}: {codigo} % 10 = {codigo % 10}  ->  {codigo} % 20 = {codigo % 20}")
    comprobar("la capacidad paso de 10 a 20", tabla.historial == [(10, 20, 8)])
    comprobar("los 8 registros siguen disponibles",
              all(tabla.contiene(p.codigo) for p in PRODUCTOS + NUEVOS if p.codigo != 111))

    print(f"\nVerificaciones correctas: {sum(verificaciones)} de {len(verificaciones)}")


if __name__ == "__main__":
    main()
