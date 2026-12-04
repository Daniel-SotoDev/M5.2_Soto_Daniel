# Publicación en GitHub Pages

Guía para publicar este portafolio gratis con GitHub Pages. El sitio es estático
(HTML, CSS y JavaScript sin dependencias), usa rutas relativas y no necesita un
proceso de compilación, así que funciona dentro de un repositorio de proyecto
(`https://USUARIO.github.io/M5.2_Soto_Daniel/`).

> Sustituye `USUARIO` por tu nombre de usuario real de GitHub. No escribas
> contraseñas ni tokens en ningún archivo del proyecto. Si Git pide autenticación,
> usa el inicio de sesión del navegador que abre Git Credential Manager.

## Antes de publicar

- El repositorio será **público**: cualquiera podrá ver y descargar todos los
  archivos. La revisión de privacidad está en `VALIDACION_FINAL.md`.
- Límites oficiales de GitHub Pages: el sitio publicado no puede superar 1 GB, el
  repositorio de origen tiene un límite recomendado de 1 GB y hay un límite
  flexible de 100 GB de transferencia al mes. Este portafolio ocupa alrededor de
  8 MB.

## 1. Crear el repositorio

1. Inicia sesión en <https://github.com>.
2. Haz clic en **New repository**.
3. Nombre: `M5.2_Soto_Daniel`.
4. Visibilidad: **Public**.
5. No agregues README, .gitignore ni licencia (ya vienen en esta carpeta).
6. Haz clic en **Create repository**.

## 2. Subir los archivos

### Opción A: desde la terminal (PowerShell), dentro de esta carpeta

```powershell
git init
git add .
git commit -m "Portafolio digital Meta 5.2"
git branch -M main
git remote add origin https://github.com/USUARIO/M5.2_Soto_Daniel.git
git push -u origin main
```

### Opción B: desde el navegador

En la página del repositorio vacío usa **uploading an existing file** y arrastra
**el contenido** de esta carpeta (no la carpeta misma), de modo que
`index.html` quede en la raíz del repositorio. Confirma con **Commit changes**.
El navegador puede no subir archivos que empiezan con punto; si `.nojekyll` no
aparece, créalo con **Add file > Create new file** y déjalo vacío.

## 3. Configurar la rama `main`

Comprueba en la página del repositorio que la rama se llama `main` y que en la
raíz aparecen `index.html` y `.nojekyll`.

## 4 a 8. Activar GitHub Pages

4. En el repositorio, abre **Settings** (icono de engrane).
5. En la barra lateral, sección *Code, planning, and automation*, abre **Pages**.
6. En **Build and deployment**, en **Source**, elige **Deploy from a branch**.
7. En el menú de la rama elige **main** y en el de carpeta **/ (root)**.
8. Haz clic en **Save**.

## 9. Obtener la URL

Después de unos minutos, la misma página **Settings > Pages** muestra el aviso
*Your site is live at* con la dirección, que tendrá la forma:

```
https://USUARIO.github.io/M5.2_Soto_Daniel/
```

El avance también se ve en la pestaña **Actions** (flujo *pages build and deployment*).

## 10. Verificar la publicación

1. Abre la URL y recorre Inicio, las cinco unidades, Evidencias, Reflexión y Referencias.
2. Abre un reporte PDF, la vista de un archivo `.py` y descarga un archivo.
3. Prueba la página en el teléfono (menú desplegable).
4. Si aparece un error 404, espera unos minutos y revisa que `index.html` esté
   en la raíz y que la fuente sea `main` y `/ (root)`.

## Actualizar el sitio

```powershell
git add .
git commit -m "Actualiza el portafolio"
git push
```

Cada envío a `main` vuelve a publicar el sitio.

Documentación oficial: <https://docs.github.com/en/pages>
