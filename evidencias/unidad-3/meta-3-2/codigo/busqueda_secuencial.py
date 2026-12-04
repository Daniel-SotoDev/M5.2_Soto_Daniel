"""Busqueda secuencial. Funciona con datos ordenados o desordenados."""


def busqueda_secuencial(datos, objetivo):
    """Regresa el indice del objetivo o -1."""
    for i in range(len(datos)):
        if datos[i] == objetivo:
            return i
    return -1


def busqueda_secuencial_con_conteo(datos, objetivo):
    """Igual a la anterior, regresa tambien las comparaciones."""
    comparaciones = 0
    for i in range(len(datos)):
        comparaciones += 1
        if datos[i] == objetivo:
            return i, comparaciones
    return -1, comparaciones


if __name__ == "__main__":
    lista = [27, 3, 91, 45, 12, 68, 7, 34]
    print("Lista (desordenada):", lista)
    for valor in (27, 12, 34, 50):
        indice, comps = busqueda_secuencial_con_conteo(lista, valor)
        if indice == -1:
            print(f"Buscar {valor}: no encontrado ({comps} comparaciones)")
        else:
            print(f"Buscar {valor}: indice {indice} ({comps} comparaciones)")
