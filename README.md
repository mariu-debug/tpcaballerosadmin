# Panel administrativo de Caballeros del Zodiaco

Proyecto Flask **independiente** que contiene **únicamente** el panel administrativo de personajes:

- login con contraseña hasheada (un solo administrador);
- listado con botones de editar y eliminar;
- formulario de alta con imagen;
- formulario de edición (imagen opcional);
- confirmación de eliminación.

No incluye portada pública, wiki, tarjetas, buscador, detalle público ni registro/signup de usuarios. **No modifica la aplicación pública existente**: solo comparte la base `caballeros_del_zodiaco` y la carpeta de imágenes. La edición, la eliminación y el login se agregaron por pedidos posteriores, reemplazando la restricción inicial de “solo alta y listado”.

---

## Archivos

| Archivo | Función |
| --- | --- |
| `config.py` | Configuración de MySQL, `IMAGENES_DIR` y límites de imagen. **Acá se edita la ruta de imágenes.** |
| `run.py` | Arranca el panel en el puerto 5001. |
| `crear_hash.py` | Genera el hash de la contraseña del administrador (no crea usuarios). |
| `app/__init__.py` | Crea la app Flask y carga la configuración. |
| `app/database.py` | Conexión y consultas SQL parametrizadas (sin ORM). |
| `app/models/personaje.py` | Clase `Personaje`: atributos, validación y tuplas para INSERT y UPDATE. |
| `app/utilidades/imagenes.py` | Validación real de JPG/JPEG/PNG/WEBP con Pillow (o firmas de bytes), nombres únicos, control de ruta y búsqueda/borrado de imágenes. |
| `app/routes.py` | `/login`, `/logout`, `/`, listado, alta, edición, eliminación, `/imagenes/<ruta>` y errores 404/413. |
| `app/templates/base.html` | Estructura común, menú, usuario en sesión y mensajes flash. |
| `app/templates/admin/login.html` | Formulario de ingreso del administrador. |
| `app/templates/admin/listado.html` | Listado en tarjetas con toda la información y botones Editar/Eliminar. |
| `app/templates/admin/_formulario.html` | Macro de formulario compartido por alta y edición. |
| `app/templates/admin/nuevo.html` | Formulario de alta (multipart/form-data). |
| `app/templates/admin/editar.html` | Formulario de edición (imagen opcional). |
| `app/templates/admin/eliminar.html` | Confirmación de eliminación. |
| `app/static/css/estilos.css` | CSS simple con Flexbox y medidas en píxeles. |

Se aprovechó la base mínima de Flask que ya existía (`app/`, `run.py`, CSS y plantillas). Se quitó la plantilla sin uso `app/templates/index.html` porque este proyecto no tiene portada pública.

---

## Instalación (comandos individuales)

Desde la carpeta del proyecto, en PowerShell:

1. Crear el entorno virtual:

```powershell
py -3 -m venv .venv
```

2. Activar el entorno virtual:

```powershell
.venv\Scripts\activate
```

3. Instalar Flask:

```powershell
pip install Flask
```

4. Instalar el conector de MySQL:

```powershell
pip install mysql-connector-python
```

5. Instalar Pillow (recomendado; el panel arranca también sin él):

```powershell
pip install Pillow
```

**¿Para qué sirve Pillow?** Abre el archivo subido y llama a `verify()` para comprobar que el contenido **real** es una imagen JPG, PNG o WEBP y que no está corrupta. Si no está instalado, el panel igual funciona: `app/utilidades/imagenes.py` valida las firmas de bytes de cada formato (`FF D8 FF` para JPEG, `89 50 4E 47 0D 0A 1A 0A` para PNG y `RIFF....WEBP` para WEBP). Para una validación más estricta, instalar Pillow con el comando anterior.

**Si aparece `ModuleNotFoundError: No module named 'PIL'`:** activá el entorno (`.venv\Scripts\activate`) y ejecutá `pip install Pillow`. Ya no es obligatorio para iniciar, pero es la forma recomendada de validar imágenes.

---

## Login del panel

Hay **un solo usuario administrador** y no hay registro público ni recuperación de contraseña. La contraseña **nunca se guarda en texto plano**: se guarda un hash generado por Werkzeug.

### Cómo crear el usuario administrador (sin ejecutarlo desde acá)

1. Con el entorno virtual activado, ejecutá:

```powershell
python crear_hash.py
```

2. El script pregunta el usuario y la contraseña dos veces, y muestra algo así:

```python
USUARIO_ADMIN = "admin"
HASH_CONTRASENA_ADMIN = "scrypt:32768:8:1$..."
```

3. Copiá esas dos líneas en `config.py` (reemplazando las que ya están) y **reiniciá el panel**.

`crear_hash.py` usa `generate_password_hash()` de `werkzeug.security`: agrega una sal aleatoria y aplica un algoritmo lento (pbkdf2/scrypt), por lo que dos contraseñas iguales generan hashes distintos. **No crea ningún usuario en MySQL ni guarda datos de ejemplo**: vos decidís el usuario y la contraseña.

Si `HASH_CONTRASENA_ADMIN` está vacío, el login muestra un aviso de configuración y no deja entrar. No se creó ningún registro de usuario: solo existe la configuración que vos completes.

Todas las rutas del panel (`/`, listado, alta, edición, eliminación e imágenes) están protegidas por el decorador `login_requerido`. `/login` y el cierre de sesión están en `/logout`. Para un uso real, también conviene cambiar `SECRET_KEY` en `config.py` por un valor largo y aleatorio.

---

## Configuración

### MySQL

Editar `config.py`, diccionario `MYSQL_CONFIG`:

- `host`: `127.0.0.1`
- `port`: `3306`
- `user`: `root` (valor habitual de XAMPP)
- `password`: dejar `""` si no tiene contraseña, o completar la real
- `database`: `caballeros_del_zodiaco`

La base ya existe. **El panel no ejecuta el SQL de `requisitos/`, no crea otra base, no crea tablas, no borra registros ni modifica el esquema.**

### IMAGENES_DIR (ruta compartida)

Editar `config.py`, constante `IMAGENES_DIR`, con la **ruta absoluta** a la carpeta `app/static/img` **de la aplicación pública**. Actualmente quedó configurada así; verificá que coincida con tu carpeta real:

```python
IMAGENES_DIR = r"C:\Users\Mariana\Desktop\tpcaballerosentrega-main\app\static\img"
```

También se puede pasar por variable de entorno sin tocar el archivo:

```powershell
$env:IMAGENES_DIR = "C:\Users\Mariana\Desktop\tpcaballerosentrega-main\app\static\img"
```

### Subcarpetas por categoría

La carpeta `img` de la aplicación pública tiene las imágenes separadas en `bronce`, `plata`, `oro`, `otros`, etc. El panel usa el diccionario `CARPETAS_POR_CATEGORIA` de `config.py`:

| `id_categoria` | Categoría | Carpeta donde guarda el panel |
| --- | --- | --- |
| 1 | Bronce | `bronce` |
| 2 | Plata | `plata` |
| 3 | Oro | `oro` |
| 4 | Otros | `otros` |

Si aparece una categoría nueva, se usa `CARPETA_PREDETERMINADA = "otros"`. Al cargar un personaje de bronce, el archivo se guarda en `img/bronce/nombre_unico.jpg`, **pero en MySQL se guarda solo `nombre_unico.jpg`**, sin la carpeta, para mantener el requisito original y que la aplicación pública pueda usarlo igual que sus imágenes actuales.

Para las miniaturas, la ruta controlada `/imagenes/<ruta>` busca primero en `img/<carpeta_de_la_categoría>/<nombre>` y, si no está ahí, en `img/<nombre>` (imágenes viejas sueltas como `personaje.svg`). Solo se permiten esas subcarpetas: cualquier otra ruta devuelve 404. Si falta alguna carpeta configurada, el panel muestra un error claro y no guarda nada.

> Nota del esquema existente: `nombre` es `varchar(40)`, por lo que se validan los 100 caracteres pedidos y además se avisa del límite real de 40 para evitar errores al insertar. El listado muestra imagen, nombre, categoría, fecha de nacimiento, lugar de nacimiento, descripción, género, edad, peso, altura, maestro, constelación y armadura, usando solo columnas que ya existen en la tabla.

---

## Ejecución

Con el entorno activado:

```powershell
python run.py
```

Abrir en el navegador:

```
http://127.0.0.1:5001/
```

La raíz (`/`) redirige a `/admin/personajes`. El puerto 5001 deja el puerto por defecto libre para la aplicación pública.

---

## Pasos para probar un alta

1. Abrir `http://127.0.0.1:5001/admin/personajes` y comprobar que aparecen las tarjetas con imagen, todos los datos y los botones Editar/Eliminar a la vista; si la base está vacía debe aparecer el mensaje “No hay personajes cargados todavía”.
2. Clic en **Nuevo personaje** y completar todos los campos; la categoría debe venir del selector de la base.
3. Elegir una imagen JPG, JPEG, PNG o WEBP de hasta 5 MB y clic en **Guardar personaje**.
4. Verificar el mensaje verde de confirmación y que el nuevo registro aparece en el listado.
5. Verificar que el archivo nuevo está en `app/static/img/<carpeta_de_la_categoría>` (por ejemplo `.../img/bronce/nombre.jpg`) y que en MySQL `personajes.imagen` contiene **solo el nombre del archivo**, sin la carpeta.

Pruebas de validación que **no escriben** en la base: dejar campos vacíos, repetir un nombre existente, enviar un ID de categoría inexistente (por ejemplo editando el HTML), subir un `.txt`, subir una imagen falsa y subir un archivo de más de 5 MB. En todos los casos deben aparecer mensajes en español y conservarse el texto cargado; la imagen hay que volver a seleccionarla.

Para comprobar el INSERT real hace falta cargar un registro nuevo. **No se cargaron datos de prueba** en la base existente. Si decidís hacerlo, usá un personaje real: se agregará una fila nueva, sin modificar las existentes.

## Probar edición y eliminación

1. En el listado, clic en **Editar** de cualquier personaje.
2. Cambiar datos y guardar. Dejar el mismo nombre debe ser válido: la validación excluye al propio personaje de la búsqueda de nombres repetidos.
3. Si se elige una imagen nueva, se guarda en la carpeta de la categoría seleccionada. Si no se elige ninguna, se conserva la actual.
4. Si se cambia la categoría sin cambiar la imagen, el archivo viejo queda en su carpeta original y la miniatura igual se encuentra porque se buscan todas las carpetas permitidas.
5. Clic en **Eliminar** en el listado → pantalla de confirmación → **Eliminar personaje**. Se borra la fila y su imagen solo si ningún otro personaje usa ese archivo.

Estas pruebas sí modifican o borran registros existentes: hacelas solo con autorización sobre los datos.

---

## Verificación realizada y pruebas pendientes

Sin ejecutar Python (según la indicación recibida) se verificó de solo lectura, con el cliente de MySQL de XAMPP:

- conexión a `127.0.0.1:3306` y acceso a `caballeros_del_zodiaco`;
- 34 personajes y 4 categorías (`Bronce`, `Plata`, `Oro`, `Otros`);
- 0 nombres repetidos;
- columnas reales de la tabla, para confirmar el orden del INSERT y los límites de texto.

**Quedaron pendientes** (requieren iniciar el panel con Python):

- las rutas HTTP `/login`, `/logout`, `/`, `/admin/personajes`, `/admin/personajes/nuevo`, `/admin/personajes/<id>/editar`, `/admin/personajes/<id>/eliminar` (GET y POST) y `/imagenes/<ruta>`;
- el ingreso con el hash configurado, el rechazo de contraseñas incorrectas y el bloqueo de rutas sin sesión;
- el renderizado de las plantillas y el diseño CSS;
- el guardado físico de la imagen en la subcarpeta de la categoría;
- el alta correcta con INSERT, la edición con UPDATE y la eliminación, con su reflejo en el listado;
- el comportamiento ante campos vacíos, nombre repetido (incluido dejar el mismo nombre al editar), IDs inválidos, imágenes inválidas y mayores a 5 MB;
- la limpieza de la imagen nueva cuando falla el INSERT o el UPDATE, y el borrado de la imagen al eliminar si nadie más la usa.

Tampoco pude probar `/imagenes/<ruta>` ni la búsqueda de miniaturas en las subcarpetas; la ruta real ya está cargada en `config.py`, pero la verificación HTTP la tenés que hacer vos al iniciar el panel.

---

## Recorrido del login, el alta, la edición y la eliminación (resumen)

0. **Login**: `GET /login` muestra el formulario; el `POST` compara el usuario con `USUARIO_ADMIN` y la contraseña con `check_password_hash()` contra `HASH_CONTRASENA_ADMIN`. Si está bien, guarda el nombre en `session["usuario"]`; si no, muestra un mensaje genérico. El decorador `login_requerido` protege todas las demás rutas.
1. **Formulario**: `nuevo.html` envía `multipart/form-data` a `POST /admin/personajes/nuevo`; el selector de categoría se llena desde MySQL.
2. **Validación**: `Personaje.validar()` controla obligatorios, espacios, longitudes, números, nombre repetido y existencia del ID; `imagenes.validar_imagen()` controla extensión, tamaño y contenido real con Pillow (o con firmas de bytes si Pillow no está instalado). Si hay errores, vuelve a mostrarse el formulario con los textos conservados.
3. **Guardado e INSERT**: se genera un nombre único, se guarda el archivo en `IMAGENES_DIR/<carpeta de la categoría>` y se inserta solo su nombre con consulta parametrizada y `commit()`. Si falla, hay `rollback()` y se borra únicamente la imagen recién guardada.
4. **Listado**: redirección a `/admin/personajes`, que trae los personajes con `JOIN` a categorías y muestra las miniaturas mediante `/imagenes/<carpeta>/<nombre>` (o `/imagenes/<nombre>` para las imágenes viejas que están sueltas).
5. **Edición**: `GET /admin/personajes/<id>/editar` precarga los datos con `Personaje.desde_fila()`; el `POST` usa la misma validación (el nombre repetido se ignora para el propio ID), guarda una imagen nueva solo si se eligió, ejecuta un `UPDATE` parametrizado y borra la imagen nueva si falla.
6. **Eliminación**: `GET /admin/personajes/<id>/eliminar` pide confirmación; el `POST` ejecuta el `DELETE` y borra el archivo de imagen solo si `contar_usos_imagen()` devuelve 0, para no afectar a otros personajes.
