import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from arbol_bst import ArbolBinarioBusqueda
from experimento_arbol import orden_equilibrado
from main import IDENTIFICADORES

COLOR_RAIZ = "#1F4E79"
COLOR_NODO = "#D9E2F3"
COLOR_HOJA = "#E2EFDA"
COLOR_LINEA = "#595959"


def posiciones(arbol):
    """Calcula (x, nivel) de cada nodo con un inorden iterativo."""
    pos = {}
    pila = []
    actual, nivel, x = arbol.raiz, 0, 0
    while pila or actual is not None:
        while actual is not None:
            pila.append((actual, nivel))
            actual, nivel = actual.izquierdo, nivel + 1
        actual, nivel = pila.pop()
        pos[actual] = (x, nivel)
        x += 1
        actual, nivel = actual.derecho, nivel + 1
    return pos


def dibujar(arbol, archivo, titulo, ancho, alto, diametro=26, fuente=10):
    pos = posiciones(arbol)
    altura = arbol.altura()
    fig, ax = plt.subplots(figsize=(ancho, alto), dpi=200)

    for nodo, (x, y) in pos.items():
        for hijo in (nodo.izquierdo, nodo.derecho):
            if hijo is not None:
                hx, hy = pos[hijo]
                ax.plot([x, hx], [-y, -hy], color=COLOR_LINEA, lw=1.2, zorder=1)

    # Los marcadores tienen tamano fijo en puntos, asi los nodos son circulos
    # aunque la escala horizontal y vertical sea distinta
    for nodo, (x, y) in pos.items():
        if nodo is arbol.raiz:
            relleno, texto = COLOR_RAIZ, "white"
        elif nodo.izquierdo is None and nodo.derecho is None:
            relleno, texto = COLOR_HOJA, "black"
        else:
            relleno, texto = COLOR_NODO, "black"
        ax.scatter([x], [-y], s=diametro ** 2, facecolor=relleno,
                   edgecolor="#1F3864", linewidths=1.2, zorder=2)
        ax.text(x, -y, str(nodo.valor), ha="center", va="center",
                fontsize=fuente, color=texto, weight="bold", zorder=3)

    # Etiquetas de nivel a la izquierda
    for nivel in range(altura + 1):
        ax.text(-1.0, -nivel, f"Nivel {nivel}", ha="right", va="center",
                fontsize=fuente - 1, color="#404040")
        ax.axhline(-nivel, color="#E6E6E6", lw=0.6, zorder=0)

    ax.set_xlim(-2.6, len(pos) - 0.4)
    ax.set_ylim(-altura - 0.6, 0.6)
    ax.axis("off")
    ax.set_title(titulo, fontsize=fuente + 1, pad=6)
    fig.tight_layout()
    fig.savefig(archivo, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Imagen guardada: {archivo} (altura {altura}, {len(arbol)} nodos)")


def main():
    principal = ArbolBinarioBusqueda(IDENTIFICADORES)
    dibujar(principal, "arbol_bst.png",
            "BST principal (raíz en azul oscuro, hojas en verde)", 8, 3.4,
            diametro=30, fuente=12)

    claves = list(range(10, 160, 10))  # 15 identificadores simulados
    equilibrado = ArbolBinarioBusqueda(orden_equilibrado(claves))
    dibujar(equilibrado, "arbol_equilibrado.png",
            "Inserción por medianas: altura 3", 9, 2.6, diametro=30)

    degenerado = ArbolBinarioBusqueda(claves)
    dibujar(degenerado, "arbol_degenerado.png",
            "Inserción ascendente: altura 14", 9, 5.0,
            diametro=26, fuente=8)


if __name__ == "__main__":
    main()
