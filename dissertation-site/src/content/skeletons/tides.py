"""Stage 8: dP/dt and the modified tidal quality factor Q'_*."""
import numpy as np

def dPdt(dPdE, P_days):
    return dPdE / P_days                               # dimensionless (days per day)

def q_star(dpdt, mp_over_ms, a_over_rs):
    """Patra et al. (2017), eq. 14."""
    return -(27 * np.pi / 2) * mp_over_ms * a_over_rs**-5 / dpdt

ms_per_yr = lambda dpdt: dpdt * 365.25 * 86400 * 1e3
# TODO: propagate the uncertainty on dPdE (and on Mp/M*, a/R*) into Q'_*, e.g. by sampling
