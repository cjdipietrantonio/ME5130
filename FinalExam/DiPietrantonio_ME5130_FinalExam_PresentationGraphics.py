"""
Christian DiPietrantonio
ME5130: Advanced Heat and Mass Transfer
Final Exam, Problem 2: presentation graphics

This script draws the four pictures in the presentation that are drawings,
not results:

    1. the title-slide graphic: the eight 2d velocity profiles, drawn the way
       a boundary layer is usually sketched, with the flat plate highlighted
    2. a sketch of the 2d wedge flow
    3. a sketch of the 2e heated flat plate
    4. a sketch of the 2f porous flat plate, with blowing through the wall

Every result figure comes from DiPietrantonio_ME5130_FinalExam.py. This script
imports that file, which must be in the same folder, for the Falkner-Skan
solver (the title graphic shows the real 2d solutions) and for the plot
colors, so the drawings match the result figures. Importing it does not run
its main(), so it prints nothing and saves none of its figures.

Running the script saves the four pictures as 300 dpi PNG files with
transparent backgrounds.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, FancyArrowPatch, Polygon

# From the main script: the 2d solver and data, BSL's digitized curve, and the plot colors.
# Importing it also applies its font settings (DejaVu Sans), so the text matches the result figures.
from DiPietrantonio_ME5130_FinalExam import (solve_falkner_skan, M_VALUES, FPP0_APPROX,
                                             BSL_ETA, BSL_PI, COLORS, INK, INK2)

GRAY = "#c9ced6"         # fill color of the walls in the sketches


# =============================================================================
# Title-slide graphic
# =============================================================================

def plot_title_graphic(sols, filename):
    """
    Title-slide graphic: the eight 2d velocity profiles drawn the way a boundary layer is usually sketched
    (u/U across, eta up from the wall), with the flat plate (Blasius, m = 0) in orange with velocity arrows.
    White lines on a transparent background, for a dark slide.
    """
    fig = plt.figure(figsize=(4.4, 5.4))
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])                       # drawing area fills almost the whole picture
    for sol in sols:                                                  # all eight profiles, faint
        ax.plot(sol["dF"], sol["eta"], color="white", alpha=0.32, linewidth=1.8, solid_capstyle="round")
    flat = sols[M_VALUES.index(0.0)]                                  # the flat plate (m = 0), drawn on top
    ax.plot(flat["dF"], flat["eta"], color=COLORS[1], linewidth=3.2, solid_capstyle="round")
    for e in (0.6, 1.2, 1.8, 2.4, 3.2, 4.2, 5.4, 6.8):               # velocity arrows of the Blasius profile
        u = np.interp(e, flat["eta"], flat["dF"])                     # u/U at this height
        ax.annotate("", xy=(u - 0.012, e), xytext=(0.0, e),
                    arrowprops=dict(arrowstyle="-|>", color=COLORS[1], lw=1.4, alpha=0.75,
                                    shrinkA=0, shrinkB=0, mutation_scale=11))
    ax.plot([0, 0], [0, 7.6], color="white", linewidth=1.2, alpha=0.5)                             # eta axis
    ax.plot([-0.06, 1.12], [0, 0], color="white", linewidth=3, alpha=0.9, solid_capstyle="butt")   # the wall
    for x0 in np.arange(-0.04, 1.12, 0.07):                           # wall hatching
        ax.plot([x0, x0 - 0.05], [0, -0.32], color="white", linewidth=1.0, alpha=0.45)
    ax.set_xlim(-0.08, 1.14)
    ax.set_ylim(-0.4, 7.8)
    ax.axis("off")                                                    # a drawing: no axes, ticks or frame
    fig.savefig(filename, dpi=300, transparent=True)
    plt.close()


# =============================================================================
# Sketches of the three problems
# =============================================================================

def arrow(ax, p0, p1, color=INK, lw=1.6, size=12):
    """Draw a straight arrow from point p0 to point p1."""
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=size, color=color, lw=lw,
                                 shrinkA=0, shrinkB=0))


def new_sketch():
    """Start a 3.5 in x 1.75 in sketch, with the drawing area filling the whole picture."""
    fig = plt.figure(figsize=(3.5, 1.75))
    ax = fig.add_axes([0, 0, 1, 1])
    return fig, ax


def save_sketch(fig, ax, xlim, ylim, filename):
    """Set the drawing area (same scale in x and y, no axes) and save it with a transparent background."""
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(filename, dpi=300, transparent=True)
    plt.close()


def sketch_wedge(filename):
    """2d: the oncoming stream, the wedge with U = C x^m, and the boundary layer growing along its top surface."""
    fig, ax = new_sketch()
    th, L = np.radians(17.0), 2.7                                     # half-angle of the sketch and wedge length
    ax.add_patch(Polygon([(0, 0), (L, L * np.tan(th)), (L, -L * np.tan(th))], closed=True,
                         facecolor=GRAY, edgecolor=INK, lw=1.6))      # the wedge
    s = np.linspace(0.0, L / np.cos(th), 200)                         # distance along the top surface
    nx, ny = -np.sin(th), np.cos(th)                                  # unit normal to the top surface
    xs, ys, d = s * np.cos(th), s * np.sin(th), 0.11 * s**0.42        # surface points and a growing layer
    ax.fill(np.r_[xs, (xs + d * nx)[::-1]], np.r_[ys, (ys + d * ny)[::-1]], color=COLORS[1], alpha=0.35, lw=0)
    for y in (0.75, 0.35, -0.05, -0.45):
        arrow(ax, (-1.55, y), (-0.55, y))                             # oncoming stream
    a0, a1, off = 0.85, 2.15, 0.36                                    # arrow along the surface, above the layer
    arrow(ax, (a0 * np.cos(th) + off * nx, a0 * np.sin(th) + off * ny),
          (a1 * np.cos(th) + off * nx, a1 * np.sin(th) + off * ny), color=COLORS[1], lw=1.8)
    ax.text(0.78, 0.76, r"$U = Cx^{m}$", fontsize=14, color=INK, rotation=17, rotation_mode="anchor",
            ha="left", va="bottom")                                   # outer velocity along the surface
    ax.add_patch(Arc((0, 0), 1.3, 1.3, theta1=-17, theta2=17, color=INK, lw=1.3))   # the wedge angle
    ax.text(0.78, -0.02, r"$\beta\pi$", fontsize=14, color=INK, ha="left", va="center")
    save_sketch(fig, ax, (-1.75, 3.35), (-1.0, 1.55), filename)


def sketch_heated_plate(filename):
    """2e: a heated flat plate, with the edge of the boundary layer and one temperature profile."""
    fig, ax = new_sketch()
    ax.add_patch(Polygon([(0, 0), (3.3, 0), (3.3, -0.16), (0, -0.16)], closed=True,
                         facecolor=GRAY, edgecolor=INK, lw=1.4))      # the plate
    x = np.linspace(0.0, 3.3, 200)
    ax.plot(x, 0.55 * np.sqrt(x), "--", color=INK2, lw=1.3)            # edge of the layer, growing as sqrt(x)
    for y in (1.15, 0.75, 0.35):
        arrow(ax, (-1.55, y), (-0.55, y))                             # oncoming stream
    ax.text(-1.55, 1.42, r"$v_\infty,\ T_\infty$", fontsize=14, color=INK, ha="left", va="center")
    x0, top = 1.45, 0.55 * np.sqrt(1.45) * 1.1                        # station and height of the drawn profile
    y = np.linspace(0.0, 1.0, 100)
    shape = np.interp(4.0 * y, BSL_ETA, BSL_PI, right=1.0)            # shape of BSL's printed Lambda = 0.72 curve
    ax.plot(x0 + 0.85 * shape, top * y, color=COLORS[1], lw=2.4)      # the temperature profile
    ax.plot([x0 + 0.85, x0 + 0.85], [top, top + 0.25], color=COLORS[1], lw=2.4)   # T = T_inf above the layer
    ax.plot([x0, x0], [0, top + 0.25], color=INK, lw=1.0, alpha=0.6)  # the station where the profile is drawn
    ax.text(x0 + 0.95, 0.35, r"$T(y)$", fontsize=14, color=INK, ha="left", va="center")
    ax.text(1.0, -0.38, r"wall at $T_0$", fontsize=13, color=INK, ha="center", va="center")
    save_sketch(fig, ax, (-1.7, 3.4), (-0.6, 1.6), filename)


def sketch_porous_plate(filename):
    """2f: a porous flat plate, with blowing through the wall that weakens downstream as x^(-1/2)."""
    fig, ax = new_sketch()
    for k in range(11):                                               # porous wall: blocks with gaps
        ax.add_patch(Polygon([(0.3 * k, 0), (0.3 * k + 0.24, 0), (0.3 * k + 0.24, -0.16), (0.3 * k, -0.16)],
                             closed=True, facecolor=GRAY, edgecolor=INK, lw=1.0))
    x = np.linspace(0.0, 3.3, 200)
    ax.plot(x, 0.75 * np.sqrt(x), "--", color=INK2, lw=1.3)            # edge of the (thicker) blown layer
    for y in (1.15, 0.75, 0.35):
        arrow(ax, (-1.55, y), (-0.55, y))                             # oncoming stream
    for k, x0 in enumerate((0.27, 0.87, 1.47, 2.07, 2.67)):           # blowing through the gaps, shorter downstream
        arrow(ax, (x0, -0.42), (x0, -0.14 + 0.62 / np.sqrt(1.0 + 1.6 * k)), color=COLORS[1], lw=1.8, size=11)
    ax.text(1.55, 1.38, r"$v_{y0} \propto x^{-1/2}$", fontsize=14, color=INK, ha="center", va="center")
    save_sketch(fig, ax, (-1.7, 3.4), (-0.6, 1.6), filename)


# =============================================================================
# Main driver
# =============================================================================

def main():
    # Title-slide graphic, from the 2d solutions (the same solver and settings as the main script)
    sols = [solve_falkner_skan(m, g) for m, g in zip(M_VALUES, FPP0_APPROX)]
    plot_title_graphic(sols, "DiPietrantonio_ME5130_Final_P2_title_graphic.png")

    # Sketches of the three problems
    sketch_wedge("DiPietrantonio_ME5130_Final_P2_sketch_wedge.png")
    sketch_heated_plate("DiPietrantonio_ME5130_Final_P2_sketch_plate_heat.png")
    sketch_porous_plate("DiPietrantonio_ME5130_Final_P2_sketch_plate_mass.png")


if __name__ == "__main__":
    main()