Crear únicamente un panel de administración independiente para cargar personajes con imágenes en la base de datos existente caballeros_del_zodiaco.

1. Alcance

- Crear solamente el panel administrativo.
- No crear una aplicación pública, una wiki, una portada, tarjetas de personajes ni páginas públicas de detalle.
- No modificar el proyecto público existente.
- Incluir únicamente listado administrativo y alta de personajes.
- No incluir edición, eliminación, login ni registro en esta primera versión de práctica local.
- La ruta / debe redirigir al listado administrativo.

2. Tecnologías y nivel

- Python y Flask.
- MySQL con XAMPP y mysql-connector-python.
- Plantillas HTML con Jinja.
- CSS sencillo con Flexbox y medidas en píxeles.
- POO básica: una clase Personaje con constructor, atributos y métodos cuando sean necesarios.
- Consultas SQL directas y parametrizadas.
- Comentarios explicativos en español.
- No usar SQLAlchemy, ORM, React, Bootstrap ni patrones avanzados.

3. Base de datos existente

Usar caballeros_del_zodiaco y sus dos tablas:

- categorias: id_categoria, nombre_categoria.
- personajes: id_personaje, nombre, fecha_nacimiento, lugar_nacimiento, , 
  descripción, genero, edad, peso, altura, maestro, constelación, armadura, imagen,
  id_ categoria.

El archivo requisitos/caballeros_del_zodiaco.sql sirve como referencia del esquema.

No ejecutar el SQL automáticamente, crear otra base, modificar tablas, borrar registros ni cargar datos de prueba en la base existente.

4. Pantallas y rutas

GET /:
- Redirigir a /admin/personajes.

GET /admin/personajes:
- Mostrar una tabla administrativa con imagen pequeña, nombre, categoría, fecha_nacimiento, lugar_nacimiento, descripción, genero, edad, peso, altura, maestro, constelación, armadura.
- Mostrar un botón “Nuevo personaje”.
- Si no hay registros, mostrar un mensaje claro.

GET /admin/personajes/nuevo:
- Mostrar el formulario de alta.

POST /admin/personajes/nuevo:
- Validar los datos y la imagen.
- Guardar el personaje.
- Redirigir al listado y mostrar un mensaje de confirmación.

No crear otras pantallas funcionales fuera de este alcance.

5. Formulario de alta

Campos:

- Nombre: obligatorio, hasta 100 caracteres.
- Categoría: selector obligatorio.
- Fecha de nacimiento: campo de texto, obligatorio.
- Lugar de nacimiento: obligatorio.
- Descripción: obligatoria.
- Género: obligatorio.
- Edad: obligatorio.
- Peso: obligatorio.
- Altura: obligatorio.
- Maestro: obligatorio.
- Constelación: obligatorio.
- Armadura: obligatorio.
- Imagen: archivo obligatorio.
- Botones “Guardar personaje” y “Cancelar”.

Los selectores deben obtener sus opciones desde la base de datos, mostrar nombres y enviar los IDs correspondientes.

Validar del lado del servidor:
- Campos obligatorios y nombre no vacío después de quitar espacios.
- Longitud máxima del nombre.
- Nombre no repetido.
- Existencia de los IDs seleccionados.
- Imagen válida y dentro del tamaño permitido.

6. Imágenes compartidas con la aplicación pública

El panel será independiente, pero los personajes e imágenes deben poder utilizarse desde la aplicación pública existente.

- Configurar una ruta absoluta IMAGENES_DIR que apunte a la carpeta app/static/img de la aplicación pública.
- Documentar dónde cambiar esa ruta.
- Guardar las nuevas imágenes en esa carpeta compartida.
- No crear una segunda copia de las imágenes dentro del panel.
- Guardar solamente el nombre del archivo en personajes.imagen.
- Para mostrar miniaturas en el panel, servir archivos de esa carpeta mediante una ruta controlada, por ejemplo /imagenes/<nombre>.
- Resolver los archivos únicamente dentro de IMAGENES_DIR, sin permitir acceder a otras carpetas.
- Mantener compatibles las imágenes existentes, incluida personaje.svg.

Para nuevas cargas:
- Usar multipart/form-data.
- Aceptar JPG, JPEG, PNG y WEBP.
- Validar extensión y contenido real de la imagen en el servidor.
- Limitar cada archivo a 5 MB y configurar un límite de petición ligeramente mayor.
- Generar nombres únicos para evitar sobrescrituras.
- Si la carpeta configurada no existe, mostrar un error claro de configuración.

7. Guardado y errores

- Usar consultas parametrizadas.
- Usar commit al guardar y rollback si falla.
- Cerrar conexiones y cursores.
- Si falla el INSERT, eliminar solamente la imagen nueva guardada durante ese intento.
- No eliminar ni modificar imágenes anteriores.
- Mostrar mensajes claros en español.
- Conservar los campos de texto y selectores cuando falle la validación.
- Informar que la imagen debe volver a seleccionarse.
- No mostrar contraseñas ni detalles internos de MySQL en la página.

8. Ejecución y entrega

- Ejecutar el panel localmente en el puerto 5001 para poder usarlo junto a la aplicación pública.
- Mantener la configuración de conexión en un archivo claramente identificado.
- Documentar la instalación de cada dependencia con comandos separados.
- Incluir un README con configuración, ejecución y pruebas.
- Explicar brevemente los archivos y el recorrido del alta.
- Verificar listado, alta correcta, campos vacíos, nombre repetido, IDs inválidos e imágenes inválidas o demasiado grandes.
- Confirmar que los errores no dejan registros incompletos ni archivos nuevos sin un registro asociado.
- No modificar datos existentes durante las pruebas.
- Indicar expresamente qué verificaciones quedaron pendientes si MySQL no estuvo disponible.

