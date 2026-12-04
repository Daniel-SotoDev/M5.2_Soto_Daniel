"""Revisa los enlaces locales del portafolio.

Detecta archivos inexistentes, rutas incorrectas, imagenes ausentes, anclas
(#id) que no existen, rutas absolutas que fallarian en GitHub Pages y
diferencias de mayusculas y minusculas (GitHub Pages distingue entre ellas).

Uso, desde la carpeta del sitio:  py herramientas/verificar_enlaces.py
"""
import html.parser
import os
import sys
from urllib.parse import unquote, urlsplit

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Analizador(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.enlaces = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for campo in ("href", "src"):
            if campo in a and a[campo] is not None:
                self.enlaces.append((tag, campo, a[campo]))


def existe_exacto(ruta):
    """Comprueba que cada parte de la ruta coincida en mayusculas y minusculas."""
    actual = RAIZ
    for parte in os.path.relpath(ruta, RAIZ).split(os.sep):
        if parte in ("", "."):
            continue
        if not os.path.isdir(actual) or parte not in os.listdir(actual):
            return False
        actual = os.path.join(actual, parte)
    return True


def main():
    paginas = {}
    for carpeta, _, archivos in os.walk(RAIZ):
        if ".git" in carpeta:
            continue
        for nombre in archivos:
            if nombre.endswith(".html"):
                ruta = os.path.join(carpeta, nombre)
                a = Analizador()
                a.feed(open(ruta, encoding="utf-8").read())
                paginas[os.path.normcase(ruta)] = (ruta, a)

    errores, revisados, externos = [], 0, set()
    for ruta, a in paginas.values():
        rel_pagina = os.path.relpath(ruta, RAIZ)
        for tag, campo, valor in a.enlaces:
            partes = urlsplit(valor)
            if partes.scheme in ("http", "https", "mailto"):
                externos.add(valor)
                continue
            revisados += 1
            if valor.startswith("/"):
                errores.append(f"{rel_pagina}: ruta absoluta no permitida: {valor}")
                continue
            if partes.path == "":
                destino, pagina_destino = ruta, a
            else:
                destino = os.path.normpath(os.path.join(os.path.dirname(ruta), unquote(partes.path)))
                if not os.path.exists(destino):
                    errores.append(f"{rel_pagina}: no existe {valor}")
                    continue
                if not existe_exacto(destino):
                    errores.append(f"{rel_pagina}: mayusculas/minusculas distintas en {valor}")
                    continue
                pagina_destino = paginas.get(os.path.normcase(destino), (None, None))[1]
            if partes.fragment and pagina_destino is not None and unquote(partes.fragment) not in pagina_destino.ids:
                errores.append(f"{rel_pagina}: el ancla #{partes.fragment} no existe en {valor or rel_pagina}")

    print(f"Paginas HTML revisadas: {len(paginas)}")
    print(f"Enlaces y recursos locales revisados: {revisados}")
    print(f"Enlaces externos (no se revisan sin conexion): {len(externos)}")
    for x in sorted(externos):
        print(f"  - {x}")
    if errores:
        print(f"\nErrores: {len(errores)}")
        for x in errores:
            print("  " + x)
        return 1
    print("\nSin errores: todos los enlaces locales apuntan a archivos existentes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
