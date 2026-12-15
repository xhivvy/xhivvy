"""Stage 7: linear, quadratic (decay) and apsidal-precession ephemerides, compared with BIC."""
import numpy as np
from scipy.optimize import least_squares

def linear(E, t0, P):
    return t0 + P * E

def decay(E, t0, P, dPdE):
    return t0 + P * E + 0.5 * dPdE * E**2

def apsidal(E, t0, Ps, e, w0, dwdE):
    Pa = Ps / (1 - dwdE / (2 * np.pi))
    return t0 + Ps * E - (e * Pa / np.pi) * np.cos(w0 + dwdE * E)

def fit(model, E, t, sig, p0):
    res = least_squares(lambda p: (t - model(E, *p)) / sig, p0)
    chi2 = np.sum(res.fun**2)
    return res.x, chi2

def bic(chi2, k, n):
    return chi2 + k * np.log(n)

# TODO: fit all three, print chi2, BIC and delta-BIC; for apsidal try several starting dwdE (it has local minima)
# TODO: uncertainties from the Jacobian (res.jac) or an MCMC run, not from least_squares alone
