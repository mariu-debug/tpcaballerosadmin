"""Rutas del panel: listado, alta, edición y eliminación de personajes."""

import os
from functools import wraps

import mysql.connector
from flask import (
    abort,
    flash,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from app import app, database
from app.models.personaje import Personaje
from app.utilidades import imagenes
from config import HASH_CONTRASENA_ADMIN, IMAGENES_DIR, USUARIO_ADMIN


def login_requerido(funcion):
    """Decorador simple: si no hay sesión, manda al login pidiendo la URL deseada."""
    @wraps(funcion)
    def envolver(*args, **kwargs):
        if "usuario" not in session:
            flash("Iniciá sesión para usar el panel.", "error")
            return redirect(url_for("login", next=request.path))
        return funcion(*args, **kwargs)

    return envolver


def _ruta_segura(destino):
    """Solo permite redirecciones relativas dentro de este panel."""
    return bool(destino) and destino.startswith("/") and not destino.startswith("//")


def _categorias():
    """Trae las categorías para los selectores; si falla, avisa sin romper la página."""
    try:
        return database.obtener_categorias()
    except mysql.connector.Error:
        flash("No se pudieron cargar las categorías. Intentá nuevamente.", "error")
        return []


def _pagina_formulario(plantilla, categorias, personaje, errores, error_config="", titulo=""):
    """Renderiza alta o edición conservando lo que cargó el usuario."""
    return render_template(
        plantilla,
        titulo=titulo,
        categorias=categorias,
        personaje=personaje,
        errores=errores,
        error_config=error_config,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    """Ingreso del administrador. No hay registro ni recuperación de contraseña."""
    if "usuario" in session:
        return redirect(url_for("listado_personajes"))

    destino = request.values.get("next", "")
    if request.method == "GET":
        return render_template(
            "admin/login.html",
            titulo="Iniciar sesión",
            usuario="",
            next_url=destino,
            errores=[],
        )

    usuario = request.form.get("usuario", "").strip()
    contrasena = request.form.get("contrasena", "")
    destino = request.form.get("next", "")

    if not HASH_CONTRASENA_ADMIN:
        errores = [
            "El panel todavía no tiene administrador configurado. "
            "Generá el hash con crear_hash.py y pegalo en config.py."
        ]
        return render_template(
            "admin/login.html",
            titulo="Iniciar sesión",
            usuario=usuario,
            next_url=destino,
            errores=errores,
        )

    # check_password_hash compara la contraseña contra el hash guardado.
    if usuario == USUARIO_ADMIN and check_password_hash(HASH_CONTRASENA_ADMIN, contrasena):
        session.clear()
        session["usuario"] = usuario
        flash("Sesión iniciada correctamente.", "exito")
        return redirect(destino if _ruta_segura(destino) else url_for("listado_personajes"))

    errores = ["Usuario o contraseña incorrectos."]
    return render_template(
        "admin/login.html",
        titulo="Iniciar sesión",
        usuario=usuario,
        next_url=destino,
        errores=errores,
    )


@app.route("/logout", methods=["POST"])
def logout():
    """Cierra la sesión y vuelve al login."""
    session.clear()
    flash("Sesión cerrada.", "exito")
    return redirect(url_for("login"))


@app.route("/")
@login_requerido
def index():
    """La raíz no es una portada: lleva directo al listado del panel."""
    return redirect(url_for("listado_personajes"))


@app.route("/admin/personajes")
@login_requerido
def listado_personajes():
    """Muestra la tabla administrativa con botones de editar y eliminar."""
    try:
        personajes = database.listar_personajes()
    except mysql.connector.Error:
        personajes = []
        # Mensaje genérico: nunca mostramos detalles internos de MySQL.
        flash("No se pudo leer el listado de personajes. Intentá nuevamente.", "error")

    # La imagen se busca en la subcarpeta de su categoría (y en la raíz si es vieja).
    for personaje in personajes:
        personaje["imagen_ruta"] = imagenes.ruta_relativa_imagen(
            personaje["imagen"], personaje["id_categoria"]
        )
    return render_template(
        "admin/listado.html", titulo="Listado de personajes", personajes=personajes
    )


@app.route("/admin/personajes/nuevo", methods=["GET", "POST"])
@login_requerido
def nuevo_personaje():
    """Formulario de alta (GET) y guardado del personaje (POST)."""
    categorias = _categorias()
    configuracion_ok, error_configuracion = imagenes.estado_configuracion()

    if request.method == "GET":
        return _pagina_formulario(
            "admin/nuevo.html",
            categorias,
            None,
            [],
            "" if configuracion_ok else error_configuracion,
            "Nuevo personaje",
        )

    # --- Validación del formulario y de la imagen (obligatoria en el alta) ---
    personaje = Personaje.desde_formulario(request.form)
    errores = personaje.validar()

    archivo = request.files.get("imagen")
    error_imagen = imagenes.validar_imagen(archivo)
    if error_imagen:
        errores.append(error_imagen)
    if not configuracion_ok:
        errores.append(error_configuracion)
    if personaje.id_categoria is not None:
        carpeta_ok, error_carpeta = imagenes.estado_carpeta_categoria(
            personaje.id_categoria
        )
        if not carpeta_ok:
            errores.append(error_carpeta)

    if errores:
        # La imagen NO se conserva: hay que volver a seleccionarla.
        return _pagina_formulario(
            "admin/nuevo.html", categorias, personaje, errores, titulo="Nuevo personaje"
        )

    # --- Guardado de la imagen en la subcarpeta de la categoría ---
    extension = os.path.splitext(archivo.filename)[1].lower().lstrip(".")
    nombre_imagen = imagenes.nombre_unico(extension)
    carpeta = imagenes.carpeta_para_categoria(personaje.id_categoria)
    try:
        ruta_imagen = imagenes.guardar_imagen(archivo, nombre_imagen, carpeta)
    except OSError:
        errores.append(
            "No se pudo guardar la imagen en la carpeta configurada. "
            "Revisá los permisos y volvé a seleccionar el archivo."
        )
        return _pagina_formulario(
            "admin/nuevo.html", categorias, personaje, errores, titulo="Nuevo personaje"
        )

    # En MySQL se guarda solo el nombre del archivo, nunca la ruta ni la carpeta.
    personaje.imagen = nombre_imagen

    # --- INSERT parametrizado; si falla, se borra solo la imagen nueva ---
    mensaje_fallo = (
        "No se pudo guardar el personaje. Se descartó la imagen nueva; "
        "volvé a seleccionarla e intentá de nuevo."
    )
    try:
        database.insertar_personaje(personaje)
    except mysql.connector.Error:
        imagenes.eliminar_imagen(ruta_imagen)
        app.logger.exception("Fallo al insertar el personaje en MySQL.")
        errores.append(mensaje_fallo)
        return _pagina_formulario(
            "admin/nuevo.html", categorias, personaje, errores, titulo="Nuevo personaje"
        )
    except Exception:
        imagenes.eliminar_imagen(ruta_imagen)
        app.logger.exception("Error inesperado al guardar el personaje.")
        errores.append(mensaje_fallo)
        return _pagina_formulario(
            "admin/nuevo.html", categorias, personaje, errores, titulo="Nuevo personaje"
        )

    flash("Personaje guardado correctamente.", "exito")
    return redirect(url_for("listado_personajes"))


@app.route("/admin/personajes/<int:id_personaje>/editar", methods=["GET", "POST"])
@login_requerido
def editar_personaje(id_personaje):
    """Edita un personaje; la imagen es opcional (si no se elige, se mantiene)."""
    try:
        fila = database.obtener_personaje(id_personaje)
    except mysql.connector.Error:
        flash("No se pudo cargar el personaje. Intentá nuevamente.", "error")
        return redirect(url_for("listado_personajes"))
    if fila is None:
        abort(404)

    categorias = _categorias()
    configuracion_ok, error_configuracion = imagenes.estado_configuracion()

    if request.method == "GET":
        return _pagina_formulario(
            "admin/editar.html",
            categorias,
            Personaje.desde_fila(fila),
            [],
            "" if configuracion_ok else error_configuracion,
            "Editar personaje",
        )

    # --- Validación: se mantiene la imagen anterior si no se elige otra ---
    archivo = request.files.get("imagen")
    personaje = Personaje.desde_formulario(request.form, fila["imagen"] or "")
    personaje.id_personaje = id_personaje
    errores = personaje.validar()

    if archivo and archivo.filename:
        error_imagen = imagenes.validar_imagen(archivo)
        if error_imagen:
            errores.append(error_imagen)
    if not configuracion_ok:
        errores.append(error_configuracion)
    if personaje.id_categoria is not None:
        carpeta_ok, error_carpeta = imagenes.estado_carpeta_categoria(
            personaje.id_categoria
        )
        if not carpeta_ok:
            errores.append(error_carpeta)

    def pagina_con_error():
        return _pagina_formulario(
            "admin/editar.html", categorias, personaje, errores, titulo="Editar personaje"
        )

    if errores:
        return pagina_con_error()

    # --- Si hay imagen nueva, se guarda en la carpeta de la categoría elegida ---
    ruta_imagen_nueva = None
    nombre_imagen_nuevo = None
    if archivo and archivo.filename:
        extension = os.path.splitext(archivo.filename)[1].lower().lstrip(".")
        nombre_imagen_nuevo = imagenes.nombre_unico(extension)
        carpeta = imagenes.carpeta_para_categoria(personaje.id_categoria)
        try:
            ruta_imagen_nueva = imagenes.guardar_imagen(
                archivo, nombre_imagen_nuevo, carpeta
            )
        except OSError:
            errores.append(
                "No se pudo guardar la imagen nueva. Revisá los permisos y "
                "volvé a seleccionar el archivo."
            )
            return pagina_con_error()
        personaje.imagen = nombre_imagen_nuevo

    # --- UPDATE parametrizado; si falla, se descarta solo la imagen nueva ---
    mensaje_fallo = (
        "No se pudo guardar los cambios. Si elegiste una imagen nueva, "
        "volvé a seleccionarla e intentá de nuevo."
    )
    try:
        database.actualizar_personaje(personaje)
    except mysql.connector.Error:
        imagenes.eliminar_imagen(ruta_imagen_nueva)
        app.logger.exception("Fallo al actualizar el personaje en MySQL.")
        errores.append(mensaje_fallo)
        return pagina_con_error()
    except Exception:
        imagenes.eliminar_imagen(ruta_imagen_nueva)
        app.logger.exception("Error inesperado al actualizar el personaje.")
        errores.append(mensaje_fallo)
        return pagina_con_error()

    # Si la imagen cambió y la anterior ya no la usa nadie, se borra esa sola imagen.
    imagen_antigua = fila["imagen"] or ""
    if nombre_imagen_nuevo and imagen_antigua and imagen_antigua != nombre_imagen_nuevo:
        try:
            if database.contar_usos_imagen(imagen_antigua) == 0:
                imagenes.eliminar_imagen(
                    imagenes.ruta_absoluta_imagen(imagen_antigua, fila["id_categoria"])
                )
        except mysql.connector.Error:
            app.logger.exception("No se pudo verificar el uso de la imagen anterior.")

    flash("Personaje actualizado correctamente.", "exito")
    return redirect(url_for("listado_personajes"))


@app.route("/admin/personajes/<int:id_personaje>/eliminar", methods=["GET", "POST"])
@login_requerido
def eliminar_personaje(id_personaje):
    """Pide confirmación (GET) y elimina el personaje y su imagen (POST)."""
    try:
        fila = database.obtener_personaje(id_personaje)
    except mysql.connector.Error:
        flash("No se pudo cargar el personaje. Intentá nuevamente.", "error")
        return redirect(url_for("listado_personajes"))
    if fila is None:
        abort(404)

    if request.method == "GET":
        return render_template(
            "admin/eliminar.html",
            titulo="Eliminar personaje",
            personaje=Personaje.desde_fila(fila),
        )

    try:
        database.eliminar_personaje(id_personaje)
    except mysql.connector.Error:
        flash("No se pudo eliminar el personaje. Intentá nuevamente.", "error")
        return redirect(url_for("listado_personajes"))
    except Exception:
        app.logger.exception("Error inesperado al eliminar el personaje.")
        flash("No se pudo eliminar el personaje. Intentá nuevamente.", "error")
        return redirect(url_for("listado_personajes"))

    # La imagen se borra solo si ningún otro personaje la está usando.
    nombre_imagen = fila["imagen"] or ""
    if nombre_imagen:
        try:
            if database.contar_usos_imagen(nombre_imagen) == 0:
                imagenes.eliminar_imagen(
                    imagenes.ruta_absoluta_imagen(nombre_imagen, fila["id_categoria"])
                )
        except mysql.connector.Error:
            app.logger.exception("No se pudo verificar el uso de la imagen al eliminar.")

    flash("Personaje eliminado correctamente.", "exito")
    return redirect(url_for("listado_personajes"))


@app.route("/imagenes/<path:ruta>")
@login_requerido
def servir_imagen(ruta):
    """Sirve miniaturas desde IMAGENES_DIR o sus subcarpetas permitidas."""
    if not imagenes.ruta_segura(ruta):
        abort(404)
    if not imagenes.estado_configuracion()[0]:
        abort(404)
    return send_from_directory(IMAGENES_DIR, ruta)


@app.errorhandler(413)
def peticion_demasiado_grande(error):
    """La imagen supera el límite de la petición configurado en config.py."""
    flash(
        "La imagen es demasiado grande. El tamaño máximo por archivo es de 5 MB.",
        "error",
    )
    return redirect(url_for("nuevo_personaje"))


@app.errorhandler(404)
def pagina_no_encontrada(error):
    return render_template("404.html"), 404
