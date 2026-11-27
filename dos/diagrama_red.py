"""
diagrama_red.py  -  Genera el esquema de red del laboratorio (evidencias/esquema_red.png).

Dibuja la topologia de laboratorio aislada: un switch/segmento privado que conecta
el servidor (servicio objetivo), el equipo atacante (Slowloris) y un cliente
independiente (navegador + monitor de disponibilidad).
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def caja(ax, x, y, w, h, titulo, lineas, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                linewidth=1.6, edgecolor=color, facecolor="white", zorder=3))
    ax.text(x + w / 2, y + h - 0.16, titulo, ha="center", va="top", fontsize=11,
            fontweight="bold", color=color, zorder=4)
    ax.text(x + w / 2, y + h - 0.42, "\n".join(lineas), ha="center", va="top",
            fontsize=8.3, color="#334155", zorder=4)


def main():
    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")

    # Switch / red de laboratorio aislada
    ax.add_patch(FancyBboxPatch((3.2, 2.15), 3.6, 0.6, boxstyle="round,pad=0.02,rounding_size=0.05",
                                linewidth=1.4, edgecolor="#64748b", facecolor="#e2e8f0", zorder=2))
    ax.text(5.0, 2.45, "Switch · Red de laboratorio aislada (host-only)\n192.168.56.0/24",
            ha="center", va="center", fontsize=8.6, color="#334155", zorder=3)

    # Nodos
    caja(ax, 0.3, 3.3, 3.0, 1.4, "Servidor (objetivo)",
         ["Servicio HTTP (Flask + Waitress)", "192.168.56.10 : 5000", "threads=4 · connection_limit=50", "Monitorea CPU/RAM/conexiones"], "#2563eb")
    caja(ax, 6.7, 3.3, 3.0, 1.4, "Atacante",
         ["Slowloris (DoS controlado)", "192.168.56.20", "Agota las conexiones", "Limites de conexiones y tiempo"], "#dc2626")
    caja(ax, 3.5, 0.15, 3.0, 1.4, "Cliente independiente",
         ["Navegador + monitor.py", "192.168.56.30", "Mide disponibilidad", "antes / durante / despues"], "#16a34a")

    # Conexiones al switch
    conexiones = [((1.8, 3.3), (4.0, 2.75)), ((8.2, 3.3), (6.0, 2.75)), ((5.0, 1.55), (5.0, 2.15))]
    for (x1, y1), (x2, y2) in conexiones:
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-", linewidth=1.5,
                                     color="#94a3b8", zorder=1))

    # Flecha de ataque
    ax.add_patch(FancyArrowPatch((6.7, 4.0), (3.3, 4.0), arrowstyle="-|>", mutation_scale=16,
                                 linewidth=2.0, color="#dc2626", zorder=5,
                                 connectionstyle="arc3,rad=-0.25"))
    ax.text(5.0, 4.75, "Ataque Slowloris (conexiones lentas)", ha="center", va="center",
            fontsize=8.6, color="#dc2626", fontweight="bold")

    ax.text(5.0, -0.35, "En la demostración sobre un solo equipo, los tres roles se ejecutan en 127.0.0.1 (loopback).",
            ha="center", va="center", fontsize=7.8, color="#64748b", style="italic")

    fig.tight_layout()
    salida = os.path.join(REPO, "evidencias", "esquema_red.png")
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    fig.savefig(salida, dpi=140, bbox_inches="tight")
    print(f"Esquema de red guardado en: {salida}")


if __name__ == "__main__":
    main()
