"""Stage 1: calibration masters and reduced science frames (ccdproc)."""
from pathlib import Path
import astropy.units as u
import ccdproc
from ccdproc import ImageFileCollection

RAW = Path("raw/2027-03-09")        # one folder per night (assumed layout)
OUT = Path("reduced/2027-03-09")
OUT.mkdir(parents=True, exist_ok=True)

ifc = ImageFileCollection(RAW, keywords=["imagetyp", "exptime", "filter", "date-obs"])

def master_bias(ifc):
    biases = list(ifc.ccds(imagetyp="BIAS", ccd_kwargs={"unit": "adu"}))
    # TODO: sigma-clip outliers when combining (look at sigma_clip=True and its limits)
    return ccdproc.combine(biases, method="median")

def master_dark(ifc, bias):
    # TODO: subtract the bias from each dark, then combine; keep EXPTIME so darks can be scaled
    ...

def master_flat(ifc, bias, dark, band):
    # TODO: bias- and dark-correct each flat, normalise each by its median, then median-combine
    ...

def reduce_frame(ccd, bias, dark, flat):
    ccd = ccdproc.subtract_bias(ccd, bias)
    ccd = ccdproc.subtract_dark(ccd, dark, exposure_time="exptime", exposure_unit=u.s, scale=True)
    return ccdproc.flat_correct(ccd, flat)

# TODO: loop over the science frames, reduce each and write it to OUT with the original header
