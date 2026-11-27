"""
servidor.py  -  Sirve la PAGINA WEB (index.html) como objetivo de la prueba DoS.

Es un servidor HTTP minimo y MONOHILO (atiende una conexion a la vez), por lo que
el ataque Slowloris lo satura con facilidad: mientras el ataque mantiene conexiones
abiertas, la pagina deja de cargar en el navegador.

    python pagina/servidor.py                 # http://127.0.0.1:8000
    python pagina/servidor.py --port 8080

Detener: Ctrl + C.
"""
import argparse
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler

AQUI = os.path.dirname(os.path.abspath(__file__))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=AQUI, **kwargs)

    def log_message(self, formato, *args):
        print(f"  {self.address_string()} - {formato % args}")


def main():
    p = argparse.ArgumentParser(description="Servidor de la pagina web (objetivo del DoS).")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    args = p.parse_args()

    # HTTPServer (no ThreadingHTTPServer) => MONOHILO: una conexion a la vez.
    servidor = HTTPServer((args.host, args.port), Handler)
    print("=" * 58)
    print("  PAGINA WEB DE LABORATORIO  (objetivo de la prueba DoS)")
    print("=" * 58)
    print(f"  Abre en el navegador:  http://{args.host}:{args.port}")
    print("  Servidor MONOHILO: el ataque Slowloris lo tumba facilmente.")
    print("  Detener: Ctrl + C")
    print("=" * 58)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\n  Servidor detenido.")
        servidor.server_close()


if __name__ == "__main__":
    main()
