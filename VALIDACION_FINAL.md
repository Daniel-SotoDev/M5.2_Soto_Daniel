# Validación final

Primera validación: 4 de diciembre de 2026. Auditoría final de calidad y privacidad: 4 de diciembre de
2026, antes de publicar. Python 3.14.0, Windows 11, Microsoft Edge.

| Requisito | Estado | Observaciones |
|---|---|---|
| Competencia del curso revisada | No verificable | No se localizaron el programa de la unidad de aprendizaje, la competencia general ni la rúbrica. Se usaron los requisitos de la actividad y el ejemplo `Portafolio Digital.pdf` (solo organización). |
| Unidad I integrada | Parcial | Metas 1.1 y 1.2. El código de la 1.1 no existe como archivo .py; se publican las capturas originales y una prueba complementaria basada en su transcripción. |
| Unidad II integrada | Parcial | Metas 2.1 y 2.2. El código de la 2.1 solo estaba en el reporte; se publica una transcripción identificada como tal en la página y dentro del propio archivo. |
| Unidad III integrada | Completo | Metas 3.1 y 3.2 con código, reportes, CSV y salidas. Las discrepancias entre tablas, CSV y capturas están documentadas con su causa (ver abajo). |
| Unidad IV integrada | Completo | Metas 4.1, 4.2 y 4.3. Se agregaron `grafo.py`, `arbol_bst.py` y `test_huffman.py`, que faltaban en los paquetes de entrega. |
| Unidad V integrada | Parcial | Meta 5.1 completa. Heaps y tries solo tienen fundamento teórico; no hay implementación. La Meta 5.2 es este sitio. |
| Código fuente disponible | Completo | 30 archivos .py con vista HTML y descarga (29 originales y 1 transcripción). Sintaxis revisada con `ast.parse`; los programas principales y las pruebas se ejecutaron desde las copias publicadas. |
| Reportes incluidos | Completo | 10 PDF finales. En las copias públicas solo se limpiaron metadatos y se ocultaron rutas de carpetas en capturas (ver Privacidad). |
| Pruebas de escritorio documentadas | Completo | 38 bloques en 10 actividades, con entrada, pasos, resultado esperado y observado. Las que no estaban en los reportes se marcan como complementarias. |
| Mejor caso analizado | Completo | En todas las actividades con programa. |
| Caso promedio analizado | Completo | Con ejemplo representativo y el supuesto usado (posiciones equiprobables, hash uniforme, inserción aleatoria, etc.). |
| Peor caso analizado | Completo | Donde no hay diferencia asintótica (selección, min/max, factorial, BFS, DFS, Merge Sort, filtro por rango) se explica por qué, sin inventar diferencias. En Huffman se distingue entre tasa de compresión y complejidad temporal. |
| Reflexión final incluida | Completo | `reflexion.html`, 689 palabras. |
| Sitio responsivo | Completo | Probado con clics reales en Edge (DevTools Protocol) a 390 px con emulación móvil y a 1366 px: ninguna de las 10 páginas principales desborda horizontalmente, ni siquiera con todas las secciones abiertas. Revisión visual adicional a 820 px. |
| Menú móvil | Completo | Clic abre y cierra, los 5 enlaces son visibles, Escape lo cierra y devuelve el foco al botón, y los enlaces navegan (Reflexión, Unidades). |
| Enlaces verificados | Completo | `herramientas/verificar_enlaces.py`: 39 páginas, 808 enlaces y recursos locales, sin errores. Además se descargaron por HTTP las 118 URL locales distintas desde un subdirectorio `/M5.2_Soto_Daniel/` (como en GitHub Pages): 118 respuestas 200. Las 39 páginas HTML cargan sin errores de consola. |
| ZIP generado | Completo | Regenerado tras la auditoría y comprobado con `testzip`. |
| Publicado en GitHub Pages | Completo | Publicado el 4 de diciembre de 2026 en https://daniel-sotodev.github.io/M5.2_Soto_Daniel/ (repositorio público Daniel-SotoDev/M5.2_Soto_Daniel, rama `main`, carpeta raíz). En el sitio publicado: 119 URL locales con respuesta 200 y contenido idéntico al local; 32 de 32 pruebas de clics en Edge correctas. |

## Pruebas de interacción (clics reales en Edge)

32 de 32 comprobaciones correctas: menú móvil (abrir, cerrar, Escape, navegar), menú de escritorio,
las 5 tarjetas «Explorar unidad», botón «Expandir/Contraer todas las secciones», apertura de una
sección por clic, índice de actividades con ancla, «Siguiente unidad», enlace con ancla que abre la
sección destino, filtros del catálogo (Unidad III + Código = 9 de 76) y su restablecimiento, «Abrir»
en el catálogo, «Ver código» y «Volver a la actividad» del visor, ausencia de desbordes y de errores
de consola. Al abrir directamente un archivo PNG, el navegador pide `/favicon.ico` en la raíz del
servidor; es un comportamiento normal de los archivos que no son HTML y no afecta al sitio. Las
páginas HTML declaran su propio icono (`assets/img/favicon.svg`).

## Ejecución de programas (desde las copias publicadas)

| Programa | Resultado |
|---|---|
| Meta 1.2 `soporte_daniel_soto.py` (entrada simulada) | Termina sin errores («Programa finalizado») |
| Meta 2.1 transcripción | Termina sin errores |
| Meta 2.2 `actividad_diseno_correccion.py` | «Todas las pruebas fueron correctas» |
| Meta 3.1 tres ordenamientos | Ordenan [5, 3, 8, 4, 2] correctamente |
| Meta 3.2 tres búsquedas | Ejemplos internos correctos |
| Meta 4.1 `main.py` | 19 de 19 pruebas correctas |
| Meta 4.2 `main.py` | 27 de 27 pruebas correctas |
| Meta 4.3 `test_huffman.py` | 34 pruebas correctas |
| Meta 5.1 `test_tabla_hash.py` / `main.py` | 21 pruebas correctas / 8 de 8 verificaciones |

Los experimentos largos se ejecutaron sin errores con copias idénticas de los archivos; sus tiempos
varían en cada equipo.

## Discrepancias de las Metas 3.1 y 3.2 (causa y tratamiento)

No se modificó ningún resultado experimental para hacerlo coincidir.

**Meta 3.1.** Las Tablas 4 y 5 del reporte coinciden con `resultados_ordenamientos_tablas_reporte.csv`
(copia del CSV de la carpeta general, escrito el 17/10/2026 a las 22:02:27). La captura de la
Figura 4 coincide con `resultados_ordenamientos.csv` de la carpeta de entrega (escrito a las 22:29:06).
El script escribe el CSV en la carpeta desde la que se ejecuta: hubo dos ejecuciones, una desde la
carpeta general y otra desde la de entrega. El reporte se exportó a las 22:33:29 con las tablas de la
primera y la captura de la segunda. Las diferencias de tiempo son variaciones normales de medición
(el reporte indica que el equipo funcionaba con batería). Se publican ambos CSV identificados.

**Meta 3.2.** La última ejecución de `experimento_busquedas.py` empezó el 23/10/2026 a las 21:35:41
y terminó a las 21:41:34 (352.3 s), y al terminar sobrescribió `resultados_busquedas.csv` y
`resultados_terminal.txt` de una ejecución anterior. El DOCX se guardó a las 21:39:57 y el PDF se
exportó a las 21:40:57, antes de que terminara: la captura de la Figura 5 muestra las primeras
líneas de esa última ejecución, mientras que las Tablas 3 a 5 y la Figura 6 provienen de la
ejecución anterior, cuyos archivos ya no existen. Los índices y sondeos coinciden en todas las
ejecuciones (al repetir el experimento para el portafolio, esas columnas salieron idénticas); solo
cambian los tiempos. Se publican el CSV y la salida entregados, con la explicación en la página.

## Archivos complementarios, transcritos o reconstruidos

| Archivo o contenido | Identificación |
|---|---|
| `meta-2-1/codigo/codigo_transcrito_reporte_m21.py` | Nombre del archivo, encabezado dentro del archivo, aviso en la ficha y en el inventario |
| Capturas de la Meta 1.1 y transcripción de `practica_estructura.py` | Aviso «Código fuente .py no localizado» y pie de cada figura |
| Pruebas de escritorio complementarias (1.1, 2.1, 3.1 mejor/peor, 3.2, 4.1) | Aviso «Prueba de escritorio complementaria» en cada ficha |
| `grafica_sondeos.png` y `grafica_tiempos_csv_entregado.png` (3.2) | Pie de figura: regeneradas con el CSV entregado |
| `grafo.py`, `arbol_bst.py`, `test_huffman.py` | Aviso «Dependencia faltante en la entrega» / «Archivo agregado» |
| Copias públicas de los PDF y de las capturas de la 1.1 | Aviso en el catálogo y en la Meta 1.1 sobre las rutas ocultas |

## Privacidad

Revisión de los 10 PDF, sus 71 imágenes de contenido, las 13 imágenes PNG del sitio y todos los
archivos de texto (HTML, CSS, JS, MD, PY, CSV, TXT).

- **Rutas personales de Windows:** 30 capturas (28 dentro de los PDF y 2 PNG de la Meta 1.1) mostraban
  rutas como `C:\Users\<usuario>\Desktop\...` y `...\AppData\Local\Python\...`, que revelan el nombre de
  usuario del equipo. En las copias públicas se cubrieron con recuadros grises: detección con el OCR de
  Windows en varias escalas y con colores invertidos, repetida hasta no encontrar coincidencias, más una
  línea cubierta manualmente tras la revisión visual. Una verificación final independiente (84 imágenes,
  168 variantes) no encontró coincidencias. Los PDF originales del curso no se modificaron.
- **Metadatos:** los PDF originales registraban como autora a otra persona (heredado de la plantilla);
  en las copias públicas el autor es el estudiante y se eliminaron creador, productor y XMP.
- **Archivos de texto:** sin rutas de usuario, correos, contraseñas ni tokens.
- **Barra de estado del editor:** por decisión del estudiante, en las copias públicas de la Meta 2.2
  (páginas 6 y 15) se cubrió la barra de estado de VS Code, que listaba las extensiones instaladas.
- **Foto de perfil de la cuenta de VS Code:** visible en algunas capturas; se conserva por decisión del
  estudiante.
- **Nombres en datos de prueba:** las capturas de la Meta 1.2 muestran como clientes del sistema de
  soporte «Daniel Soto», «Yazmin Medina» y «Raul Gonzalez», sin datos de contacto. Se conservan por
  decisión del estudiante.
- No hay archivos `.env`, credenciales, entornos virtuales, cachés ni configuraciones de VS Code
  (`.gitignore` los excluye). No se publicaron los DOCX.

## Cambios de la auditoría final

- Rutas personales ocultas en las copias públicas de los PDF y en 2 capturas PNG.
- Barra de estado de VS Code cubierta en dos capturas de la Meta 2.2 (decisión del estudiante).
- Los tres PDF con espacios en el nombre se publicaron como `M3.2_Soto_Daniel.pdf`,
  `M4.1_Soto_Daniel.pdf` y `M4.2_Soto_Daniel.pdf`.
- Encabezado de transcripción dentro de `codigo_transcrito_reporte_m21.py`.
- Icono del sitio (`assets/img/favicon.svg`).
- La etiqueta de unidad ya no se divide en dos líneas en el teléfono.
- Causas de las discrepancias de las Metas 3.1 y 3.2 documentadas en el sitio y aquí.

## Problemas encontrados en las evidencias originales (no se corrigieron los originales)

- Los paquetes finales de las Metas 4.1 y 4.2 no incluían el módulo del que depende `main.py`; el de la 4.3 no incluía las pruebas.
- La Meta 1.1 usa «s. f.» en sus referencias; la 1.2 tiene una inconsistencia en el peor caso; la 2.1 tiene un dato teórico mal transcrito (9,996 en lugar de 9,966); la 2.2 tiene un arreglo incorrecto en la fila «Arreglo vacío».
- Algunos reportes conservan el encabezado «Propuesta de proyecto» de la plantilla.
