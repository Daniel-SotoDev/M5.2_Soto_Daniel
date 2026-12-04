from grafo import Grafo

UBICACIONES = [
    "Centro",
    "Almacen Norte",
    "Almacen Sur",
    "Punto A",
    "Punto B",
    "Punto C",
    "Cliente 1",
    # Zona sin conexion con el resto de la red (para probar rutas inexistentes)
    "Bodega Remota",
    "Cliente 3",
]

# (origen, destino, costo)
CONEXIONES = [
    ("Centro", "Almacen Norte", 8),
    ("Centro", "Almacen Sur", 12),
    ("Centro", "Punto B", 20),
    ("Almacen Norte", "Punto A", 6),
    ("Almacen Norte", "Punto B", 9),
    ("Almacen Sur", "Punto B", 6),
    ("Almacen Sur", "Punto C", 14),
    ("Punto A", "Punto C", 9),
    ("Punto A", "Cliente 1", 15),
    ("Punto B", "Punto C", 4),
    ("Punto C", "Cliente 1", 7),
    ("Bodega Remota", "Cliente 3", 5),
]


def construir_red():
    """Crea el grafo base de la red de distribucion."""
    red = Grafo()
    for ubicacion in UBICACIONES:
        red.agregar_vertice(ubicacion)
    for origen, destino, costo in CONEXIONES:
        red.agregar_arista(origen, destino, costo)
    return red
