"""Busqueda por interpolacion. Requiere lista ordenada de numeros."""


def busqueda_interpolada(datos, objetivo):
    """Regresa el indice del objetivo o -1."""
    bajo = 0
    alto = len(datos) - 1
    while bajo <= alto and datos[bajo] <= objetivo <= datos[alto]:
        # Valores iguales: evita dividir entre cero
        if datos[alto] == datos[bajo]:
            return bajo if datos[bajo] == objetivo else -1
        # Posicion estimada
        pos = bajo + ((objetivo - datos[bajo]) * (alto - bajo)
                      // (datos[alto] - datos[bajo]))
        if datos[pos] == objetivo:
            return pos
        if datos[pos] < objetivo:
            bajo = pos + 1
        else:
            alto = pos - 1
    return -1


def busqueda_interpolada_con_conteo(datos, objetivo):
    """Igual a la anterior, regresa tambien los sondeos."""
    bajo = 0
    alto = len(datos) - 1
    sondeos = 0
    while bajo <= alto and datos[bajo] <= objetivo <= datos[alto]:
        if datos[alto] == datos[bajo]:
            sondeos += 1
            return (bajo if datos[bajo] == objetivo else -1), sondeos
        pos = bajo + ((objetivo - datos[bajo]) * (alto - bajo)
                      // (datos[alto] - datos[bajo]))
        sondeos += 1
        if datos[pos] == objetivo:
            return pos, sondeos
        if datos[pos] < objetivo:
            bajo = pos + 1
        else:
            alto = pos - 1
    return -1, sondeos


if __name__ == "__main__":
    lista = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    print("Lista (ordenada, uniforme):", lista)
    for valor in (10, 70, 100, 55, 5, 120):
        indice, sondeos = busqueda_interpolada_con_conteo(lista, valor)
        if indice == -1:
            print(f"Buscar {valor}: no encontrado ({sondeos} sondeos)")
        else:
            print(f"Buscar {valor}: indice {indice} ({sondeos} sondeos)")
    repetidos = [4, 4, 4, 4]
    print("Lista con valores repetidos:", repetidos)
    print("Buscar 4:", busqueda_interpolada(repetidos, 4),
          "| Buscar 5:", busqueda_interpolada(repetidos, 5))
    print("Lista vacia, buscar 1:", busqueda_interpolada([], 1))
