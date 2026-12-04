"""Dibuja el arbol de Huffman de la prueba de escritorio (requiere matplotlib).

Ejecutar con:  py visualizar.py [texto]
"""

import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import huffman
from main import TEXTO_ESCRITORIO


def posiciones(raiz):
    """x segun el orden de las hojas de izquierda a derecha, y segun la profundidad."""
    pos = {}
    contador = [0]

    def visitar(nodo, nivel):
        if nodo.es_hoja():
            pos[nodo] = (contador[0], -nivel)
            contador[0] += 1
            return
        visitar(nodo.izquierdo, nivel + 1)
        visitar(nodo.derecho, nivel + 1)
        pos[nodo] = ((pos[nodo.izquierdo][0] + pos[nodo.derecho][0]) / 2, -nivel)

    visitar(raiz, 0)
    return pos


def dibujar(texto, ruta):
    datos = texto.encode("utf-8")
    raiz = huffman.construir_arbol(huffman.contar_frecuencias(datos))
    codigos = huffman.generar_codigos(raiz)
    pos = posiciones(raiz)

    hojas = sum(1 for n in pos if n.es_hoja())
    niveles = -min(y for _, y in pos.values())
    fig, ax = plt.subplots(figsize=(1.45 * hojas + 1, 1.35 * niveles + 1.4))

    for nodo, (x, y) in pos.items():
        if nodo.es_hoja():
            continue
        for hijo, bit in ((nodo.izquierdo, "0"), (nodo.derecho, "1")):
            hx, hy = pos[hijo]
            ax.plot([x, hx], [y, hy], color="#555555", lw=1.4, zorder=1)
            ax.text((x + hx) / 2 + (-0.13 if bit == "0" else 0.13), (y + hy) / 2 + 0.05, bit,
                    ha="center", va="center", fontsize=12, fontweight="bold", color="#C0392B",
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"), zorder=3)

    for nodo, (x, y) in pos.items():
        if nodo.es_hoja():
            ax.text(x, y, f"{huffman.describir_simbolo(nodo.simbolo)}\n{nodo.frecuencia}",
                    ha="center", va="center", fontsize=12, linespacing=1.25,
                    bbox=dict(boxstyle="round,pad=0.45", fc="#DCEBFA", ec="#2E6DA4", lw=1.6), zorder=4)
            ax.text(x, y - 0.5, codigos[nodo.simbolo], ha="center", va="center",
                    fontsize=10.5, family="monospace", color="#1F3B57", zorder=4)
        else:
            ax.scatter([x], [y], s=1500, c="#F3F3F3", edgecolors="#444444", linewidths=1.6, zorder=2)
            ax.text(x, y, str(nodo.frecuencia), ha="center", va="center", fontsize=12,
                    fontweight="bold", zorder=4)
            ax.text(x, y + 0.36, f"N{nodo.orden - 255}", ha="center", va="center",
                    fontsize=9, color="#666666", zorder=4)

    xs = [x for x, _ in pos.values()]
    ax.set_xlim(min(xs) - 0.7, max(xs) + 0.7)
    ax.set_ylim(-niveles - 0.85, 0.65)
    ax.axis("off")
    ax.set_title(f"Texto: \"{texto}\"   (hojas: símbolo y frecuencia; debajo, su código)",
                 fontsize=10.5, color="#333333")
    fig.tight_layout()
    fig.savefig(ruta, dpi=200)
    plt.close(fig)
    print(f"Imagen guardada en {ruta}")


if __name__ == "__main__":
    dibujar(sys.argv[1] if len(sys.argv) > 1 else TEXTO_ESCRITORIO, "arbol_huffman.png")
