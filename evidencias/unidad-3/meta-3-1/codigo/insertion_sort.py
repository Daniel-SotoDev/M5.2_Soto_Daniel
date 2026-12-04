def insertion_sort(datos):
    # Ordena con Insertion Sort
    for i in range(1, len(datos)):
        valor = datos[i]
        j = i - 1
        # Desplaza a la derecha los mayores que valor
        while j >= 0 and datos[j] > valor:
            datos[j + 1] = datos[j]
            j -= 1
        # Inserta el valor en su posicion
        datos[j + 1] = valor
    return datos


if __name__ == "__main__":
    lista = [5, 3, 8, 4, 2]
    print("Lista original:", lista)
    print("Insertion Sort:", insertion_sort(lista[:]))
