"""
graficar.py  -  Dibuja la disponibilidad/latencia a partir de medicion.csv.

Lee el CSV generado por monitor.py y produce:
    - evidencias/disponibilidad.png : latencia en el tiempo, con las fases
      (antes/durante/despues) sombreadas y los fallos marcados en rojo.
    - Un resumen por fase en la consola.

USO
    python graficar.py
    python graficar.py --csv evidencias/medicion.csv --salida evidencias/disponibilidad.png

Requiere matplotlib (pip install matplotlib).
"""
import argparse
import csv
from collections import OrderedDict

import matplotlib
matplotlib.use("Agg")  # no necesita ventana; guarda a archivo
import matplotlib.pyplot as plt  # noqa: E402

COLOR_FASE = {"antes": "#2563eb", "durante": "#dc2626", "despues": "#16a34a"}
SOMBRA_FASE = {"antes": "#dbeafe", "durante": "#fee2e2", "despues": "#dcfce7"}


def cargar(csv_path):
    filas = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            filas.append(r)
    return filas


def main():
    p = argparse.ArgumentParser(description="Grafica la disponibilidad del servicio.")
    p.add_argument("--csv", default="evidencias/medicion.csv")
    p.add_argument("--salida", default="evidencias/disponibilidad.png")
    args = p.parse_args()

    filas = cargar(args.csv)
    if not filas:
        print("No hay datos en el CSV.")
        return

    t0 = float(filas[0]["epoch"])
    xs = [float(r["epoch"]) - t0 for r in filas]
    ys = [float(r["latencia_ms"]) for r in filas]
    fases = [r["fase"] for r in filas]
    exitos = [int(r["exito"]) for r in filas]

    fig, ax = plt.subplots(figsize=(10, 4.8))

    # Sombrear el intervalo temporal de cada fase.
    rangos = OrderedDict()
    for x, fase in zip(xs, fases):
        if fase not in rangos:
            rangos[fase] = [x, x]
        rangos[fase][1] = x
    for fase, (ini, fin) in rangos.items():
        ax.axvspan(ini, fin, color=SOMBRA_FASE.get(fase, "#f3f4f6"), alpha=0.6,
                   label=f"Fase: {fase}")

    # Linea de latencia.
    ax.plot(xs, ys, color="#374151", linewidth=1.0, alpha=0.7, zorder=2)
    # Puntos OK (por fase) y fallos (rojo con X).
    for fase in rangos:
        fx = [x for x, f, e in zip(xs, fases, exitos) if f == fase and e == 1]
        fy = [y for y, f, e in zip(ys, fases, exitos) if f == fase and e == 1]
        ax.scatter(fx, fy, s=14, color=COLOR_FASE.get(fase, "#374151"), zorder=3)
    fallos_x = [x for x, e in zip(xs, exitos) if e == 0]
    fallos_y = [y for y, e in zip(ys, exitos) if e == 0]
    if fallos_x:
        ax.scatter(fallos_x, fallos_y, s=55, marker="x", color="#dc2626",
                   linewidths=2, zorder=4, label="Peticion fallida")

    ax.set_xlabel("Tiempo desde el inicio de la medicion (s)")
    ax.set_ylabel("Latencia de respuesta (ms)")
    ax.set_title("Disponibilidad del servicio HTTP antes, durante y despues del ataque DoS")
    ax.grid(True, linestyle=":", alpha=0.4)
    # Leyenda sin duplicados.
    man, lab = ax.get_legend_handles_labels()
    visto = dict(zip(lab, man))
    ax.legend(visto.values(), visto.keys(), loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(args.salida, dpi=130)
    print(f"Grafica guardada en: {args.salida}")

    # Resumen por fase + grafica de barras de disponibilidad.
    print("\nResumen por fase:")
    print(f"  {'fase':<10}{'n':>5}{'exito%':>9}{'lat.media(OK)':>16}{'lat.max':>10}")
    fases_ord, disps = [], []
    for fase in rangos:
        idx = [i for i, f in enumerate(fases) if f == fase]
        n = len(idx)
        ok = [i for i in idx if exitos[i] == 1]
        disp = len(ok) / n * 100 if n else 0
        media = sum(ys[i] for i in ok) / len(ok) if ok else 0
        mx = max((ys[i] for i in idx), default=0)
        print(f"  {fase:<10}{n:>5}{disp:>8.1f}%{media:>14.1f}ms{mx:>8.1f}ms")
        fases_ord.append(fase)
        disps.append(disp)

    # Segunda figura: barras de disponibilidad por fase.
    fig2, ax2 = plt.subplots(figsize=(6.2, 4.2))
    colores = [COLOR_FASE.get(f, "#374151") for f in fases_ord]
    barras = ax2.bar(fases_ord, disps, color=colores, width=0.6)
    for b, d in zip(barras, disps):
        ax2.text(b.get_x() + b.get_width() / 2, d + 1.5, f"{d:.0f}%",
                 ha="center", va="bottom", fontweight="bold")
    ax2.set_ylim(0, 108)
    ax2.set_ylabel("Disponibilidad (% de peticiones exitosas)")
    ax2.set_title("Disponibilidad del servicio por fase")
    ax2.grid(True, axis="y", linestyle=":", alpha=0.4)
    fig2.tight_layout()
    salida_barras = args.salida.replace(".png", "_barras.png")
    fig2.savefig(salida_barras, dpi=130)
    print(f"\nGrafica de barras guardada en: {salida_barras}")


if __name__ == "__main__":
    main()
