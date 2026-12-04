import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from main import NUEVOS, PRODUCTOS
from tabla_hash import TablaHash


def dibujar_tabla(ax, tabla, titulo, resaltar):
    filas = tabla.capacidad
    for i, cubeta in enumerate(tabla.buckets):
        y = filas - 1 - i
        ax.add_patch(FancyBboxPatch((0, y + 0.12), 0.75, 0.76, boxstyle="round,pad=0.02",
                                    fc="#E8E8E8", ec="#555555", lw=1))
        ax.text(0.375, y + 0.5, str(i), ha="center", va="center", fontsize=10, fontweight="bold")
        x = 0.75
        if not cubeta:
            ax.text(x + 0.25, y + 0.5, "[ ]", ha="left", va="center", fontsize=9, color="#888888")
        for p in cubeta:
            ax.annotate("", xy=(x + 0.45, y + 0.5), xytext=(x + 0.02, y + 0.5),
                        arrowprops=dict(arrowstyle="->", color="#444444", lw=1.1))
            x += 0.45
            color = "#F9D6D5" if i == resaltar else "#DCEBFA"
            borde = "#B03A2E" if i == resaltar else "#2E6DA4"
            ax.add_patch(FancyBboxPatch((x, y + 0.14), 0.95, 0.72, boxstyle="round,pad=0.02",
                                        fc=color, ec=borde, lw=1.3))
            ax.text(x + 0.475, y + 0.5, str(p.codigo), ha="center", va="center", fontsize=10)
            x += 0.95
    ax.set_xlim(-0.1, 5.15)
    ax.set_ylim(-0.2, filas + 0.1)
    ax.axis("off")
    ax.set_title(titulo, fontsize=10.5)


def main():
    tabla = TablaHash(capacidad=10)
    for p in PRODUCTOS:
        tabla.insertar(p)
    estado_inicial = TablaHash(capacidad=10)
    for p in PRODUCTOS:
        estado_inicial.insertar(p)

    tabla.eliminar(111)
    for p in NUEVOS:
        tabla.insertar(p)

    fig, (izq, der) = plt.subplots(1, 2, figsize=(10, 6.6),
                                   gridspec_kw={"width_ratios": [1, 1]})
    dibujar_tabla(izq, estado_inicial,
                  "a) Capacidad 10, 6 registros, α = 0.60\nColisión en la cubeta 1 (101, 111, 121)", 1)
    dibujar_tabla(der, tabla,
                  "b) Después del rehashing: capacidad 20, 8 registros, α = 0.40\n"
                  "(111 eliminado; 650, 763 y 874 insertados)", 1)
    fig.tight_layout()
    fig.savefig("tabla_hash_colisiones.png", dpi=200)
    print("Imagen guardada en tabla_hash_colisiones.png")


if __name__ == "__main__":
    main()
