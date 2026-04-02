"""
Genera un diagrama PNG del flujo ETL del proyecto Mage AI.
Ejecutar: python docs/generate_etl_diagram.py
Requiere: pip install matplotlib
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(1, 1, figsize=(20, 13))
ax.set_xlim(0, 20)
ax.set_ylim(0, 13)
ax.axis("off")
fig.patch.set_facecolor("#f0f2f5")

COLORS = {
    "extract": "#27AE60",
    "transform": "#F39C12",
    "load": "#E74C3C",
    "orchestrator": "#6C63FF",
    "pipeline_bg1": "#E8F8F5",
    "pipeline_bg2": "#EBF5FB",
    "db": "#2C3E50",
    "source": "#16A085",
    "arrow": "#2D3436",
    "text_white": "#FFFFFF",
    "text_dark": "#2D3436",
    "sequential": "#8E44AD",
}


def draw_box(x, y, w, h, color, label, sublabel=None, fontsize=9, text_color="#FFFFFF"):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.15",
        facecolor=color, edgecolor="#2D3436", linewidth=2,
    )
    ax.add_patch(box)
    offset = 0.18 if sublabel else 0
    ax.text(x + w / 2, y + h / 2 + offset, label,
            ha="center", va="center", fontsize=fontsize,
            fontweight="bold", color=text_color)
    if sublabel:
        ax.text(x + w / 2, y + h / 2 - 0.22, sublabel,
                ha="center", va="center", fontsize=7,
                color=text_color, style="italic")


def draw_etl_badge(x, y, letter, color):
    circle = plt.Circle((x, y), 0.3, facecolor=color, edgecolor="#2D3436", linewidth=2, zorder=5)
    ax.add_patch(circle)
    ax.text(x, y, letter, ha="center", va="center",
            fontsize=14, fontweight="bold", color="#FFFFFF", zorder=6)


def draw_arrow(x1, y1, x2, y2, label=None, color=None, lw=2.5, style="arc3,rad=0.0"):
    c = color or COLORS["arrow"]
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=lw,
                                connectionstyle=style))
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + 0.25
        ax.text(mx, my, label, ha="center", va="center",
                fontsize=7.5, color="#636E72", fontweight="bold")


# ============================================================
# TÍTULO
# ============================================================
ax.text(10, 12.4, "Arquitectura ETL — NYC Yellow Taxi Data Pipeline",
        ha="center", fontsize=18, fontweight="bold", color=COLORS["text_dark"])
ax.text(10, 11.9, "Orquestación secuencial de 2 pipelines con Mage AI",
        ha="center", fontsize=11, color="#636E72", style="italic")

# ============================================================
# ORQUESTADOR — CAJA GRANDE QUE ENVUELVE TODO
# ============================================================
orch_bg = FancyBboxPatch((0.5, 0.5), 19.0, 11.0, boxstyle="round,pad=0.3",
                         facecolor="none", edgecolor=COLORS["orchestrator"],
                         linewidth=3, linestyle="-", alpha=0.9)
ax.add_patch(orch_bg)

# Título del orquestador (esquina superior izquierda)
draw_box(0.8, 10.3, 5.5, 1.0, COLORS["orchestrator"],
         "ORQUESTADOR: pipeline_orquestador", fontsize=10)

# Año-mes badge
ax.text(7.5, 10.8, "for year in range(2025, 2026):", ha="left",
        fontsize=9, fontweight="bold", color=COLORS["orchestrator"], family="monospace")
ax.text(7.9, 10.45, "for month in range(1, 2):", ha="left",
        fontsize=9, fontweight="bold", color=COLORS["orchestrator"], family="monospace")
ax.text(8.3, 10.1, "→ Ejecuta Pipeline 1, luego Pipeline 2", ha="left",
        fontsize=8, color=COLORS["sequential"], style="italic")

# Año-mes emphasis box
draw_box(15.5, 10.1, 3.8, 1.0, COLORS["sequential"],
         "year=2025, month=1", "Configurable para\ncualquier rango de fechas",
         fontsize=10)

# ============================================================
# PIPELINE 1 BACKGROUND
# ============================================================
bg1 = FancyBboxPatch((1.2, 6.2), 17.5, 3.5, boxstyle="round,pad=0.2",
                      facecolor=COLORS["pipeline_bg1"], edgecolor=COLORS["extract"],
                      linewidth=2, linestyle="--", alpha=0.5)
ax.add_patch(bg1)
ax.text(10, 9.3, "PASO 1 — PIPELINE: cargar_datos_crudos",
        ha="center", fontsize=12, fontweight="bold", color=COLORS["extract"])

# E - Extract
draw_etl_badge(3.0, 8.6, "E", COLORS["extract"])
draw_box(2.3, 7.0, 2.5, 1.0, COLORS["source"],
         "NYC TLC API", "New York Taxi Data")
ax.text(3.6, 8.6, "EXTRACT", ha="left", fontsize=9, fontweight="bold", color=COLORS["extract"])

# T - Transform
draw_etl_badge(7.5, 8.6, "T", COLORS["transform"])
draw_box(6.8, 7.0, 2.5, 1.0, COLORS["transform"],
         "Sin Transform", "Datos crudos tal cual")
ax.text(8.1, 8.6, "TRANSFORM", ha="left", fontsize=9, fontweight="bold", color=COLORS["transform"])

# L - Load
draw_etl_badge(12.0, 8.6, "L", COLORS["load"])
draw_box(11.3, 7.0, 2.5, 1.0, COLORS["load"],
         "PostgreSQL", "raw.ny_taxi_trips")
ax.text(12.6, 8.6, "LOAD", ha="left", fontsize=9, fontweight="bold", color=COLORS["load"])

draw_arrow(4.8, 7.5, 6.8, 7.5, "pass-through")
draw_arrow(9.3, 7.5, 11.3, 7.5, "INSERT chunks")

# ============================================================
# FLECHA SECUENCIAL ENTRE PIPELINES
# ============================================================
ax.annotate("", xy=(10, 5.0), xytext=(10, 6.2),
            arrowprops=dict(arrowstyle="-|>", color=COLORS["sequential"],
                            lw=3.5, connectionstyle="arc3,rad=0.0"))
ax.text(10.6, 5.6, "Secuencial:\nPipeline 1 termina,\nluego Pipeline 2",
        ha="center", fontsize=8, fontweight="bold", color=COLORS["sequential"], style="italic")

# ============================================================
# PIPELINE 2 BACKGROUND
# ============================================================
bg2 = FancyBboxPatch((1.2, 0.8), 17.5, 4.0, boxstyle="round,pad=0.2",
                      facecolor=COLORS["pipeline_bg2"], edgecolor="#0984E3",
                      linewidth=2, linestyle="--", alpha=0.5)
ax.add_patch(bg2)
ax.text(10, 4.5, "PASO 2 — PIPELINE: limpiar_datos",
        ha="center", fontsize=12, fontweight="bold", color="#0984E3")

# E - Extract
draw_etl_badge(3.0, 3.8, "E", COLORS["extract"])
draw_box(2.3, 2.2, 2.5, 1.1, COLORS["db"],
         "PostgreSQL", "SELECT * FROM\nraw.ny_taxi_trips")
ax.text(3.6, 3.8, "EXTRACT", ha="left", fontsize=9, fontweight="bold", color=COLORS["extract"])

# T - Transform
draw_etl_badge(7.2, 3.8, "T", COLORS["transform"])
draw_box(6.2, 2.0, 3.0, 1.5, COLORS["transform"],
         "clean_data.py", "• Filtrar filas inválidas\n• Calcular ride_duration\n• Seleccionar columnas",
         text_color=COLORS["text_dark"])
ax.text(7.8, 3.8, "TRANSFORM", ha="left", fontsize=9, fontweight="bold", color=COLORS["transform"])

# L - Load
draw_etl_badge(11.5, 3.8, "L", COLORS["load"])
draw_box(10.7, 2.0, 3.0, 1.5, COLORS["load"],
         "load_data_in_ps.py", "• INSERT schema clean\n• Crear dim_vendor\n• Crear dim_location\n• Crear dim_payment\n• Foreign Keys",
         fontsize=8)
ax.text(12.1, 3.8, "LOAD", ha="left", fontsize=9, fontweight="bold", color=COLORS["load"])

# DB final
draw_box(14.8, 2.0, 3.2, 1.5, COLORS["db"],
         "PostgreSQL", "clean.facts_ny_taxi_trips\n+ dim_vendor\n+ dim_location\n+ dim_payment_type")

draw_arrow(4.8, 2.75, 6.2, 2.75)
draw_arrow(9.2, 2.75, 10.7, 2.75, "datos limpios")
draw_arrow(13.7, 2.75, 14.8, 2.75, "INSERT\n+ dims + FKs")

# ============================================================
# LEYENDA
# ============================================================
legend_items = [
    mpatches.Patch(color=COLORS["extract"], label="Extract (E)"),
    mpatches.Patch(color=COLORS["transform"], label="Transform (T)"),
    mpatches.Patch(color=COLORS["load"], label="Load (L)"),
    mpatches.Patch(color=COLORS["orchestrator"], label="Orquestador (envuelve todo)"),
    mpatches.Patch(color=COLORS["sequential"], label="Ejecución secuencial"),
    mpatches.Patch(color=COLORS["db"], label="PostgreSQL"),
]
ax.legend(handles=legend_items, loc="lower right", fontsize=9,
          framealpha=0.95, fancybox=True, shadow=True)

plt.tight_layout()
plt.savefig("docs/etl_pipeline_diagram.png", dpi=200, bbox_inches="tight",
            facecolor=fig.get_facecolor())
print("Diagrama guardado en docs/etl_pipeline_diagram.png")
