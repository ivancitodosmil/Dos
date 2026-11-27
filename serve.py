"""
serve.py  -  Lanzador del SERVICIO OBJETIVO del laboratorio.

Sirve la aplicacion Flask (app.py) mediante Waitress, un servidor WSGI real,
con un POOL DE HILOS FIJO y un LIMITE DE CONEXIONES conocido. Esto hace que el
comportamiento del servicio sea DETERMINISTA y, por tanto, que la prueba de
Denegacion de Servicio (DoS) pueda explicarse con precision:

  - threads            : numero de hilos que atienden peticiones (trabajo util).
  - connection_limit   : numero maximo de conexiones TCP simultaneas aceptadas.
                         Al alcanzarlo, el servidor deja de aceptar conexiones
                         nuevas -> los clientes legitimos no consiguen entrar.
  - channel_timeout    : segundos que el servidor mantiene una conexion inactiva
                         antes de cerrarla (clave para Slowloris).

Uso:
    python serve.py                 # valores por defecto del laboratorio
    python serve.py --threads 4 --connections 50 --port 5000

Parar: Ctrl + C.
"""
import argparse
from app import app, init_db

# Valores por defecto pensados para una demostracion clara en el laboratorio.
HOST_DEF = "127.0.0.1"
PORT_DEF = 5000
THREADS_DEF = 4            # pocos hilos => saturacion visible y explicable
CONN_LIMIT_DEF = 50        # tope de conexiones simultaneas del servidor
CHANNEL_TIMEOUT_DEF = 60   # una conexion inactiva se cierra a los 60 s


def main():
    parser = argparse.ArgumentParser(description="Servicio objetivo del laboratorio (HTTP sobre Waitress).")
    parser.add_argument("--host", default=HOST_DEF, help="Direccion de escucha (por defecto 127.0.0.1).")
    parser.add_argument("--port", type=int, default=PORT_DEF, help="Puerto (por defecto 5000).")
    parser.add_argument("--threads", type=int, default=THREADS_DEF, help="Hilos de atencion (por defecto 4).")
    parser.add_argument("--connections", type=int, default=CONN_LIMIT_DEF, help="Limite de conexiones (por defecto 50).")
    parser.add_argument("--timeout", type=int, default=CHANNEL_TIMEOUT_DEF, help="channel_timeout en segundos (por defecto 60).")
    args = parser.parse_args()

    # Prepara la base de datos de la aplicacion (usuarios de demostracion).
    init_db()

    from waitress import serve
    print("=" * 62)
    print(" SERVICIO OBJETIVO DEL LABORATORIO - Seguridad de la Informacion")
    print("=" * 62)
    print(f"  URL            : http://{args.host}:{args.port}")
    print(f"  Servidor WSGI  : Waitress")
    print(f"  Hilos          : {args.threads}")
    print(f"  Conexiones max : {args.connections}")
    print(f"  channel_timeout: {args.timeout} s")
    print("-" * 62)
    print("  Para detener el servicio: Ctrl + C")
    print("=" * 62)

    serve(
        app,
        host=args.host,
        port=args.port,
        threads=args.threads,
        connection_limit=args.connections,
        channel_timeout=args.timeout,
    )


if __name__ == "__main__":
    main()
