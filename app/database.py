"""Acceso directo y parametrizado a la base existente.

No hay ORM: son consultas SQL simples. Cada función abre y cierra su conexión.
"""

import mysql.connector

from config import MYSQL_CONFIG


def conectar():
    """Devuelve una conexión nueva usando los datos de config.py."""
    return mysql.connector.connect(**MYSQL_CONFIG)


def obtener_categorias():
    """Trae el id y el nombre de las categorías para el selector del formulario."""
    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id_categoria, nombre_categoria "
            "FROM categorias ORDER BY id_categoria"
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conexion.close()


def listar_personajes():
    """Devuelve los personajes con el nombre de su categoría (JOIN simple)."""
    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT p.id_personaje, p.nombre, p.imagen, p.id_categoria, "
            "c.nombre_categoria, p.fecha_nacimiento, p.lugar_nacimiento, "
            "p.descripcion, p.genero, p.edad, p.peso, p.altura, "
            "p.maestro, p.constelacion, p.armadura "
            "FROM personajes AS p "
            "LEFT JOIN categorias AS c ON p.id_categoria = c.id_categoria "
            "ORDER BY p.id_personaje DESC"
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conexion.close()


def existe_categoria(id_categoria):
    """Comprueba que el ID enviado por el formulario exista en la base."""
    conexion = conectar()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            "SELECT 1 FROM categorias WHERE id_categoria = %s",
            (id_categoria,),
        )
        return cursor.fetchone() is not None
    finally:
        cursor.close()
        conexion.close()


def existe_nombre(nombre, id_excluido=None):
    """Comprueba que no haya otro personaje con el mismo nombre.

    En la edición se excluye al propio personaje para poder dejar su nombre.
    """
    conexion = conectar()
    cursor = conexion.cursor()
    try:
        if id_excluido is None:
            cursor.execute(
                "SELECT 1 FROM personajes WHERE nombre = %s",
                (nombre,),
            )
        else:
            cursor.execute(
                "SELECT 1 FROM personajes WHERE nombre = %s AND id_personaje <> %s",
                (nombre, id_excluido),
            )
        return cursor.fetchone() is not None
    finally:
        cursor.close()
        conexion.close()


def insertar_personaje(personaje):
    """Inserta un Personaje con consulta parametrizada y commit/rollback."""
    conexion = conectar()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            "INSERT INTO personajes "
            "(nombre, fecha_nacimiento, lugar_nacimiento, descripcion, genero, "
            "edad, peso, altura, maestro, constelacion, armadura, imagen, id_categoria) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            personaje.para_insertar(),
        )
        conexion.commit()
        return cursor.lastrowid
    except Exception:
        # Si algo falla, no dejamos la transacción abierta a medias.
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def obtener_personaje(id_personaje):
    """Trae un personaje completo para cargar el formulario de edición."""
    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id_personaje, nombre, fecha_nacimiento, lugar_nacimiento, "
            "descripcion, genero, edad, peso, altura, maestro, constelacion, "
            "armadura, imagen, id_categoria "
            "FROM personajes WHERE id_personaje = %s",
            (id_personaje,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conexion.close()


def actualizar_personaje(personaje):
    """Actualiza todos los campos menos el ID. Consulta parametrizada."""
    conexion = conectar()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            "UPDATE personajes SET "
            "nombre = %s, fecha_nacimiento = %s, lugar_nacimiento = %s, "
            "descripcion = %s, genero = %s, edad = %s, peso = %s, altura = %s, "
            "maestro = %s, constelacion = %s, armadura = %s, imagen = %s, "
            "id_categoria = %s "
            "WHERE id_personaje = %s",
            personaje.para_actualizar(),
        )
        conexion.commit()
        return cursor.rowcount
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def eliminar_personaje(id_personaje):
    """Borra el registro del personaje indicado."""
    conexion = conectar()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            "DELETE FROM personajes WHERE id_personaje = %s",
            (id_personaje,),
        )
        conexion.commit()
        return cursor.rowcount
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def contar_usos_imagen(nombre):
    """Cuenta cuántos personajes siguen usando un archivo de imagen."""
    if not nombre:
        return 0
    conexion = conectar()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            "SELECT COUNT(*) FROM personajes WHERE imagen = %s",
            (nombre,),
        )
        return cursor.fetchone()[0]
    finally:
        cursor.close()
        conexion.close()
