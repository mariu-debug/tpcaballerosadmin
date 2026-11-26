"""Configuración central del panel administrativo.

Acá se editan SOLAMENTE los valores que cambian según la computadora:
la conexión a MySQL y la carpeta compartida de imágenes.
No contiene lógica de negocio para que sea fácil de explicar en clase.
"""

import os

# ---------------------------------------------------------------------------
# 1) MySQL existente (XAMPP: usuario root y contraseña vacía por defecto)
# ---------------------------------------------------------------------------
MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "",  # <- completar si tu MySQL tiene contraseña
    "database": "caballeros_del_zodiaco",  # base ya creada; NO se crea ni se modifica acá
    "charset": "utf8mb4",
    "use_pure": True,  # implementación pura de Python del conector
}

# ---------------------------------------------------------------------------
# 2) Carpeta de imágenes COMPARTIDA con la aplicación pública
#    IMPORTANTE: reemplazá el valor de abajo por la ruta ABSOLUTA real
#    ...\app\static\img de tu aplicación pública de Caballeros del Zodiaco.
#    No es la carpeta de este panel: el panel no guarda una segunda copia.
#    También podés sobrescribirlo sin editar el archivo con la variable de entorno
#    IMAGENES_DIR (ver README).
# ---------------------------------------------------------------------------
IMAGENES_DIR = os.environ.get(
    "IMAGENES_DIR",
    r"C:\Users\Mariana\Desktop\tpcaballerosentrega-main\app\static\img",  # <<< EDITAR AQUÍ LA RUTA ABSOLUTA
)

# ---------------------------------------------------------------------------
# 3) Reglas de imágenes nuevas (requisitos_panel.md, punto 6)
# ---------------------------------------------------------------------------
EXTENSIONES_IMAGEN = {"jpg", "jpeg", "png", "webp"}
# Relación entre lo que informa Pillow y la extensión permitida.
FORMATOS_IMAGEN = {
    "JPEG": {"jpg", "jpeg"},
    "PNG": {"png"},
    "WEBP": {"webp"},
}
# Extensiones que se pueden *mostrar* en el panel (incluye imágenes viejas .svg).
EXTENSIONES_SERVIR = EXTENSIONES_IMAGEN | {"svg", "gif"}

# La aplicación pública guarda las imágenes en subcarpetas por categoría.
# El id_categoria viene de la tabla categorias: 1 Bronce, 2 Plata, 3 Oro, 4 Otros.
# Si aparece otra categoría, se usa la carpeta por defecto.
CARPETAS_POR_CATEGORIA = {
    1: "bronce",
    2: "plata",
    3: "oro",
    4: "otros",
}
CARPETA_PREDETERMINADA = "otros"

MAX_IMAGEN_BYTES = 5 * 1024 * 1024      # 5 MB por archivo
MAX_CONTENIDO_BYTES = 6 * 1024 * 1024   # límite de petición algo mayor (413)

# ---------------------------------------------------------------------------
# 4) Validaciones de texto
# ---------------------------------------------------------------------------
SECRET_KEY = "clave-local-panel-caballeros"  # necesaria para sesión y mensajes flash

# ---------------------------------------------------------------------------
# 5) Login del panel (un solo administrador, sin registro público)
#    La contraseña NUNCA se guarda en texto plano: se guarda el HASH que genera
#    crear_hash.py. No se crea ningún usuario en MySQL ni datos de ejemplo.
# ---------------------------------------------------------------------------
USUARIO_ADMIN = "admin"                 # <- cambiar si querés otro nombre de usuario
HASH_CONTRASENA_ADMIN = "scrypt:32768:8:1$UFDRnUQ7zleoTqEg$dc3213a2464f6963eba5bd96c526fe9b1090d364e1a887f3c40058d69eb3d623320a57a91fa952bba321e31885d30ddbe7f82d9468a41cc644b56643eb2fcea4"              # <- pegar acá el hash de crear_hash.py

MAX_NOMBRE = 100            # lo que pide el enunciado
LIMITE_NOMBRE_BD = 40       # límite real de la columna nombre (varchar(40))

# Longitudes reales del esquema existente, para evitar errores al insertar.
LONGITUDES_BD = {
    "fecha_nacimiento": 50,
    "lugar_nacimiento": 40,
    "genero": 40,
    "maestro": 40,
    "constelacion": 40,
    "armadura": 40,
}
