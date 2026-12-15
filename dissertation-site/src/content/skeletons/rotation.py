"""Stage 9: the spin-up cross-check, rotation period from a light curve (Lomb-Scargle)."""
import numpy as np
from astropy.timeseries import LombScargle

def rotation_period(t, f, pmin=0.5, pmax=30):
    freq = np.linspace(1 / pmax, 1 / pmin, 20000)
    power = LombScargle(t, f).power(freq)
    best = 1 / freq[np.argmax(power)]
    # TODO: mask transits first; check harmonics (P/2, 2P) and the false-alarm probability
    return best, freq, power

# TODO: compare the measured or literature P_rot with the gyrochronology expectation for the star's age and Teff,
#       as in the population studies cited on the timing page
