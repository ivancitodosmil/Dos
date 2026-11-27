"""
escaneo.py  -  Escaneo de puertos y banner HTTP (respaldo de nmap) PARA LABORATORIO.

Herramienta minima en Python estandar para la Etapa 2 (escaneo e identificacion).
En la demostracion se recomienda usar NMAP (ver README). Este script sirve como
respaldo o comprobacion rapida cuando nmap no este disponible.

    - Prueba una lista de puertos TCP mediante conexion (connect scan).
    - Para los puertos abiertos, intenta leer el banner / cabeceras HTTP.
    - Solo admite objetivos de loopback o redes privadas (laboratorio).

USO
    python escaneo.py                       # 127.0.0.1, puertos comunes
    python escaneo.py --host 127.0.0.1 --puertos 5000,80,443,8080
"""
import argparse
import ipaddress
import socket
import sys

COMUNES = [21, 22, 23, 25, 53, 80, 110, 139, 143, 443, 445, 3000, 3306, 5000, 5432, 8000, 8080, 8443]


def es_laboratorio(host):
    try:
        ip = socket.gethostbyname(host)
        d = ipaddress.ip_address(ip)
        return (d.is_loopback or d.is_private), ip
    except (socket.gaierror, ValueError):
        return False, None


def banner_http(host, port, timeout=2.0):
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            s.settimeout(timeout)
            s.sendall(f"HEAD / HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n".encode())
            data = s.recv(1024).decode("latin-1", errors="replace")
            lineas = [l for l in data.splitlines() if l.strip()]
            cab = [l for l in lineas if l.lower().startswith(("http/", "server:", "date:", "content-type:"))]
            return cab[:4]
    except socket.error:
        return []


def main():
    p = argparse.ArgumentParser(description="Escaneo de puertos de laboratorio (connect scan).")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--puertos", default="", help="Lista separada por comas; por defecto, puertos comunes.")
    p.add_argument("--timeout", type=float, default=1.0)
    args = p.parse_args()

    ok, ip = es_laboratorio(args.host)
    if not ok:
        print(f"[ABORTADO] {args.host} no es un objetivo de laboratorio (solo loopback/privadas).")
        sys.exit(1)

    puertos = [int(x) for x in args.puertos.split(",") if x.strip()] if args.puertos else COMUNES

    print("=" * 56)
    print(f" ESCANEO DE PUERTOS (laboratorio)  ->  {args.host} ({ip})")
    print("=" * 56)
    abiertos = []
    for port in puertos:
        try:
            with socket.create_connection((args.host, port), timeout=args.timeout):
                abiertos.append(port)
                print(f"  [ABIERTO ] {port}/tcp")
        except (socket.timeout, ConnectionRefusedError, OSError):
            print(f"  [cerrado ] {port}/tcp")

    if abiertos:
        print("-" * 56)
        print(" Banners de los puertos abiertos:")
        for port in abiertos:
            cab = banner_http(args.host, port)
            print(f"  Puerto {port}:")
            if cab:
                for l in cab:
                    print(f"      {l}")
            else:
                print("      (sin banner HTTP legible)")
    print("=" * 56)
    print(f" Puertos abiertos: {', '.join(str(x) for x in abiertos) or 'ninguno'}")


if __name__ == "__main__":
    main()
