"""
Generador de la gráfica comparativa de complejidades.

Dibuja las curvas teóricas de O(1), O(log n), O(n), O(n log n), O(n^2)
y O(2^n) en escala logarítmica y resalta la curva que coincide con la
complejidad estimada del archivo analizado.
"""
import math
import os
from typing import List

import matplotlib
# Backend sin display: permite generar imágenes desde CLI sin abrir ventana.
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402  (debe ir después del use())


# Funciones de cada complejidad. Se normalizan para que todas valgan
# 1 en n=1 (origen común). Esto preserva la forma asintótica — la
# notación Big-O ignora constantes multiplicativas, así que 2^n y
# 2^(n-1) pertenecen a la misma clase de complejidad.
COMPLEXITY_FUNCS = {
    "O(1)":       lambda n: 1,
    "O(log n)":   lambda n: math.log2(n) + 1,
    "O(n)":       lambda n: n,
    "O(n log n)": lambda n: n * (math.log2(n) + 1),
    "O(n^2)":     lambda n: n ** 2,
    "O(2^n)":     lambda n: 2 ** (n - 1),
}

# Paleta sincronizada con la UI web.
COMPLEXITY_COLORS = {
    "O(1)":       "#22C55E",
    "O(log n)":   "#14B8A6",
    "O(n)":       "#3B82F6",
    "O(n log n)": "#8B5CF6",
    "O(n^2)":     "#F59E0B",
    "O(2^n)":     "#EF4444",
}


def generate_complexity_graph(highlighted: str, output_path: str) -> str:
    """
    Genera la gráfica y la guarda en `output_path`.
    Resalta la curva correspondiente a `highlighted`.
    Devuelve la ruta absoluta del archivo generado.
    """
    ns: List[int] = list(range(1, 21))  # 1..20 mantiene 2^n acotado a ~1M.

    fig, ax = plt.subplots(figsize=(11, 6.5))
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FAFBFC")

    for label, func in COMPLEXITY_FUNCS.items():
        ys = [func(n) for n in ns]
        is_highlighted = (label == highlighted)
        color = COMPLEXITY_COLORS.get(label, "#94A3B8")
        # Las curvas no destacadas conservan su color (para que se las
        # pueda identificar en la leyenda) pero con menor opacidad y
        # línea más fina para que la destacada quede claramente al frente.
        ax.plot(
            ns,
            ys,
            label=(f"{label}  ←  complejidad estimada" if is_highlighted else label),
            color=color,
            linewidth=3.5 if is_highlighted else 1.4,
            linestyle="-" if is_highlighted else "--",
            alpha=1.0 if is_highlighted else 0.55,
            marker="o" if is_highlighted else None,
            markersize=5 if is_highlighted else 0,
            markerfacecolor=color,
            markeredgecolor="white",
            markeredgewidth=0.7,
            zorder=3 if is_highlighted else 2,
        )

    # Título y ejes.
    ax.set_title(
        "Comparación de crecimientos de complejidad",
        fontsize=14,
        fontweight="bold",
        color="#1E293B",
        pad=16,
    )
    ax.set_xlabel("Tamaño de la entrada (n)", fontsize=11, color="#475569", labelpad=8)
    ax.set_ylabel("Operaciones (escala logarítmica)", fontsize=11, color="#475569", labelpad=8)

    # Escala logarítmica pura: todos los valores son >= 1, así que el
    # eje Y muestra potencias limpias (10^0, 10^1, ...) sin doble cero.
    ax.set_yscale("log")
    ax.set_ylim(bottom=0.9, top=2_000_000)
    ax.set_xlim(left=1, right=20)
    ax.set_xticks(range(2, 21, 2))

    # Estilo limpio: sin marcos arriba/derecha, grilla suave.
    ax.grid(True, which="major", linestyle="-", linewidth=0.6, color="#E2E8F0", alpha=0.9)
    ax.grid(True, which="minor", linestyle=":", linewidth=0.4, color="#E2E8F0", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.tick_params(colors="#64748B", labelsize=10)

    legend = ax.legend(
        loc="upper left",
        fontsize=10,
        frameon=True,
        framealpha=0.95,
        edgecolor="#E2E8F0",
        facecolor="white",
        borderpad=0.8,
    )
    for text in legend.get_texts():
        text.set_color("#334155")

    plt.tight_layout()
    abs_path = os.path.abspath(output_path)
    plt.savefig(abs_path, dpi=140, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close()
    return abs_path
