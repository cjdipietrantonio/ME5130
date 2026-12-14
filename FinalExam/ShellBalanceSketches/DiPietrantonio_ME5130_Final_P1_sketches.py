"""
Christian DiPietrantonio
ME5130: Advanced Heat and Mass Transfer
Final Exam, Problem 1: control-volume sketches

Draws the control volume used in the shell balance of Problem 1a (continuity):
a fixed box of size dx by dy by dz centered at the point (x, y, z), with the
mass flux (mass flow rate per unit area) at each of its six faces. Every arrow
points in the positive coordinate direction, so the face at the lower
coordinate is the "in" face and the face at the higher coordinate is the "out"
face. Multiplying each flux by the area of its face, to get the mass flow rate,
is done in the written solution, the same way the notes do it.

The box is drawn in oblique projection: x to the right, y up, and z toward
the viewer (drawn down and to the left). Hidden edges are dashed.

It also draws the same control volume for the shell balances of Problem 1b
(x- and y-momentum). The flow there is two-dimensional, so nothing crosses or
acts on the faces normal to z, and the box is drawn as seen along z: x to the
right, y up, and z out of the page. Each sketch shows the momentum fluxes,
the stresses (surface force per unit area) and the body force (per unit
volume). The fluxes point in the positive coordinate directions, as in 1a.
Each stress is drawn the way the notes define it (Set03 PDF p. 8): on a face
whose outward normal points in a positive direction, a positive stress acts in
the positive direction, and on the opposite face it acts in the negative
direction.

It then draws the same box for the energy shell balance of Problem 1c: the
enthalpy carried by the flow, the heat conducted through each face, and the
heat generated inside the box. All fluxes point in the positive coordinate
directions, as in 1a.

Finally, it draws the same box for the species-a shell balance of Problem 1d:
species a carried by the flow (convection), species a diffusing relative to
the flow (Fick's law), and species a produced inside the box by chemical
reaction. All fluxes point in the positive coordinate directions, as in 1a.

All text is set in Computer Modern, the default LaTeX font, so the sketch
matches the text of the report. This font ships with Matplotlib, so the script
runs on any computer without a LaTeX installation.

Running the script saves each sketch as a 300 dpi PNG file.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Circle

plt.rcParams.update({"font.family": "serif",          # regular text in Computer Modern Roman (cmr10),
                     "font.serif": ["cmr10"],          # the default LaTeX text font
                     "mathtext.fontset": "cm"})        # math in Computer Modern, as in LaTeX

INK = "#1B1F24"                                  # lines and text
X_COLOR, Y_COLOR, Z_COLOR = "#257DE0", "#0B8A64", "#C4501A"   # 1a: arrows in x, y and z
FLUX_COLOR, STRESS_COLOR, BODY_COLOR = "#257DE0", "#C4501A", "#0B8A64"   # 1b: momentum fluxes, stresses, body force
ENTHALPY_COLOR, CONDUCTION_COLOR, GENERATION_COLOR = "#257DE0", "#C4501A", "#0B8A64"   # 1c: enthalpy, conduction, generation
CONVECTION_COLOR, DIFFUSION_COLOR, PRODUCTION_COLOR = "#257DE0", "#C4501A", "#0B8A64"   # 1d: convection, diffusion, production
TEXT_SIZE = 14                                   # label size; prints at about 10 pt when a sketch is 0.75\textwidth wide in the report

W, H = 4.4, 3.0                                  # drawn width (dx) and height (dy) of the box
DEPTH = np.array([1.6, 1.05])                    # drawn offset of the back face (dz, pointing away from the viewer)


def arrow(ax, start, end, color, lw=2.2):
    """Draw a straight arrow from start to end."""
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=18, color=color, lw=lw,
                                 shrinkA=0, shrinkB=0, zorder=4))


def draw_box(ax):
    """Draw the control volume: front face at z + dz/2, back face at z - dz/2, hidden edges dashed."""
    f = np.array([[0, 0], [W, 0], [W, H], [0, H]])             # front face corners
    b = f + DEPTH                                               # back face corners
    for i in range(4):                                          # front face: all edges visible
        ax.plot(*zip(f[i], f[(i + 1) % 4]), color=INK, lw=1.8, zorder=2)
    visible_back = [(1, 2), (2, 3)]                             # back edges seen past the top and right faces
    for i, j in [(0, 1), (1, 2), (2, 3), (3, 0)]:
        style = "-" if (i, j) in visible_back else "--"
        ax.plot(*zip(b[i], b[j]), color=INK, lw=1.8 if style == "-" else 1.0, ls=style, zorder=2)
    for i in range(4):                                          # edges joining the two faces
        style = "--" if i == 0 else "-"                          # the corner nearest the origin is hidden
        ax.plot(*zip(f[i], b[i]), color=INK, lw=1.8 if style == "-" else 1.0, ls=style, zorder=2)


def sketch_continuity(filename):
    """Problem 1a: control volume with the mass flux at all six faces."""
    fig, ax = plt.subplots(figsize=(8.6, 6.6))
    draw_box(ax)

    xc, yc = W / 2 + DEPTH[0] / 2, H / 2 + DEPTH[1] / 2         # drawn position of the center (x, y, z)
    ax.plot(xc, yc, "o", color=INK, ms=6, zorder=5)
    ax.text(xc + 0.12, yc + 0.12, r"$(x,y,z)$", fontsize=TEXT_SIZE - 1, color=INK, zorder=5)

    # box dimensions
    ax.text(W / 2, -0.22, r"$\Delta x$", fontsize=TEXT_SIZE, color=INK, ha="center", va="top")
    ax.text(-0.18, H / 2 - 0.35, r"$\Delta y$", fontsize=TEXT_SIZE, color=INK, ha="right", va="center")
    ax.text(W + DEPTH[0] / 2 + 0.15, DEPTH[1] / 2 - 0.15, r"$\Delta z$", fontsize=TEXT_SIZE, color=INK,
            ha="left", va="center")

    # In the labels below, the braces around + and - keep the subscripts tight, the way LaTeX sets them.

    # faces normal to x: mass flux rho*u, in at x - dx/2, out at x + dx/2
    arrow(ax, (DEPTH[0] / 2 - 2.3, yc), (DEPTH[0] / 2, yc), X_COLOR)
    ax.text(-0.2, yc + 0.18, r"$\rho u|_{x{-}\Delta x/2}$", fontsize=TEXT_SIZE,
            color=X_COLOR, ha="right", va="bottom")
    arrow(ax, (W + DEPTH[0] / 2, yc), (W + DEPTH[0] / 2 + 2.3, yc), X_COLOR)
    ax.text(W + DEPTH[0] + 0.2, yc + 0.18, r"$\rho u|_{x{+}\Delta x/2}$",
            fontsize=TEXT_SIZE, color=X_COLOR, ha="left", va="bottom")

    # faces normal to y: mass flux rho*v, in at y - dy/2, out at y + dy/2
    arrow(ax, (xc, DEPTH[1] / 2 - 1.7), (xc, DEPTH[1] / 2), Y_COLOR)
    ax.text(xc + 0.15, DEPTH[1] / 2 - 1.55, r"$\rho v|_{y{-}\Delta y/2}$", fontsize=TEXT_SIZE,
            color=Y_COLOR, ha="left", va="center")
    arrow(ax, (xc, H + DEPTH[1] / 2), (xc, H + DEPTH[1] / 2 + 1.7), Y_COLOR)
    ax.text(xc + 0.15, H + DEPTH[1] / 2 + 1.55, r"$\rho v|_{y{+}\Delta y/2}$",
            fontsize=TEXT_SIZE, color=Y_COLOR, ha="left", va="center")

    # faces normal to z: mass flux rho*w. +z points toward the viewer, so in at the back face, out at the front
    p_in = np.array([DEPTH[0] + W - 1.4, DEPTH[1] + H - 0.3])           # a point on the back face
    arrow(ax, p_in + 0.9 * DEPTH, p_in, Z_COLOR)
    ax.text(*(p_in + 0.95 * DEPTH + [0.05, 0.05]), r"$\rho w|_{z{-}\Delta z/2}$",
            fontsize=TEXT_SIZE, color=Z_COLOR, ha="left", va="bottom")
    p_out = np.array([2.1, 0.8])                                         # a point on the front face
    arrow(ax, p_out, p_out - 0.9 * DEPTH, Z_COLOR)
    ax.text(*(p_out - 0.95 * DEPTH + [-0.05, -0.08]), r"$\rho w|_{z{+}\Delta z/2}$",
            fontsize=TEXT_SIZE, color=Z_COLOR, ha="right", va="top")

    # coordinate axes in the lower left corner (z toward the viewer)
    o = np.array([-2.9, -1.05])
    for vec, name in ((np.array([0.75, 0.0]), "x"), (np.array([0.0, 0.75]), "y"), (-0.42 * DEPTH, "z")):
        arrow(ax, o, o + vec, INK, lw=1.4)
        ax.text(*(o + 1.3 * vec + [-0.02, -0.02]), r"$%s$" % name, fontsize=TEXT_SIZE, color=INK,
                ha="center", va="center")

    # what is stored inside, placed well above the drawing
    ax.text(-3.2, 6.55, "Rate of mass stored:  " + r"$\dfrac{\partial \rho}{\partial t}\,"
            r"\Delta x\,\Delta y\,\Delta z$", fontsize=TEXT_SIZE, color=INK, ha="left", va="center")

    ax.set_xlim(-4.0, 9.0)
    ax.set_ylim(-2.0, 7.2)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# Problem 1b: momentum shell balances, with the box seen along z
# ---------------------------------------------------------------------------

def draw_rect(ax):
    """Draw the control volume seen along z: a W by H rectangle (its depth, dz, points out of the page)."""
    corners = np.array([[0, 0], [W, 0], [W, H], [0, H], [0, 0]])
    ax.plot(corners[:, 0], corners[:, 1], color=INK, lw=1.8, zorder=2)


def label(ax, xy, text, ha="center", va="center", size=TEXT_SIZE, color=INK):
    """Write a label at the point xy."""
    ax.text(xy[0], xy[1], text, fontsize=size, color=color, ha=ha, va=va, zorder=5)


def draw_axes_2d(ax, o):
    """Draw the x and y axes from the point o, with z out of the page (a circle with a dot in it)."""
    r = 0.13                                                     # radius of the z symbol
    arrow(ax, o + [r, 0], o + [0.85, 0], INK, lw=1.4)
    arrow(ax, o + [0, r], o + [0, 0.85], INK, lw=1.4)
    ax.add_patch(Circle(o, r, fill=False, ec=INK, lw=1.4, zorder=4))
    ax.plot(o[0], o[1], "o", color=INK, ms=2.5, zorder=5)
    label(ax, o + [1.1, 0], r"$x$")
    label(ax, o + [0, 1.1], r"$y$")
    label(ax, o + [-0.32, -0.32], r"$z$")


def draw_legend(ax, x0, y0, momentum):
    """Draw a legend with one short arrow per kind of quantity, starting at (x0, y0)."""
    rows = [(FLUX_COLOR, momentum + "-momentum flux"), (STRESS_COLOR, "stress"), (BODY_COLOR, "body force")]
    for k, (color, text) in enumerate(rows):
        y = y0 - 0.5 * k
        arrow(ax, (x0, y), (x0 + 0.7, y), color, lw=2.0)
        label(ax, (x0 + 0.9, y), text, ha="left", size=TEXT_SIZE - 1)


def sketch_x_momentum(filename):
    """Problem 1b: x-momentum fluxes, stresses and body force on the control volume."""
    fig, ax = plt.subplots(figsize=(8.6, 6.6))
    draw_rect(ax)
    xc, yc = W / 2, H / 2                                        # center of the box, the point (x, y, z)
    hi, lo = 0.75 * H, 0.25 * H                                  # heights of the flux and stress arrows on the x faces
    xf = 0.25 * W                                                # position of the flux arrows on the y faces

    # center, box dimensions and stored momentum
    ax.plot(xc, yc, "o", color=INK, ms=6, zorder=5)
    label(ax, (xc - 0.12, yc - 0.12), r"$(x,y,z)$", ha="right", va="top", size=TEXT_SIZE - 1)
    label(ax, (W / 2, 0.3), r"$\Delta x$")
    label(ax, (0.35, H / 2), r"$\Delta y$")
    label(ax, (-3.2, H + 3.1), "Rate of " + r"$x$" + "-momentum stored:  "
          + r"$\dfrac{\partial (\rho u)}{\partial t}\,\Delta x\,\Delta y\,\Delta z$", ha="left")

    # faces normal to x: flux rho*u*u in the +x direction; normal stress sigma_x, which acts
    # in -x on the face at x - dx/2 and in +x on the face at x + dx/2
    arrow(ax, (-2.3, hi), (0, hi), FLUX_COLOR)
    label(ax, (-1.15, hi + 0.15), r"$\rho uu|_{x{-}\Delta x/2}$", va="bottom", color=FLUX_COLOR)
    arrow(ax, (W, hi), (W + 2.3, hi), FLUX_COLOR)
    label(ax, (W + 1.15, hi + 0.15), r"$\rho uu|_{x{+}\Delta x/2}$", va="bottom", color=FLUX_COLOR)
    arrow(ax, (0, lo), (-2.3, lo), STRESS_COLOR)
    label(ax, (-1.15, lo + 0.15), r"$\sigma_x|_{x{-}\Delta x/2}$", va="bottom", color=STRESS_COLOR)
    arrow(ax, (W, lo), (W + 2.3, lo), STRESS_COLOR)
    label(ax, (W + 1.15, lo + 0.15), r"$\sigma_x|_{x{+}\Delta x/2}$", va="bottom", color=STRESS_COLOR)

    # faces normal to y: flux rho*v*u in the +y direction; shear stress tau_yx, which acts
    # in -x on the face at y - dy/2 and in +x on the face at y + dy/2
    arrow(ax, (xf, -1.7), (xf, 0), FLUX_COLOR)
    label(ax, (xf + 0.15, -1.45), r"$\rho vu|_{y{-}\Delta y/2}$", ha="left", color=FLUX_COLOR)
    arrow(ax, (xf, H), (xf, H + 1.7), FLUX_COLOR)
    label(ax, (xf + 0.15, H + 1.45), r"$\rho vu|_{y{+}\Delta y/2}$", ha="left", color=FLUX_COLOR)
    arrow(ax, (0.85 * W, -0.3), (0.5 * W, -0.3), STRESS_COLOR)
    label(ax, (0.675 * W, -0.45), r"$\tau_{yx}|_{y{-}\Delta y/2}$", va="top", color=STRESS_COLOR)
    arrow(ax, (0.5 * W, H + 0.3), (0.85 * W, H + 0.3), STRESS_COLOR)
    label(ax, (0.675 * W, H + 0.45), r"$\tau_{yx}|_{y{+}\Delta y/2}$", va="bottom", color=STRESS_COLOR)

    # body force per unit volume, acting at the center
    arrow(ax, (xc, yc), (xc + 1.1, yc), BODY_COLOR)
    label(ax, (xc + 0.55, yc + 0.12), r"$B_x$", va="bottom", color=BODY_COLOR)

    draw_axes_2d(ax, np.array([-2.8, -1.35]))
    draw_legend(ax, 5.3, H + 1.9, r"$x$")

    ax.set_xlim(-4.0, 9.0)
    ax.set_ylim(-2.2, 7.0)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()


def sketch_y_momentum(filename):
    """Problem 1b: y-momentum fluxes, stresses and body force on the control volume."""
    fig, ax = plt.subplots(figsize=(8.6, 6.6))
    draw_rect(ax)
    xc, yc = W / 2, H / 2                                        # center of the box, the point (x, y, z)
    hi = 0.75 * H                                                # height of the flux arrows on the x faces
    xf, xs = 0.25 * W, 0.75 * W                                  # positions of the flux and stress arrows on the y faces

    # center, box dimensions and stored momentum
    ax.plot(xc, yc, "o", color=INK, ms=6, zorder=5)
    label(ax, (xc + 0.12, yc - 0.12), r"$(x,y,z)$", ha="left", va="top", size=TEXT_SIZE - 1)
    label(ax, (W / 2, 0.3), r"$\Delta x$")
    label(ax, (0.35, H / 2), r"$\Delta y$")
    label(ax, (-3.2, H + 3.1), "Rate of " + r"$y$" + "-momentum stored:  "
          + r"$\dfrac{\partial (\rho v)}{\partial t}\,\Delta x\,\Delta y\,\Delta z$", ha="left")

    # faces normal to x: flux rho*u*v in the +x direction; shear stress tau_xy, which acts
    # in -y on the face at x - dx/2 and in +y on the face at x + dx/2
    arrow(ax, (-2.3, hi), (0, hi), FLUX_COLOR)
    label(ax, (-1.15, hi + 0.15), r"$\rho uv|_{x{-}\Delta x/2}$", va="bottom", color=FLUX_COLOR)
    arrow(ax, (W, hi), (W + 2.3, hi), FLUX_COLOR)
    label(ax, (W + 1.15, hi + 0.15), r"$\rho uv|_{x{+}\Delta x/2}$", va="bottom", color=FLUX_COLOR)
    arrow(ax, (-0.3, 1.35), (-0.3, 0.05), STRESS_COLOR)
    label(ax, (-0.45, 0.7), r"$\tau_{xy}|_{x{-}\Delta x/2}$", ha="right", color=STRESS_COLOR)
    arrow(ax, (W + 0.3, 0.05), (W + 0.3, 1.35), STRESS_COLOR)
    label(ax, (W + 0.45, 0.7), r"$\tau_{xy}|_{x{+}\Delta x/2}$", ha="left", color=STRESS_COLOR)

    # faces normal to y: flux rho*v*v in the +y direction; normal stress sigma_y, which acts
    # in -y on the face at y - dy/2 and in +y on the face at y + dy/2
    arrow(ax, (xf, -1.7), (xf, 0), FLUX_COLOR)
    label(ax, (xf + 0.15, -1.45), r"$\rho vv|_{y{-}\Delta y/2}$", ha="left", color=FLUX_COLOR)
    arrow(ax, (xf, H), (xf, H + 1.7), FLUX_COLOR)
    label(ax, (xf + 0.15, H + 1.45), r"$\rho vv|_{y{+}\Delta y/2}$", ha="left", color=FLUX_COLOR)
    arrow(ax, (xs, 0), (xs, -1.7), STRESS_COLOR)
    label(ax, (xs + 0.15, -1.45), r"$\sigma_y|_{y{-}\Delta y/2}$", ha="left", color=STRESS_COLOR)
    arrow(ax, (xs, H), (xs, H + 1.7), STRESS_COLOR)
    label(ax, (xs + 0.15, H + 1.45), r"$\sigma_y|_{y{+}\Delta y/2}$", ha="left", color=STRESS_COLOR)

    # body force per unit volume, acting at the center
    arrow(ax, (xc, yc), (xc, yc + 1.1), BODY_COLOR)
    label(ax, (xc + 0.12, yc + 0.85), r"$B_y$", ha="left", color=BODY_COLOR)

    draw_axes_2d(ax, np.array([-2.8, -1.35]))
    draw_legend(ax, 5.3, H + 1.9, r"$y$")

    ax.set_xlim(-4.0, 9.0)
    ax.set_ylim(-2.2, 7.0)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# Problem 1c: energy shell balance, with the box seen along z
# ---------------------------------------------------------------------------

def draw_legend_energy(ax, x0, y0):
    """Draw the legend for the energy sketch, starting at (x0, y0)."""
    rows = [(ENTHALPY_COLOR, "enthalpy flux"), (CONDUCTION_COLOR, "conduction flux")]
    for k, (color, text) in enumerate(rows):
        y = y0 - 0.5 * k
        arrow(ax, (x0, y), (x0 + 0.7, y), color, lw=2.0)
        label(ax, (x0 + 0.9, y), text, ha="left", size=TEXT_SIZE - 1)
    label(ax, (x0 + 0.35, y0 - 1.0), r"$q'''$", size=TEXT_SIZE - 1, color=GENERATION_COLOR)   # generation has no arrow
    label(ax, (x0 + 0.9, y0 - 1.0), "heat generation", ha="left", size=TEXT_SIZE - 1)


def sketch_energy(filename):
    """Problem 1c: enthalpy fluxes, conduction heat fluxes and heat generation on the control volume."""
    fig, ax = plt.subplots(figsize=(8.6, 6.6))
    draw_rect(ax)
    xc, yc = W / 2, H / 2                                        # center of the box, the point (x, y, z)
    hi, lo = 0.75 * H, 0.25 * H                                  # heights of the enthalpy and conduction arrows on the x faces
    xf, xq = 0.25 * W, 0.75 * W                                  # positions of the enthalpy and conduction arrows on the y faces

    # center, heat generated inside, box dimensions and stored energy
    ax.plot(xc, yc, "o", color=INK, ms=6, zorder=5)
    label(ax, (xc + 0.12, yc - 0.12), r"$(x,y,z)$", ha="left", va="top", size=TEXT_SIZE - 1)
    label(ax, (xc - 0.12, yc + 0.12), r"$q'''$", ha="right", va="bottom", color=GENERATION_COLOR)
    label(ax, (W / 2, 0.3), r"$\Delta x$")
    label(ax, (0.35, H / 2), r"$\Delta y$")
    label(ax, (-3.2, H + 3.1), "Rate of energy stored:  "
          + r"$\dfrac{\partial (\rho e)}{\partial t}\,\Delta x\,\Delta y\,\Delta z$", ha="left")

    # faces normal to x: enthalpy flux rho*u*h and conduction heat flux q_x, both in the +x direction
    arrow(ax, (-2.3, hi), (0, hi), ENTHALPY_COLOR)
    label(ax, (-1.15, hi + 0.15), r"$\rho uh|_{x{-}\Delta x/2}$", va="bottom", color=ENTHALPY_COLOR)
    arrow(ax, (W, hi), (W + 2.3, hi), ENTHALPY_COLOR)
    label(ax, (W + 1.15, hi + 0.15), r"$\rho uh|_{x{+}\Delta x/2}$", va="bottom", color=ENTHALPY_COLOR)
    arrow(ax, (-2.3, lo), (0, lo), CONDUCTION_COLOR)
    label(ax, (-1.15, lo + 0.15), r"$q_x|_{x{-}\Delta x/2}$", va="bottom", color=CONDUCTION_COLOR)
    arrow(ax, (W, lo), (W + 2.3, lo), CONDUCTION_COLOR)
    label(ax, (W + 1.15, lo + 0.15), r"$q_x|_{x{+}\Delta x/2}$", va="bottom", color=CONDUCTION_COLOR)

    # faces normal to y: enthalpy flux rho*v*h and conduction heat flux q_y, both in the +y direction
    arrow(ax, (xf, -1.7), (xf, 0), ENTHALPY_COLOR)
    label(ax, (xf + 0.15, -1.45), r"$\rho vh|_{y{-}\Delta y/2}$", ha="left", color=ENTHALPY_COLOR)
    arrow(ax, (xf, H), (xf, H + 1.7), ENTHALPY_COLOR)
    label(ax, (xf + 0.15, H + 1.45), r"$\rho vh|_{y{+}\Delta y/2}$", ha="left", color=ENTHALPY_COLOR)
    arrow(ax, (xq, -1.7), (xq, 0), CONDUCTION_COLOR)
    label(ax, (xq + 0.15, -1.45), r"$q_y|_{y{-}\Delta y/2}$", ha="left", color=CONDUCTION_COLOR)
    arrow(ax, (xq, H), (xq, H + 1.7), CONDUCTION_COLOR)
    label(ax, (xq + 0.15, H + 1.45), r"$q_y|_{y{+}\Delta y/2}$", ha="left", color=CONDUCTION_COLOR)

    draw_axes_2d(ax, np.array([-2.8, -1.35]))
    draw_legend_energy(ax, 5.3, H + 1.9)

    ax.set_xlim(-4.0, 9.0)
    ax.set_ylim(-2.2, 7.0)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# Problem 1d: species-a shell balance, with the box seen along z
# ---------------------------------------------------------------------------

def draw_legend_species(ax, x0, y0):
    """Draw the legend for the species sketch, starting at (x0, y0)."""
    rows = [(CONVECTION_COLOR, "convective flux"), (DIFFUSION_COLOR, "diffusive flux")]
    for k, (color, text) in enumerate(rows):
        y = y0 - 0.5 * k
        arrow(ax, (x0, y), (x0 + 0.7, y), color, lw=2.0)
        label(ax, (x0 + 0.9, y), text, ha="left", size=TEXT_SIZE - 1)
    label(ax, (x0 + 0.35, y0 - 1.0), r"$r_a$", size=TEXT_SIZE - 1, color=PRODUCTION_COLOR)    # production has no arrow
    label(ax, (x0 + 0.9, y0 - 1.0), "production", ha="left", size=TEXT_SIZE - 1)


def sketch_species(filename):
    """Problem 1d: convective and diffusive fluxes of species a, and its production, on the control volume."""
    fig, ax = plt.subplots(figsize=(8.6, 6.6))
    draw_rect(ax)
    xc, yc = W / 2, H / 2                                        # center of the box, the point (x, y, z)
    hi, lo = 0.75 * H, 0.25 * H                                  # heights of the convective and diffusive arrows on the x faces
    xf, xd = 0.25 * W, 0.75 * W                                  # positions of the convective and diffusive arrows on the y faces

    # center, species a produced inside, box dimensions and stored mass of species a
    ax.plot(xc, yc, "o", color=INK, ms=6, zorder=5)
    label(ax, (xc + 0.12, yc - 0.12), r"$(x,y,z)$", ha="left", va="top", size=TEXT_SIZE - 1)
    label(ax, (xc - 0.12, yc + 0.12), r"$r_a$", ha="right", va="bottom", color=PRODUCTION_COLOR)
    label(ax, (W / 2, 0.3), r"$\Delta x$")
    label(ax, (0.35, H / 2), r"$\Delta y$")
    label(ax, (-3.2, H + 3.1), "Rate of mass of " + r"$a$" + " stored:  "
          + r"$\dfrac{\partial \rho_a}{\partial t}\,\Delta x\,\Delta y\,\Delta z$", ha="left")

    # faces normal to x: convective flux rho_a*u and diffusive flux j_ax, both in the +x direction
    arrow(ax, (-2.3, hi), (0, hi), CONVECTION_COLOR)
    label(ax, (-1.15, hi + 0.15), r"$\rho_a u|_{x{-}\Delta x/2}$", va="bottom", color=CONVECTION_COLOR)
    arrow(ax, (W, hi), (W + 2.3, hi), CONVECTION_COLOR)
    label(ax, (W + 1.15, hi + 0.15), r"$\rho_a u|_{x{+}\Delta x/2}$", va="bottom", color=CONVECTION_COLOR)
    arrow(ax, (-2.3, lo), (0, lo), DIFFUSION_COLOR)
    label(ax, (-1.15, lo + 0.15), r"$j_{a,x}|_{x{-}\Delta x/2}$", va="bottom", color=DIFFUSION_COLOR)
    arrow(ax, (W, lo), (W + 2.3, lo), DIFFUSION_COLOR)
    label(ax, (W + 1.15, lo + 0.15), r"$j_{a,x}|_{x{+}\Delta x/2}$", va="bottom", color=DIFFUSION_COLOR)

    # faces normal to y: convective flux rho_a*v and diffusive flux j_ay, both in the +y direction
    arrow(ax, (xf, -1.7), (xf, 0), CONVECTION_COLOR)
    label(ax, (xf + 0.15, -1.45), r"$\rho_a v|_{y{-}\Delta y/2}$", ha="left", color=CONVECTION_COLOR)
    arrow(ax, (xf, H), (xf, H + 1.7), CONVECTION_COLOR)
    label(ax, (xf + 0.15, H + 1.45), r"$\rho_a v|_{y{+}\Delta y/2}$", ha="left", color=CONVECTION_COLOR)
    arrow(ax, (xd, -1.7), (xd, 0), DIFFUSION_COLOR)
    label(ax, (xd + 0.15, -1.45), r"$j_{a,y}|_{y{-}\Delta y/2}$", ha="left", color=DIFFUSION_COLOR)
    arrow(ax, (xd, H), (xd, H + 1.7), DIFFUSION_COLOR)
    label(ax, (xd + 0.15, H + 1.45), r"$j_{a,y}|_{y{+}\Delta y/2}$", ha="left", color=DIFFUSION_COLOR)

    draw_axes_2d(ax, np.array([-2.8, -1.35]))
    draw_legend_species(ax, 5.65, H + 1.9)                    # a little further right than in 1b and 1c, to clear the longer j labels

    ax.set_xlim(-4.0, 9.0)
    ax.set_ylim(-2.2, 7.0)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()


def main():
    sketch_continuity("DiPietrantonio_ME5130_Final_P1a_control_volume.png")
    sketch_x_momentum("DiPietrantonio_ME5130_Final_P1b_x_momentum.png")
    sketch_y_momentum("DiPietrantonio_ME5130_Final_P1b_y_momentum.png")
    sketch_energy("DiPietrantonio_ME5130_Final_P1c_energy.png")
    sketch_species("DiPietrantonio_ME5130_Final_P1d_species.png")


if __name__ == "__main__":
    main()