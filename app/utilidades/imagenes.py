"""Validación y guardado de imágenes compartidas con la aplicación pública.

Si Pillow está instalado se verifica la imagen con `verify()`. Si no lo está,
el panel igual arranca y valida el contenido real mediante las firmas de bytes
de JPG, PNG y WEBP. Así un import faltante nunca detiene la aplicación.
"""

import os
import uuid

try:
    from PIL import Image
except ImportError:
    Image = None  # Pillow es opcional; se usa la validación por firmas

from config import (
    CARPETA_PREDETERMINADA,
    CARPETAS_POR_CATEGORIA,
    EXTENSIONES_IMAGEN,
    EXTENSIONES_SERVIR,
    FORMATOS_IMAGEN,
    IMAGENES_DIR,
    MAX_IMAGEN_BYTES,
)

# Solamente estas subcarpetas se pueden servir por /imagenes/<ruta>.
CARPETAS_SERVIR = set(CARPETAS_POR_CATEGORIA.values()) | {CARPETA_PREDETERMINADA}


def estado_configuracion():
    """Devuelve (está_bien, mensaje) para avisar si la carpeta no está configurada."""
    if not IMAGENES_DIR or "CAMBIAR" in IMAGENES_DIR.upper():
        return False, (
            "Error de configuración: editá IMAGENES_DIR en config.py con la ruta "
            "absoluta a app/static/img de la aplicación pública."
        )
    if not os.path.isabs(IMAGENES_DIR):
        return False, (
            "Error de configuración: IMAGENES_DIR debe ser una ruta absoluta "
            "(revisá config.py)."
        )
    if not os.path.isdir(IMAGENES_DIR):
        return False, (
            "Error de configuración: la carpeta de imágenes no existe. "
            "Revisá IMAGENES_DIR en config.py: " + IMAGENES_DIR
        )
    # Las subcarpetas por categoría también deben existir en la app pública.
    for carpeta in sorted(set(CARPETAS_POR_CATEGORIA.values()) | {CARPETA_PREDETERMINADA}):
        if not os.path.isdir(os.path.join(IMAGENES_DIR, carpeta)):
            return False, (
                "Error de configuración: falta la carpeta '" + carpeta +
                "' dentro de IMAGENES_DIR. Creala en la aplicación pública: " + IMAGENES_DIR
            )
    return True, ""


def carpeta_para_categoria(id_categoria):
    """Elige la subcarpeta según la categoría del personaje."""
    return CARPETAS_POR_CATEGORIA.get(id_categoria, CARPETA_PREDETERMINADA)


def estado_carpeta_categoria(id_categoria):
    """Comprueba que exista la subcarpeta donde se va a guardar la imagen nueva."""
    carpeta = carpeta_para_categoria(id_categoria)
    if not os.path.isdir(os.path.join(IMAGENES_DIR, carpeta)):
        return False, (
            "Error de configuración: no existe la carpeta '" + carpeta +
            "' dentro de IMAGENES_DIR."
        )
    return True, ""


def ruta_relativa_imagen(nombre, id_categoria):
    """Busca la miniatura en la subcarpeta y, si no está, en la raíz (imágenes viejas)."""
    if not nombre:
        return ""
    # La BD guarda solo el nombre: nos defendemos de rutas raras con basename.
    nombre = os.path.basename(str(nombre))
    # Primero buscamos en la carpeta de la categoría y luego en las demás permitidas.
    preferida = carpeta_para_categoria(id_categoria)
    for carpeta in [preferida] + sorted(CARPETAS_SERVIR - {preferida}):
        if os.path.isfile(os.path.join(IMAGENES_DIR, carpeta, nombre)):
            return carpeta + "/" + nombre
    if os.path.isfile(os.path.join(IMAGENES_DIR, nombre)):
        return nombre
    return ""  # así el listado muestra "Sin imagen" en vez de una imagen rota


def _firma_valida(firma, extension):
    """Comprueba la firma de bytes real del archivo según su extensión."""
    if extension in ("jpg", "jpeg"):
        return firma[:3] == b"\xff\xd8\xff"          # JPEG
    if extension == "png":
        return firma[:8] == b"\x89PNG\r\n\x1a\n"     # PNG
    if extension == "webp":
        return firma[:4] == b"RIFF" and firma[8:12] == b"WEBP"  # WEBP
    return False


def validar_imagen(archivo):
    """Devuelve None si la imagen es válida o un mensaje de error en español."""
    if archivo is None or not archivo.filename:
        return "Debe seleccionar una imagen."

    # 1) Extensión permitida.
    extension = os.path.splitext(archivo.filename)[1].lower().lstrip(".")
    if extension not in EXTENSIONES_IMAGEN:
        return "Formato no permitido: solo se aceptan JPG, JPEG, PNG y WEBP."

    # 2) Tamaño real del archivo subido (5 MB como máximo).
    archivo.seek(0, os.SEEK_END)
    tamaño = archivo.tell()
    archivo.seek(0)
    if tamaño == 0:
        return "El archivo de imagen está vacío."
    if tamaño > MAX_IMAGEN_BYTES:
        return "La imagen supera el tamaño máximo permitido de 5 MB."

    # 3) Contenido real: con Pillow se verifica; sin Pillow se miran las firmas.
    if Image is not None:
        try:
            with Image.open(archivo) as imagen:
                formato = imagen.format
                imagen.verify()
        except Exception:
            # Pillow puede lanzar distintos errores según el archivo dañado.
            return "El archivo seleccionado no es una imagen válida."

        # 4) Que la extensión coincida con el formato detectado.
        if formato not in FORMATOS_IMAGEN or extension not in FORMATOS_IMAGEN[formato]:
            return "La extensión no coincide con el contenido real de la imagen."
    else:
        archivo.seek(0)
        firma = archivo.read(12)
        archivo.seek(0)
        if not _firma_valida(firma, extension):
            return "El archivo seleccionado no es una imagen válida."

    # Después de verify() hay que volver al principio para poder guardarla.
    archivo.seek(0)
    return None


def nombre_unico(extension):
    """Genera un nombre nuevo para no sobrescribir imágenes existentes."""
    return uuid.uuid4().hex + "." + extension


def guardar_imagen(archivo, nombre, carpeta):
    """Guarda la imagen en la subcarpeta de la categoría y devuelve la ruta completa."""
    ruta = os.path.join(IMAGENES_DIR, carpeta, nombre)
    archivo.save(ruta)
    return ruta


def ruta_absoluta_imagen(nombre, id_categoria=None):
    """Devuelve la ruta completa de una imagen ya guardada, o None si no existe."""
    relativa = ruta_relativa_imagen(nombre, id_categoria)
    if not relativa:
        return None
    return os.path.join(IMAGENES_DIR, relativa.replace("/", os.sep))


def eliminar_imagen(ruta):
    """Borra una imagen; si la ruta es vacía o no existe, no hace nada."""
    if not ruta:
        return
    try:
        os.remove(ruta)
    except OSError:
        pass  # si ya no existe, no hacemos nada


def ruta_segura(ruta):
    """Permite 'nombre' o 'carpetaPermitida/nombre' y nunca salir de IMAGENES_DIR."""
    if not ruta:
        return False
    partes = ruta.replace("\\", "/").split("/")
    if any(parte in ("", ".", "..") for parte in partes):
        return False
    if len(partes) > 2:
        return False
    extension = os.path.splitext(partes[-1])[1].lower().lstrip(".")
    # Se incluyen svg/gif para mantener compatibles las imágenes ya existentes.
    if extension not in EXTENSIONES_SERVIR:
        return False
    if len(partes) == 2 and partes[0] not in CARPETAS_SERVIR:
        return False
    return True
