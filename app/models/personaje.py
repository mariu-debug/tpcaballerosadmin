"""Modelo POO básico: una clase Personaje con atributos y métodos.

No es un ORM: la clase solo guarda datos, valida y arma la tupla del INSERT.
"""

import mysql.connector

from app import database
from config import LIMITE_NOMBRE_BD, LONGITUDES_BD, MAX_NOMBRE

# Etiqueta para cada campo obligatorio, tal como se muestra en el formulario.
CAMPOS_OBLIGATORIOS = (
    ("nombre", "Nombre"),
    ("fecha_nacimiento", "Fecha de nacimiento"),
    ("lugar_nacimiento", "Lugar de nacimiento"),
    ("descripcion", "Descripción"),
    ("genero", "Género"),
    ("edad", "Edad"),
    ("peso", "Peso"),
    ("altura", "Altura"),
    ("maestro", "Maestro"),
    ("constelacion", "Constelación"),
    ("armadura", "Armadura"),
)


class Personaje:
    """Representa un personaje que se quiere cargar desde el panel."""

    def __init__(
        self,
        nombre,
        id_categoria,
        fecha_nacimiento,
        lugar_nacimiento,
        descripcion,
        genero,
        edad,
        peso,
        altura,
        maestro,
        constelacion,
        armadura,
        imagen="",
        id_personaje=None,
    ):
        # Los valores llegan como texto del formulario; se normalizan acá.
        self.id_personaje = id_personaje
        self.nombre = nombre
        self.id_categoria = id_categoria
        self.fecha_nacimiento = fecha_nacimiento
        self.lugar_nacimiento = lugar_nacimiento
        self.descripcion = descripcion
        self.genero = genero
        self.edad = edad
        self.peso = peso
        self.altura = altura
        self.maestro = maestro
        self.constelacion = constelacion
        self.armadura = armadura
        self.imagen = imagen  # solo el NOMBRE del archivo, nunca la ruta

    @classmethod
    def desde_formulario(cls, formulario, nombre_imagen=""):
        """Fábrica simple: arma el objeto a partir de request.form."""
        return cls(
            nombre=formulario.get("nombre", ""),
            id_categoria=formulario.get("id_categoria", ""),
            fecha_nacimiento=formulario.get("fecha_nacimiento", ""),
            lugar_nacimiento=formulario.get("lugar_nacimiento", ""),
            descripcion=formulario.get("descripcion", ""),
            genero=formulario.get("genero", ""),
            edad=formulario.get("edad", ""),
            peso=formulario.get("peso", ""),
            altura=formulario.get("altura", ""),
            maestro=formulario.get("maestro", ""),
            constelacion=formulario.get("constelacion", ""),
            armadura=formulario.get("armadura", ""),
            imagen=nombre_imagen,
        )

    @classmethod
    def desde_fila(cls, fila):
        """Arma el objeto a partir de una fila leída de MySQL (para editar)."""
        return cls(
            nombre=fila["nombre"],
            id_categoria=fila["id_categoria"],
            fecha_nacimiento=fila["fecha_nacimiento"],
            lugar_nacimiento=fila["lugar_nacimiento"],
            descripcion=fila["descripcion"],
            genero=fila["genero"],
            edad=fila["edad"],
            peso=fila["peso"],
            altura=fila["altura"],
            maestro=fila["maestro"],
            constelacion=fila["constelacion"],
            armadura=fila["armadura"],
            imagen=fila["imagen"] or "",
            id_personaje=fila["id_personaje"],
        )

    def validar(self):
        """Devuelve una lista de errores en español (vacía si está todo bien)."""
        errores = []

        # 1) Obligatorios, espacios y longitudes máximas.
        for campo, etiqueta in CAMPOS_OBLIGATORIOS:
            valor = getattr(self, campo)
            texto = str(valor).strip() if valor is not None else ""
            if not texto:
                errores.append(f"El campo {etiqueta} es obligatorio.")
                continue
            setattr(self, campo, texto)  # guardamos sin espacios sobrantes

            if campo == "nombre":
                if len(texto) > MAX_NOMBRE:
                    errores.append("El nombre no puede superar los 100 caracteres.")
                elif len(texto) > LIMITE_NOMBRE_BD:
                    errores.append(
                        "El nombre no puede superar los 40 caracteres "
                        "permitidos por la tabla existente."
                    )
            elif campo in LONGITUDES_BD and len(texto) > LONGITUDES_BD[campo]:
                errores.append(
                    f"{etiqueta} no puede superar los {LONGITUDES_BD[campo]} caracteres."
                )

        # 2) La categoría debe venir de la lista y existir en la base.
        id_texto = str(self.id_categoria).strip()
        if not id_texto.isdigit():
            errores.append("Seleccioná una categoría válida de la lista.")
            self.id_categoria = None
        else:
            self.id_categoria = int(id_texto)

        # 3) Edad, peso y altura deben ser números no negativos.
        self.edad = self._validar_entero(self.edad, "La edad", errores)
        self.peso = self._validar_decimal(self.peso, "El peso", errores)
        self.altura = self._validar_decimal(self.altura, "La altura", errores)

        # 4) Consultas a la base: nombre repetido e ID de categoría existente.
        #    Solo se hacen si no hay errores previos para no consultar datos raros.
        if not errores:
            try:
                if not database.existe_categoria(self.id_categoria):
                    errores.append("La categoría seleccionada no existe en la base.")
                if database.existe_nombre(self.nombre, self.id_personaje):
                    errores.append("Ya existe un personaje con ese nombre.")
            except mysql.connector.Error:
                # No mostramos detalles internos de MySQL en la página.
                errores.append(
                    "No se pudo verificar la información en la base de datos. "
                    "Intentá nuevamente."
                )

        return errores

    def _validar_entero(self, valor, etiqueta, errores):
        """Convierte a int y deja el texto original si no se puede."""
        if str(valor).strip() == "":
            return valor  # el error "obligatorio" ya se agregó antes
        try:
            numero = int(valor)
        except (TypeError, ValueError):
            errores.append(f"{etiqueta} debe ser un número entero.")
            return valor
        if numero < 0:
            errores.append(f"{etiqueta} no puede ser negativa.")
            return valor
        return numero

    def _validar_decimal(self, valor, etiqueta, errores):
        """Convierte a float (la columna es decimal) y controla negativos."""
        if str(valor).strip() == "":
            return valor  # el error "obligatorio" ya se agregó antes
        try:
            numero = float(valor)
        except (TypeError, ValueError):
            errores.append(f"{etiqueta} debe ser un número.")
            return valor
        if numero < 0:
            errores.append(f"{etiqueta} no puede ser negativa.")
            return valor
        return numero

    def para_insertar(self):
        """Tupla ordenada igual que la lista de columnas del INSERT."""
        return (
            self.nombre,
            self.fecha_nacimiento,
            self.lugar_nacimiento,
            self.descripcion,
            self.genero,
            self.edad,
            self.peso,
            self.altura,
            self.maestro,
            self.constelacion,
            self.armadura,
            self.imagen,
            self.id_categoria,
        )

    def para_actualizar(self):
        """Tupla para el UPDATE: mismos campos que el INSERT y el ID al final."""
        return self.para_insertar() + (self.id_personaje,)
