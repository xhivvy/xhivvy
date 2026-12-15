"""Stage 2: centroids and aperture photometry (photutils)."""
import numpy as np
from astropy.io import fits
from photutils.centroids import centroid_sources, centroid_com
from photutils.aperture import CircularAperture, CircularAnnulus, ApertureStats, aperture_photometry

def measure(path, xy_guess, r_ap, r_in, r_out, gain):
    """Return a background-subtracted flux and its error for every star in xy_guess."""
    data, hdr = fits.getdata(path, header=True)
    x, y = centroid_sources(data, xy_guess[:, 0], xy_guess[:, 1], box_size=15, centroid_func=centroid_com)
    pos = np.column_stack([x, y])
    ap = CircularAperture(pos, r=r_ap)
    ann = CircularAnnulus(pos, r_in=r_in, r_out=r_out)
    bkg = ApertureStats(data, ann).median          # sky per pixel, robust to stars in the annulus
    raw = aperture_photometry(data, ap)["aperture_sum"]
    flux = raw - bkg * ap.area
    # TODO: the error: Poisson noise of the star and the sky (in electrons, via the gain) plus read noise
    err = ...
    return pos, flux, err, hdr

# TODO: try several aperture radii (e.g. 1.5-3 x FWHM) and keep the one with the smallest out-of-transit scatter
