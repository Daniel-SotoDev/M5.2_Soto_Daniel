"""Genera las graficas a partir de resultados_busquedas.csv (usa matplotlib)."""

import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

CARPETA = os.path.dirname(os.path.abspath(__file__))
COLORES = {"Secuencial": "#2a78d6", "Binaria": "#eb6834", "Interpolada": "#1baf7a"}
TEXTO = "#0b0b0b"
TEXTO_2 = "#52514e"
REJILLA = "#e4e3df"


def leer_csv():
    with open(os.path.join(CARPETA, "resultados_busquedas.csv"), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def serie(filas, escenario, distribucion, algoritmo, caso, campo):
    puntos = [(int(f["tamano"]), float(f[campo])) for f in filas
              if f["escenario"] == escenario and f["distribucion"] == distribucion
              and f["algoritmo"] == algoritmo and f["caso"] == caso
              and f["componente"] == "busqueda"]
    return zip(*sorted(puntos))


def estilo_ejes(ax, titulo, etiqueta_y):
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title(titulo, loc="left", fontsize=11, color=TEXTO, pad=10)
    ax.set_xlabel("Tamaño de la lista (n)", color=TEXTO_2, fontsize=9)
    ax.set_ylabel(etiqueta_y, color=TEXTO_2, fontsize=9)
    ax.grid(True, which="major", color=REJILLA, linewidth=0.8)
    ax.set_axisbelow(True)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color("#b8b7b1")
    ax.tick_params(colors=TEXTO_2, labelsize=8)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v):,}"))


def etiqueta_final(ax, xs, ys, texto):
    """Etiqueta con el ultimo valor."""
    ax.annotate(texto, (xs[-1], ys[-1]), xytext=(6, 0), textcoords="offset points",
                va="center", fontsize=8.5, color=TEXTO)


def main():
    filas = leer_csv()

    # Tiempo, datos ordenados, valor inexistente
    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=200)
    for algoritmo, color in COLORES.items():
        xs, ys = serie(filas, "A. Ordenados", "Uniforme", algoritmo, "Inexistente", "mediana_ns")
        ys = [y / 1000 for y in ys]  # microsegundos
        ax.plot(xs, ys, color=color, linewidth=2, marker="o", markersize=5,
                markeredgecolor="white", markeredgewidth=1, label=algoritmo)
    estilo_ejes(ax, "Mediana del tiempo de búsqueda de un valor inexistente (datos ordenados)",
                "Tiempo (microsegundos, escala log)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}" if v >= 1 else f"{v:g}"))
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(CARPETA, "grafica_tiempos.png"))
    plt.close(fig)

    # Sondeos, elemento en el 1 %
    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=200)
    series = [
        ("Binaria (uniforme)", "A. Ordenados", "Uniforme", "Binaria", COLORES["Binaria"], "-"),
        ("Interpolada (uniforme)", "A. Ordenados", "Uniforme", "Interpolada",
         COLORES["Interpolada"], "-"),
        ("Interpolada (no uniforme, i³)", "C. Ordenados", "No uniforme (i^3)", "Interpolada",
         "#6250d6", "--"),
    ]
    for nombre, esc, dist, alg, color, linea in series:
        xs, ys = serie(filas, esc, dist, alg, "Inicio (1 %)", "sondeos")
        ax.plot(xs, ys, color=color, linewidth=2, linestyle=linea, marker="o", markersize=5,
                markeredgecolor="white", markeredgewidth=1, label=nombre)
        etiqueta_final(ax, xs, ys, f"{int(ys[-1]):,}")
    estilo_ejes(ax, "Sondeos para encontrar el elemento ubicado en el 1 % de la lista",
                "Número de sondeos (escala log)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlim(right=2.2e6)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(CARPETA, "grafica_sondeos.png"))
    plt.close(fig)
    print("Graficas generadas: grafica_tiempos.png, grafica_sondeos.png")


if __name__ == "__main__":
    main()
