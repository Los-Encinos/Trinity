"""Reproduce the editorial edition and analytical figures; does not run Trinity."""

import csv
import math
import re
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Ellipse, Rectangle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIG = HERE / "figuras"
FIG.mkdir(exist_ok=True)
plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial"],
        "font.size": 10,
        "text.color": "black",
        "axes.labelcolor": "black",
        "axes.edgecolor": "black",
        "xtick.color": "black",
        "ytick.color": "black",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "savefig.facecolor": "white",
    }
)


def save(fig, name):
    for ext in ("pdf", "svg", "png"):
        fig.savefig(FIG / f"{name}.{ext}", dpi=220, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


def canvas(h):
    fig, ax = plt.subplots(figsize=(6.3, h))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, h * 1.5)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, title, body=""):
    ax.add_patch(Rectangle((x, y), w, h, fill=False, lw=0.9))
    ax.text(x + 0.17, y + h - 0.22, title, va="top", weight="bold", fontsize=10)
    if body:
        ax.text(x + 0.17, y + 0.17, body, va="bottom", fontsize=9.5, linespacing=1.35)


def arrow(ax, a, b, style="-", rad=0):
    ax.annotate(
        "",
        xy=b,
        xytext=a,
        arrowprops=dict(
            arrowstyle="->", lw=1, linestyle=style, color="black", connectionstyle=f"arc3,rad={rad}"
        ),
    )


# 1. Architectural contracts, with observation outside the coherent evolution.
fig, ax = canvas(4.7)
box(ax, 0.1, 5.45, 4.1, 1.35, "1. Geometría fija", "Esferas, marcos y Tiers\nEnlaces válidos")
box(
    ax,
    5.4,
    5.45,
    4.5,
    1.35,
    "2. Puertos y operaciones",
    "Regiones → referencias\nPermutación reversible",
)
arrow(ax, (4.2, 6.1), (5.4, 6.1))
box(ax, 0.1, 3.15, 4.1, 1.35, "3. Preparación", "Entrada x → estado inicial\nControles explícitos")
box(
    ax,
    5.4,
    3.15,
    4.5,
    1.35,
    "4. Evolución coherente",
    "Mezcla C → desplazamiento S\nRepetir sin medición intermedia",
)
arrow(ax, (7.65, 5.45), (7.65, 4.5))
arrow(ax, (4.2, 3.85), (5.4, 3.85))
box(
    ax, 0.1, 0.85, 4.1, 1.35, "6. Optimización clásica", "Objetivo y gradientes\nActualización de θ"
)
box(
    ax,
    5.4,
    0.85,
    4.5,
    1.35,
    "5. Lectura final",
    "Mediciones repetidas\nEstimación de probabilidades",
)
arrow(ax, (7.65, 3.15), (7.65, 2.2))
arrow(ax, (5.4, 1.5), (4.2, 1.5))
arrow(ax, (2.15, 2.2), (2.15, 3.15))
ax.text(2.3, 2.65, "nueva ejecución", fontsize=9)
ax.text(5.4, 0.15, "Visor: amplitudes del simulador o estimaciones de medición.", fontsize=9)
save(fig, "01_arquitectura")

# 2. Spherical local directions, schematic only (not a frozen Trinity geometry).
fig, ax = canvas(3.5)
ax.set_aspect("equal")
for x, label in [(1.9, "Esfera i"), (8, "Esfera j")]:
    ax.add_patch(Circle((x, 2.8), 1.45, fill=False, lw=1.1))
    ax.add_patch(Ellipse((x, 2.8), 2.9, 0.7, fill=False, lw=0.7, ls="--"))
    ax.text(x, 4.55, label, ha="center", weight="bold")
    ax.plot(x, 2.8, "ko", ms=3)
    ax.text(x, 2.05, "centro", ha="center", va="center", fontsize=9)
arrow(ax, (1.9, 2.8), (2.94, 3.81))
ax.plot(2.94, 3.81, "ko", ms=5)
ax.text(2.3, 3.1, "u", fontsize=11)
ax.add_patch(Arc((1.9, 2.8), 2.9, 2.9, theta1=24, theta2=64, lw=4))
ax.text(0.2, 1, "Región k en marco local", fontsize=9)
arrow(ax, (0.9, 1.3), (2.75, 3.85), rad=-0.4)
ax.plot(6.79, 3.6, "ko", ms=5)
arrow(ax, (8, 2.8), (6.79, 3.6))
ax.text(7.4, 3.35, "v", fontsize=11)
arrow(ax, (3.12, 3.9), (6.68, 3.72), rad=-0.1)
ax.text(4.9, 4.35, "Referencia y operación", ha="center", fontsize=9.5)
ax.text(5, 2.2, "(i, k, c) ↔ (j, k′, c′)", ha="center", fontsize=11)
ax.text(
    5,
    0.35,
    "El enlace se admite por contrato; la flecha no presupone un rayo físico.",
    ha="center",
    fontsize=9,
)
save(fig, "02_referencia_direccional")

# 3. Distinguish global mass from conditional concentration.
joint = np.array([[0.36, 0.04], [0.15, 0.15], [0.05, 0.15], [0.02, 0.08]])
occ = joint.sum(axis=1)
cond = joint / occ[:, None]
fig, axs = plt.subplots(1, 3, figsize=(6.45, 2.9))
for ax, data, title in zip(
    axs,
    [occ, joint[:, 0], cond[:, 0]],
    ["Ocupación P(i)", "Masa conjunta P(i, 0)", "Condicional P(0 | i)"],
    strict=False,
):
    ax.bar(
        np.arange(4),
        data,
        color="white",
        edgecolor="black",
        width=0.65,
        hatch="//" if "Condicional" in title else None,
    )
    for j, val in enumerate(data):
        ax.text(j, val + 0.025, f"{val:.2f}", ha="center", fontsize=9)
    ax.set_xticks(range(4), ["A", "B", "C", "D"])
    ax.set_ylim(0, 1.06)
    ax.set_title(title, fontsize=10, pad=14)
    ax.set_xlabel("Esfera")
axs[0].set_ylabel("Probabilidad")
fig.tight_layout(w_pad=1.1)
save(fig, "03_ocupacion_concentracion")

# 4. Recombination with two output ports.
fig, ax = canvas(3.5)
nodes = {
    "A": (0.7, 2.6),
    "B": (3, 4.1),
    "C": (3, 1.1),
    "R": (6.5, 2.6),
    "D": (9.1, 4.1),
    "E": (9.1, 1.1),
}
for a, b in [("A", "B"), ("A", "C"), ("B", "R"), ("C", "R"), ("R", "D"), ("R", "E")]:
    p = np.array(nodes[a])
    q = np.array(nodes[b])
    v = (q - p) / np.linalg.norm(q - p)

    # Intersect the ray with each actual container, then leave a visible gap.
    def boundary_distance(name, direction):
        if name == "R":
            return min(
                0.5 / abs(direction[0]) if direction[0] else np.inf,
                0.45 / abs(direction[1]) if direction[1] else np.inf,
            )
        return 0.34

    gap = 0.12
    arrow(ax, p + (boundary_distance(a, v) + gap) * v, q - (boundary_distance(b, v) + gap) * v)
for name, (x, y) in nodes.items():
    if name == "R":
        ax.add_patch(Rectangle((x - 0.5, y - 0.45), 1, 0.9, fill=False))
        label = "H"
    else:
        ax.add_patch(Circle((x, y), 0.34, fill=False))
        label = name
    ax.text(x, y, label, ha="center", va="center", fontsize=11)
ax.text(3.6, 4.5, "amplitud 1/√2", fontsize=9)
ax.text(3.6, 0.6, "amplitud exp(iφ)/√2", fontsize=9)
ax.text(6.5, 1.55, "recombinador\nunitario", ha="center", fontsize=9)
ax.text(0.2, 0.05, "D y E son puertos ortogonales; pueden pertenecer al mismo módulo.", fontsize=9)
save(fig, "04_interferometro")

phi = np.linspace(0, 2 * np.pi, 401)
pd = np.cos(phi / 2) ** 2
pe = np.sin(phi / 2) ** 2
fig, axs = plt.subplots(2, 1, figsize=(6.45, 4.5), sharex=True)
axs[0].plot(phi, pd, "k-", label="P(D)", lw=1.7)
axs[0].plot(phi, pe, "k--", label="P(E)", lw=1.4)
axs[0].legend(frameon=False, ncol=2, loc="upper right", bbox_to_anchor=(1, 1.22))
axs[0].set_title(
    "A. Rutas indistinguibles: interferencia completa", loc="left", fontsize=10, pad=17
)
for eta, ls in [(1, "-"), (0.5, "--"), (0, ":")]:
    axs[1].plot(
        phi, 0.5 * (1 + eta * np.cos(phi)), color="black", ls=ls, lw=1.5, label=f"η = {eta:g}"
    )
axs[1].set_title("B. Distinción de caminos", loc="left", fontsize=10, pad=12)
axs[1].legend(frameon=False, ncol=3, loc="upper right", bbox_to_anchor=(1, 1.22))
for ax in axs:
    ax.set_ylim(-0.03, 1.06)
    ax.set_ylabel("Probabilidad")
    ax.set_yticks([0, 0.5, 1])
    ax.set_xlim(0, 2 * np.pi)
axs[1].set_xticks([0, np.pi / 2, np.pi, 3 * np.pi / 2, 2 * np.pi], ["0", "π/2", "π", "3π/2", "2π"])
axs[1].set_xlabel("Fase relativa φ (radianes)")
fig.tight_layout(h_pad=1.5)
save(fig, "05_interferencia_visibilidad")
with (FIG / "interferencia_analitica.csv").open("w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f)
    wr.writerow(["phi_rad", "P_D_eta_1", "P_E_eta_1", "P_D_eta_0_5", "P_D_eta_0"])
    wr.writerows(
        zip(phi, pd, pe, 0.5 * (1 + 0.5 * np.cos(phi)), np.full_like(phi, 0.5), strict=False)
    )

# 6. Complementary views: fixed latitude, then phase around that latitude.
fig, axs = plt.subplots(1, 2, figsize=(6.45, 3.9))
fig.subplots_adjust(left=0.025, right=0.975, bottom=0.24, top=0.88, wspace=0.13)
for ax in axs:
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlim(-1.38, 1.38)
    ax.set_ylim(-1.35, 1.35)
    ax.axis("off")
ax = axs[0]
elevation = np.deg2rad(18)


def project_bloch(x, y, z):
    # Orthographic projection preserves the circular silhouette of a sphere.
    return x, z * np.cos(elevation) - y * np.sin(elevation)


t = np.linspace(0, 2 * np.pi, 150)
ax.add_patch(Circle((0, 0), 1, fill=False, lw=1.0))
# A single equator supplies depth without a grid that hides the highlighted ring.
ax.plot(*project_bloch(np.cos(t), np.sin(t), np.zeros_like(t)), "k--", lw=0.6)
arrow(ax, (0, -1.03), (0, 1.10))
ax.text(0.10, 1.04, "z", fontsize=10)
z = 0.34
r = math.sqrt(1 - z * z)
ax.plot(*project_bloch(r * np.cos(t), r * np.sin(t), np.full_like(t, z)), "k-", lw=1.7)
for ph, filled in [(0, True), (np.pi, False)]:
    px, py = project_bloch(r * np.cos(ph), r * np.sin(ph), z)
    ax.plot([0, px], [0, py], color="black", ls="-" if filled else ":", lw=0.8)
    ax.plot(px, py, "o", ms=5, mfc="black" if filled else "white", mec="black", zorder=5)
ax.text(0, 1.24, r"$|0\rangle$", ha="center", va="center", fontsize=10)
ax.text(0, -1.22, r"$|1\rangle$", ha="center", va="center", fontsize=10)
ax.text(0.12, -0.16, "O", fontsize=9)

ax = axs[1]
ax.add_patch(Circle((0, 0), 1, fill=False, lw=1.6))
ax.plot([-1, 1], [0, 0], "k:", lw=0.6)
ax.plot([0, 0], [-1, 1], "k:", lw=0.6)
ax.plot(0, 0, "ko", ms=2)
ax.plot([0, 1], [0, 0], "k-", lw=0.9)
ax.plot(1, 0, "o", ms=5, mfc="black", mec="black", zorder=5)
ax.plot(-1, 0, "o", ms=5, mfc="white", mec="black", zorder=5)
arc_phase = np.linspace(0, np.pi, 90)
ax.plot(0.62 * np.cos(arc_phase), 0.62 * np.sin(arc_phase), "k-", lw=0.9)
arrow(ax, (-0.60, 0.17), (-0.62, 0))
ax.text(0.18, 0.78, r"$\varphi$", ha="center", fontsize=12)
ax.text(0.95, -0.21, r"$\varphi=0$", ha="right", fontsize=10)
ax.text(-0.95, -0.21, r"$\varphi=\pi$", ha="left", fontsize=10)
fig.text(0.255, 0.94, "A. Probabilidad → latitud", ha="center", fontsize=10, weight="bold")
fig.text(0.755, 0.94, "B. Fase → punto del círculo", ha="center", fontsize=10, weight="bold")
fig.text(0.255, 0.19, r"$P(1)=0.33\;\Rightarrow\;z=0.34$", ha="center", fontsize=10)
fig.text(0.755, 0.19, "Vista del círculo desde el eje z", ha="center", fontsize=9.5)
fig.text(
    0.50,
    0.08,
    r"Misma probabilidad de medir $|1\rangle$; distinta fase relativa.",
    ha="center",
    fontsize=10,
)
save(fig, "06_bloch_latitud")

# 7. Evidence ladder; no calendar or achieved performance implied.
fig, ax = canvas(4.4)
steps = [
    ("E0", "Contrato geométrico", "Identificadores, regiones y enlaces"),
    ("E1", "Validez de la evolución", "Unitariedad, norma y reversibilidad"),
    ("E2", "Interferencia", "Fase y marcadores de camino"),
    ("E3", "Entrada y control", "Dependencia explícita de x"),
    ("E4", "Aprendizaje", "Generalización y variación entre semillas"),
    ("E5", "Ablaciones y costes", "Controles con recursos comparables"),
    ("E6", "Decisión", "Continuar, reformular o conservar el modelo clásico"),
]
for n, (eid, title, desc) in enumerate(steps):
    y = 6.15 - n * 0.88
    ax.text(0.3, y, eid, weight="bold", fontsize=11, va="center")
    ax.text(1.5, y + 0.12, title, weight="bold", fontsize=10)
    ax.text(1.5, y - 0.22, desc, fontsize=9.5)
    if n < 6:
        arrow(ax, (0.52, y - 0.22), (0.52, y - 0.6))
save(fig, "07_programa_experimental")

print("7 figuras analíticas generadas en PDF, SVG y PNG.")

# The original remains intact. This edition preserves its scope and all stages,
# hypotheses, limitations and decisions; additions close mathematical contracts.
source = (
    ROOT / "references/Trinity_Propuesta_Red_Neuronal_Cuantica_Concentracion_Direccional_v0.1.md"
)
md = source.read_text(encoding="utf-8-sig")
md = md.replace(
    "# Trinity — Propuesta de una arquitectura neuronal cuántica de concentración direccional",
    """# Trinity-QCD
## Dinámica cuántica de concentración direccional

*Formalización de una arquitectura de aprendizaje sobre geometría esférica recursiva*""",
    1,
)
md = md.replace("**Versión:** 0.1.0", "**Versión:** 0.2.0 · edición formal e ilustrada", 1)
md = md.replace(
    "**Estado:** hipótesis de investigación; formalización inicial, no arquitectura validada",
    (
        "**Estado:** hipótesis de investigación; especifica"
        "ción matemática propuesta, pendiente de validación"
    ),
    1,
)
md = md.replace(
    (
        "**Ámbito:** Trinity — geometría esférica recursiva"
        ", información cuántica y aprendizaje computacional"
    ),
    (
        "**Investigador del área:** Paolo Giovanni Ceretti "
        "Gómez  \n**Ámbito:** Trinity — geometría esférica r"
        "ecursiva, información cuántica y aprendizaje compu"
        "tacional"
    ),
    1,
)
md = md.replace("## 0. Resumen ejecutivo", "## 0. Síntesis y alcance de la formalización", 1)
md = md.replace("u_i(u)=c_i+r_i u.", r"\nu_i(u)=c_i+r_i Q_i u,\qquad Q_i\in SO(3).", 1)
md = md.replace(
    "\\(u\\) indica una **dirección local**, mientras",
    (
        "\\(Q_i\\) transforma el marco local en coordenadas g"
        "lobales; \\(u\\) indica una **dirección local**, mie"
        "ntras"
    ),
    1,
)
md = md.replace(
    "Para cada esfera se define una relación parcial:",
    (
        "Para cada esfera se define una aplicación parcial "
        "de referencia; cuando una dirección admite varias "
        "salidas, un índice de puerto o control debe resolv"
        "er la elección (§3.5):"
    ),
    1,
)
md = md.replace(
    "### Resultado mínimo esperado de v0.1",
    "### Resultado mínimo exigido a la primera prueba de concepto",
    1,
)
md = md.replace(
    (
        "H1 y H2 son propiedades matemático-físicas del mec"
        "anismo. H3-H5 son preguntas empíricas; **ninguna m"
        "ejora está asumida**."
    ),
    (
        "H1 exige una construcción compatible con el contra"
        "to geométrico elegido; no demuestra que cualquier "
        "geometría admita cualquier desplazamiento. H2 es u"
        "na predicción analítica de la dinámica que debe re"
        "producirse numéricamente y, si procede, físicament"
        "e. H3 exige aprendizaje y generalización reproduci"
        "bles; superar controles constituye una exigencia c"
        "omparativa adicional. H4 y H5 se evalúan empíricam"
        "ente con presupuestos comparables. **Ninguna mejor"
        "a está asumida.**"
    ),
)
md = md.replace(
    (
        "Evaluar convergencia y generalización en datos no "
        "vistos. Rechazar si no supera controles adecuados."
    ),
    (
        "Evaluar convergencia y generalización en datos no "
        "vistos. Rechazar la entrenabilidad para la tarea y"
        " el presupuesto fijados si no mejora el objetivo n"
        "i generaliza reproduciblemente; evaluar superiorid"
        "ad por separado."
    ),
)
md = md.replace(
    (
        "5. Larocca, M., et al. (2024). *A Review of Barren"
        " Plateaus in Variational Quantum Computing*. https"
        "://arxiv.org/abs/2405.00781 — limitaciones de entr"
        "enabilidad de modelos variacionales."
    ),
    (
        "5. Larocca, M., et al. (2025; preprint inicial de "
        "2024). *Barren Plateaus in Variational Quantum Com"
        "puting*. **Nature Reviews Physics**, 7, 174–189. h"
        "ttps://doi.org/10.1038/s42254-025-00813-9 — limita"
        "ciones de entrenabilidad de modelos variacionales."
        " Preprint: https://arxiv.org/abs/2405.00781"
    ),
)
md = md.replace(
    (
        "3. *Quantum walk neural networks with feature depe"
        "ndent coins* (2019). **Applied Network Science**."
    ),
    (
        "3. Dernbach, S., Mohseni-Kabir, A., Pal, S., Gepne"
        "r, M. & Towsley, D. (2019). *Quantum walk neural n"
        "etworks with feature dependent coins*. **Applied N"
        "etwork Science**, 4, 76."
    ),
)
md = md.replace(
    (
        "6. Chagas, B. & Portugal, R. (2020). *Discrete-Tim"
        "e Quantum Walks on Oriented Graphs*. https://arxiv"
        ".org/abs/2001.04814"
    ),
    (
        "6. Chagas, B. & Portugal, R. (2020). *Discrete-Tim"
        "e Quantum Walks on Oriented Graphs*. **EPTCS**, 31"
        "5, 26–37. https://doi.org/10.4204/EPTCS.315.3 · ht"
        "tps://arxiv.org/abs/2001.04814"
    ),
)
md = md.replace(
    "### D1. Geometría recursiva de Trinity",
    (
        "Esta edición añade contratos de partició"
        "n, marcos locales y reversibilidad; una "
        "definición general de observables; propo"
        "siciones de conservación e interferencia"
        "; y un protocolo de verificación. Son es"
        "pecificaciones propuestas, no afirmacion"
        "es sobre código implementado. El nombre "
        "Trinity-QCD designa una línea de investi"
        "gación. «Neuronal» se reserva aquí para "
        "la hipótesis de módulos acoplados con pa"
        "rámetros aprendibles; el modelo inicial "
        "es un paseo cuántico variacional.\n\n### D"
        "1. Geometría recursiva de Trinity"
    ),
    1,
)


def figure(name, caption):
    return f"\n\n![{caption}](figuras/{name}.png)\n\n"


md = md.replace(
    "## 1. Problema y motivación",
    (
        "La secuencia operacional de la Figura 1 "
        "distingue la ejecución coherente de la a"
        "ctualización clásica entre ejecuciones. "
        "Las concentraciones son salidas observab"
        "les de la dinámica; el modelo inicial no"
        " las lee para decidir cada salto.\n"
    )
    + figure(
        "01_arquitectura",
        (
            "Figura 1. Arquitectura y contratos de Trinity-QCD."
            " Las flechas de aprendizaje representan nuevas eje"
            "cuciones con parámetros actualizados; no una lectu"
            "ra intermedia de amplitudes. Fuente: elaboración c"
            "onceptual de esta edición."
        ),
    )
    + "## 1. Problema y motivación",
    1,
)
md = md.replace(
    "### D3. Estado de información y parámetros",
    (
        "La Figura 2 separa dirección, punto de s"
        "uperficie, referencia de destino y opera"
        "ción. Una dirección se define en el marc"
        "o de la esfera de origen; la referencia "
        "de llegada pertenece al marco del destin"
        "o.\n"
    )
    + figure(
        "02_referencia_direccional",
        (
            "Figura 2. Referencia entre regiones de dos módulos"
            " esféricos. Esquema local abstracto, sin escala y "
            "sin fijar la geometría real de Trinity. La bidirec"
            "cionalidad corresponde al contrato reversible prop"
            "uesto. Fuente: elaboración de esta edición."
        ),
    )
    + "### D3. Estado de información y parámetros",
    1,
)
md = md.replace(
    "### 3.3. Evolución y propagación",
    (
        "La Figura 3 permite comparar las tres ca"
        "ntidades con un ejemplo numérico normali"
        "zado. Para A, una ocupación de 0.40 y un"
        "a probabilidad condicional de 0.90 produ"
        "cen una masa conjunta de 0.36 en la regi"
        "ón 0. El valor 0.90 no significa que el "
        "90 % de la probabilidad total esté en A."
        "\n"
    )
    + figure(
        "03_ocupacion_concentracion",
        (
            "Figura 3. Ocupación, masa conjunta y concentración"
            " condicional. Ejemplo sintético: P(i,0/1) = (0.36/"
            "0.04), (0.15/0.15), (0.05/0.15), (0.02/0.08). Son "
            "valores ilustrativos, no mediciones ni resultados "
            "de entrenamiento. Fuente: cálculo normalizado de e"
            "sta edición."
        ),
    )
    + r"""### 3.3. Evolución y propagación""",
    1,
)

formal = (
    "\n### 3.5. Contrato finito de una instanc"
    "ia ejecutable\n\n**Definición 1. Instancia"
    " Trinity-QCD.** Una instancia finita que"
    "da especificada por la geometría y sus m"
    "arcos, una partición direccional, un cat"
    "álogo de puertos, un espacio de Hilbert,"
    " una preparación, una familia de operado"
    "res y una medición de salida:\n\n\\[\n\\mathc"
    "al Q=(\\mathcal S,\\{Q_i\\},\\mathcal P,\\mat"
    "hcal A,\n\\mathcal H,E,\\{U_t(\\boldsymbol\\t"
    "heta,x)\\}_{t=0}^{T-1},\\{\\Pi_y\\}).\n\\]\n\nLa"
    " geometría se importa de una versión ide"
    "ntificada de Trinity. El catálogo \\(\\mat"
    "hcal A\\) debe conservar el tipo de enlac"
    "e —vecindad, intersección o jerarquía— y"
    " la justificación de cada transición. Pa"
    "ra evitar la sobrecarga de la letra \\(G\\"
    "), en este contrato la conectividad se c"
    "onserva dentro de \\(\\mathcal A\\); \\(G_{i"
    "j,u}\\) sigue designando una operación, m"
    "ientras el subíndice de \\(S_G\\) alude a "
    "la conectividad.\n\n**Partición.** Para ca"
    "da esfera, las regiones discretas deben "
    "cubrir la superficie sin asignaciones am"
    "biguas:\n\n\\[\n\\bigcup_{k=1}^{K_i}\\Omega_{i"
    ",k}=S^2,\\qquad\n\\Omega_{i,k}\\cap\\Omega_{i"
    ",l}=\\varnothing\\quad(k\\ne l).\n\\]\n\nLas fr"
    "onteras compartidas se asignan mediante "
    "una regla determinista. La continuidad g"
    "eométrica no implica convergencia automá"
    "tica del modelo discreto: aumentar \\(K_i"
    "\\) requiere definir una familia de opera"
    "dores compatible y estudiar su límite.\n\n"
    "**Puertos.** Sea \\(\\mathcal V=\\{(i,k,c)\\"
    "}\\) el conjunto de configuraciones válid"
    "as, con control de dimensión fija \\(q\\)."
    " La referencia operacional discreta debe"
    " determinar una aplicación total y biyec"
    "tiva\n\n\\[\ns:\\mathcal V\\longrightarrow\\mat"
    "hcal V,\\qquad\nS_G=\\sum_{v\\in\\mathcal V}|"
    "s(v)\\rangle\\langle v|\\otimes I_D.\n\\]\n\nLa"
    " referencia geométrica puede ser parcial"
    "; el desplazamiento unitario debe estar "
    "definido en toda la base utilizada. Los "
    "puertos sin salida requieren una operaci"
    "ón de espera, reflexión o ampliación de "
    "espacio explícitamente admitida. No se c"
    "ompletan con enlaces geométricos inventa"
    "dos. Si el contrato impide completar la "
    "biyección, debe reformularse el modelo o"
    " usarse una dinámica abierta declarada.\n"
    "\nDos configuraciones distintas no pueden"
    " enviarse al mismo estado completo de sa"
    "lida. Pueden llegar a la misma esfera si"
    " conservan regiones o puertos ortogonale"
    "s; la recombinación posterior debe mezcl"
    "ar esos grados de libertad mediante una "
    "unitaria. La Figura 4 desarrolla precisa"
    "mente esta distinción.\n\n**Moneda local.*"
    "* Una familia válida y comprobable es\n\n\\"
    "[\nC_t=\\sum_{i,k}|i,k\\rangle\\langle i,k|\\"
    "otimes C_{ik,t},\n\\qquad C_{ik,t}^{\\dagge"
    "r}C_{ik,t}=I_{C\\otimes D}.\n\\]\n\nEn este c"
    "aso la moneda actúa sobre control y dato"
    "s sin cambiar el índice de región; el de"
    "splazamiento cambia después la configura"
    "ción. Si se desea mezclar regiones dentr"
    "o de una esfera, se define un bloque uni"
    "tario mayor con ese soporte. Esta elecci"
    "ón operacional es una restricción del pr"
    "ototipo, no una consecuencia de la forma"
    " esférica.\n\n**Proposición 1. Conservació"
    "n y reversibilidad.** Si \\(s\\) es biyect"
    "iva y cada bloque \\(C_{ik,t}\\) es unitar"
    "io, entonces \\(U_t=S_GC_t\\) es unitario "
    "y preserva la norma y los productos inte"
    "rnos.\n\n**Demostración.** La biyección pe"
    "rmuta una base ortonormal, por lo que \\("
    "S_G^{\\dagger}S_G=I\\). Los bloques de \\(C"
    "_t\\) actúan en subespacios ortogonales y"
    " satisfacen \\(C_t^{\\dagger}C_t=I\\). Por "
    "tanto,\n\n\\[\nU_t^{\\dagger}U_t=C_t^{\\dagger"
    "}S_G^{\\dagger}S_GC_t=I.\n\\]\n\nEl resultado"
    " establece una condición suficiente; no "
    "certifica que los enlaces de una instanc"
    "ia concreta de Trinity satisfagan el con"
    "trato. Esa certificación corresponde a E"
    "0–E1.\n\n### 3.6. Observables, estados mix"
    "tos y tamaño de representación\n\nPara un "
    "estado puro o mixto, la concentración co"
    "njunta se expresa con un proyector:\n\n\\[\n"
    "M_{ik}=|i,k\\rangle\\langle i,k|\\otimes I_"
    "C\\otimes I_D,\n\\qquad P_t(i,k)=\\operatorn"
    "ame{Tr}(\\rho_tM_{ik}).\n\\]\n\nEn el caso pu"
    "ro, \\(\\rho_t=|\\Psi_t\\rangle\\langle\\Psi_t"
    "|\\), se recupera la suma de módulos cuad"
    "rados del §3.2. Como \\(M_{ik}\\) son posi"
    "tivos y suman la identidad, las probabil"
    "idades son no negativas y normalizadas. "
    "La distribución condicional \\(P_t(k\\mid "
    "i)\\) solo se define cuando \\(P_t(i)>0\\)."
    " Un módulo desocupado no recibe una conc"
    "entración local ficticia de cero o unifo"
    "rme.\n\nSi \\(d_D=\\dim\\mathcal H_D\\), la di"
    "mensión lógica del modelo discreto es\n\n\\"
    "[\nD_{\\mathrm{log}}=q\\,d_D\\sum_i K_i,\\qqu"
    "ad\nn_{\\mathrm{rep}}=\\lceil\\log_2 D_{\\mat"
    "hrm{log}}\\rceil.\n\\]\n\nEstos cúbits expres"
    "an capacidad de representación, no el co"
    "ste de compilar operaciones. Si \\(D_{\\ma"
    "thrm{log}}\\) no es potencia de dos, la e"
    "xtensión a los estados de relleno debe s"
    "er unitaria y no introducir población de"
    "sde el subespacio válido. Los costes de "
    "datos, auxiliares, conectividad y síntes"
    "is de puertas se registran aparte. Para "
    "E1, \\(N=4\\), \\(K_i=2\\), \\(q=2\\) y \\(d_D="
    "1\\) dan 16 amplitudes y cuatro cúbits de"
    " representación.\n\n"
)
md = md.replace(
    "## 4. Correspondencia con la esfera de Bloch y el punto «0.33»",
    formal + "## 4. Correspondencia con la esfera de Bloch y el punto «0.33»",
    1,
)
md = md.replace(
    "## 5. Ejemplo mínimo: dos caminos que llegan al mismo destino",
    (
        "La Figura 6 descompone esta relación en "
        "dos vistas. El panel A destaca la latitu"
        "d fijada por la probabilidad. El panel B"
        " muestra ese mismo círculo visto desde e"
        "l eje z: recorrerlo cambia la fase relat"
        "iva. Los dos puntos señalados representa"
        "n fases 0 y π; ambos conservan P(1) = 0."
        "33, aunque corresponden a estados distin"
        "tos.\n"
    )
    + figure(
        "06_bloch_latitud",
        (
            "Figura 6. Probabilidad y fase en la esfera de Bloc"
            "h de un solo cúbit. A: P(1) = 0.33 fija la latitud"
            " z = 0.34 y θ ≈ 1.224 rad; O marca el origen. B: v"
            "ista superior del mismo círculo, ampliado para lee"
            "r la fase. El punto lleno corresponde a φ = 0 y el"
            " hueco a φ = π en ambas vistas. Sus estados difier"
            "en en el signo relativo entre las amplitudes y man"
            "tienen P(1) = 0.33. Esta figura representa un cúbi"
            "t, no el estado de toda la red Trinity. Fuente: pa"
            "rametrización analítica de un cúbit."
        ),
    )
    + "## 5. Ejemplo mínimo: dos caminos que llegan al mismo destino",
    1,
)
md = md.replace(
    "Supongamos dos rutas geométricamente admitidas:",
    (
        "La Figura 4 expone el mecanismo de recom"
        "binación. Los símbolos B y C representan"
        " modos ortogonales de entrada al recombi"
        "nador; D y E representan modos ortogonal"
        "es de salida. La geometría que los reali"
        "ce queda pendiente de E0. En particular,"
        " E es un puerto complementario y no exig"
        "e añadir una quinta esfera al prototipo "
        "de cuatro esferas.\n"
    )
    + figure(
        "04_interferometro",
        (
            "Figura 4. Dos rutas coherentes y dos puertos de sa"
            "lida. H es un recombinador de Hadamard entre modos"
            ", no una fusión irreversible de B y C. Las conexio"
            "nes son un esquema de mecanismo, condicionado al c"
            "ontrato geométrico. Fuente: ejemplo analítico del "
            "§5."
        ),
    )
    + """Supongamos dos rutas geométricamente admitidas:""",
    1,
)

coherence = (
    "\n### 5.1. Proposición de interferencia y"
    " control de caminos\n\n**Proposición 2. Re"
    "distribución por fase.** Para el estado "
    "y el recombinador del §5, la norma de sa"
    "lida es uno y la variación de \\(\\varphi\\"
    ") redistribuye probabilidad entre D y E "
    "sin modificar los módulos de entrada.\n\n*"
    "*Demostración.** El recombinador tiene c"
    "olumnas ortonormales. Al tomar el módulo"
    " cuadrado de \\((1\\pm e^{i\\varphi})/2\\), "
    "se obtiene \\((1\\pm\\cos\\varphi)/2\\). De a"
    "hí resultan \\(P(D)+P(E)=1\\) y las expres"
    "iones de la Figura 5A. La diferencia pro"
    "cede del término cruzado, no de un incre"
    "mento de la probabilidad total.\n\nPara mo"
    "delar información de camino, se introduc"
    "en marcadores normalizados \\(|h_B\\rangle"
    "\\) y \\(|h_C\\rangle\\):\n\n\\[\n|\\Psi\\rangle=\\"
    "frac{|B\\rangle|h_B\\rangle+\ne^{i\\varphi}|"
    "C\\rangle|h_C\\rangle}{\\sqrt2},\n\\qquad \\et"
    "a=\\langle h_B|h_C\\rangle.\n\\]\n\nDespués de"
    " recombinar y sin resolver el marcador, "
    "las probabilidades marginales son\n\n\\[\nP("
    "D)=\\frac{1+\\operatorname{Re}(e^{i\\varphi"
    "}\\eta)}2,\n\\qquad P(E)=1-P(D).\n\\]\n\nSi los"
    " marcadores son idénticos, \\(\\eta=1\\) y "
    "reaparecen las franjas completas. Si son"
    " ortogonales, \\(\\eta=0\\), ambas probabil"
    "idades valen \\(1/2\\) para cualquier fase"
    ". La pérdida de interferencia marginal o"
    "curre aunque nadie lea el marcador: bast"
    "a con que la información permanezca en u"
    "n subsistema distinguible. Una lectura c"
    "ondicionada o un borrado cuántico consti"
    "tuye un protocolo diferente.\n\nEn el caso"
    " balanceado, la visibilidad de las franj"
    "as es \\(V=|\\eta|\\). La Figura 5B fija \\("
    "\\eta\\) real y no negativo para mostrar t"
    "res grados de distinción de camino. Con "
    "\\(\\eta\\) complejo se desplaza además la "
    "fase de la franja. Este cálculo ilustra "
    "el mecanismo general; no determina por s"
    "í mismo el ruido de un dispositivo Trini"
    "ty.\n\n"
)
md = md.replace(
    "## 6. Arquitectura propuesta",
    coherence
    + figure(
        "05_interferencia_visibilidad",
        (
            "Figura 5. Predicciones analíticas de la interferen"
            "cia. A: salidas complementarias cos²(φ/2) y sin²(φ"
            "/2). B: P(D) = [1 + η cos(φ)]/2 para η = 1, 0.5 y "
            "0. Curvas calculadas en 401 fases entre 0 y 2π; no"
            " son datos experimentales. Fuente: ecuaciones del "
            "§5.1."
        ),
    )
    + "## 6. Arquitectura propuesta",
    1,
)
md = md.replace(
    "### 6.6. Capa de observación y visualización",
    (
        "Para una puerta \\(R(\\theta)=e^{-i\\theta "
        "P/2}\\) con \\(P^2=I\\), un parámetro que a"
        "parece en esa puerta y un observable fij"
        "o, la regla de desplazamiento admite\n\n\\["
        "\n\\partial_\\theta f(\\theta)=\\frac{f(\\thet"
        "a+\\pi/2)-f(\\theta-\\pi/2)}2.\n\\]\n\nSe aplic"
        "a primero a probabilidades o valores esp"
        "erados y después se usa la regla de la c"
        "adena para la pérdida [4]. Si un parámet"
        "ro se comparte entre varias puertas, se "
        "suman sus contribuciones. La identidad n"
        "o se traslada automáticamente a cualquie"
        "r parametrización ni a una pérdida logar"
        "ítmica completa. El término \\(\\varepsilo"
        "n>0\\) estabiliza el logaritmo; su valor "
        "y su efecto se documentan.\n\n### 6.6. Cap"
        "a de observación y visualización"
    ),
    1,
)
md = md.replace(
    "## 8. Programa experimental por etapas",
    (
        "La familia de operadores propuesta se re"
        "laciona con los paseos cuánticos de [1, "
        "2, 6]; el aprendizaje de monedas dependi"
        "entes de características tiene precedent"
        "es en [3]. La revisión [5] motiva evalua"
        "r gradientes y entrenabilidad. Estas con"
        "exiones delimitan el antecedente técnico"
        " y no establecen originalidad de Trinity"
        ".\n\n## 8. Programa experimental por etapa"
        "s"
    ),
    1,
)
md = md.replace(
    "### E0 — Inventario y contratos de la geometría",
    (
        "El orden de la Figura 7 expresa dependen"
        "cias de evidencia. Ninguna etapa se cons"
        "idera completada por su inclusión en est"
        "e documento. Si falla un contrato físico"
        " o geométrico, se revisa antes de interp"
        "retar un resultado de aprendizaje.\n"
    )
    + figure(
        "07_programa_experimental",
        (
            "Figura 7. Secuencia de validación E0–E6. Es un pro"
            "grama de trabajo, sin fechas ni resultados atribui"
            "dos. La decisión final depende de consistencia, ge"
            "neralización, controles y coste completo. Fuente: "
            "programa experimental de la propuesta."
        ),
    )
    + "### E0 — Inventario y contratos de la geometría",
    1,
)

protocol = (
    "\n### 8.1. Protocolo mínimo de verificaci"
    "ón y trazabilidad\n\nAntes de ejecutar E1 "
    "se congelan la versión de geometría, la "
    "tabla de puertos, la base ordenada, la c"
    "odificación de entrada, los operadores y"
    " la medición. Cada artefacto debe inclui"
    "r una huella o identificador de versión."
    " La construcción algebraica del §3.5 se "
    "verifica además numéricamente; una compr"
    "obación de norma sobre un único estado n"
    "o reemplaza la comprobación de unitaried"
    "ad del operador completo.\n\nSe proponen l"
    "as siguientes condiciones iniciales para"
    " matrices pequeñas en doble precisión. S"
    "on umbrales de ingeniería revisables y n"
    "o tolerancias de hardware ni garantías d"
    "e escalamiento:\n\n| Control | Magnitud | "
    "Criterio inicial propuesto |\n|---|---|--"
    "-|\n| Unitariedad | Norma espectral de U†"
    "U − I | ≤ 10⁻¹⁰ por operador pequeño |\n|"
    " Norma del estado | Diferencia absoluta "
    "respecto a 1 | ≤ 10⁻¹⁰ por paso registra"
    "do |\n| Probabilidad total | Diferencia a"
    "bsoluta respecto a 1 | ≤ 10⁻¹⁰; valores "
    "negativos solo por redondeo documentado "
    "|\n| Reversibilidad | Imagen de la tabla "
    "de puertos | Biyectiva; ningún destino d"
    "uplicado |\n| Interferencia ideal | Error"
    " absoluto frente a la fórmula | ≤ 10⁻¹⁰ "
    "en el simulador exacto pequeño |\n| Resul"
    "tado con shots | Conteos sobre ejecucion"
    "es independientes | Intervalos de incert"
    "idumbre y número de shots explícitos |\n\n"
    "Para el ejemplo de interferencia se eval"
    "úan al menos las fases \\(0,\\pi/2,\\pi\\), "
    "el caso sin marcador y el caso de marcad"
    "ores ortogonales. En simulación, debe co"
    "mpararse la marginal después de trazar e"
    "l registro de camino, no eliminarlo info"
    "rmalmente del vector de estado. Los gráf"
    "icos de la presente edición reproducen l"
    "as fórmulas, sin sustituir la futura ver"
    "ificación del motor.\n\nEn E4 se fijan de "
    "antemano tarea, partición de datos, pres"
    "upuesto de optimización y semillas. Como"
    " punto de partida se propone usar al men"
    "os cinco semillas, publicar resultados p"
    "or semilla e informar incertidumbre entr"
    "e repeticiones; un conjunto de cinco no "
    "garantiza potencia estadística suficient"
    "e. La selección de hiperparámetros usa v"
    "alidación; la prueba se reserva para la "
    "evaluación final. Deben publicarse tambi"
    "én ejecuciones que no converjan.\n\nEn E5 "
    "se conserva el mismo problema, informaci"
    "ón de entrada y criterio de salida. La c"
    "omparación distingue calidad predictiva,"
    " coste de preparación, ejecuciones del c"
    "ircuito, entrenamiento, medición y memor"
    "ia. Se controlan parámetros, profundidad"
    " y recursos, o se explicitan las diferen"
    "cias y se presentan curvas de calidad fr"
    "ente a coste. Una mejora a presupuesto d"
    "esigual no demuestra una ventaja de la g"
    "eometría ni una ventaja cuántica.\n\nEl re"
    "gistro mínimo de resultados debe contene"
    "r: configuración versionada, semillas y "
    "datos; precisión y pérdida por partición"
    "; métricas por semilla; norma y errores "
    "de unitariedad; puertas, profundidad y a"
    "uxiliares si hay compilación; shots y ru"
    "ido si hay muestreo; y tiempos y memoria"
    " con plataforma identificada. No se pres"
    "cribe un rendimiento esperado antes de m"
    "edirlo.\n\n"
)
md = md.replace("## 9. Validaciones obligatorias", protocol + "## 9. Validaciones obligatorias", 1)

appendix = (
    "\n\n## Apéndice A. Guía de lectura de conc"
    "eptos\n\n| Concepto | Qué representa | Cóm"
    "o se verifica o utiliza |\n|---|---|---|\n"
    "| Esfera Trinity | Módulo y marco geomét"
    "rico | Contrato de geometría y enlaces |"
    "\n| Dirección u | Coordenada unitaria en "
    "el marco local | Marco Qᵢ, partición y r"
    "eferencia |\n| Punto νᵢ(u) | Posición en "
    "el espacio geométrico | cᵢ + rᵢQᵢu |\n| R"
    "egión k | Conjunto de direcciones discre"
    "tizado | Cobertura y fronteras determini"
    "stas |\n| Amplitud a | Coeficiente comple"
    "jo del estado | Evolución lineal y norma"
    "lización |\n| Ocupación P(i) | Masa total"
    " de una esfera | Suma sobre regiones y r"
    "egistros |\n| Concentración P(k\\|i) | Dis"
    "tribución local condicionada | Cociente "
    "válido solo si P(i) > 0 |\n| Fase relativ"
    "a | Relación entre amplitudes | Cambia t"
    "érminos de interferencia |\n| Puerto | Gr"
    "ado de libertad de transición | Catálogo"
    " e inversión de la referencia |\n| Aprend"
    "izaje | Ajuste de parámetros de puertas "
    "| Objetivo y generalización medidos |\n\nU"
    "n camino es una contribución en la expan"
    "sión de la evolución. Una concentración "
    "es una probabilidad derivada del estado."
    " Esta distinción evita interpretar el di"
    "bujo de una ruta como una secuencia de d"
    "ecisiones ya observadas.\n\n## Apéndice B."
    " Procedencia y reproducción de esta edic"
    "ión\n\n**Documento base.** Trinity — Propu"
    "esta de una arquitectura neuronal cuánti"
    "ca de concentración direccional, versión"
    " 0.1.0, 24 de octubre de 2026. Se conser"
    "va como fuente independiente. La versión"
    " 0.2.0 mantiene sus hipótesis H1–H5, eta"
    "pas E0–E6, diez decisiones pendientes y "
    "límites L1–L8; añade contratos matemátic"
    "os y apoyos visuales. Las recomendacione"
    "s numéricas del §8.1 son nuevas y se ide"
    "ntifican como propuestas.\n\n**Naturaleza "
    "de las figuras.** Figuras 1, 2, 4 y 7: e"
    "squemas conceptuales. Figura 3: distribu"
    "ción sintética normalizada. Figuras 5 y "
    "6: cálculo analítico a partir de las ecu"
    "aciones. No contienen resultados de entr"
    "enamiento, medidas de hardware ni una ge"
    "ometría Trinity certificada.\n\n**Archivos"
    " reproducibles.** El directorio de esta "
    "edición incluye la fuente Markdown, la f"
    "uente XeLaTeX y el generador build_edito"
    "rial.py. Las siete figuras se entregan e"
    "n SVG, PDF y PNG. El archivo interferenc"
    "ia_analitica.csv conserva las 401 fases "
    "y sus probabilidades. El script verifica"
    " identidades del ejemplo analítico; no i"
    "mplementa ni valida el motor cuántico de"
    " Trinity. Requiere Python con NumPy y Ma"
    "tplotlib; para componer el PDF requiere "
    "XeLaTeX y las fuentes originales instala"
    "das.\n\n**Revisión bibliográfica.** Se ver"
    "ificaron las fichas primarias de [3]–[6]"
    " el 24 de octubre de 2026. Se completaro"
    "n autores y metadatos de [3] y [6], y se"
    " actualizó [5] a la publicación de 2025 "
    "conservando su preprint de 2024. [1] y ["
    "2] se mantienen como referencias heredad"
    "as del documento base; esta edición no r"
    "epresenta una revisión exhaustiva de lit"
    "eratura.\n"
)
md += appendix
md = re.sub(
    r"\n\*\*Clasificación del documento:\*\*[^\n]*\n\*\*No constituye:\*\*[^\n]*\n", "\n", md
)
# Figure order follows argument, not the order in which drawings were generated.
# Bloch is before the interferometer in prose, so renumber in reading order.
md = re.sub(r"Figura ([456])", lambda m: "Figura " + {"4": "5", "5": "6", "6": "4"}[m[1]], md)
# Lowercase references in captions do not need separate numbering; appendix uses plural.
md = md.replace("Figuras 1, 2, 4 y 7", "Figuras 1, 2, 5 y 7").replace(
    "Figuras 5 y 6: cálculo", "Figuras 4 y 6: cálculo"
)
outmd = HERE / "Trinity_QCD_Formalizacion_v0.2.md"
outmd.write_text(md, encoding="utf-8")

# Analytical checks are scoped to the illustrations, not the repository model.
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
assert np.linalg.norm(H.conj().T @ H - np.eye(2), 2) < 1e-12
for p in phi:
    state = H @ np.array([1, np.exp(1j * p)]) / np.sqrt(2)
    assert np.allclose(np.abs(state) ** 2, [np.cos(p / 2) ** 2, np.sin(p / 2) ** 2], atol=1e-12)
assert abs(joint.sum() - 1) < 1e-12
assert np.allclose(joint.sum(axis=1) * cond[:, 0], joint[:, 0])
assert np.allclose(pd + pe, 1)
assert abs(math.sin(math.acos(0.34) / 2) ** 2 - 0.33) < 1e-12
print("Identidades analíticas, normalización ilustrativa y latitud verificadas.")


# Limited Markdown -> XeLaTeX conversion for this edition. Mathematics remains
# actual TeX, tables can span pages, and figures are vector PDFs.
def unbox(s):
    s = s.replace(r"\boldsymbol", r"\symbf")
    while r"\boxed{" in s:
        start = s.index(r"\boxed{")
        pos = start + 7
        depth = 1
        while depth:
            depth += (s[pos] == "{") - (s[pos] == "}")
            pos += 1
        s = s[:start] + s[start + 7 : pos - 1] + s[pos:]
    return s


def inline(s):
    protected = []

    def hold(v):
        protected.append(v)
        return f"ZZTOKEN{len(protected) - 1}ZZ"

    s = re.sub(r"\\\(.*?\\\)", lambda m: hold(m[0].replace(r"\boldsymbol", r"\symbf")), s)
    s = re.sub(r"`([^`]+)`", lambda m: hold(r"\texttt{" + m[1].replace("_", r"\_") + "}"), s)
    s = re.sub(
        r"https?://[^\s]+",
        lambda m: hold(r"\url{" + m[0].rstrip(".,;") + "}" + m[0][len(m[0].rstrip(".,;")) :]),
        s,
    )
    s = s.replace("&", r"\&").replace("%", r"\%").replace("#", r"\#").replace("_", r"\_")
    s = s.replace("→", r"\(\to\)").replace("↔", r"\(\leftrightarrow\)").replace("≤", r"\(\le\)")
    s = s.replace("−", r"\(-\)").replace("†", r"\(\dagger\)").replace("⁻¹⁰", r"\(^{-10}\)")
    # Unicode math tokens in text tables need the mathematical font.
    s = (
        s.replace("Qᵢ", r"\(Q_i\)")
        .replace("cᵢ", r"\(c_i\)")
        .replace("rᵢ", r"\(r_i\)")
        .replace("νᵢ", r"\(\nu_i\)")
    )
    s = s.replace("₀", r"\(_0\)").replace("θ", r"\(\theta\)")
    for char, cmd in [("φ", "varphi"), ("η", "eta"), ("π", "pi")]:
        s = s.replace(char, "\\(" + "\\" + cmd + "\\)")
    s = s.replace(r"\|", "|")
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"\\emph{\1}", s)
    for i, v in enumerate(protected):
        s = s.replace(f"ZZTOKEN{i}ZZ", v)
    return s


preamble = (
    "\\documentclass[11pt,letterpaper,onecolum"
    "n]{article}\n\\usepackage[letterpaper,top="
    "2.3cm,bottom=2.4cm,left=2.6cm,right=2.6c"
    "m,headheight=14pt,headsep=12pt,footskip="
    "18pt]{geometry}\n\\usepackage{fontspec}\n\\u"
    "sepackage[spanish,es-nodecimaldot]{babel"
    "}\n\\usepackage{amssymb}\n\\usepackage{unico"
    "de-math}\n\\usepackage{microtype}\n\\usepack"
    "age{titlesec,needspace}\n\\usepackage{book"
    "tabs,longtable,array}\n\\usepackage{enumit"
    "em,fancyhdr,graphicx,caption}\n\\usepackag"
    "e{placeins}\n\\usepackage{float}\n\\usepacka"
    "ge[hidelinks,unicode]{hyperref}\n\\usepack"
    "age{xurl}\n\\usepackage{bookmark}\n\\setmain"
    "font{Michelangelus-Regular.ttf}[Path=C:/"
    "Users/unesp/AppData/Local/Microsoft/Wind"
    "ows/Fonts/,BoldFont=Michelangelus-Bold.t"
    "tf,ItalicFont=Michelangelus-Italic.ttf,B"
    "oldItalicFont=Michelangelus-BoldItalic.t"
    "tf,Scale=1.0]\n\\setsansfont{TeX Gyre Hero"
    "s}\n\\setmonofont{Latin Modern Mono}\n\\setm"
    "athfont{TeX Gyre Termes Math}\n\\hypersetu"
    "p{pdftitle={Trinity-QCD: dinámica cuánti"
    "ca de concentración direccional},pdfsubj"
    "ect={Formalización de investigación, ver"
    "sión 0.2.0},pdfkeywords={Trinity, concen"
    "tración direccional, paseo cuántico, pro"
    "puesta}}\n\\makeatletter\n\\renewcommand\\nor"
    "malsize{\\@setfontsize\\normalsize{11}{14}"
    "\\abovedisplayskip=9pt\\belowdisplayskip=9"
    "pt\\abovedisplayshortskip=9pt\\belowdispla"
    "yshortskip=9pt}\n\\makeatother\n\\AtBeginDoc"
    "ument{\\normalsize}\n\\setlength{\\parindent"
    "}{0.5cm}\n\\setlength{\\parskip}{0pt}\n\\setl"
    "ength{\\emergencystretch}{1.5em}\n\\raggedb"
    "ottom\n\\clubpenalty=10000\\widowpenalty=10"
    "000\\displaywidowpenalty=10000\n\\titleform"
    "at{\\section}{\\fontsize{17}{21}\\selectfon"
    "t\\bfseries}{}{0pt}{}\n\\titleformat{\\subse"
    "ction}{\\fontsize{13}{17}\\selectfont\\bfse"
    "ries}{}{0pt}{}\n\\titleformat{\\subsubsecti"
    "on}{\\fontsize{11}{14}\\selectfont\\bfserie"
    "s\\itshape}{}{0pt}{}\n\\titlespacing*{\\sect"
    "ion}{0pt}{24pt}{9pt}\n\\titlespacing*{\\sub"
    "section}{0pt}{18pt}{6pt}\n\\titlespacing*{"
    "\\subsubsection}{0pt}{12pt}{3pt}\n\\setlist"
    "{topsep=9pt,itemsep=3pt,parsep=0pt,parto"
    "psep=0pt,leftmargin=0.6cm}\n\\setlength{\\t"
    "extfloatsep}{12pt}\\setlength{\\intextsep}"
    "{12pt}\\setlength{\\floatsep}{12pt}\n\\setle"
    "ngth{\\tabcolsep}{6pt}\\setlength{\\heavyru"
    "lewidth}{0.6pt}\\setlength{\\lightrulewidt"
    "h}{0.4pt}\n\\setlength{\\LTpre}{12pt}\\setle"
    "ngth{\\LTpost}{12pt}\n\\DeclareCaptionFont{"
    "editorial}{\\fontsize{9.5}{12}\\selectfont"
    "}\n\\captionsetup{font=editorial,labelfont"
    "=bf,skip=6pt,justification=justified,sin"
    "glelinecheck=false}\n\\pagestyle{fancy}\\fa"
    "ncyhf{}\n\\fancyhead[L]{\\sffamily\\fontsize"
    "{8.5}{11}\\selectfont Trinity-QCD}\n\\fancy"
    "head[R]{\\sffamily\\fontsize{8.5}{11}\\sele"
    "ctfont Propuesta de investigación · v0.2"
    ".0}\n\\fancyfoot[R]{\\sffamily\\fontsize{8.5"
    "}{11}\\selectfont\\thepage}\n\\renewcommand{"
    "\\headrulewidth}{0.4pt}\\renewcommand{\\foo"
    "trulewidth}{0pt}\n\\urlstyle{same}\n\\addto\\"
    "captionsspanish{\\renewcommand{\\tablename"
    "}{Tabla}}\n\\begin{document}\n\\begin{titlep"
    "age}\\thispagestyle{empty}\\raggedright\n{\\"
    "sffamily\\fontsize{9.5}{12}\\selectfont PR"
    "OPUESTA DE INVESTIGACIÓN}\\par\n\\vspace{12"
    "pt}\\hrule height .5pt\\vspace{48pt}\n{\\fon"
    "tsize{38}{42}\\selectfont\\bfseries Trinit"
    "y-QCD\\par}\n\\vspace{12pt}\n{\\fontsize{32}{"
    "36}\\selectfont\\bfseries Dinámica cuántic"
    "a\\linebreak de concentración\\linebreak d"
    "ireccional\\par}\n\\vspace{12pt}\n{\\fontsize"
    "{15}{19}\\selectfont\\itshape Formalizació"
    "n de una arquitectura de aprendizaje sob"
    "re geometría esférica recursiva\\par}\n\\vs"
    "pace{30pt}\n{\\sffamily\\fontsize{9.5}{12}\\"
    "selectfont Investigador del área\\par}\n\\v"
    "space{3pt}\n{\\sffamily\\fontsize{10.5}{14}"
    "\\selectfont Paolo Giovanni Ceretti Gómez"
    "\\par}\n\\vfill\n\\vspace{24pt}\n{\\sffamily\\fo"
    "ntsize{9}{12}\\selectfont 24 de octubre d"
    "e 2026\\par}\n\\vspace{3pt}\n{\\sffamily\\font"
    "size{9}{12}\\selectfont Hipótesis y espec"
    "ificación propuesta · En investigación\\p"
    "ar}\n\\end{titlepage}\n\\pagenumbering{roman"
    "}\\thispagestyle{empty}\n\\tableofcontents\n"
    "\\clearpage\\pagenumbering{arabic}\n"
)

lines = md.splitlines()
chunks = []
i = 0
tablecount = 0
bibliography = False
# Skip cover metadata: the principle rector starts the reading text.
while i < len(lines) and not lines[i].startswith("> **Principio rector."):
    i += 1
while i < len(lines):
    line = lines[i].strip()
    if not line or line == "---":
        i += 1
        continue
    if line == r"\[":
        end = i + 1
        while end < len(lines) and lines[end].strip() != r"\]":
            end += 1
        eq = unbox("\n".join(lines[i + 1 : end]))
        chunks.append("\\[\n" + eq + "\n\\]\n")
        i = end + 1
        continue
    if line.startswith("!["):
        m = re.match(r"!\[(.*?)\]\((.*?)\)", line)
        cap, path = m.groups()
        path = path.removesuffix(".png") + ".pdf"
        cap = re.sub(r"^Figura \d+\.\s*", "", cap)
        # Let LaTeX count in reading order.
        placement = "[H]" if "06_bloch_latitud" in path else "[!htbp]"
        chunks.append(
            r"\begin{figure}"
            + placement
            + r"\centering"
            + "\n"
            + r"\includegraphics[width=\linewidth]{"
            + path
            + "}\n"
            + r"\caption{"
            + inline(cap)
            + "}\n"
            + r"\end{figure}"
            + "\n"
        )
        i += 1
        continue
    if line.startswith("#"):
        level = len(line) - len(line.lstrip("#"))
        title = line[level:].strip()
        cmd = {2: "section", 3: "subsection", 4: "subsubsection"}.get(level, "section")
        bibliography = title.startswith("14. Bibliografía")
        if level == 2:
            chunks.append(r"\FloatBarrier" + "\n")
        if title.startswith("Apéndice "):
            chunks.append(r"\clearpage" + "\n")
        reserve = "14" if title.startswith("11. Decisiones") else ("7" if level == 2 else "5")
        chunks.append(
            r"\Needspace{"
            + reserve
            + r"\baselineskip}"
            + "\n"
            + "\\"
            + cmd
            + "*{"
            + inline(title)
            + "}\n"
        )
        if level == 2:
            chunks.append(r"\addcontentsline{toc}{section}{" + inline(title) + "}\n")
        i += 1
        continue
    if line.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            raw = lines[i].strip().replace(r"\|", "PIPEESC")
            cells = [x.strip().replace("PIPEESC", "|") for x in raw.strip("|").split("|")]
            if not all(re.fullmatch(r"[:\- ]+", x) for x in cells):
                rows.append(cells)
            i += 1
        n = len(rows[0])
        tablecount += 1
        widths = [0.14, 0.36, 0.50] if n == 3 else [1 / n] * n
        col = "".join(
            r">{\raggedright\arraybackslash}p{"
            + f"{w:.3f}\\dimexpr\\linewidth-{2 * n * 6}pt\\relax"
            + "}"
            for w in widths
        )
        head = " & ".join(r"\textbf{" + inline(c) + "}" for c in rows[0]) + r" \\ \midrule"
        title = {
            1: "Hipótesis separables y condiciones de contraste.",
            2: "Verificaciones mínimas del prototipo; umbrales propuestos.",
            3: "Decisiones de diseño pendientes.",
            4: "Conceptos y criterios de interpretación.",
        }.get(tablecount, "")
        chunks.append(
            r"\begingroup\fontsize{10}{12.5}\selectfont"
            + "\n"
            + r"\renewcommand{\arraystretch}{1}\setlength{\extrarowheight}{6pt}"
            + "\n"
            + r"\begin{longtable}{"
            + col
            + "}\n"
            + r"\caption{"
            + inline(title)
            + r"}\\"
            + "\n"
            + r"\toprule "
            + head
            + "\n"
            + r"\endfirsthead"
            + "\n"
            + r"\caption[]{"
            + inline(title)
            + r" (continuación).}\\"
            + "\n"
            + r"\toprule "
            + head
            + "\n"
            + r"\endhead"
            + "\n"
            + r"\bottomrule\endfoot"
            + "\n"
        )
        for row in rows[1:]:
            chunks.append(" & ".join(inline(c) for c in row) + r" \\" + "\n")
        chunks.append(r"\end{longtable}\endgroup" + "\n")
        continue
    if re.match(r"^(- |\d+\. )", line):
        numbered = bool(re.match(r"^\d+\. ", line))
        env = "enumerate" if numbered else "itemize"
        if bibliography:
            chunks.append(r"\begingroup\fontsize{10.5}{13.5}\selectfont" + "\n")
        chunks.append("\\begin{" + env + "}\n")
        while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i].strip()):
            item = re.sub(r"^(- |\d+\. )", "", lines[i].strip())
            item = item.replace("[ ] ", r"\(\square\) ")
            chunks.append(r"\item " + inline(item) + "\n")
            i += 1
        chunks.append("\\end{" + env + "}\n")
        if bibliography:
            chunks.append(r"\endgroup" + "\n")
        continue
    if line.startswith(">"):
        paragraph = line.lstrip("> ").strip()
        # These blocks contain authorial definitions, not external quotations.
        chunks.append(
            r"\par\addvspace{12pt}\noindent " + inline(paragraph) + r"\par\addvspace{12pt}" + "\n"
        )
        i += 1
        continue
    paragraph = [line]
    i += 1
    while (
        i < len(lines)
        and lines[i].strip()
        and not lines[i].startswith(("#", "|", "!", ">", "- ", r"\["))
        and not re.match(r"^\d+\. ", lines[i])
        and lines[i].strip() != "---"
    ):
        paragraph.append(lines[i].strip())
        i += 1
    s = " ".join(paragraph)
    next_nonempty = next((line.strip() for line in lines[i:] if line.strip()), "")
    if next_nonempty == r"\[":
        chunks.append(r"\Needspace{5\baselineskip}" + "\n")
    if s.startswith("**Definición ") or s.startswith("**Proposición "):
        chunks.append(
            r"\par\addvspace{12pt}\noindent " + inline(s) + r"\par\addvspace{12pt}" + "\n"
        )
    else:
        chunks.append(inline(s) + "\n\n")

tex = HERE / "Trinity_QCD_Formalizacion_v0.2.tex"
tex.write_text(preamble + "\n".join(chunks) + r"\end{document}", encoding="utf-8")
print("Fuentes Markdown y XeLaTeX generadas.")
