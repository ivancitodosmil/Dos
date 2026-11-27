"""
demo_automatica.py  -  Ejecuta TODA la prueba DoS de forma automatica y reproducible.

Orquesta las tres fases de la Etapa 4-5 y deja la evidencia lista:

    ANTES    -> mide la disponibilidad con el servicio sano.
    DURANTE  -> lanza el ataque Slowloris y mide mientras esta activo.
    DESPUES  -> detiene el ataque y mide la recuperacion.

Al terminar escribe  evidencias/medicion.csv  y genera la grafica
evidencias/disponibilidad.png.

MODOS DE USO
  A) El servicio ya esta corriendo (recomendado para la demo en clase):
       Terminal 1:  python serve.py
       Terminal 2:  python dos/demo_automatica.py

  B) Que el propio script levante y apague el servicio (prueba desatendida):
       python dos/demo_automatica.py --iniciar-servidor

Todo es contra 127.0.0.1 (o la IP de laboratorio que se indique). La herramienta
de ataque solo admite objetivos de loopback o de redes privadas.
"""
import argparse
import csv
import os
import subprocess
import sys
import time
from urllib.parse import urlparse

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from monitor import medir_una_vez  # noqa: E402  (reutiliza la medicion del monitor)


def objetivo_por_defecto():
    """Lee el objetivo de la variable de entorno OBJETIVO o del archivo objetivo.py."""
    v = os.environ.get("OBJETIVO")
    if v:
        return v
    try:
        import objetivo
        return objetivo.OBJETIVO
    except Exception:
        return None


def esperar_servicio(url, intentos=40, espera=0.25):
    for _ in range(intentos):
        _, _, exito = medir_una_vez(url, timeout=2)
        if exito:
            return True
        time.sleep(espera)
    return False


def medir_fase(url, fase, duracion, intervalo, timeout, writer, fh):
    total = exitos = 0
    suma = 0.0
    inicio = time.time()
    while time.time() - inicio < duracion:
        ciclo = time.time()
        ms, estado, exito = medir_una_vez(url, timeout)
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        writer.writerow([ts, round(ciclo, 3), fase, ms, estado, exito])
        fh.flush()
        total += 1
        if exito:
            exitos += 1
            suma += ms
        marca = "OK   " if exito else "FALLA"
        print(f"  [{fase:<7}] {marca} {estado:<22} {ms:>8.1f} ms")
        resto = intervalo - (time.time() - ciclo)
        if resto > 0:
            time.sleep(resto)
    disp = exitos / total * 100 if total else 0
    media = suma / exitos if exitos else 0
    print(f"  --> fase '{fase}': {exitos}/{total} OK  |  disponibilidad {disp:.1f}%  |  lat.media {media:.1f} ms\n")
    return {"fase": fase, "total": total, "exitos": exitos, "disp": disp, "media": media}


def main():
    p = argparse.ArgumentParser(description="Demostracion automatica de la prueba DoS (antes/durante/despues).")
    p.add_argument("--url", default=objetivo_por_defecto(),
                   help="URL del objetivo. Por defecto usa la variable OBJETIVO (entorno o dos/objetivo.py).")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=5000)
    p.add_argument("--conexiones", type=int, default=180, help="Conexiones del ataque Slowloris.")
    p.add_argument("--dur-antes", type=int, default=12)
    p.add_argument("--dur-durante", type=int, default=24)
    p.add_argument("--dur-despues", type=int, default=15)
    p.add_argument("--intervalo", type=float, default=0.5)
    p.add_argument("--timeout", type=float, default=4.0)
    p.add_argument("--iniciar-servidor", action="store_true",
                   help="Levanta serve.py (y lo apaga al final) en lugar de usar uno ya abierto.")
    p.add_argument("--threads", type=int, default=4, help="Hilos del servidor (solo con --iniciar-servidor).")
    p.add_argument("--conn-limit", type=int, default=50, help="Limite de conexiones del servidor (solo con --iniciar-servidor).")
    p.add_argument("--csv", default=os.path.join(REPO, "evidencias", "medicion.csv"))
    p.add_argument("--graficar", action="store_true", help="Generar la grafica al terminar.")
    args = p.parse_args()

    # Si se da una URL completa, se extraen host y puerto de ella.
    if args.url:
        u = urlparse(args.url if "//" in args.url else "http://" + args.url)
        if u.hostname:
            args.host = u.hostname
        args.port = u.port or (443 if u.scheme == "https" else 80)

    url = f"http://{args.host}:{args.port}/"
    os.makedirs(os.path.dirname(args.csv), exist_ok=True)
    # Empezamos de cero en cada corrida.
    if os.path.exists(args.csv):
        os.remove(args.csv)

    proc_servidor = None
    if args.iniciar_servidor:
        print(f"Levantando el servicio (threads={args.threads}, connection_limit={args.conn_limit})...")
        proc_servidor = subprocess.Popen(
            [sys.executable, os.path.join(REPO, "serve.py"),
             "--host", args.host, "--port", str(args.port),
             "--threads", str(args.threads), "--connections", str(args.conn_limit)],
            cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    try:
        if not esperar_servicio(url):
            print("[ERROR] El servicio no respondio. Abortando.")
            return
        print(f"Servicio disponible en {url}\n")

        with open(args.csv, "a", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["timestamp", "epoch", "fase", "latencia_ms", "estado", "exito"])
            fh.flush()
            resumen = []

            print(">>> FASE 1/3: ANTES (servicio sano)")
            resumen.append(medir_fase(url, "antes", args.dur_antes, args.intervalo, args.timeout, w, fh))

            print(">>> FASE 2/3: DURANTE (ataque Slowloris activo)")
            dur_ataque = args.dur_durante + 10  # el ataque cubre toda la fase 'durante'
            # Se pasa --url (no --host/--port): en slowloris_lab.py, --url tiene
            # prioridad sobre --host/--port, asi que esta es la unica forma de
            # garantizar que el ataque va EXACTAMENTE al mismo objetivo que se
            # esta midiendo, aunque exista un objetivo.py o la variable OBJETIVO.
            proc_ataque = subprocess.Popen(
                [sys.executable, os.path.join(AQUI, "slowloris_lab.py"),
                 "--url", url,
                 "--conexiones", str(args.conexiones), "--duracion", str(dur_ataque), "--si-acepto"],
                cwd=REPO,
            )
            print(f"  (ataque lanzado: {args.conexiones} conexiones; esperando saturacion ~7 s)")
            time.sleep(7)
            resumen.append(medir_fase(url, "durante", args.dur_durante, args.intervalo, args.timeout, w, fh))
            print("  Esperando a que el ataque termine por su limite de tiempo...")
            proc_ataque.wait()

            print(">>> FASE 3/3: DESPUES (recuperacion)")
            time.sleep(2)
            resumen.append(medir_fase(url, "despues", args.dur_despues, args.intervalo, args.timeout, w, fh))

        print("=" * 64)
        print(" RESUMEN DE LA PRUEBA")
        print("=" * 64)
        print(f"  {'fase':<10}{'OK/total':>12}{'disponibilidad':>16}{'lat.media':>12}")
        for r in resumen:
            print(f"  {r['fase']:<10}{str(r['exitos'])+'/'+str(r['total']):>12}"
                  f"{r['disp']:>14.1f}%{r['media']:>10.1f}ms")
        print(f"\n  Evidencia CSV: {args.csv}")
    finally:
        if proc_servidor is not None:
            proc_servidor.terminate()
            print("  Servicio detenido.")

    if args.graficar:
        print("\nGenerando grafica...")
        subprocess.run([sys.executable, os.path.join(AQUI, "graficar.py"),
                        "--csv", args.csv,
                        "--salida", os.path.join(REPO, "evidencias", "disponibilidad.png")],
                       cwd=REPO)


if __name__ == "__main__":
    main()
