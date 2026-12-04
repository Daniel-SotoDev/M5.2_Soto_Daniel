def bubble_sort(datos):
    # Ordena con Bubble Sort (intercambio de adyacentes)
    n = len(datos)
    for i in range(n - 1):
        hubo_intercambio = False
        # Los ultimos i elementos ya estan en su lugar
        for j in range(n - 1 - i):
            if datos[j] > datos[j + 1]:
                datos[j], datos[j + 1] = datos[j + 1], datos[j]
                hubo_intercambio = True
        # Si no hubo intercambios la lista ya esta ordenada
        if not hubo_intercambio:
            break
    return datos


if __name__ == "__main__":
    lista = [5, 3, 8, 4, 2]
    print("Lista original:", lista)
    print("Bubble Sort:   ", bubble_sort(lista[:]))
