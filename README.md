# Portafolio digital · Estructuras de Datos y Algoritmos

**Meta 5.2 · Daniel De Jesus Soto Lopez · 2026**
Universidad Autónoma de Baja California · Facultad de Ciencias de la Ingeniería y Tecnología ·
Licenciatura en Desarrollo de Software · Docente: Abigail Moreno Cabrera

Sitio web estático que reúne los programas, reportes, pruebas de escritorio y resultados de las cinco
unidades de la materia, junto con la reflexión final sobre la optimización de recursos computacionales.

## Cómo abrirlo

- **En línea:** <https://daniel-sotodev.github.io/M5.2_Soto_Daniel/> (GitHub Pages, repositorio
  <https://github.com/Daniel-SotoDev/M5.2_Soto_Daniel>).
- **Localmente:** desde esta carpeta ejecuta `py -m http.server 8000` y abre <http://localhost:8000>.
  También se puede abrir `index.html` directamente con doble clic.

## Estructura

```text
index.html            Inicio: datos académicos, unidades, reflexión y documentación
unidad-1.html ... unidad-5.html   Una página por unidad con la ficha de cada actividad
evidencias.html       Catálogo de todos los archivos con filtros por unidad y tipo
reflexion.html        Reflexión final integradora
referencias.html      Referencias APA 7 y fuentes de cada reporte
assets/css, assets/js Estilos y JavaScript sin dependencias
evidencias/unidad-N/meta-X-Y/
    codigo/           Programas .py originales (y su vista .py.html con números de línea)
    reportes/         Reporte final en PDF
    resultados/       CSV, salidas de ejecución e imágenes
    capturas/         Capturas originales extraídas del reporte (Meta 1.1)
herramientas/verificar_enlaces.py   Revisión automática de enlaces locales
```

## Ejecutar los programas

GitHub Pages no ejecuta Python. Descarga la carpeta `codigo/` de la actividad y ejecuta, por ejemplo:

```powershell
py main.py
py -m unittest test_tabla_hash.py -v
```

Se usó Python 3.14.0. Solo `visualizar.py` y `graficar_resultados.py` requieren matplotlib.
`graficar_resultados.py` (Meta 3.2) lee `resultados_busquedas.csv` de su misma carpeta: copia ese
archivo desde `resultados/` a `codigo/` antes de ejecutarlo. `soporte_daniel_soto.py` (Meta 1.2) es
interactivo y pide datos por teclado.

## Verificar los enlaces

```powershell
py herramientas/verificar_enlaces.py
```

## Documentos de control

- `INVENTARIO_EVIDENCIAS.md`: qué se encontró, qué versión se usó y qué falta.
- `VALIDACION_FINAL.md`: lista de cumplimiento con las comprobaciones realizadas.
- `PUBLICACION_GITHUB_PAGES.md`: pasos para publicar el sitio.
