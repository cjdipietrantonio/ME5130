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

Method (shooting): each boundary-value problem is turned into an
initial-value problem. The unknown slope at the wall is guessed, the ODEs are
marched out to a large eta ("numerical infinity") with a fixed-step
4th-order Runge-Kutta (RK4) method, and the guess is corrected by bisection
until the outer boundary condition is met.

Running the script prints the 2d and 2e tables and saves the figures as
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


# =============================================================================
# Numerical settings
# =============================================================================

H = 0.01                 # RK4 step size in eta (same for every case)
ETA_INF_FS = 15.0        # numerical infinity for 2d (eta = y sqrt(U/(nu x)))
ETA_INF_BSL = 10.0       # numerical infinity for 2e (BSL eta = half of the 2d eta, so this is 20 in 2d's eta)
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
    for K, row in bsl_table.items():
        vel = solve_bsl_velocity(K)                                 # step 1 for this K
        mine = [2.0 * solve_bsl_scalar(vel, Lam)["dPi0"] for Lam in (0.7, 1.0, 2.0)]   # step 2 for each Lambda
        print(table_row(["%.1f" % K] + ["%.4f / %.4g" % (a, b) for a, b in zip(mine, row)], w))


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
    plt.close()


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
    plt.close()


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
    plt.close()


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
    style_axes(ax, r"$\eta_B = \frac{y}{2}\sqrt{v_\infty/(\nu x)}$  (BSL Eq. 19.3-25)", ylabel)
    ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(1.01, 1.0), labelcolor=INK)
    fig.tight_layout()
    fig.savefig(filename, dpi=300)
    plt.close()


# =============================================================================
# Main driver
# =============================================================================

def main():
    # ---------------------------------------------------------------- 2d ----
    # Solve the Falkner-Skan equation for every m (shooting on F''(0))
    sols = [solve_falkner_skan(m, g) for m, g in zip(M_VALUES, FPP0_APPROX)]

    # Table for 2d: refined F''(0), delta1 and delta2, plus convergence checks 1-3
    print("2d RESULTS (h = %g, eta_inf = %g)" % (H, ETA_INF_FS))
    print("   check 1 (bisection bracket < %g x s_hi) is built into bisection(): it only returns once it holds" % TOL)
    print("   checks 2 and 3 must be < %g" % CONV_TOL)
    w = [10, 16, 17, 22, 22, 27, 23, 22]                                  # column widths
    print(table_row(["m", "F''(0) approx", "F''(0) refined", "delta1*sqrt(U/nu x)", "delta2*sqrt(U/nu x)",
                     "delta2 (direct integral)", "check 2: |F'(inf)-1|", "check 3: |F''(inf)|"], w))
    for sol, g, label in zip(sols, FPP0_APPROX, M_LABELS):
        d1, d2, d2_direct = thicknesses(sol)
        print(table_row([label, "%g" % g, "%.6f" % sol["fpp0"], "%.5f" % d1, "%.5f" % d2, "%.5f" % d2_direct,
                         "%.1e %s" % (abs(sol["residual"]), pass_fail(sol["residual"])),
                         "%.1e %s" % (abs(sol["edge"]), pass_fail(sol["edge"]))], w))

    # Plots for 2d
    plot_fs_profiles(sols, "eta_minus_F", 10.0, r"$\eta - F$", "DiPietrantonio_ME5130_Final_P2d_eta_minus_F.png")
    plot_fs_profiles(sols, "dF", 8.0, r"$dF/d\eta = u/U$", "DiPietrantonio_ME5130_Final_P2d_Fprime.png")
    plot_shooting_convergence(sols, "DiPietrantonio_ME5130_Final_P2d_shooting_convergence.png")
    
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

    # Check for 2e: BSL Table 19.3-1
    if RUN_STUDIES:
        bsl_table_check()

    #plt.show()

if __name__ == "__main__":
    main()