from flask import Flask

from config import MAX_CONTENIDO_BYTES, SECRET_KEY

# Flask busca las carpetas templates y static dentro de app.
app = Flask(__name__)

# La clave secreta permite usar mensajes "flash" (confirmaciones y errores).
app.config["SECRET_KEY"] = SECRET_KEY

# Límite de la petición completa: un poco mayor que el máximo de una imagen.
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENIDO_BYTES

# Se importa al final para evitar problemas de importación circular.
from app import routes  # noqa: E402
