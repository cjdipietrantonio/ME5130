"""
Christian DiPietrantonio
ME5130: Advanced Heat and Mass Transfer
Final Exam

2d  Falkner-Skan (wedge) flow, in the variables of
    ME5130_LectureNotes_Set04_LaminarBoundaryLayers.pdf (PDF p. 33):

        F''' + (m + 1)/2 F F'' + m (1 - F'^2) = 0
        F(0) = 0,  F'(0) = 0,  F'(inf) = 1

    with eta = y sqrt(U / (nu x)) and F' = u / U.

2e  BSL (1960) Eqs. 19.3-27 to 19.3-31
    (ME5130_LectureNotes_Set05_HMTBoundaryLayerSolution.pdf, PDF pp. 2-3 = BSL pp. 611-612):

        f = -K + integral_0^eta 2 Pi_v d(eta)      (19.3-27)
        -Lambda f dPi/deta = d2Pi/deta2            (19.3-29)
        Pi(0) = 0,  Pi(inf) = 1                    (19.3-30, 19.3-31)

    with BSL's eta = (y/2) sqrt(v_inf / (nu x))   (Eq. 19.3-25).
    BSL's eta is HALF of the 2d eta (it is called eta_B in the write-up).
    That PDF is a scan of BSL (1960) pp. 608-619, so "BSL p. ..." in this
    script means a page in it.
    The 2e plot overlays BSL's own Lambda = 0.72, K = 0 solution, computed
    from BSL Eq. 19.3-32 and/or read off BSL Fig. 19.3-2 (setting BSL_OVERLAY).

2f  The same BSL equations for the concentration profile Pi_AB, with mass
    transfer at the wall: Lambda = Sc = 0.72 and K = -4, 0, 2, where
    f(0) = -K and K = (2 v_y0 / v_inf) sqrt(v_inf x / nu) (BSL Eq. 19.3-28a).
    K < 0 is suction and K > 0 is blowing. K = 2 has no boundary-layer
    solution: it is past the blow-off limit, K = 1.2385 in BSL (1960)'s K.
    The 2nd edition (BSL 2002, p. 630) gives this limit as 0.87574, because
    its K is BSL (1960)'s K divided by sqrt(2) (BSL 2002, Eq. 20.2-37).
    The script shows this three ways: a forced K = 2 answer changes with the
    numerical infinity, no wall-slope guess makes the velocity level off at 1,
    and the wall gradient falls to zero as K approaches 1.2385.

Method (shooting): each boundary-value problem is turned into an
initial-value problem. The unknown slope at the wall is guessed, the ODEs are
marched out to a large eta ("numerical infinity") with a fixed-step
4th-order Runge-Kutta (RK4) method, and the guess is corrected by bisection
until the outer boundary condition is met.

Running the script prints the 2d, 2e and 2f tables and saves the figures as
300 dpi PNG files.
"""

import numpy as np
import matplotlib.pyplot as plt


# =============================================================================
# Given data (from the problem statement)
# =============================================================================

# 2d: wedge exponents m and the approximate F''(0) values given in the 2d table.
# They are only starting guesses (the table says "approximate - must refine"):
# they set the first bisection bracket, and the shooting method refines them.
M_VALUES = [5.0, 1.0, 1.0 / 3.0, 1.0 / 9.0, 0.0, -0.06542, -0.08257, -0.09041]
FPP0_APPROX = [2.6844, 1.2326, 0.75746, 0.51199, 0.33206, 0.16372, 0.08228, 0.0]
M_LABELS = ["5", "1", "1/3", "1/9", "0", "-0.06542", "-0.08257", "-0.09041"]

# 2e: temperature profiles, no mass transfer at the wall
LAMBDAS_2E = [0.5, 0.72, 3.0]           # Lambda = Pr
K_2E = 0.0                              # no mass transfer through the wall

# 2f: concentration profiles with mass transfer at the wall
LAMBDA_2F = 0.72                        # Lambda = Sc
K_VALUES_2F = [-4.0, 0.0, 2.0]          # K < 0: suction, K > 0: blowing (BSL Eq. 19.3-28a)
K_EXTRA_2F = 1.0                        # BSL's own blowing case (Fig. 19.3-2), shown because K = 2 has no solution
K_CRIT_2002 = 0.87574                   # largest K with a steady laminar solution, in the 2nd edition's K (BSL 2002, p. 630)
K_CRIT = np.sqrt(2.0) * K_CRIT_2002     # the same limit in BSL (1960)'s K: K_1960 = sqrt(2) K_2002


# =============================================================================
# Numerical settings
# =============================================================================

H = 0.01                 # RK4 step size in eta (same for every case)
ETA_INF_FS = 15.0        # numerical infinity for 2d (eta = y sqrt(U/(nu x)))
ETA_INF_BSL = 10.0       # numerical infinity for 2e (BSL eta = half of the 2d eta, so this is 20 in 2d's eta)
ETA_INF_LONG = 16.0      # 2f: longer numerical infinity for the thick layers close to the blow-off limit
ETA_FAR = 40.0           # 2f: "far from the wall" in the K = 2 wall-slope sweep (every profile has leveled off by here)
TOL = 1e-12              # bisection stops when the bracket width < TOL * (upper end)
EDGE_TOL = 1e-6          # a converged profile must be flat at eta_inf: |slope| < EDGE_TOL
CONV_TOL = 1e-6          # 2d convergence checks 2-5 must each be below this (results are reported to 6 decimals)
RUN_STUDIES = True       # False skips the step / domain / bracket studies (faster run)
BSL_OVERLAY = "both"     # BSL's Lambda = 0.72, K = 0 curve on the 2e plot:
                         #   "equation"  = computed from BSL Eq. 19.3-32
                         #   "digitized" = read off BSL Fig. 19.3-2
                         #   "both"      = show both


# =============================================================================
# BSL (1960) Fig. 19.3-2, K = 0, Lambda = 0.72 curve
# Digitized from BSL p. 613 (ME5130_LectureNotes_Set05_HMTBoundaryLayerSolution.pdf, PDF p. 3)
# (grid-line calibration of the scanned page; reading accuracy about +-0.002 in Pi)
# =============================================================================

BSL_ETA = np.array([0.0000, 0.0987, 0.2482, 0.4485, 0.5485, 0.6481, 0.7476, 0.8994,
                    1.1252, 1.2493, 1.3491, 1.4507, 1.6508, 1.7488, 1.8482, 2.0489,
                    2.1500, 2.2498, 2.3499, 2.4500, 2.5499, 2.6499, 2.7499, 2.8499])
BSL_PI = np.array([0.0000, 0.0597, 0.1485, 0.2657, 0.3237, 0.3810, 0.4372, 0.5176,
                   0.6300, 0.6873, 0.7294, 0.7671, 0.8335, 0.8635, 0.8888, 0.9279,
                   0.9415, 0.9547, 0.9649, 0.9729, 0.9800, 0.9852, 0.9898, 0.9929])


# =============================================================================
# Plot colors (fixed order, colorblind-checked) and figure ink
# =============================================================================

COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600",
          "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK = "#191919"          # text and data markers
INK2 = "#666666"         # tick labels and secondary text
GRID = "#e7e7e7"         # grid lines
AXIS = "#c2c2c2"         # plot frame
MINUS = chr(0x2212)      # typeset minus sign for text in the plots (the same sign the tick labels use)
TICK_SIZE = 14           # font sizes (pt), chosen so the same figures work on the slides and in the report
LABEL_SIZE = 16          # axis labels
TEXT_SIZE = 13           # legends and labels inside the plots
plt.rcParams.update({"font.family": "DejaVu Sans",        # this font ships with Matplotlib, so the
                     "mathtext.fontset": "dejavusans"})   # figures look the same on any computer


# =============================================================================
# Numerical method: RK4 marching and bisection shooting
# =============================================================================

def rk4(rhs, Y0, eta_inf, h, stop=None):
    """
    March dY/deta = rhs(Y) from eta = 0 to eta = eta_inf with the classical
    4th-order Runge-Kutta method and a fixed step h.

    stop(Y) is an optional test that is called after every step. If it
    returns +1 or -1 the march ends early and that value is returned as
    'flag'. flag = 0 means the march reached eta_inf.
    """
    n = int(round(eta_inf / h))                  # number of RK4 steps
    eta = h * np.arange(n + 1)                   # grid: eta_0 = 0, eta_1 = h, ..., eta_n = eta_inf
    Y = np.zeros((n + 1, len(Y0)))               # one row of unknowns per grid point
    Y[0] = Y0                                    # initial (wall) values
    for i in range(n):
        k1 = rhs(Y[i])                           # slope at the start of the step
        k2 = rhs(Y[i] + 0.5 * h * k1)            # slope at the midpoint, using k1
        k3 = rhs(Y[i] + 0.5 * h * k2)            # slope at the midpoint, using k2
        k4 = rhs(Y[i] + h * k3)                  # slope at the end of the step, using k3
        Y[i + 1] = Y[i] + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)   # weighted average of the 4 slopes
        if stop is not None:
            flag = stop(Y[i + 1])                # has this trial already failed?
            if flag != 0:
                return eta[:i + 2], Y[:i + 2], flag
    return eta, Y, 0


def bisection(trial, s_lo, s_hi, tol=TOL):
    """
    Bisection on the unknown wall slope s.

    trial(s) returns +1 if s is too big and -1 if s is too small.
    s_lo must be too small and s_hi must be too big.
    Returns the converged s and the list of midpoints (iteration history).
    """
    if trial(s_lo) != -1 or trial(s_hi) != +1:              # the root must lie inside [s_lo, s_hi]
        raise ValueError("starting bracket does not contain the solution")
    history = []                                            # every midpoint that was tried
    while (s_hi - s_lo) > tol * s_hi:                       # convergence criterion on the bracket width
        s_mid = 0.5 * (s_lo + s_hi)                         # halve the bracket
        history.append(s_mid)
        if trial(s_mid) == +1:                              # midpoint too big -> root is in the lower half
            s_hi = s_mid
        else:                                               # midpoint too small -> root is in the upper half
            s_lo = s_mid
    return 0.5 * (s_lo + s_hi), history


def find_upper_bracket(trial, s_start):
    """Double s_start until trial(s) says 'too big'. Used to build the bisection bracket."""
    s_hi = s_start
    while trial(s_hi) != +1:                                # not too big yet
        s_hi = 2.0 * s_hi                                   # so double it
    return s_hi


def pass_fail(value, tol=CONV_TOL):
    """Convergence check: 'PASS' if |value| < tol, otherwise 'FAIL'."""
    return "PASS" if abs(value) < tol else "FAIL"


def table_row(cells, widths):
    """One printed table line: each cell is centered in its column width, so values line up under their headers."""
    return "".join(str(c).center(w) for c, w in zip(cells, widths))


def simpson(g, x):
    """
    Composite Simpson's 1/3 rule for samples g on the uniform grid x
    (written out so it runs on any NumPy/SciPy version; needs an even number of intervals).
    """
    n = len(x) - 1                                          # number of intervals
    if n % 2 != 0:
        raise ValueError("Simpson's rule needs an even number of intervals")
    h = x[1] - x[0]                                         # uniform spacing
    return h / 3.0 * (g[0] + 4.0 * np.sum(g[1:-1:2]) + 2.0 * np.sum(g[2:-1:2]) + g[-1])


def cumulative_trapezoid(g, x):
    """Running trapezoid-rule integral of g from x[0] up to every grid point (it is 0 at x[0])."""
    pieces = 0.5 * (g[1:] + g[:-1]) * np.diff(x)            # area of each small trapezoid
    return np.concatenate([[0.0], np.cumsum(pieces)])       # running sum of the areas, starting from 0


# =============================================================================
# 2d: Falkner-Skan equation
# =============================================================================

def falkner_skan_rhs(m):
    """
    Falkner-Skan equation written as three first-order ODEs.
    Unknowns Y = [F, dF/deta, d2F/deta2]; returns dY/deta.
    """
    def rhs(Y):
        F, dF, d2F = Y                                               # F, F', F''
        d3F = -0.5 * (m + 1.0) * F * d2F - m * (1.0 - dF**2)         # F''' from the Falkner-Skan equation
        return np.array([dF, d2F, d3F])
    return rhs


def fs_stop(Y):
    """
    Early-exit test for a trial value of F''(0).
    +1: u overshoots U (F' > 1), so F''(0) was too big.
    -1: u turns back down before reaching U (F'' < 0 while F' < 1), so F''(0) was too small.
     0: no decision yet, keep marching.
    """
    F, dF, d2F = Y
    if dF > 1.0:
        return +1
    if d2F < 0.0 and dF < 1.0:
        return -1
    return 0


def solve_falkner_skan(m, fpp0_guess, h=H, eta_inf=ETA_INF_FS, s_hi_start=None):
    """
    Shooting solution of the Falkner-Skan equation for one value of m.
    Returns a dictionary with F''(0), the profiles and the convergence checks.
    """
    rhs = falkner_skan_rhs(m)

    def trial(s):
        """March out with F''(0) = s and report +1 (too big) or -1 (too small)."""
        eta, Y, flag = rk4(rhs, [0.0, 0.0, s], eta_inf, h, stop=fs_stop)
        if flag != 0:
            return flag
        return +1 if Y[-1, 1] > 1.0 else -1       # reached eta_inf: compare F'(eta_inf) with 1

    if s_hi_start is None:
        s_hi_start = 1.5 * fpp0_guess + 0.1      # comfortably above the approximate value
    s_hi = find_upper_bracket(trial, s_hi_start)
    s, history = bisection(trial, 0.0, s_hi)     # F''(0) = 0 is always 'too small' for these m

    eta, Y, _ = rk4(rhs, [0.0, 0.0, s], eta_inf, h)              # final march with the converged F''(0)
    return {"m": m, "fpp0": s, "eta": eta, "F": Y[:, 0], "dF": Y[:, 1], "d2F": Y[:, 2],
            "history": history,
            "residual": Y[-1, 1] - 1.0,                           # F'(eta_inf) - 1   (outer BC)
            "edge": Y[-1, 2]}                                     # F''(eta_inf)      (profile is flat)


def thicknesses(sol):
    """
    2c results: displacement and momentum thickness, scaled by sqrt(U/(nu x)).
    delta2 is also found by direct integration of F'(1 - F') to check the 2c formula.
    """
    m, s, eta, F, dF = sol["m"], sol["fpp0"], sol["eta"], sol["F"], sol["dF"]
    delta1 = eta[-1] - F[-1]                                     # (eta - F) at eta_inf
    delta2 = 2.0 * (s - m * delta1) / (3.0 * m + 1.0)            # 2c formula
    delta2_direct = simpson(dF * (1.0 - dF), eta)                # integral of F'(1 - F') d(eta)
    return delta1, delta2, delta2_direct

# =============================================================================
# 2d: separation point (zero wall shear)
# =============================================================================

def find_separation(h=H, eta_inf=ETA_INF_FS):
    """
    Separation point: the value of m where the wall shear is zero, F''(0) = 0.

    Normally m is known and F''(0) is found by shooting. At separation it is the
    other way around: F''(0) = 0 is known and m is the unknown. So the same
    shooting method is used, with F''(0) = 0 at the wall and bisection on m.

    The bisection is done on q = -m, which is positive, so the bisection
    function above can be used as it is:
        q too big   (m too negative)        -> u overshoots U                -> +1
        q too small (m not negative enough) -> u is still below U at eta_inf -> -1
    """
    
    def trial(q):
        """March out with F''(0) = 0 and m = -q, and report +1 (q too big) or -1 (q too small)."""
        eta, Y, flag = rk4(falkner_skan_rhs(-q), [0.0, 0.0, 0.0], eta_inf, h, stop=fs_stop)
        if flag != 0:
            return flag
        return +1 if Y[-1, 1] > 1.0 else -1          # reached eta_inf: compare F'(eta_inf) with 1

    q_sep, history = bisection(trial, 0.08, 0.10)    # m = -0.08 is still attached, m = -0.10 is past separation
    m_sep = -q_sep
    beta_sep = 2.0 * m_sep / (1.0 + m_sep)           # m = beta/(2 - beta), solved for beta
    return m_sep, beta_sep

def separation_study(m_near=(-0.09040, -0.09041, -0.09042, -0.090428, -0.090429)):
    """Find the separation point, check it, and list F''(0) for m values approaching it."""
    m_sep, beta_sep = find_separation()
    print("\n2d SEPARATION POINT (F''(0) = 0):  m_sep = %.7f   beta_sep = %.6f" % (m_sep, beta_sep))
    print("   check, h = 0.005:      m_sep = %.7f" % find_separation(h=0.005)[0])        # half the step size
    print("   check, eta_inf = 20:   m_sep = %.7f" % find_separation(eta_inf=20.0)[0])   # longer domain

    w = [12, 40]                                                # column widths
    print(table_row(["m", "F''(0)"], w))
    for m in m_near:
        try:
            s = solve_falkner_skan(m, 0.0)["fpp0"]               # approximate value near separation is 0
            print(table_row(["%.6f" % m, "%.5f" % s], w))
        except ValueError:                                      # no bracket: even F''(0) = 0 overshoots U
            print(table_row(["%.6f" % m, "no attached solution (past separation)"], w))


# =============================================================================
# 2e, 2f: BSL (1960) Eqs. 19.3-27 to 19.3-31
# =============================================================================

def bsl_rhs(Lam):
    """
    BSL boundary-layer equations as five first-order ODEs.
    Unknowns Y = [f, Pi_v, dPi_v/deta, Pi, dPi/deta]; returns dY/deta.
      df/deta = 2 Pi_v                   (derivative of Eq. 19.3-27)
      d2Pi_v/deta2 = -f dPi_v/deta       (Eq. 19.3-29 with Lambda = 1: velocity)
      d2Pi/deta2 = -Lambda f dPi/deta    (Eq. 19.3-29: temperature or concentration)
    """
    def rhs(Y):
        f, Pv, dPv, Pi, dPi = Y
        return np.array([2.0 * Pv, dPv, -f * dPv, dPi, -Lam * f * dPi])
    return rhs


def solve_bsl_velocity(K, h=H, eta_inf=ETA_INF_BSL):
    """
    Step 1 (BSL p. 612): velocity profile Pi_v and the function f for a given K.
    Shooting on the unknown wall slope s = dPi_v/deta at eta = 0.
    """
    rhs = bsl_rhs(1.0)                                            # Lambda is not used by the velocity part
    Y0 = lambda s: [-K, 0.0, s, 0.0, 0.0]                         # f(0) = -K, Pi_v(0) = 0, dPi_v/deta(0) = s

    def trial(s):
        eta, Y, flag = rk4(rhs, Y0(s), eta_inf, h, stop=lambda Y: +1 if Y[1] > 1.0 else 0)
        if flag != 0:
            return flag                                           # Pi_v went above 1: s too big
        return +1 if Y[-1, 1] > 1.0 else -1                       # compare Pi_v(eta_inf) with 1

    s_hi = find_upper_bracket(trial, 1.0)
    s, history = bisection(trial, 0.0, s_hi)                      # s = 0 gives Pi_v = 0: always too small
    eta, Y, _ = rk4(rhs, Y0(s), eta_inf, h)                       # final march with the converged slope
    return {"K": K, "dPv0": s, "eta": eta, "f": Y[:, 0], "Pv": Y[:, 1],
            "edge": Y[-1, 2],                                     # dPi_v/deta at eta_inf
            "converged": abs(Y[-1, 2]) < EDGE_TOL}                # True only if Pi_v is flat at eta_inf


def solve_bsl_scalar(vel, Lam, h=H, eta_inf=ETA_INF_BSL):
    """
    Step 2 (BSL p. 612): temperature or concentration profile Pi for a given Lambda,
    using the f found in step 1.

    Eq. 19.3-29 is linear in Pi once f is known, so the shooting needs only one
    trial: march with dPi/deta(0) = 1, then divide the trial profile by its value
    at eta_inf so that Pi(inf) = 1. (This is the same operation as BSL Eq. 19.3-32.)
    """
    rhs = bsl_rhs(Lam)
    eta, Y, _ = rk4(rhs, [-vel["K"], 0.0, vel["dPv0"], 0.0, 1.0], eta_inf, h)   # trial with dPi/deta(0) = 1
    scale = 1.0 / Y[-1, 3]                                        # correction factor from the single trial
    return {"Lam": Lam, "K": vel["K"], "eta": eta,
            "Pi": scale * Y[:, 3],                                # corrected profile, Pi(eta_inf) = 1
            "dPi0": scale,                                        # corrected wall slope dPi/deta at eta = 0
            "edge": scale * Y[-1, 4]}                             # dPi/deta at eta_inf


def bsl_equation_19_3_32(vel, Lam):
    """
    BSL's own formula for the profile, Eq. 19.3-32 (BSL p. 612), evaluated by numerical integration:

        Pi(eta) = [integral from 0 to eta of exp(-Lambda * integral_0^eta' f) d(eta')] / [same integral to infinity]

    f is the velocity function from step 1. BSL also had to compute f numerically; there is no formula for it.
    The wall slope is BSL Eq. 19.3-33: dPi/deta(0) = 1 / (the integral to infinity).
    """
    eta, f = vel["eta"], vel["f"]
    inner = cumulative_trapezoid(f, eta)                          # inner integral: integral_0^eta f d(eta)
    g = np.exp(-Lam * inner)                                      # the exponential inside the outer integral
    outer = cumulative_trapezoid(g, eta)                          # outer integral from 0 to each eta (numerator)
    return {"Lam": Lam, "K": vel["K"], "eta": eta,
            "Pi": outer / outer[-1],                              # Eq. 19.3-32: divide by the value at eta_inf
            "dPi0": 1.0 / outer[-1]}                              # Eq. 19.3-33


# =============================================================================
# 2e, 2f: one (K, Lambda) case, and the convergence checks
# =============================================================================

def solve_bsl_case(K, Lam, h=H, eta_inf=ETA_INF_BSL):
    """Step 1 (velocity and f, with f(0) = -K) and step 2 (temperature or concentration) for one (K, Lambda) case."""
    vel = solve_bsl_velocity(K, h=h, eta_inf=eta_inf)
    return vel, solve_bsl_scalar(vel, Lam, h=h, eta_inf=eta_inf)


def bsl_convergence_checks(h_half=H / 2.0, eta_next=15.0):
    """
    The five convergence checks of 2d, rewritten in BSL's variables, for every 2e and 2f case.
    Pi is the temperature profile in 2e and the concentration profile in 2f.
      check 1: bisection bracket on s_v < TOL x upper end        (built into bisection(), as in 2d)
      check 2: |Pi_v(eta_inf) - 1|                              (the velocity meets its outer boundary condition)
      check 3: |dPi_v/deta(eta_inf)| and |dPi/deta(eta_inf)|     (both profiles are flat at the edge)
      check 4: change in both wall gradients, 2 dPi_v/deta(0) and 2 dPi/deta(0), when h is halved (0.01 -> 0.005)
      check 5: change in both wall gradients when eta_inf is increased from 10 to 15
    Checks 2-5 must each be below CONV_TOL.
    """
    cases = ([("2e", 0.0, Lam) for Lam in LAMBDAS_2E]                           # 2e: K = 0, Lambda = Pr
             + [("2f", K, LAMBDA_2F) for K in (-4.0, 0.0, K_EXTRA_2F, 2.0)])    # 2f: Lambda = Sc, each K (plus K = 1)
    print("\n2e/2f CONVERGENCE CHECKS (h = %g, eta_inf = %g; checks 2-5 must each be < %g; check 1 is built into bisection())"
          % (H, ETA_INF_BSL, CONV_TOL))
    print("   check 2: |Pi_v(eta_inf) - 1|    check 3: slope at eta_inf    check 4: change when h = %g    check 5: change when eta_inf = %g"
          % (h_half, eta_next))
    print("   (velocity = Pi_v and its wall gradient; Pi = temperature in 2e, concentration in 2f)")
    w = [6, 8, 6, 15, 20, 15, 20, 15, 20, 15]                                   # column widths
    print(table_row(["part", "Lambda", "K", "check 2", "check 3: velocity", "check 3: Pi", "check 4: velocity",
                     "check 4: Pi", "check 5: velocity", "check 5: Pi"], w))
    for part, K, Lam in cases:
        vel, p = solve_bsl_case(K, Lam)                                         # the chosen settings
        vel_h, p_h = solve_bsl_case(K, Lam, h=h_half)                           # half the step size
        vel_e, p_e = solve_bsl_case(K, Lam, eta_inf=eta_next)                   # longer domain
        checks = [vel["Pv"][-1] - 1.0,                                          # check 2
                  vel["edge"], p["edge"],                                       # check 3: velocity, Pi
                  2.0 * (vel_h["dPv0"] - vel["dPv0"]), 2.0 * (p_h["dPi0"] - p["dPi0"]),    # check 4: velocity, Pi
                  2.0 * (vel_e["dPv0"] - vel["dPv0"]), 2.0 * (p_e["dPi0"] - p["dPi0"])]    # check 5: velocity, Pi
        print(table_row([part, "%g" % Lam, "%g" % K] + ["%.1e %s" % (abs(c), pass_fail(c)) for c in checks], w))


# =============================================================================
# 2f: the K = 2 investigation
# =============================================================================

def k2_forced_study(eta_infs=(4.0, 6.0, 8.0, 10.0, 12.0)):
    """
    K = 2 'answers' forced onto finite domains. On each domain the shooting makes Pi_v(eta_inf) = 1,
    so it always returns a number. But the number changes every time eta_inf changes, the profile
    reaches 0.99 only at the very edge of the domain, and the velocity is still rising steeply there.
    Returns the forced velocity solutions, as (eta_inf, solution) pairs, for plot_k2_forced().
    """
    print("\n2f K = 2 FORCED ONTO FINITE DOMAINS (h = %g): the answer depends on the numerical infinity" % H)
    w = [10, 19, 20, 24, 28]                                        # column widths
    print(table_row(["eta_inf", "2 dPi_v/deta(0)", "2 dPi_AB/deta(0)", "Pi_AB = 0.99 at eta",
                     "check 3: |dPi_v/deta(inf)|"], w))
    forced = []
    for e in eta_infs:
        vel, conc = solve_bsl_case(2.0, LAMBDA_2F, eta_inf=e)       # same K, different numerical infinity
        forced.append((e, vel))
        eta99 = np.interp(0.99, conc["Pi"], conc["eta"])            # where the concentration profile reaches 0.99
        print(table_row(["%g" % e, "%.4e" % (2.0 * vel["dPv0"]), "%.4e" % (2.0 * conc["dPi0"]), "%.2f" % eta99,
                         "%.2f %s" % (abs(vel["edge"]), pass_fail(vel["edge"]))], w))
    return forced


def far_field_value(K, s, eta_far=ETA_FAR, h=H):
    """March the velocity equations from the wall with wall slope s (no shooting) and return Pi_v far away."""
    eta, Y, _ = rk4(bsl_rhs(1.0), [-K, 0.0, s, 0.0, 0.0], eta_far, h)
    return Y[-1, 1]


def no_root_sweep(K_list=(0.0, K_EXTRA_2F, K_CRIT, 2.0), slopes=np.logspace(-10.0, 1.0, 34)):
    """
    For each K, try every wall slope in 'slopes' and record where Pi_v levels off far from the wall.
    A boundary-layer solution needs Pi_v(far) = 1. For K = 2 every slope gives Pi_v(far) > 2.6.
    """
    print("\n2f K = 2: WHERE Pi_v LEVELS OFF (eta = %g) FOR EVERY WALL-SLOPE GUESS, 2 dPi_v/deta(0) = %.0e to %.0f"
          % (ETA_FAR, 2.0 * slopes[0], 2.0 * slopes[-1]))
    w = [10, 20, 21, 22, 26]                                        # column widths
    print(table_row(["K", "lowest Pi_v(far)", "highest Pi_v(far)", "lowest Pi_v(far)/K^2", "a guess reaches 1?"], w))
    sweep = {}
    for K in K_list:
        keep = slopes if K > 0 else slopes[slopes >= 1e-2]          # with K = 0, tiny slopes rise too slowly to level off
        far = np.array([far_field_value(K, s) for s in keep])
        sweep[K] = (keep, far)
        ratio = "%.5f" % (far.min() / K**2) if K > 0 else "-"
        hits = "yes" if far.min() < 1.0 < far.max() else "NO"
        if K == K_CRIT:
            hits = "only as the slope -> 0"                          # the limit itself: lowest Pi_v(far) is 1
        print(table_row(["%.4f" % K, "%.5f" % far.min(), "%.3f" % far.max(), ratio, hits], w))
    c = sweep[2.0][1].min() / 4.0                                   # lowest Pi_v(far) = c K^2, from the K = 2 row
    print("   lowest Pi_v(far) = %.5f K^2 equals 1 at K = 1/sqrt(%.5f) = %.4f (the blow-off limit)" % (c, c, 1.0 / np.sqrt(c)))
    return sweep


def blowoff_trend(K_list=(-1.0, -0.5, 0.0, 0.25, 0.5, 0.75, 1.0, 1.1, 1.2, 1.23, 1.238, 1.24, 1.3, 2.0)):
    """Velocity wall gradient as the blowing rate K increases (long domain, so the thick layers still fit)."""
    print("\n2f BLOW-OFF LIMIT: velocity wall gradient vs K (h = %g, eta_inf = %g)" % (H, ETA_INF_LONG))
    print("   literature: K = %.5f in the 2nd edition's K (BSL 2002, p. 630) = %.5f x sqrt(2) = %.4f in BSL (1960)'s K"
          % (K_CRIT_2002, K_CRIT_2002, K_CRIT))
    w = [8, 19, 28, 32]                                             # column widths
    print(table_row(["K", "2 dPi_v/deta(0)", "check 3: |dPi_v/deta(inf)|", "boundary-layer solution?"], w))
    trend = []
    for K in K_list:
        vel = solve_bsl_velocity(K, eta_inf=ETA_INF_LONG)
        ok = vel["converged"]
        if ok:
            trend.append((K, 2.0 * vel["dPv0"]))                    # keep only real solutions for the plot
        print(table_row(["%g" % K, "%.4e" % (2.0 * vel["dPv0"]), "%.1e %s" % (abs(vel["edge"]), pass_fail(vel["edge"])),
                         "yes" if ok else "NO (profile still rising at the edge)"], w))
    return np.array(trend)

# =============================================================================
# Convergence and independence studies
# =============================================================================

def fs_step_study(steps=(0.04, 0.02, 0.01, 0.005, 0.0025)):
    """Grid (step-size) independence of F''(0) for every m."""
    print("\n2d STEP-SIZE STUDY: F''(0) for each RK4 step size h (eta_inf = %.0f)" % ETA_INF_FS)
    w = [10] + [15] * len(steps) + [16]                           # column widths
    print(table_row(["m"] + ["h = %g" % h for h in steps] + ["observed order"], w))
    table = np.zeros((len(M_VALUES), len(steps)))                 # rows: m values, columns: step sizes
    for i, (m, guess) in enumerate(zip(M_VALUES, FPP0_APPROX)):
        for j, h in enumerate(steps):
            table[i, j] = solve_falkner_skan(m, guess, h=h)["fpp0"]   # same problem, different step
        e1 = abs(table[i, 0] - table[i, 1])                        # change from h = 0.04 to 0.02
        e2 = abs(table[i, 1] - table[i, 2])                        # change from h = 0.02 to 0.01
        order = np.log2(e1 / e2) if e2 > 0 else np.nan             # halving h cuts the change by 2^order (RK4: 4)
        print(table_row([M_LABELS[i]] + ["%.10f" % v for v in table[i]] + ["%.2f" % order], w))

    # Check 4: halving the step size must change F''(0) by less than CONV_TOL
    print("\n2d CHECK 4: change in F''(0) when the step size is halved (must be < %g; the chosen step is h = %g)" % (CONV_TOL, H))
    w = [10] + [22] * (len(steps) - 1)                            # column widths
    print(table_row(["m"] + ["h = %g -> %g" % (steps[j], steps[j + 1]) for j in range(len(steps) - 1)], w))
    for i in range(len(M_VALUES)):
        changes = [abs(table[i, j + 1] - table[i, j]) for j in range(len(steps) - 1)]   # each pair is a halving
        print(table_row([M_LABELS[i]] + ["%.1e %s" % (c, pass_fail(c)) for c in changes], w))
    return np.array(steps), table


def fs_domain_study(eta_infs=(10.0, 15.0, 20.0)):
    """Domain (numerical infinity) independence of F''(0), delta1 and delta2, with convergence checks 3 and 5."""
    print("\n2d DOMAIN STUDY: results for each numerical infinity eta_inf (h = %g); checks 3 and 5 must be < %g" % (H, CONV_TOL))
    w = [10, 9, 15, 21, 21, 23, 33]                                         # column widths
    print(table_row(["m", "eta_inf", "F''(0)", "delta1*sqrt(U/nu x)", "delta2*sqrt(U/nu x)",
                     "check 3: F''(eta_inf)", "check 5: change at next eta_inf"], w))
    for m, guess, label in zip(M_VALUES, FPP0_APPROX, M_LABELS):
        sols = [solve_falkner_skan(m, guess, eta_inf=e) for e in eta_infs]    # same problem, shorter or longer domain
        for k, (e, sol) in enumerate(zip(eta_infs, sols)):
            d1, d2, _ = thicknesses(sol)
            check5 = ""                                                      # the largest eta_inf has nothing to compare with
            if k + 1 < len(sols):                                            # there is a larger eta_inf to compare with
                change = abs(sols[k + 1]["fpp0"] - sol["fpp0"])              # check 5 for this eta_inf
                check5 = "%.1e %s" % (change, pass_fail(change))
            print(table_row([label, "%.1f" % e, "%.10f" % sol["fpp0"], "%.8f" % d1, "%.8f" % d2,
                             "%+.1e %s" % (sol["edge"], pass_fail(sol["edge"])), check5], w))


def fs_bracket_study(m=-0.09041, guess=0.0, starts=(0.01, 0.1, 1.0, 5.0)):
    """Independence of the starting guess (upper end of the first bracket)."""
    print("\n2d STARTING-GUESS STUDY for m = %g: F''(0) for different starting brackets [0, s_hi]" % m)
    w = [14, 18, 24]                                                # column widths
    print(table_row(["first s_hi", "F''(0)", "bisection iterations"], w))
    for s0 in starts:
        sol = solve_falkner_skan(m, guess, s_hi_start=s0)           # only the starting bracket changes
        print(table_row(["%g" % s0, "%.12f" % sol["fpp0"], "%d" % len(sol["history"])], w))


def bsl_table_check():
    """Compare 2 dPi/deta(0) with BSL (1960) Table 19.3-1 (BSL p. 614)."""
    # BSL Table 19.3-1 values of 2 Pi'(0, Lambda, K) for Lambda = 0.7, 1.0 and 2.0
    bsl_table = {1.0: (0.2067, 0.1419, 0.03423), 0.5: (0.6644, 0.6580, 0.5587), 0.0: (1.170, 1.328, 1.689),
                 -1.0: (2.288, 2.916, 4.892), -3.0: (4.765, 6.529, 12.41), -5.0: (7.402, 10.36, 20.26)}
    print("\n2e/2f CHECK AGAINST BSL (1960) TABLE 19.3-1: 2 dPi/deta(0), this code / BSL")
    w = [8, 22, 22, 22]                                             # column widths
    print(table_row(["K", "Lambda = 0.7", "Lambda = 1.0", "Lambda = 2.0"], w))
    worst = (0.0, None, None)                                       # largest relative difference, and where
    for K, row in bsl_table.items():
        vel = solve_bsl_velocity(K)                                 # step 1 for this K
        mine = [2.0 * solve_bsl_scalar(vel, Lam)["dPi0"] for Lam in (0.7, 1.0, 2.0)]   # step 2 for each Lambda
        print(table_row(["%.1f" % K] + ["%.4f / %.4g" % (a, b) for a, b in zip(mine, row)], w))
        for a, b, Lam in zip(mine, row, (0.7, 1.0, 2.0)):
            if abs(a / b - 1.0) > worst[0]:
                worst = (abs(a / b - 1.0), K, Lam)
    print("   largest difference from BSL: %.2f %% (K = %.1f, Lambda = %.1f)" % (100.0 * worst[0], worst[1], worst[2]))


# =============================================================================
# Plots
# =============================================================================

def style_axes(ax, xlabel, ylabel):
    """Common look: light grid, gray frame, dark text."""
    ax.grid(True, color=GRID, linewidth=0.8)                       # light grid behind the curves
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_color(AXIS)                                      # light gray frame
    ax.tick_params(which="both", colors=INK2, labelsize=TICK_SIZE) # major and minor ticks
    ax.set_xlabel(xlabel, color=INK, fontsize=LABEL_SIZE)
    ax.set_ylabel(ylabel, color=INK, fontsize=LABEL_SIZE)


def add_legend(ax, **options):
    """Legend on a white box, so the grid lines do not run through its text."""
    options.setdefault("fontsize", TEXT_SIZE)
    ax.legend(frameon=True, facecolor="white", edgecolor="none", framealpha=0.94, labelcolor=INK, **options)


def minus(label):
    """Write negative numbers in plot text with the typeset minus sign, the same sign the tick labels use."""
    return label.replace("-", MINUS)


def plot_fs_profiles(sols, quantity, eta_max, ylabel, filename):
    """2d plots: (eta - F) or F' versus eta for every m."""
    fig, ax = plt.subplots(figsize=(5.95, 4.45))
    for i, sol in enumerate(sols):
        y = sol["eta"] - sol["F"] if quantity == "eta_minus_F" else sol["dF"]   # quantity to plot
        style = "--" if sol["m"] < 0 else "-"                        # dashed = adverse pressure gradient (m < 0)
        ax.plot(sol["eta"], y, style, color=COLORS[i], linewidth=2.2, label="m = " + minus(M_LABELS[i]))
        if quantity == "eta_minus_F":                                # name each plateau at the right edge
            ax.text(1.02 * eta_max, np.interp(eta_max, sol["eta"], y), ("m = " if i == 0 else "") + minus(M_LABELS[i]),
                    color=INK2, fontsize=TEXT_SIZE, va="center", ha="left")
    ax.set_xlim(0.0, eta_max)                                        # abscissa range asked for in 2d
    style_axes(ax, r"$\eta = y\sqrt{U/(\nu x)}$", ylabel)
    if quantity == "eta_minus_F":
        ax.set_ylim(0.0, 3.8)
        fig.subplots_adjust(left=0.12, right=0.78, bottom=0.16, top=0.97)   # room on the right for the m labels
    else:
        ax.set_ylim(0.0, 1.05)
        add_legend(ax, loc="lower right", handlelength=1.8, labelspacing=0.3)
        fig.tight_layout()
    fig.savefig(filename, dpi=300)
    plt.close()


def plot_shooting_demo(sol_flat, filename):
    """
    The shooting idea, shown for the flat plate (m = 0): trial wall slopes s = F''(0) marched out with RK4.
    Too big: F' passes 1 (the solver stops such a trial as soon as that happens). Too small: F' levels off
    below 1. Only the converged slope from solve_falkner_skan() levels off at exactly 1.
    """
    rhs = falkner_skan_rhs(0.0)
    trials = [(0.48, "#ec4647"), (0.40, "#f29a9a"), (sol_flat["fpp0"], INK), (0.27, "#8ab8ef"), (0.20, "#257de0")]
    fig, ax = plt.subplots(figsize=(6.5, 4.55))
    ax.axhline(1.0, color=INK2, linewidth=1.2, linestyle="--", zorder=1)       # target: F' = 1 far from the wall
    ax.text(0.2, 1.02, "target", color=INK2, fontsize=TEXT_SIZE, va="bottom", ha="left")
    for s, color in trials:
        eta, Y, _ = rk4(rhs, [0.0, 0.0, s], 10.0, H)                          # the whole trial, no early stop
        converged = (color == INK)
        ax.plot(eta, Y[:, 1], color=color, linewidth=3.0 if converged else 2.2, zorder=3 if converged else 2)
        ax.text(10.15, Y[-1, 1], ("s = %.6f" if converged else "s = %.2f") % s, color=INK if converged else INK2,
                fontsize=TEXT_SIZE, fontweight="bold" if converged else "normal", va="center", ha="left")
        if Y[-1, 1] > 1.0:                                                    # too big: where the solver stops it
            i = np.argmax(Y[:, 1] > 1.0)
            ax.plot(eta[i], Y[i, 1], "o", markersize=8, markerfacecolor="white", markeredgecolor=color,
                    markeredgewidth=2, zorder=4)
    ax.text(7.5, 1.205, "too big", color=INK2, fontsize=TEXT_SIZE, ha="center", va="center")
    ax.text(7.5, 0.935, "converged", color=INK, fontsize=TEXT_SIZE, ha="center", va="center")
    ax.text(7.5, 0.79, "too small", color=INK2, fontsize=TEXT_SIZE, ha="center", va="center")
    ax.annotate("stopped early:\n" + r"$F'$ passed 1", xy=(2.75, 0.985), xytext=(4.7, 0.32), fontsize=TEXT_SIZE,
                color=INK2, arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.1, mutation_scale=11))
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 1.35)
    style_axes(ax, r"$\eta$", r"$F' = u/U$")
    fig.subplots_adjust(left=0.11, right=0.76, bottom=0.15, top=0.97)       # room on the right for the s labels
    fig.savefig(filename, dpi=300)
    plt.close()


def plot_shooting_convergence(sols, filename):
    """Error in F''(0) at every bisection iteration (shooting convergence history)."""
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    for i, sol in enumerate(sols):
        err = np.abs(np.array(sol["history"]) - sol["fpp0"])      # distance of each midpoint from the final answer
        err = np.maximum(err, 1e-16)                               # keep exact hits visible on the log scale
        style = "--" if sol["m"] < 0 else "-"
        ax.semilogy(np.arange(1, len(err) + 1), err, style, color=COLORS[i], linewidth=1.8,
                    label="m = " + minus(M_LABELS[i]))
    ax.axhline(TOL, color=INK2, linewidth=1.2, linestyle=":")      # the stopping tolerance
    ax.text(1, TOL * 0.03, r"stopping tolerance: bracket < $10^{%d}$ $\times$ upper end" % round(np.log10(TOL)),
            color=INK2, fontsize=TEXT_SIZE, va="top")                 # below the line, where no curve is yet
    style_axes(ax, "bisection iteration", r"$|F''(0)_{\mathrm{iteration}} - F''(0)_{\mathrm{final}}|$")
    add_legend(ax, ncol=2, loc="upper right", fontsize=TEXT_SIZE - 1)
    fig.tight_layout()
    fig.savefig(filename, dpi=300)
    plt.close()


def plot_step_study(steps, table, filename):
    """Change in F''(0) versus step size, compared with the RK4 slope of 4."""
    fig, ax = plt.subplots(figsize=(5.9, 4.3))
    for i in range(len(M_VALUES)):
        err = np.abs(table[i, :-1] - table[i, -1])                 # compare with the finest step
        err[err < 1e-13] = np.nan                                  # differences at round-off level are not drawn
        style = "--" if M_VALUES[i] < 0 else "-"
        ax.loglog(steps[:-1], err, style, marker="o", markersize=6.5, color=COLORS[i], linewidth=2.0,
                  label="m = " + minus(M_LABELS[i]))
    h_ref = np.array([steps[0], steps[-2]])
    ax.loglog(h_ref, 5e-7 * (h_ref / steps[0])**4, color=INK, linewidth=1.4, linestyle=":",
              label="slope 4 (RK4)")                               # reference line with slope 4
    ax.set_xticks(steps[:-1])                                      # one tick per step size, written as a number
    ax.set_xticks([], minor=True)
    ax.set_xticklabels(["%g" % h for h in steps[:-1]])
    ax.set_ylim(5e-14, 1e-2)                                       # room above the lines for the legend
    style_axes(ax, "RK4 step size $h$", r"$|F''(0)_h - F''(0)_{h = %g}|$" % steps[-1])
    add_legend(ax, ncol=2, loc="upper left", fontsize=TEXT_SIZE - 1.5, handlelength=1.8, columnspacing=1.0)
    fig.tight_layout()
    fig.savefig(filename, dpi=300)
    plt.close()


def plot_bsl(profiles, labels, ylabel, filename, bsl_formula, styles=None):
    """2e/2f plots in the format of BSL (1960) Fig. 19.3-2, with BSL's Lambda = 0.72, K = 0 solution overlaid."""
    fig, ax = plt.subplots(figsize=(7.55, 4.75))
    for i, (p, lab) in enumerate(zip(profiles, labels)):
        ls = "-" if styles is None else styles[i]
        ax.plot(p["eta"], p["Pi"], ls, color=COLORS[i], linewidth=2.4, label=lab)
    if BSL_OVERLAY in ("equation", "both"):                        # BSL's formula, Eq. 19.3-32 (Lambda = 0.72, K = 0)
        ax.plot(bsl_formula["eta"], bsl_formula["Pi"], ":", color=INK, linewidth=2.0, label="BSL Eq. 19.3-32")
    if BSL_OVERLAY in ("digitized", "both"):                       # BSL's printed curve, Fig. 19.3-2 (Lambda = 0.72, K = 0)
        ax.plot(BSL_ETA, BSL_PI, "o", markersize=7, markerfacecolor="white", markeredgecolor=INK,
                markeredgewidth=1.4, label="BSL Fig. 19.3-2")
    ax.set_xlim(0.0, 4.0)                                          # same window as Fig. 19.3-2
    ax.set_ylim(0.0, 1.0)
    ax.set_xticks(np.arange(0.0, 4.01, 0.4))                       # BSL tick labels every 0.4
    ax.set_xticks(np.arange(0.0, 4.01, 0.2), minor=True)           # BSL grid every 0.2
    ax.set_yticks(np.arange(0.0, 1.01, 0.2))                       # tick labels every 0.2
    ax.set_yticks(np.arange(0.0, 1.01, 0.1), minor=True)           # BSL grid every 0.1
    ax.grid(True, which="minor", color=GRID, linewidth=0.6)
    style_axes(ax, r"$\eta_B = \frac{y}{2}\sqrt{v_\infty/(\nu x)}$  (BSL Eq. 19.3-25)", ylabel)
    add_legend(ax, loc="lower right", handlelength=2.0, labelspacing=0.3)
    fig.tight_layout()
    fig.savefig(filename, dpi=300)
    plt.close()


def plot_k2_forced(forced, vel_k1, filename):
    """
    2f, K = 2 forced onto finite domains (the cases of k2_forced_study): each 'profile' stays near zero and
    then rises to Pi_v = 1 only at the edge of its own domain. The converged K = 1 profile levels off
    inside the domain.
    """
    fig, ax = plt.subplots(figsize=(6.6, 4.6))
    ax.plot(vel_k1["eta"], vel_k1["Pv"], "--", color=COLORS[2], linewidth=2.4)
    ax.text(1.45, 0.56, "K = 1", color=INK, fontsize=TEXT_SIZE, ha="right", va="center")
    for e, vel in forced:
        ax.plot(vel["eta"], vel["Pv"], color=COLORS[7], linewidth=2.4)
        ax.plot(vel["eta"][-1], vel["Pv"][-1], "o", markersize=7, color=COLORS[7])
        ax.text(e, 1.03, "%g" % e, color=INK, fontsize=TEXT_SIZE, ha="center", va="bottom")
    ax.text(0.2, 1.135, r"K = 2 forced, domain edge $\eta_{B\infty}$:", color=INK, fontsize=TEXT_SIZE,
            ha="left", va="bottom")
    ax.text(4.85, 0.45, "K = 2", color=INK, fontsize=TEXT_SIZE, ha="center", va="center")
    ax.set_xlim(0.0, 12.6)
    ax.set_ylim(0.0, 1.25)
    ax.set_yticks(np.arange(0.0, 1.01, 0.2))
    style_axes(ax, r"$\eta_B$", r"$\Pi_v = v_x/v_\infty$")
    fig.tight_layout()
    fig.savefig(filename, dpi=300)
    plt.close()


def plot_k2(trend, sweep, filename):
    """
    2f, K = 2. Left: the velocity wall gradient falls to zero at the blow-off limit K = 1.2385 (shaded:
    no boundary-layer solution). Right: where Pi_v levels off far from the wall, for every wall-slope guess.
    A solution is a guess that lands on Pi_v = 1. K = 0 and K = 1 cross that target once; K = 2 stays above 2.6.
    """
    fig, (axl, axr) = plt.subplots(1, 2, figsize=(11.9, 4.0))
    axl.axvspan(K_CRIT, 2.2, color=COLORS[7], alpha=0.08, linewidth=0)             # beyond the limit: no solution
    axl.plot(trend[:, 0], trend[:, 1], "o-", color=INK, linewidth=2.0, markersize=5.5, label="converged solutions")
    axl.axvline(K_CRIT, color=INK2, linewidth=1.3, linestyle=":")
    axl.text(K_CRIT + 0.05, 2.55, "blow-off limit\nK = %.4f" % K_CRIT, color=INK, fontsize=TEXT_SIZE, ha="left", va="top")
    axl.plot([2.0], [0.0], "X", color=COLORS[7], markersize=13, markeredgecolor="white", markeredgewidth=1.2,
             zorder=5, label="K = 2: no solution")
    axl.set_xlim(-1.1, 2.15)
    axl.set_ylim(-0.12, 3.1)
    style_axes(axl, "K  (BSL Eq. 19.3-28a)", r"$2\,d\Pi_v/d\eta_B$ at the wall")
    add_legend(axl, loc="upper right", bbox_to_anchor=(0.70, 0.99))  # above the curve, left of the limit
    names = {0.0: "K = 0", K_EXTRA_2F: "K = 1", K_CRIT: "K = %.4f (limit)" % K_CRIT, 2.0: "K = 2"}
    colors = {0.0: COLORS[1], K_EXTRA_2F: COLORS[2], K_CRIT: COLORS[3], 2.0: COLORS[7]}
    for K, (slopes, far) in sweep.items():
        axr.plot(2.0 * slopes, far, color=colors[K], linewidth=2.4, label=names[K])
    for K in (0.0, K_EXTRA_2F):                                    # the one guess that lands on the target
        axr.plot([2.0 * solve_bsl_velocity(K)["dPv0"]], [1.0], "o", color=colors[K], markersize=9.5,
                 markeredgecolor="white", markeredgewidth=1.5, zorder=5)
    axr.axhline(1.0, color=INK, linewidth=1.2, linestyle="--")
    axr.text(3e-10, 1.12, r"target: $\Pi_v$ = 1", color=INK, fontsize=TEXT_SIZE)
    axr.set_xscale("log")
    axr.set_yscale("log")
    axr.set_xlim(1e-10, 30.0)
    axr.set_ylim(0.05, 20.0)
    style_axes(axr, r"wall-slope guess  $2\,d\Pi_v/d\eta_B(0)$", r"$\Pi_v$ far from the wall ($\eta_B$ = %g)" % ETA_FAR)
    add_legend(axr, loc="lower left", labelspacing=0.3)
    fig.tight_layout(w_pad=2.0)
    fig.savefig(filename, dpi=300)
    plt.close()


# =============================================================================
# Main driver
# =============================================================================

def main():
    # ---------------------------------------------------------------- 2d ----
    # Solve the Falkner-Skan equation for every m (shooting on F''(0))
    sols = [solve_falkner_skan(m, g) for m, g in zip(M_VALUES, FPP0_APPROX)]

    # Table for 2d: refined F''(0), delta1 and delta2, convergence checks 1-3, and where u/U reaches 0.99
    print("2d RESULTS (h = %g, eta_inf = %g)" % (H, ETA_INF_FS))
    print("   check 1 (bisection bracket < %g x s_hi) is built into bisection(): it only returns once it holds" % TOL)
    print("   checks 2 and 3 must be < %g" % CONV_TOL)
    w = [10, 16, 17, 22, 22, 27, 23, 22, 20]                              # column widths
    print(table_row(["m", "F''(0) approx", "F''(0) refined", "delta1*sqrt(U/nu x)", "delta2*sqrt(U/nu x)",
                     "delta2 (direct integral)", "check 2: |F'(inf)-1|", "check 3: |F''(inf)|", "u/U = 0.99 at eta"], w))
    for sol, g, label in zip(sols, FPP0_APPROX, M_LABELS):
        d1, d2, d2_direct = thicknesses(sol)
        eta99 = np.interp(0.99, sol["dF"], sol["eta"])                    # boundary-layer thickness (u/U = 0.99)
        print(table_row([label, "%g" % g, "%.6f" % sol["fpp0"], "%.5f" % d1, "%.5f" % d2, "%.5f" % d2_direct,
                         "%.1e %s" % (abs(sol["residual"]), pass_fail(sol["residual"])),
                         "%.1e %s" % (abs(sol["edge"]), pass_fail(sol["edge"])), "%.2f" % eta99], w))

    # Plots for 2d (and the shooting picture for the presentation, from the m = 0 solution)
    plot_fs_profiles(sols, "eta_minus_F", 10.0, r"$\eta - F$", "DiPietrantonio_ME5130_Final_P2d_eta_minus_F.png")
    plot_fs_profiles(sols, "dF", 8.0, r"$dF/d\eta = u/U$", "DiPietrantonio_ME5130_Final_P2d_Fprime.png")
    plot_shooting_convergence(sols, "DiPietrantonio_ME5130_Final_P2d_shooting_convergence.png")
    plot_shooting_demo(sols[M_VALUES.index(0.0)], "DiPietrantonio_ME5130_Final_P2d_shooting_demo.png")

    # Separation point (zero wall shear) and F''(0) just before it
    separation_study()

    # Step-size, domain and starting-guess independence for 2d (convergence checks 4 and 5)
    if RUN_STUDIES:
        steps, table = fs_step_study()
        plot_step_study(steps, table, "DiPietrantonio_ME5130_Final_P2d_step_study.png")
        fs_domain_study()
        fs_bracket_study()

    # ---------------------------------------------------------------- 2e ----
    # Step 1: velocity profile and f for K = 0; step 2: temperature profile for each Pr
    vel0 = solve_bsl_velocity(K_2E)
    temps = [solve_bsl_scalar(vel0, Lam) for Lam in LAMBDAS_2E]
    eta99_v = np.interp(0.99, vel0["Pv"], vel0["eta"])                    # where the velocity profile reaches 0.99
    fpp0_flat = sols[M_VALUES.index(0.0)]["fpp0"]                         # F''(0) of the 2d flat plate (m = 0)
    print("\n2e RESULTS (K = 0, h = %g, eta_inf = %g; every eta here is BSL's eta)" % (H, ETA_INF_BSL))
    print("   Step 1, velocity (Lambda = 1):")
    print("      2 dPi_v/deta(0) = %.5f   (check: 4 x F''(0) of the 2d flat plate = 4 x %.6f = %.5f)"
          % (2.0 * vel0["dPv0"], fpp0_flat, 4.0 * fpp0_flat))
    print("      Pi_v = 0.99 at eta = %.2f   (velocity boundary-layer thickness delta, used for delta_T/delta below)" % eta99_v)
    print("      |dPi_v/deta(inf)| = %.1e   (the velocity profile is flat at the edge)" % abs(vel0["edge"]))
    print("   Step 2, temperature (one row per Lambda = Pr):")
    w = [8, 18, 13, 13, 21, 16, 16, 20]                                   # column widths
    print(table_row(["Lambda", "2 dPi_T/deta(0)", "Pohlhausen", "difference", "Pi_T = 0.99 at eta",
                     "delta_T/delta", "Lambda^(-1/3)", "|dPi_T/deta(inf)|"], w))
    for p in temps:
        eta99 = np.interp(0.99, p["Pi"], p["eta"])                        # where the temperature profile reaches 0.99
        pohl = 1.328 * p["Lam"]**(1.0 / 3.0)                              # 2 x BSL Eq. 19.3-44 (= 4 x 0.332 Pr^(1/3) in Set 4)
        print(table_row(["%g" % p["Lam"], "%.5f" % (2.0 * p["dPi0"]), "%.5f" % pohl,
                         "%+.1f %%" % (100.0 * (2.0 * p["dPi0"] / pohl - 1.0)), "%.2f" % eta99,
                         "%.2f" % (eta99 / eta99_v), "%.2f" % p["Lam"]**(-1.0 / 3.0), "%.1e" % abs(p["edge"])], w))
    p072 = temps[LAMBDAS_2E.index(0.72)]                                  # the Lambda = 0.72 profile
    bsl072 = bsl_equation_19_3_32(vel0, 0.72)                             # BSL's formula, Eq. 19.3-32, same f
    print("   Check of the Lambda = 0.72 row, computed again with BSL's formula (Eq. 19.3-32/33, same f):")
    print("      2 dPi_T/deta(0) = %.5f   (shooting: %.5f)" % (2.0 * bsl072["dPi0"], 2.0 * p072["dPi0"]))
    print("      largest difference between the two Pi_T curves = %.1e" % np.abs(bsl072["Pi"] - p072["Pi"]).max())
    dev = np.interp(BSL_ETA, p072["eta"], p072["Pi"]) - BSL_PI            # this code minus BSL at the digitized points
    print("   Check of the Lambda = 0.72 row against BSL's printed curve (%d points read off Fig. 19.3-2, including the origin):" % len(BSL_ETA))
    print("      largest difference in Pi_T = %.4f" % np.abs(dev).max())
    plot_bsl(temps, [r"$\Lambda$ = Pr = %g" % L for L in LAMBDAS_2E], r"$\Pi_T = (T - T_0)/(T_\infty - T_0)$",
             "DiPietrantonio_ME5130_Final_P2e_temperature.png", bsl072)

    # ---------------------------------------------------------------- 2f ----
    # For each K: step 1 (velocity and f, with f(0) = -K), check that it converged, then step 2 (concentration)
    concs, labels, styles = [], [], []
    vel_k1 = None                                                         # BSL's blowing case, kept for the K = 2 plot
    print("\n2f RESULTS (Lambda = Sc = %g, h = %g, eta_inf = %g; every eta here is BSL's eta)" % (LAMBDA_2F, H, ETA_INF_BSL))
    w = [16, 18, 19, 22, 28]                                              # column widths
    print(table_row(["K", "2 dPi_v/deta(0)", "2 dPi_AB/deta(0)", "Pi_AB = 0.99 at eta", "check 3: |dPi_v/deta(inf)|"], w))
    for K in K_VALUES_2F + [K_EXTRA_2F]:
        vel, p = solve_bsl_case(K, LAMBDA_2F)
        if not vel["converged"]:                                          # velocity still rising at the edge: no solution
            print(table_row(["%g" % K, "-", "-", "-", "%.2f %s" % (abs(vel["edge"]), pass_fail(vel["edge"]))], w)
                  + "   <- no boundary-layer solution (blow-off)")
            continue
        eta99 = np.interp(0.99, p["Pi"], p["eta"])                        # concentration boundary-layer thickness
        concs.append(p)
        labels.append(minus("K = %g" % K) + (" (suction)" if K < 0 else " (blowing)" if K > 0 else ""))
        styles.append("--" if K == K_EXTRA_2F else "-")
        if K == K_EXTRA_2F:
            vel_k1 = vel
        print(table_row(["%g" % K + (" (extra)" if K == K_EXTRA_2F else ""), "%.5f" % (2.0 * vel["dPv0"]),
                         "%.5f" % (2.0 * p["dPi0"]), "%.2f" % eta99, "%.1e %s" % (abs(vel["edge"]), pass_fail(vel["edge"]))], w))
    plot_bsl(concs, labels, r"$\Pi_{AB} = (x_A - x_{A0})/(x_{A\infty} - x_{A0})$",
             "DiPietrantonio_ME5130_Final_P2f_concentration.png", bsl072, styles=styles)

    # 2f: why K = 2 has no solution
    forced = k2_forced_study()                                            # a forced K = 2 answer changes with eta_inf
    plot_k2_forced(forced, vel_k1, "DiPietrantonio_ME5130_Final_P2f_K2_forced.png")
    sweep = no_root_sweep()                                               # no wall-slope guess gives Pi_v = 1 far away
    trend = blowoff_trend()                                               # the wall gradient falls to zero at K = 1.2385
    plot_k2(trend, sweep, "DiPietrantonio_ME5130_Final_P2f_K2.png")

    # Checks for 2e and 2f: BSL Table 19.3-1 and the convergence checks of every 2e and 2f case
    if RUN_STUDIES:
        bsl_table_check()
        bsl_convergence_checks()

    #plt.show()

if __name__ == "__main__":
    main()