# Actividad: diseno y correccion de algoritmos


# Busca un valor en el arreglo
def busqueda_secuencial(datos, objetivo):
    for indice, valor in enumerate(datos):
        if valor == objetivo:
            return indice
    return -1


# Calcula el factorial de forma iterativa
def factorial(n):
    # Valida la precondicion
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError("n debe ser un entero no negativo")

    resultado = 1

    for i in range(2, n + 1):
        resultado *= i

    return resultado


# Busca un valor y cuenta las comparaciones
def busqueda_con_comparaciones(datos, objetivo):
    comparaciones = 0

    for indice, valor in enumerate(datos):
        comparaciones += 1

        if valor == objetivo:
            return indice, comparaciones

    return -1, comparaciones


# Ejecuta pruebas basicas
def ejecutar_pruebas():
    datos = [8, 7, 10, 5, 1, 11, 6]

    # Pruebas de busqueda
    assert busqueda_secuencial(datos, 8) == 0
    assert busqueda_secuencial(datos, 5) == 3
    assert busqueda_secuencial(datos, 6) == 6
    assert busqueda_secuencial(datos, 99) == -1
    assert busqueda_secuencial([], 10) == -1

    # Casos del ejercicio 1
    ejemplo = [18, 7, 24, 3, 15, 9]
    assert busqueda_secuencial(ejemplo, 18) == 0
    assert busqueda_secuencial(ejemplo, 24) == 2
    assert busqueda_secuencial(ejemplo, 15) == 4
    assert busqueda_secuencial(ejemplo, 9) == 5
    assert busqueda_secuencial(ejemplo, 40) == -1

    # Pruebas de factorial
    assert factorial(0) == 1
    assert factorial(1) == 1
    assert factorial(3) == 6
    assert factorial(5) == 120
    assert factorial(6) == 720

    # Entrada invalida
    try:
        factorial(-1)
        assert False
    except ValueError:
        pass

    # Pruebas de comparaciones
    assert busqueda_con_comparaciones(datos, 8) == (0, 1)
    assert busqueda_con_comparaciones(datos, 5) == (3, 4)
    assert busqueda_con_comparaciones(datos, 6) == (6, 7)
    assert busqueda_con_comparaciones(datos, 99) == (-1, 7)

    print("Todas las pruebas fueron correctas.")


# Control principal
def main():
    print("EJERCICIO 1: BUSQUEDA EN ARREGLO NO ORDENADO")

    datos = [18, 7, 24, 3, 15, 9]
    objetivo = 15
    posicion = busqueda_secuencial(datos, objetivo)

    print(f"Datos: {datos}")
    print(f"Objetivo: {objetivo}")
    print(f"Posicion: {posicion}")

    print("\nEJERCICIO 2: FACTORIAL")

    for n in range(7):
        print(f"{n}! = {factorial(n)}")

    print("\nEJERCICIO 3: CASOS DE BUSQUEDA SECUENCIAL")

    datos = [8, 7, 10, 5, 1, 11, 6]
    print(f"Datos: {datos}")

    casos = [
        ("Mejor caso", 8),
        ("Caso promedio", 5),
        ("Peor caso", 6),
        ("No existe", 99)
    ]

    for nombre, objetivo in casos:
        posicion, comparaciones = busqueda_con_comparaciones(datos, objetivo)
        print(
            f"{nombre}: "
            f"objetivo={objetivo}, "
            f"posicion={posicion}, "
            f"comparaciones={comparaciones}"
        )

    # Promedio teorico con posiciones igualmente probables
    n = len(datos)
    promedio = (n + 1) / 2
    print(f"Promedio teorico (n + 1) / 2 = {promedio}")

    print("\nPRUEBAS AUTOMATIZADAS")
    ejecutar_pruebas()


if __name__ == "__main__":
    main()
