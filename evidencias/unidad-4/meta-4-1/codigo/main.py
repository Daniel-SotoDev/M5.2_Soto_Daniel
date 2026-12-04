from datos_red import construir_red
from grafo import GrafoError

SEPARADOR = "=" * 70


def titulo(texto):
    print()
    print(SEPARADOR)
    print(texto)
    print(SEPARADOR)


def mostrar_estado(red):
    print(red.mostrar_lista_adyacencia())
    print(f"\nNumero de vertices: {red.numero_vertices()}")
    print(f"Numero de aristas:  {red.numero_aristas()}")


def mostrar_ruta(red, origen, destino):
    ruta, costo = red.ruta_minima(origen, destino)
    print(f"Origen:  {origen}")
    print(f"Destino: {destino}")
    if not ruta:
        print("Resultado: no existe una ruta entre ambos puntos.")
    else:
        print("Ruta:    " + " -> ".join(ruta))
        print(f"Costo total: {costo}")
    return ruta, costo


def intentar(descripcion, funcion, *args):
    """Ejecuta una operacion y captura el error controlado del grafo."""
    try:
        funcion(*args)
        print(f"[SIN ERROR] {descripcion}")
        return "Sin error"
    except GrafoError as error:
        print(f"[RECHAZADO] {descripcion}: {error}")
        return f"Rechazado: {error}"


def main():
    pruebas = []  # (numero, operacion, esperado, obtenido, correcto)

    def registrar(operacion, esperado, obtenido, correcto):
        pruebas.append((len(pruebas) + 1, operacion, esperado, obtenido, correcto))

    # ------------------------------------------------------------------
    titulo("1. CONSTRUCCION DE LA RED")
    red = construir_red()
    mostrar_estado(red)

    titulo("2. RUTA MINIMA EN LA RED BASE: Centro -> Cliente 1")
    mostrar_ruta(red, "Centro", "Cliente 1")

    # ------------------------------------------------------------------
    titulo("3. OPERACIONES BASICAS")

    # Prueba 1: agregar vertice
    antes = red.numero_vertices()
    red.agregar_vertice("Cliente 2")
    ok = red.existe_vertice("Cliente 2") and red.numero_vertices() == antes + 1
    print(f"Agregar vertice 'Cliente 2': existe = {red.existe_vertice('Cliente 2')}, "
          f"vertices {antes} -> {red.numero_vertices()}")
    registrar("Agregar vertice 'Cliente 2'",
              f"Vertice creado; V pasa de {antes} a {antes + 1}",
              f"existe = {red.existe_vertice('Cliente 2')}; V = {red.numero_vertices()}", ok)

    # Prueba 2: agregar aristas
    antes = red.numero_aristas()
    red.agregar_arista("Punto B", "Cliente 2", 6)
    red.agregar_arista("Cliente 1", "Cliente 2", 3)
    ok = (red.obtener_peso("Cliente 2", "Punto B") == 6
          and red.numero_aristas() == antes + 2)
    print(f"Agregar aristas Punto B-Cliente 2 (6) y Cliente 1-Cliente 2 (3): "
          f"aristas {antes} -> {red.numero_aristas()}")
    print(f"Peso consultado en sentido inverso (Cliente 2 -> Punto B): "
          f"{red.obtener_peso('Cliente 2', 'Punto B')}")
    registrar("Agregar aristas Punto B-Cliente 2 (6) y Cliente 1-Cliente 2 (3)",
              f"E pasa de {antes} a {antes + 2}; peso visible en ambos sentidos",
              f"E = {red.numero_aristas()}; peso inverso = "
              f"{red.obtener_peso('Cliente 2', 'Punto B')}", ok)

    # Prueba 3: consultar vecinos
    vecinos = red.obtener_vecinos("Punto B")
    esperado = {"Centro": 20, "Almacen Norte": 9, "Almacen Sur": 6,
                "Punto C": 4, "Cliente 2": 6}
    print(f"Vecinos de 'Punto B': {vecinos}")
    registrar("Consultar vecinos de 'Punto B'",
              "Centro 20, Almacen Norte 9, Almacen Sur 6, Punto C 4, Cliente 2 6",
              ", ".join(f"{v} {p}" for v, p in vecinos.items()), vecinos == esperado)

    titulo("4. RED ACTUALIZADA")
    mostrar_estado(red)

    # ------------------------------------------------------------------
    titulo("5. RECORRIDOS DESDE 'Centro'")
    orden_bfs = red.bfs("Centro")
    orden_dfs = red.dfs("Centro")
    print("BFS: " + " -> ".join(orden_bfs))
    print("DFS: " + " -> ".join(orden_dfs))

    esperado_bfs = ["Centro", "Almacen Norte", "Almacen Sur", "Punto B",
                    "Punto A", "Punto C", "Cliente 2", "Cliente 1"]
    esperado_dfs = ["Centro", "Almacen Norte", "Punto A", "Punto C",
                    "Almacen Sur", "Punto B", "Cliente 2", "Cliente 1"]
    registrar("BFS desde Centro", " -> ".join(esperado_bfs),
              " -> ".join(orden_bfs), orden_bfs == esperado_bfs)
    registrar("DFS desde Centro", " -> ".join(esperado_dfs),
              " -> ".join(orden_dfs), orden_dfs == esperado_dfs)

    titulo("6. CONECTIVIDAD")
    componentes = red.componentes_conexas()
    print(f"La red es conexa: {red.es_conexo()}")
    print(f"Componentes conexas encontradas: {len(componentes)}")
    for i, comp in enumerate(componentes, start=1):
        print(f"  Componente {i}: {', '.join(comp)}")
    print(f"Hay camino Centro -> Cliente 1: {red.hay_camino('Centro', 'Cliente 1')}")
    print(f"Hay camino Centro -> Cliente 3: {red.hay_camino('Centro', 'Cliente 3')}")

    # ------------------------------------------------------------------
    titulo("7. RUTA MINIMA (DIJKSTRA)")
    ruta, costo = mostrar_ruta(red, "Centro", "Cliente 1")
    esperado_ruta = ["Centro", "Almacen Norte", "Punto B", "Cliente 2", "Cliente 1"]
    registrar("Ruta minima Centro -> Cliente 1",
              " -> ".join(esperado_ruta) + "; costo 26",
              " -> ".join(ruta) + f"; costo {costo}",
              ruta == esperado_ruta and costo == 26)

    print("\nDistancias minimas desde Centro a cada punto alcanzable:")
    distancias, _ = red.dijkstra("Centro")
    for vertice, dist in sorted(distancias.items(), key=lambda par: par[1]):
        print(f"  {vertice:<14} {dist}")

    print()
    ruta, costo = mostrar_ruta(red, "Centro", "Cliente 3")
    registrar("Ruta Centro -> Cliente 3 (zona sin conexion)",
              "Informa que no existe ruta, sin error",
              "Sin ruta" if not ruta else " -> ".join(ruta),
              ruta == [] and costo is None)

    # ------------------------------------------------------------------
    titulo("8. VALIDACIONES")
    r = intentar("Agregar arista Centro-Punto C con peso -5",
                 red.agregar_arista, "Centro", "Punto C", -5)
    registrar("Arista con peso negativo (-5)", "Rechazada por peso negativo", r,
              r.startswith("Rechazado") and not red.existe_arista("Centro", "Punto C"))

    r = intentar("Agregar vertice duplicado 'Centro'", red.agregar_vertice, "Centro")
    registrar("Vertice duplicado 'Centro'", "Rechazado por duplicado", r,
              r.startswith("Rechazado") and red.numero_vertices() == 10)

    r = intentar("Agregar arista hacia vertice inexistente 'Punto Z'",
                 red.agregar_arista, "Centro", "Punto Z", 4)
    registrar("Arista hacia vertice inexistente", "Rechazada", r,
              r.startswith("Rechazado"))

    r = intentar("Agregar lazo Punto A-Punto A", red.agregar_arista,
                 "Punto A", "Punto A", 1)
    registrar("Arista invalida (lazo Punto A-Punto A)", "Rechazada", r,
              r.startswith("Rechazado"))

    r = intentar("Agregar arista con peso no numerico 'diez'",
                 red.agregar_arista, "Centro", "Punto C", "diez")
    registrar("Arista con peso no numerico", "Rechazada", r,
              r.startswith("Rechazado"))

    r = intentar("Agregar arista duplicada Centro-Almacen Norte",
                 red.agregar_arista, "Centro", "Almacen Norte", 1)
    registrar("Arista duplicada Centro-Almacen Norte", "Rechazada; peso original 8",
              r.rstrip(".") + f"; peso = {red.obtener_peso('Centro', 'Almacen Norte')}",
              r.startswith("Rechazado")
              and red.obtener_peso("Centro", "Almacen Norte") == 8)

    r = intentar("Eliminar arista inexistente Centro-Cliente 1",
                 red.eliminar_arista, "Centro", "Cliente 1")
    registrar("Eliminar arista inexistente", "Rechazada", r, r.startswith("Rechazado"))

    r = intentar("Eliminar vertice inexistente 'Punto Z'",
                 red.eliminar_vertice, "Punto Z")
    registrar("Eliminar vertice inexistente", "Rechazado", r, r.startswith("Rechazado"))

    r = intentar("Ruta con origen inexistente 'Punto Z'",
                 red.ruta_minima, "Punto Z", "Cliente 1")
    registrar("Dijkstra con origen inexistente", "Rechazado", r,
              r.startswith("Rechazado"))

    r = intentar("Ruta con destino inexistente 'Punto Z'",
                 red.ruta_minima, "Centro", "Punto Z")
    registrar("Dijkstra con destino inexistente", "Rechazado", r,
              r.startswith("Rechazado"))

    print(f"\nLa red sigue intacta: V = {red.numero_vertices()}, "
          f"E = {red.numero_aristas()}")

    titulo("9. ELIMINACION DE ARISTAS Y VERTICES")
    # Se usa un vertice temporal para no alterar la red
    red.agregar_vertice("Punto Temporal")
    red.agregar_arista("Punto Temporal", "Centro", 3)
    red.agregar_arista("Punto Temporal", "Punto A", 2)
    print(f"  Agregado 'Punto Temporal' con 2 aristas -> V = {red.numero_vertices()}, "
          f"E = {red.numero_aristas()}")
    red.eliminar_arista("Punto Temporal", "Centro")
    ok_arista = (not red.existe_arista("Centro", "Punto Temporal")
                 and not red.existe_arista("Punto Temporal", "Centro"))
    print(f"  Eliminar arista Punto Temporal-Centro -> existe en algun sentido: "
          f"{not ok_arista}; E = {red.numero_aristas()}")
    registrar("Eliminar arista Punto Temporal-Centro",
              "La arista desaparece en ambos sentidos; E disminuye en 1",
              f"existe = {not ok_arista}; E = {red.numero_aristas()}",
              ok_arista and red.numero_aristas() == 15)
    red.eliminar_vertice("Punto Temporal")
    ok_vertice = (not red.existe_vertice("Punto Temporal")
                  and "Punto Temporal" not in red.obtener_vecinos("Punto A"))
    print(f"  Eliminar vertice 'Punto Temporal' -> existe: "
          f"{red.existe_vertice('Punto Temporal')}; aparece en vecinos de Punto A: "
          f"{'Punto Temporal' in red.obtener_vecinos('Punto A')}; "
          f"V = {red.numero_vertices()}, E = {red.numero_aristas()}")
    registrar("Eliminar vertice 'Punto Temporal' (con 1 arista restante)",
              "Se borra el vertice y su arista con Punto A; V = 10, E = 14",
              f"existe = {red.existe_vertice('Punto Temporal')}; "
              f"V = {red.numero_vertices()}, E = {red.numero_aristas()}",
              ok_vertice and red.numero_vertices() == 10 and red.numero_aristas() == 14)

    # ------------------------------------------------------------------
    titulo("10. RESUMEN DE PRUEBAS")
    correctas = 0
    for num, operacion, esperado, obtenido, ok in pruebas:
        estado = "Correcto" if ok else "Fallido"
        correctas += ok
        print(f"Prueba {num:>2} | {estado:<8} | {operacion}")
        print(f"           Esperado: {esperado}")
        print(f"           Obtenido: {obtenido}")
    print(f"\nPruebas correctas: {correctas} de {len(pruebas)}")


if __name__ == "__main__":
    main()
