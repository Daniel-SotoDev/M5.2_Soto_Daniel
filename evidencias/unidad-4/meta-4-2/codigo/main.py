import sys

from arbol_bst import ArbolBinarioBusqueda

# Identificadores simulados, en el orden en que se insertan
IDENTIFICADORES = [50, 30, 70, 20, 40, 60, 80, 35, 45, 65]

pruebas = []


def verificar(descripcion, esperado, obtenido):
    estado = "Correcto" if esperado == obtenido else "Fallido"
    pruebas.append(estado)
    print(f"  [{estado}] {descripcion}")
    print(f"      esperado: {esperado}")
    print(f"      obtenido: {obtenido}")


def titulo(texto):
    print()
    print(texto)
    print("-" * len(texto))


def mostrar_niveles(arbol):
    for i, nivel in enumerate(arbol.nodos_por_nivel()):
        print(f"  Nivel {i}: {nivel}")


def main():
    print(f"Python {sys.version.split()[0]}")

    titulo("1. Construccion del arbol")
    arbol = ArbolBinarioBusqueda()
    verificar("arbol nuevo vacio", True, arbol.esta_vacio())
    verificar("altura de arbol vacio", -1, arbol.altura())
    verificar("minimo de arbol vacio", None, arbol.minimo())
    for valor in IDENTIFICADORES:
        arbol.insertar(valor)
    print(f"  Orden de insercion: {IDENTIFICADORES}")
    mostrar_niveles(arbol)
    verificar("cantidad de nodos", 10, len(arbol))
    verificar("arbol con datos no vacio", False, arbol.esta_vacio())
    verificar("insertar duplicado 40 se rechaza", False, arbol.insertar(40))
    verificar("tamano sin cambios tras duplicado", 10, len(arbol))

    titulo("2. Recorridos")
    pre = arbol.preorden()
    ino = arbol.inorden()
    post = arbol.postorden()
    niv = arbol.por_niveles()
    print(f"  Preorden   : {pre}")
    print(f"  Inorden    : {ino}")
    print(f"  Postorden  : {post}")
    print(f"  Por niveles: {niv}")
    verificar("inorden en orden ascendente", sorted(IDENTIFICADORES), ino)
    verificar("inorden iterativo igual al recursivo", ino, arbol.inorden_iterativo())
    verificar("preorden inicia con la raiz", 50, pre[0])
    verificar("postorden termina con la raiz", 50, post[-1])

    titulo("3. Consultas")
    verificar("minimo", 20, arbol.minimo())
    verificar("maximo", 80, arbol.maximo())
    verificar("altura (aristas)", 3, arbol.altura())
    for valor in (50, 45, 55):
        encontrado, ruta = arbol.ruta_busqueda(valor)
        print(f"  buscar({valor}) -> {encontrado}; ruta {ruta}; "
              f"comparaciones con nodos: {len(ruta)}")
    verificar("buscar 45 (existe)", True, arbol.buscar(45))
    verificar("buscar 55 (no existe)", False, arbol.buscar(55))

    titulo("4. Eliminacion")
    verificar("eliminar 30 (dos hijos)", True, arbol.eliminar(30))
    print("  Arbol despues de eliminar 30:")
    mostrar_niveles(arbol)
    print(f"  Inorden: {arbol.inorden()}")
    verificar("35 (sucesor) ocupa el lugar de 30",
              [50, 35, 70], arbol.por_niveles()[:3])
    verificar("eliminar 20 (hoja)", True, arbol.eliminar(20))
    verificar("eliminar 60 (un hijo)", True, arbol.eliminar(60))
    verificar("65 sube como hijo izquierdo de 70",
              65, arbol.raiz.derecho.izquierdo.valor)
    verificar("eliminar 99 (no existe)", False, arbol.eliminar(99))
    print("  Arbol final:")
    mostrar_niveles(arbol)
    print(f"  Preorden   : {arbol.preorden()}")
    print(f"  Inorden    : {arbol.inorden()}")
    print(f"  Postorden  : {arbol.postorden()}")
    print(f"  Por niveles: {arbol.por_niveles()}")
    verificar("inorden sigue ordenado", [35, 40, 45, 50, 65, 70, 80], arbol.inorden())
    verificar("nodos restantes", 7, len(arbol))
    verificar("altura final (rama 50-35-40-45)", 3, arbol.altura())

    titulo("5. Eliminar la raiz hasta vaciar el arbol")
    while not arbol.esta_vacio():
        arbol.eliminar(arbol.raiz.valor)
    verificar("arbol vacio tras eliminar todo", True, arbol.esta_vacio())
    verificar("tamano final", 0, len(arbol))

    print()
    correctas = pruebas.count("Correcto")
    print(f"Pruebas correctas: {correctas} de {len(pruebas)}")


if __name__ == "__main__":
    main()
