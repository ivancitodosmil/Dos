"""
monitor.py  -  Cliente independiente que MIDE LA DISPONIBILIDAD del servicio.

Hace peticiones HTTP periodicas al servicio y registra, para cada una:
    - marca de tiempo
    - fase de la prueba (antes / durante / despues), segun --fase
    - latencia en milisegundos
    - resultado (codigo HTTP, o el tipo de error: timeout, conexion rechazada...)
    - exito (1) o fallo (0)

Con esto se obtiene la EVIDENCIA objetiva de la disponibilidad: no basta un ping,
hacen falta mediciones del propio servicio antes, durante y despues del ataque.

Escribe un CSV (por defecto evidencias/medicion.csv, en modo "append") que luego
se grafica con graficar.py.

USO
    # Deja esto corriendo en una terminal mientras haces la prueba:
    python monitor.py --fase antes   --duracion 20
    python monitor.py --fase durante --duracion 60
    python monitor.py --fase despues --duracion 20

Solo usa la biblioteca estandar de Python (no requiere instalar nada).
"""
import argparse
import csv
import os
import socket
import time
import urllib.error
import urllib.request


def medir_una_vez(url, timeout):
    """Devuelve (latencia_ms, estado, exito)."""
    inicio = time.perf_counter()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MonitorLab/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            resp.read(256)  # lee algo del cuerpo para confirmar respuesta real
            ms = (time.perf_counter() - inicio) * 1000
            return round(ms, 1), f"HTTP {resp.status}", 1
    except urllib.error.HTTPError as e:
        ms = (time.perf_counter() - inicio) * 1000
        return round(ms, 1), f"HTTP {e.code}", 1  # respondio, aunque con error de app
    except socket.timeout:
        ms = (time.perf_counter() - inicio) * 1000
        return round(ms, 1), "TIMEOUT", 0
    except urllib.error.URLError as e:
        ms = (time.perf_counter() - inicio) * 1000
        return round(ms, 1), f"ERROR: {e.reason}", 0
    except Exception as e:  # noqa: BLE001  (en laboratorio queremos registrar cualquier fallo)
        ms = (time.perf_counter() - inicio) * 1000
        return round(ms, 1), f"ERROR: {e}", 0


def main():
    p = argparse.ArgumentParser(description="Monitor de disponibilidad del servicio (cliente independiente).")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=5000)
    p.add_argument("--ruta", default="/", help="Ruta a consultar (por defecto /).")
    p.add_argument("--fase", default="general", help="Etiqueta de fase: antes / durante / despues.")
    p.add_argument("--duracion", type=int, default=30, help="Duracion en segundos (por defecto 30).")
    p.add_argument("--intervalo", type=float, default=0.5, help="Segundos entre mediciones (por defecto 0.5).")
    p.add_argument("--timeout", type=float, default=4.0, help="Timeout por peticion en segundos (por defecto 4).")
    p.add_argument("--salida", default=os.path.join("evidencias", "medicion.csv"), help="Archivo CSV de salida.")
    args = p.parse_args()

    url = f"http://{args.host}:{args.port}{args.ruta}"
    os.makedirs(os.path.dirname(args.salida) or ".", exist_ok=True)
    nuevo = not os.path.exists(args.salida)

    print(f"Monitoreando {url}  |  fase='{args.fase}'  |  {args.duracion}s cada {args.intervalo}s")
    print("-" * 64)

    total = exitos = 0
    suma_ok = 0.0
    inicio = time.time()
    with open(args.salida, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(["timestamp", "epoch", "fase", "latencia_ms", "estado", "exito"])
        try:
            while time.time() - inicio < args.duracion:
                ciclo = time.time()
                ms, estado, exito = medir_una_vez(url, args.timeout)
                ts = time.strftime("%Y-%m-%d %H:%M:%S")
                w.writerow([ts, round(ciclo, 3), args.fase, ms, estado, exito])
                f.flush()
                total += 1
                if exito:
                    exitos += 1
                    suma_ok += ms
                marca = "OK " if exito else "FALLA"
                print(f"[{ts}] {marca} {estado:<22} {ms:>8.1f} ms")
                # Mantener el ritmo del intervalo.
                resto = args.intervalo - (time.time() - ciclo)
                if resto > 0:
                    time.sleep(resto)
        except KeyboardInterrupt:
            print("\n[Ctrl+C] Monitor detenido.")

    disp = (exitos / total * 100) if total else 0
    prom = (suma_ok / exitos) if exitos else 0
    print("-" * 64)
    print(f"  Fase '{args.fase}': {exitos}/{total} exitosas  |  disponibilidad {disp:.1f}%  "
          f"|  latencia media (OK) {prom:.1f} ms")
    print(f"  Datos anexados a: {args.salida}")


if __name__ == "__main__":
    main()
