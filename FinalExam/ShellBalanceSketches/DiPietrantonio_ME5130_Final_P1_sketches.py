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

All text is set in Computer Modern, the default LaTeX font, so the sketch
matches the text of the report. This font ships with Matplotlib, so the script
runs on any computer without a LaTeX installation.

Running the script saves the sketch as a 300 dpi PNG file.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

plt.rcParams.update({"font.family": "serif",          # regular text in Computer Modern Roman (cmr10),
                     "font.serif": ["cmr10"],          # the default LaTeX text font
                     "mathtext.fontset": "cm"})        # math in Computer Modern, as in LaTeX

INK = "#1B1F24"                                  # lines and text
X_COLOR, Y_COLOR, Z_COLOR = "#257DE0", "#0B8A64", "#C4501A"   # arrows in x, y and z
TEXT_SIZE = 14                                   # prints at about the report's 12 pt when the figure is 0.9\textwidth wide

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
    ax.text(-3.2, 6.55, "Rate of mass stored inside the box:  " + r"$\dfrac{\partial \rho}{\partial t}\,"
            r"\Delta x\,\Delta y\,\Delta z$", fontsize=TEXT_SIZE, color=INK, ha="left", va="center")

    ax.set_xlim(-4.0, 9.0)
    ax.set_ylim(-2.0, 7.2)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()


def main():
    sketch_continuity("DiPietrantonio_ME5130_Final_P1a_control_volume.png")


if __name__ == "__main__":
    main()
