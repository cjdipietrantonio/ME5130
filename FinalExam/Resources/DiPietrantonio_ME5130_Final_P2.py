"""
DiPietrantonio_ME5130_Final_P2.py

ME 5130 Advanced Heat and Mass Transfer, Fall 2026
Final Assessment, Problem 2d, 2e and 2f

2d  Falkner-Skan (wedge) flow, in the variables of
    ME5130_LectureNotes_Set04_LaminarBoundaryLayers.pdf (PDF p. 33):

        F''' + (m + 1)/2 F F'' + m (1 - F'^2) = 0
        F(0) = 0,  F'(0) = 0,  F'(inf) = 1

    with eta = y sqrt(U / (nu x)) and F' = u / U.

2e, 2f  BSL (1960) Eqs. 19.3-27 to 19.3-31
    (ME5130_LectureNotes_Set05_HMTBoundaryLayerSolution.pdf, PDF pp. 2-3 = BSL pp. 611-612):

        f = -K + integral_0^eta 2 Pi_v d(eta)      (19.3-27)
        -Lambda f dPi/deta = d2Pi/deta2            (19.3-29)
        Pi(0) = 0,  Pi(inf) = 1                    (19.3-30, 19.3-31)

    with BSL's eta = (y/2) sqrt(v_inf / (nu x))   (Eq. 19.3-25).
    BSL's eta is HALF of the 2d eta.
    That PDF is a scan of BSL (1960) pp. 608-619, so "BSL p. ..." in this
    script means a page in it.
    The 2e and 2f plots overlay BSL's own Lambda = 0.72, K = 0 solution, computed
    from BSL Eq. 19.3-32 and/or read off BSL Fig. 19.3-2 (setting BSL_OVERLAY).

Method (shooting): each boundary-value problem is turned into an
initial-value problem. The unknown slope at the wall is guessed, the ODEs are
marched out to a large eta ("numerical infinity") with a fixed-step
4th-order Runge-Kutta (RK4) method, and the guess is corrected by bisection
until the outer boundary condition is met.

K = 2 investigation (asked for by the professor): K = 2 is past the blow-off
limit K_crit = 1.2385, so it has no boundary-layer solution. The script
  (a), (b) forces a K = 2 answer onto finite domains and shows that it passes a
           grid study but changes with every numerical infinity,
  (c)      tries every wall-slope guess and shows none reaches Pi_v = 1,
  (d)      finds K_crit a second way, from the free mixing layer,
  (e)      repeats the forced answer with a collocation solver (like bvp4c).
Literature: Emmons & Leigh (1954), ARC CP-157 (the 2nd edition's footnote, p. 630);
Klemp & Acrivos (1972), J. Fluid Mech. 51, 337-356.
The 2nd edition's K (BSL 2002, Eq. 20.2-37, p. 629) is K = (v_0/v_inf) sqrt(2 v_inf x / nu),
which is BSL (1960)'s K (Eq. 19.3-28a) divided by sqrt(2). So its limit 0.87574 is
1.2385 in BSL (1960)'s K.

Running the script prints every table used in the write-up and saves the
figures as 300 dpi PNG files. Run time is about 75 s with RUN_STUDIES = True
(about 25 s with RUN_STUDIES = False).
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_bvp     # only for the K = 2 cross-check (works like MATLAB's bvp4c)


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
K_2E = 0.0

# 2f: concentration profiles with mass transfer at the wall
LAMBDA_2F = 0.72                        # Lambda = Sc
K_VALUES_2F = [-4.0, 0.0, 2.0]
K_EXTRA_2F = 1.0                        # BSL's own blowing case (Fig. 19.3-2), added because K = 2 has no solution


# =============================================================================
# Numerical settings
# =============================================================================

H = 0.01                 # RK4 step size in eta (same for every case)
ETA_INF_FS = 15.0        # numerical infinity for 2d (eta = y sqrt(U/(nu x)))
ETA_INF_BSL = 10.0       # numerical infinity for 2e, 2f (BSL eta = half of the 2d eta)
TOL = 1e-12              # bisection stops when the bracket width < TOL * (upper end)
EDGE_TOL = 1e-6          # a converged profile must be flat at eta_inf: |slope| < EDGE_TOL
RUN_STUDIES = True       # False skips the step / domain / bracket studies (faster run)
BSL_OVERLAY = "both"     # BSL's Lambda = 0.72, K = 0 curve on the 2e/2f plots:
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
# Convergence and independence studies
# =============================================================================

def fs_step_study(steps=(0.04, 0.02, 0.01, 0.005, 0.0025)):
    """Grid (step-size) independence of F''(0) for every m."""
    print("\n2d STEP-SIZE STUDY: F''(0) for each RK4 step size h (eta_inf = %.0f)" % ETA_INF_FS)
    print(" m          " + "".join("   h = %-8g" % h for h in steps) + "  observed order")
    table = np.zeros((len(M_VALUES), len(steps)))                 # rows: m values, columns: step sizes
    for i, (m, guess) in enumerate(zip(M_VALUES, FPP0_APPROX)):
        for j, h in enumerate(steps):
            table[i, j] = solve_falkner_skan(m, guess, h=h)["fpp0"]   # same problem, different step
        e1 = abs(table[i, 0] - table[i, 1])                        # change from h = 0.04 to 0.02
        e2 = abs(table[i, 1] - table[i, 2])                        # change from h = 0.02 to 0.01
        order = np.log2(e1 / e2) if e2 > 0 else np.nan             # halving h cuts the change by 2^order (RK4: 4)
        print(" %-9s" % M_LABELS[i] + "".join("  %.10f" % v for v in table[i]) + "   %.2f" % order)
    return np.array(steps), table


def fs_domain_study(eta_infs=(10.0, 15.0, 20.0)):
    """Domain (numerical infinity) independence of F''(0), delta1 and delta2."""
    print("\n2d DOMAIN STUDY: results for each numerical infinity eta_inf (h = %g)" % H)
    print(" m          eta_inf   F''(0)          delta1*sqrt(U/nu x)  delta2*sqrt(U/nu x)  F''(eta_inf)")
    for m, guess, label in zip(M_VALUES, FPP0_APPROX, M_LABELS):
        for e in eta_infs:
            sol = solve_falkner_skan(m, guess, eta_inf=e)           # same problem, longer or shorter domain
            d1, d2, _ = thicknesses(sol)
            print(" %-9s  %5.1f    %.10f   %.8f           %.8f           %+.1e" % (label, e, sol["fpp0"], d1, d2, sol["edge"]))


def fs_bracket_study(m=-0.09041, guess=0.0, starts=(0.01, 0.1, 1.0, 5.0)):
    """Independence of the starting guess (upper end of the first bracket)."""
    print("\n2d STARTING-GUESS STUDY for m = %g: F''(0) for different starting brackets [0, s_hi]" % m)
    for s0 in starts:
        sol = solve_falkner_skan(m, guess, s_hi_start=s0)           # only the starting bracket changes
        print("   first s_hi = %-5g ->  F''(0) = %.12f   (%d bisection iterations)" % (s0, sol["fpp0"], len(sol["history"])))


def bsl_table_check():
    """Compare 2 dPi/deta(0) with BSL (1960) Table 19.3-1 (BSL p. 614)."""
    # BSL Table 19.3-1 values of 2 Pi'(0, Lambda, K) for Lambda = 0.7, 1.0 and 2.0
    bsl_table = {1.0: (0.2067, 0.1419, 0.03423), 0.5: (0.6644, 0.6580, 0.5587), 0.0: (1.170, 1.328, 1.689),
                 -1.0: (2.288, 2.916, 4.892), -3.0: (4.765, 6.529, 12.41), -5.0: (7.402, 10.36, 20.26)}
    print("\n2e/2f CHECK AGAINST BSL (1960) TABLE 19.3-1: 2 dPi/deta(0), this code / BSL")
    print("    K      Lambda = 0.7          Lambda = 1.0          Lambda = 2.0")
    for K, row in bsl_table.items():
        vel = solve_bsl_velocity(K)                                 # step 1 for this K
        mine = [2.0 * solve_bsl_scalar(vel, Lam)["dPi0"] for Lam in (0.7, 1.0, 2.0)]   # step 2 for each Lambda
        print("  %5.1f   " % K + "   ".join("%8.4f / %-8.4g" % (a, b) for a, b in zip(mine, row)))


def bsl_domain_study(K_list=(-4.0, 0.0, 1.0, 2.0), eta_infs=(6.0, 8.0, 10.0, 12.0)):
    """Domain independence of the BSL velocity solution; exposes the blow-off at K = 2."""
    print("\n2f DOMAIN STUDY of the velocity solution: dPi_v/deta at the wall and at eta_inf")
    print("    K    eta_inf    dPi_v/deta(0)       dPi_v/deta(eta_inf)   flat at eta_inf?")
    for K in K_list:
        for e in eta_infs:
            vel = solve_bsl_velocity(K, eta_inf=e)                  # same K, different numerical infinity
            print("  %5.1f   %5.1f     %.10e    %+.3e            %s" % (K, e, vel["dPv0"], vel["edge"], vel["converged"]))


def blowoff_trend(K_list=(0.0, 0.5, 1.0, 1.2, 1.23, 1.238, 1.24, 1.3, 2.0)):
    """Wall slope of the velocity profile as the blowing rate K increases (eta_inf = 16)."""
    print("\n2f BLOW-OFF CHECK: velocity wall slope vs K (eta_inf = 16)")
    for K in K_list:
        vel = solve_bsl_velocity(K, eta_inf=16.0)                   # long domain so thick layers still fit
        status = "converged" if vel["converged"] else "NO boundary-layer solution (profile not flat at eta_inf)"
        print("   K = %-6g  2 dPi_v/deta(0) = %.4e   %s" % (K, 2.0 * vel["dPv0"], status))


# =============================================================================
# 2f: the K = 2 investigation (the professor asked us to investigate and report)
# =============================================================================

def forced_k2(eta_inf, K=2.0, Lam=LAMBDA_2F, h=H):
    """
    A K = 2 'answer' forced onto a finite domain: shooting makes Pi_v(eta_inf) = 1 exactly,
    then the concentration profile is scaled to reach 1 at the same eta_inf.
    Returns the velocity and concentration results (same dictionaries as the normal solvers).
    """
    vel = solve_bsl_velocity(K, h=h, eta_inf=eta_inf)              # always 'converges' on a finite domain
    conc = solve_bsl_scalar(vel, Lam, h=h, eta_inf=eta_inf)         # Pi_AB forced to 1 at eta_inf
    return vel, conc


def k2_forced_study(eta_infs=(3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0),
                    steps=(0.1, 0.05, 0.02, 0.01, 0.005), eta_fixed=4.0):
    """
    (a) Grid study at one fixed eta_inf: the forced K = 2 answer settles as h shrinks,
        so a grid study alone makes it look converged.
    (b) Domain study: the forced answer changes every time eta_inf changes,
        Pi_AB reaches 0.99 exactly at eta_inf, and the velocity is still rising steeply there.
    """
    print("\n2f K = 2 INVESTIGATION (a): forced answer at eta_inf = %g, five step sizes" % eta_fixed)
    print("      h      2 dPi_v/deta(0)     2 dPi_AB/deta(0)")
    for h in steps:
        vel, conc = forced_k2(eta_fixed, h=h)
        print("   %-6g   %.8e     %.8e" % (h, 2.0 * vel["dPv0"], 2.0 * conc["dPi0"]))
    print("\n2f K = 2 INVESTIGATION (b): forced answer for seven numerical infinities (h = %g)" % H)
    print("   eta_inf   2 dPi_v/deta(0)   2 dPi_AB/deta(0)   Pi_AB = 0.99 at   dPi_v/deta at eta_inf")
    for e in eta_infs:
        vel, conc = forced_k2(e)
        i99 = np.argmax(conc["Pi"] >= 0.99)                         # first grid point with Pi_AB >= 0.99
        print("   %5.1f     %.4e        %.4e         %6.2f            %.3f"
              % (e, 2.0 * vel["dPv0"], 2.0 * conc["dPi0"], conc["eta"][i99], vel["edge"]))


def far_field_value(K, s, eta_max=40.0, h=H):
    """
    March the velocity equations from the wall with the wall slope s (no shooting, no target)
    out to eta_max, where the profile has leveled off, and return Pi_v there and the final slope.
    """
    rhs = bsl_rhs(1.0)                                              # velocity part: Lambda = 1
    eta, Y, _ = rk4(rhs, [-K, 0.0, s, 0.0, 0.0], eta_max, h)
    return Y[-1, 1], abs(Y[-1, 2])                                  # Pi_v far away, and how flat it is


def no_root_sweep(K_list=(0.0, 1.0, 1.2385, 2.0), slopes=np.logspace(-10.0, 1.0, 34)):
    """
    For each K, try every wall slope in 'slopes' and record Pi_v far from the wall.
    A real solution needs Pi_v(far) = 1. For K = 2 every slope gives Pi_v(far) > 2.6.
    """
    out = {}
    print("\n2f K = 2 INVESTIGATION (c): Pi_v far from the wall for each wall-slope guess")
    for K in K_list:
        keep = slopes if K > 0 else slopes[slopes >= 1e-2]          # K = 0 rises too slowly for tiny slopes
        far = np.array([far_field_value(K, s)[0] for s in keep])
        out[K] = (keep, far)
        crosses = np.any(far < 1.0) and np.any(far > 1.0)            # does any guess hit the target 1?
        print("   K = %-7g lowest Pi_v(far) = %.5f   highest = %.3f   a guess reaches 1: %s"
              % (K, far.min(), far.max(), "yes" if crosses else "NO"))
    return out


def mixing_layer_kcrit(eps=1e-10, zeta_max=45.0, h=H):
    """
    The blow-off limit from the free mixing layer, the shape a boundary layer takes when it is
    blown off to infinity: the same velocity equations, but with still blown gas on one side
    (f -> -a, Pi_v -> 0) and the stream on the other (Pi_v -> 1).
    Start on the blown-gas side on the decaying mode Pi_v ~ (eps/2) exp(a zeta), march, and read
    Pi_v far away. The scaling f -> lam f(lam zeta) gives Pi_v(far) = c a^2, so one march with
    a = 1 gives c, and the a that makes Pi_v(far) = 1 is K_crit = 1/sqrt(c).
    """
    a = 1.0
    rhs = bsl_rhs(1.0)
    Y0 = [-a + eps / a, eps / 2.0, a * eps / 2.0, 0.0, 0.0]         # f, Pi_v, dPi_v/deta on the decaying mode
    zeta, Y, _ = rk4(rhs, Y0, zeta_max, h)
    c = Y[-1, 1] / a**2                                            # Pi_v far away = c a^2
    K_crit = 1.0 / np.sqrt(c)
    print("\n2f K = 2 INVESTIGATION (d): blow-off limit from the free mixing layer")
    # 2nd-edition units: BSL (2002) Eq. 20.2-37 defines K = (v_0/v_inf) sqrt(2 v_inf x / nu),
    # which is BSL (1960)'s K divided by sqrt(2). Its footnote (p. 630) lists 0.87574.
    print("   Pi_v(far) = %.6f a^2   ->   K_crit = %.6f   (2nd-edition units: %.6f)"
          % (c, K_crit, K_crit / np.sqrt(2.0)))
    return K_crit


def bvp_check(K_list=(-4.0, 0.0, 1.0, 2.0), eta_infs=(4.0, 6.0, 8.0, 10.0)):
    """
    The same velocity problem solved a completely different way: collocation with scipy's
    solve_bvp (it works like MATLAB's bvp4c). It reports 'success' for K = 2 on every domain,
    but its K = 2 answer changes with the domain exactly like the shooting answer.
    """
    def rhs(eta, Y):                                               # Y = [f, Pi_v, dPi_v/deta]
        return np.vstack([2.0 * Y[1], Y[2], -Y[0] * Y[2]])
    print("\n2f K = 2 INVESTIGATION (e): collocation solver (solve_bvp, like bvp4c), tol = 1e-8")
    print("    K    eta_inf  success   2 dPi_v/deta(0)     dPi_v/deta at eta_inf")
    for K in K_list:
        for e in eta_infs:
            bc = lambda Ya, Yb: np.array([Ya[0] + K, Ya[1], Yb[1] - 1.0])   # f(0) = -K, Pi_v(0) = 0, Pi_v(eta_inf) = 1
            eta = np.linspace(0.0, e, 400)
            guess = np.vstack([-K + 2.0 * np.log(np.cosh(eta)), np.tanh(eta), 1.0 / np.cosh(eta)**2])
            sol = solve_bvp(rhs, bc, eta, guess, tol=1e-8, max_nodes=500000)
            print("  %5.1f   %5.1f    %-5s     %.8e      %.2e" % (K, e, sol.success, 2.0 * sol.y[2, 0], sol.y[2, -1]))


# =============================================================================
# Plots
# =============================================================================

def style_axes(ax, xlabel, ylabel):
    """Common look: light grid, gray frame, dark text."""
    ax.grid(True, color=GRID, linewidth=0.8)                       # light grid behind the curves
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_color(AXIS)                                      # light gray frame
    ax.tick_params(which="both", colors=INK2, labelsize=10)        # major and minor ticks
    ax.set_xlabel(xlabel, color=INK, fontsize=12)
    ax.set_ylabel(ylabel, color=INK, fontsize=12)


def plot_fs_profiles(sols, quantity, eta_max, ylabel, filename):
    """2d plots: (eta - F) or F' versus eta for every m."""
    fig, ax = plt.subplots(figsize=(7.0, 4.8))
    for i, sol in enumerate(sols):
        y = sol["eta"] - sol["F"] if quantity == "eta_minus_F" else sol["dF"]   # quantity to plot
        style = "--" if sol["m"] < 0 else "-"                        # dashed = adverse pressure gradient (m < 0)
        ax.plot(sol["eta"], y, style, color=COLORS[i], linewidth=1.8, label="m = " + M_LABELS[i])
    ax.set_xlim(0.0, eta_max)                                        # abscissa range asked for in 2d
    style_axes(ax, r"$\eta = y\sqrt{U/(\nu x)}$", ylabel)
    if quantity == "eta_minus_F":
        ax.set_ylim(0.0, 4.0)                                        # space above the curves for the legend
        ax.legend(frameon=False, fontsize=9, ncol=4, loc="upper left", labelcolor=INK)
    else:
        ax.set_ylim(0.0, 1.05)
        ax.legend(frameon=False, fontsize=9, ncol=2, loc="lower right", labelcolor=INK)
    fig.tight_layout()
    fig.savefig(filename, dpi=300)


def plot_shooting_convergence(sols, filename):
    """Error in F''(0) at every bisection iteration (shooting convergence history)."""
    fig, ax = plt.subplots(figsize=(7.0, 4.8))
    for i, sol in enumerate(sols):
        err = np.abs(np.array(sol["history"]) - sol["fpp0"])      # distance of each midpoint from the final answer
        err = np.maximum(err, 1e-16)                               # keep exact hits visible on the log scale
        style = "--" if sol["m"] < 0 else "-"
        ax.semilogy(np.arange(1, len(err) + 1), err, style, color=COLORS[i], linewidth=1.5, label="m = " + M_LABELS[i])
    ax.axhline(TOL, color=INK2, linewidth=1.0, linestyle=":")      # the stopping tolerance
    ax.text(1, TOL * 2, "stopping tolerance (bracket width < %.0e x upper end)" % TOL, color=INK2, fontsize=9)
    style_axes(ax, "bisection iteration", r"$|F''(0)_{\mathrm{iteration}} - F''(0)_{\mathrm{final}}|$")
    ax.legend(frameon=False, fontsize=9, ncol=2, labelcolor=INK)
    fig.tight_layout()
    fig.savefig(filename, dpi=300)


def plot_step_study(steps, table, filename):
    """Change in F''(0) versus step size, compared with the RK4 slope of 4."""
    fig, ax = plt.subplots(figsize=(7.0, 4.8))
    for i in range(len(M_VALUES)):
        err = np.abs(table[i, :-1] - table[i, -1])                 # compare with the finest step
        err[err < 1e-13] = np.nan                                  # differences at round-off level are not drawn
        style = "--" if M_VALUES[i] < 0 else "-"
        ax.loglog(steps[:-1], err, style, marker="o", markersize=5,
                  color=COLORS[i], linewidth=1.5, label="m = " + M_LABELS[i])
    h_ref = np.array([steps[0], steps[-2]])
    ax.loglog(h_ref, 5e-7 * (h_ref / steps[0])**4, color=INK, linewidth=1.0, linestyle=":",
              label="slope 4 (RK4 is 4th order)")                  # reference line with slope 4
    style_axes(ax, "RK4 step size $h$", r"$|F''(0)_h - F''(0)_{h = %g}|$" % steps[-1])
    ax.legend(frameon=False, fontsize=9, ncol=2, labelcolor=INK)
    fig.tight_layout()
    fig.savefig(filename, dpi=300)


def plot_bsl(profiles, labels, ylabel, filename, bsl_formula, styles=None, note=None):
    """2e/2f plots in the format of BSL (1960) Fig. 19.3-2, with BSL's Lambda = 0.72, K = 0 solution overlaid."""
    fig, ax = plt.subplots(figsize=(9.5, 4.8))                     # extra width for the legend on the right
    for i, (p, lab) in enumerate(zip(profiles, labels)):
        ls = "-" if styles is None else styles[i]
        ax.plot(p["eta"], p["Pi"], ls, color=COLORS[i], linewidth=1.8, label=lab)
    if BSL_OVERLAY in ("equation", "both"):                        # BSL's formula, Eq. 19.3-32
        ax.plot(bsl_formula["eta"], bsl_formula["Pi"], ":", color=INK, linewidth=1.8,
                label="BSL (1960) Eq. 19.3-32\n$\\Lambda$ = 0.72, K = 0")
    if BSL_OVERLAY in ("digitized", "both"):                       # BSL's printed curve, Fig. 19.3-2
        ax.plot(BSL_ETA, BSL_PI, "o", markersize=6, markerfacecolor="white", markeredgecolor=INK,
                markeredgewidth=1.2, label="BSL (1960) Fig. 19.3-2\n$\\Lambda$ = 0.72, K = 0 (digitized)")
    if note is not None:
        ax.plot([], [], " ", label=note)                           # text-only legend entry
    ax.set_xlim(0.0, 4.0)                                          # same window as Fig. 19.3-2
    ax.set_ylim(0.0, 1.0)
    ax.set_xticks(np.arange(0.0, 4.01, 0.4))                       # BSL tick labels every 0.4
    ax.set_xticks(np.arange(0.0, 4.01, 0.2), minor=True)           # BSL grid every 0.2
    ax.set_yticks(np.arange(0.0, 1.01, 0.2))                       # tick labels every 0.2
    ax.set_yticks(np.arange(0.0, 1.01, 0.1), minor=True)           # BSL grid every 0.1
    ax.grid(True, which="minor", color=GRID, linewidth=0.6)
    style_axes(ax, r"$\eta = \frac{y}{2}\sqrt{v_\infty/(\nu x)}$  (BSL Eq. 19.3-25)", ylabel)
    ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(1.01, 1.0), labelcolor=INK)
    fig.tight_layout()
    fig.savefig(filename, dpi=300)


def plot_blowoff(filename, eta_infs=(3.0, 4.0, 5.0, 6.0)):
    """
    K = 2 forced onto four finite domains (left: velocity, right: concentration).
    Every forced 'answer' reaches 1 exactly at its own eta_inf (dot), so the answer is set by
    the domain, not by the physics. The real K = 0 and K = 1 profiles are drawn for comparison.
    """
    fig, (axv, axc) = plt.subplots(1, 2, figsize=(12.0, 4.6))
    for i, e in enumerate(eta_infs):
        vel, conc = forced_k2(e)                                   # K = 2 forced onto [0, e]
        lab = "K = 2 forced, $\\eta_\\infty$ = %g" % e
        axv.plot(vel["eta"], vel["Pv"], color=COLORS[i], linewidth=1.8, label=lab)
        axc.plot(conc["eta"], conc["Pi"], color=COLORS[i], linewidth=1.8, label=lab)
        axv.plot([e], [1.0], "o", color=COLORS[i], markersize=6)   # where each forced curve is made to end
        axc.plot([e], [1.0], "o", color=COLORS[i], markersize=6)
    for K, ls in ((0.0, ":"), (1.0, "--")):
        vel = solve_bsl_velocity(K)                                # real (converged) solutions
        conc = solve_bsl_scalar(vel, LAMBDA_2F)
        axv.plot(vel["eta"], vel["Pv"], ls, color=INK, linewidth=1.5, label="K = %g (real solution)" % K)
        axc.plot(conc["eta"], conc["Pi"], ls, color=INK, linewidth=1.5, label="K = %g (real solution)" % K)
    for ax, ylab, title in ((axv, r"$\Pi_v = v_x/v_\infty$", "velocity"),
                            (axc, r"$\Pi_{AB}$  ($\Lambda$ = 0.72)", "concentration")):
        ax.set_xlim(0.0, 6.5)
        ax.set_ylim(0.0, 1.05)
        style_axes(ax, r"$\eta = \frac{y}{2}\sqrt{v_\infty/(\nu x)}$", ylab)
        ax.set_title(title, color=INK, fontsize=12)
    axc.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(1.01, 1.0), labelcolor=INK)
    fig.tight_layout()
    fig.savefig(filename, dpi=300)


def plot_k2_no_root(sweep, filename):
    """
    Pi_v far from the wall for every wall-slope guess. A real solution is a guess that lands on
    the target Pi_v = 1. K = 0 and K = 1 cross it once; K = 2 stays above 2.6 for every guess.
    """
    names = ["K = 0", "K = 1", "K = 1.2385 (blow-off limit)", "K = 2"]
    roots = {0.0: 1.32823, 1.0: 0.14208}                           # converged 2 dPi_v/deta(0) for K = 0 and 1
    fig, ax = plt.subplots(figsize=(9.5, 5.0))
    for i, (K, (slopes, far)) in enumerate(sweep.items()):
        ax.plot(2.0 * slopes, far, color=COLORS[i], linewidth=2.0, label=names[i])
        if K in roots:                                             # the one guess that hits the target
            ax.plot([roots[K]], [1.0], "o", color=COLORS[i], markersize=8,
                    markeredgecolor="white", markeredgewidth=1.5, zorder=5)
    ax.axhline(1.0, color=INK, linewidth=1.2, linestyle="--")
    ax.text(1.5e-10, 1.08, "target: $\\Pi_v$ = 1 far from the wall", color=INK, fontsize=10)
    ax.text(1.5e-10, 3.15, "K = 2: lowest value 2.61, never comes down to 1", color=INK2, fontsize=10)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(1e-10, 30.0)
    ax.set_ylim(0.05, 20.0)
    style_axes(ax, r"wall-slope guess  $2\,d\Pi_v/d\eta$ at the wall", r"$\Pi_v$ far from the wall")
    ax.legend(frameon=False, fontsize=10, loc="upper left", labelcolor=INK)
    fig.tight_layout()
    fig.savefig(filename, dpi=300)


def plot_kcrit_trend(filename, K_crit,
                     K_list=(-1.0, -0.5, 0.0, 0.25, 0.5, 0.75, 1.0, 1.1, 1.2, 1.23, 1.238)):
    """Velocity wall gradient against K: it falls to zero at the blow-off limit K_crit."""
    vals = [2.0 * solve_bsl_velocity(K, eta_inf=16.0)["dPv0"] for K in K_list]   # long domain near the limit
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    ax.plot(K_list, vals, "o-", color=COLORS[0], linewidth=1.8, markersize=5, label="velocity wall gradient")
    ax.axvline(K_crit, color=INK2, linewidth=1.3, linestyle=":")
    ax.text(K_crit - 0.04, 2.6, "blow-off limit\nK = %.4f" % K_crit, color=INK, fontsize=10, ha="right")
    ax.plot([2.0], [0.0], "x", color=COLORS[7], markersize=10, markeredgewidth=2.2, label="K = 2: no solution")
    ax.set_xlim(-1.1, 2.15)
    ax.set_ylim(-0.1, 3.1)
    style_axes(ax, "K (BSL 1960)", r"$2\,d\Pi_v/d\eta$ at the wall")
    ax.legend(frameon=False, fontsize=10, loc="upper right", labelcolor=INK)
    fig.tight_layout()
    fig.savefig(filename, dpi=300)


# =============================================================================
# Main driver
# =============================================================================

def main():
    # ---------------------------------------------------------------- 2d ----
    # Solve the Falkner-Skan equation for every m (shooting on F''(0))
    sols = [solve_falkner_skan(m, g) for m, g in zip(M_VALUES, FPP0_APPROX)]

    # Table for 2d: refined F''(0), delta1 and delta2, plus the convergence checks
    print("2d RESULTS (h = %g, eta_inf = %g)" % (H, ETA_INF_FS))
    print(" m          F''(0) approx   F''(0) refined   delta1*sqrt(U/nu x)   delta2*sqrt(U/nu x)"
          "   delta2 (direct integral)   |F'(inf)-1|   |F''(inf)|")
    for sol, g, label in zip(sols, FPP0_APPROX, M_LABELS):
        d1, d2, d2_direct = thicknesses(sol)
        print(" %-9s  %-13g   %.6f         %.5f               %.5f               %.5f                    %.1e       %.1e"
              % (label, g, sol["fpp0"], d1, d2, d2_direct, abs(sol["residual"]), abs(sol["edge"])))

    # Plots for 2d
    plot_fs_profiles(sols, "eta_minus_F", 10.0, r"$\eta - F$", "DiPietrantonio_ME5130_Final_P2d_eta_minus_F.png")
    plot_fs_profiles(sols, "dF", 8.0, r"$dF/d\eta = u/U$", "DiPietrantonio_ME5130_Final_P2d_Fprime.png")
    plot_shooting_convergence(sols, "DiPietrantonio_ME5130_Final_P2d_shooting_convergence.png")

    # Step-size, domain and starting-guess independence for 2d
    if RUN_STUDIES:
        steps, table = fs_step_study()
        plot_step_study(steps, table, "DiPietrantonio_ME5130_Final_P2d_step_study.png")
        fs_domain_study()
        fs_bracket_study()

    # ---------------------------------------------------------------- 2e ----
    # Step 1: velocity profile and f for K = 0; step 2: temperature profile for each Pr
    vel0 = solve_bsl_velocity(K_2E)
    temps = [solve_bsl_scalar(vel0, Lam) for Lam in LAMBDAS_2E]
    print("\n2e RESULTS (K = 0): velocity 2 dPi_v/deta(0) = %.5f  (= 4 F''(0) of the m = 0 case in 2d)" % (2.0 * vel0["dPv0"]))
    for p in temps:
        print("   Lambda = %-5g  2 dPi_T/deta(0) = %.5f   Pohlhausen 1.328 Lambda^(1/3) = %.5f   |dPi/deta(inf)| = %.1e"
              % (p["Lam"], 2.0 * p["dPi0"], 1.328 * p["Lam"]**(1.0 / 3.0), abs(p["edge"])))
    p072 = temps[LAMBDAS_2E.index(0.72)]                                  # the Lambda = 0.72 profile
    bsl072 = bsl_equation_19_3_32(vel0, 0.72)                             # BSL's formula, Eq. 19.3-32, same f
    print("   Lambda = 0.72 from BSL Eq. 19.3-32/33: 2 dPi/deta(0) = %.5f; largest difference from the shooting profile = %.1e"
          % (2.0 * bsl072["dPi0"], np.abs(bsl072["Pi"] - p072["Pi"]).max()))
    dev = np.interp(BSL_ETA, p072["eta"], p072["Pi"]) - BSL_PI            # this code minus BSL at the digitized points
    print("   Lambda = 0.72 vs digitized BSL Fig. 19.3-2: largest difference in Pi = %.4f" % np.abs(dev).max())
    plot_bsl(temps, [r"$\Lambda$ = Pr = %g" % L for L in LAMBDAS_2E], r"$\Pi_T = (T - T_0)/(T_\infty - T_0)$",
             "DiPietrantonio_ME5130_Final_P2e_temperature.png", bsl072)

    # ---------------------------------------------------------------- 2f ----
    # For each K: step 1 (velocity and f), check that it converged, then step 2 (concentration)
    concs, labels, styles = [], [], []
    print("\n2f RESULTS (Lambda = %g)" % LAMBDA_2F)
    for K in K_VALUES_2F + [K_EXTRA_2F]:
        vel = solve_bsl_velocity(K)
        if not vel["converged"]:                                          # velocity never flattens out: no solution
            print("   K = %-4g NO boundary-layer solution: dPi_v/deta(eta_inf) = %.2f is not ~0 (blow-off)" % (K, vel["edge"]))
            continue
        p = solve_bsl_scalar(vel, LAMBDA_2F)
        concs.append(p)
        labels.append("K = %g" % K + (" (BSL's blowing case)" if K == K_EXTRA_2F else ""))
        styles.append("--" if K == K_EXTRA_2F else "-")
        print("   K = %-4g 2 dPi_v/deta(0) = %.5f   2 dPi_AB/deta(0) = %.5f   |dPi/deta(inf)| = %.1e"
              % (K, 2.0 * vel["dPv0"], 2.0 * p["dPi0"], abs(p["edge"])))
    plot_bsl(concs, labels, r"$\Pi_{AB} = (x_A - x_{A0})/(x_{A\infty} - x_{A0})$",
             "DiPietrantonio_ME5130_Final_P2f_concentration.png", bsl072, styles=styles,
             note="K = 2: no boundary-layer\nsolution (blow-off above\nK = 1.24, see blow-off figure)")
    plot_blowoff("DiPietrantonio_ME5130_Final_P2f_K2_blowoff.png")

    # ------------------------------------------------- 2f: K = 2 investigation ----
    # The professor asked us to investigate K = 2 and report what we find.
    k2_forced_study()                                         # (a), (b): a forced K = 2 answer and its dependence on eta_inf
    sweep = no_root_sweep()                                   # (c): no wall-slope guess gives Pi_v = 1 far away
    K_crit = mixing_layer_kcrit()                             # (d): the blow-off limit, found a second way
    plot_k2_no_root(sweep, "DiPietrantonio_ME5130_Final_P2f_K2_no_root.png")
    plot_kcrit_trend("DiPietrantonio_ME5130_Final_P2f_K2_limit.png", K_crit)

    # Checks for 2e and 2f: BSL Table 19.3-1, domain independence, blow-off limit
    if RUN_STUDIES:
        bsl_table_check()
        bsl_domain_study()
        blowoff_trend()
        bvp_check()                                           # (e): a second, completely different solver

    plt.show()


if __name__ == "__main__":
    main()
