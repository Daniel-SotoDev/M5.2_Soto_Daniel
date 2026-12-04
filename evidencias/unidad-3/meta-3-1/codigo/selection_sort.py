def selection_sort(datos):
    # Ordena con Selection Sort
    n = len(datos)
    for i in range(n - 1):
        # Busca el menor elemento de la parte no ordenada
        pos_menor = i
        for j in range(i + 1, n):
            if datos[j] < datos[pos_menor]:
                pos_menor = j
        # Coloca el menor en la posicion i
        if pos_menor != i:
            datos[i], datos[pos_menor] = datos[pos_menor], datos[i]
    return datos


if __name__ == "__main__":
    lista = [5, 3, 8, 4, 2]
    print("Lista original:", lista)
    print("Selection Sort:", selection_sort(lista[:]))
