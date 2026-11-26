"""Genera el hash de la contraseña del administrador del panel.

NO crea usuarios, NO modifica la base y NO guarda contraseñas en texto plano:
solo imprime las dos líneas que tenés que pegar en config.py.

Uso (con el entorno virtual activado):
    python crear_hash.py
"""

from getpass import getpass

from werkzeug.security import generate_password_hash


def main():
    usuario = input("Usuario administrador: ").strip()
    contrasena = getpass("Contraseña: ")
    repeticion = getpass("Repetir contraseña: ")

    if not usuario or not contrasena:
        print("Error: el usuario y la contraseña no pueden estar vacíos.")
        return
    if contrasena != repeticion:
        print("Error: las contraseñas no coinciden.")
        return

    # generate_password_hash aplica un algoritmo lento con "salt" (pbkdf2/scrypt).
    # El resultado es distinto cada vez, incluso para la misma contraseña.
    hash_contrasena = generate_password_hash(contrasena)

    print("\nPegá estas dos líneas en config.py y reiniciá el panel:\n")
    print(f'USUARIO_ADMIN = "{usuario}"')
    print(f'HASH_CONTRASENA_ADMIN = "{hash_contrasena}"')
    print("\nLa contraseña no se guarda: en config.py queda solamente el hash.")


if __name__ == "__main__":
    main()
