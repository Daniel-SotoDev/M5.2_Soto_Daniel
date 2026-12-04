"""Busqueda binaria iterativa. Requiere lista ordenada."""


def busqueda_binaria(datos, objetivo):
    """Regresa el indice del objetivo o -1."""
    bajo = 0                      # limite inferior
    alto = len(datos) - 1         # limite superior
    while bajo <= alto:
        medio = (bajo + alto) // 2  # punto medio
        if datos[medio] == objetivo:
            return medio
        if datos[medio] < objetivo:
            bajo = medio + 1      # mitad derecha
        else:
            alto = medio - 1      # mitad izquierda
    return -1


def busqueda_binaria_con_conteo(datos, objetivo):
    """Igual a la anterior, regresa tambien los sondeos."""
    bajo = 0
    alto = len(datos) - 1
    sondeos = 0
    while bajo <= alto:
        medio = (bajo + alto) // 2
        sondeos += 1
        if datos[medio] == objetivo:
            return medio, sondeos
        if datos[medio] < objetivo:
            bajo = medio + 1
        else:
            alto = medio - 1
    return -1, sondeos


if __name__ == "__main__":
    lista = [3, 7, 12, 27, 34, 45, 68, 91]
    print("Lista (ordenada):", lista)
    for valor in (3, 34, 91, 50):
        indice, sondeos = busqueda_binaria_con_conteo(lista, valor)
        if indice == -1:
            print(f"Buscar {valor}: no encontrado ({sondeos} sondeos)")
        else:
            print(f"Buscar {valor}: indice {indice} ({sondeos} sondeos)")
