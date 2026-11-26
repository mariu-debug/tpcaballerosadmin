from app import app

if __name__ == "__main__":
    # debug=True ayuda a ver errores durante la práctica local.
    # El puerto 5001 deja libre el puerto de la aplicación pública.
    app.run(host="127.0.0.1", port=5001, debug=True)
