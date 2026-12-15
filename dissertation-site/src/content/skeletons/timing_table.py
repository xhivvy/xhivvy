"""Stage 6: one timing table for new and archival mid-times (pandas)."""
import pandas as pd
import astropy.units as u
from astropy.time import Time

COLS = ["epoch", "tc_bjd_tdb", "err_min", "source", "reference", "kind"]   # kind: "new" or "archive"

def hjd_utc_to_bjd_tdb(hjd, target, site):
    """Archive times are sometimes HJD_UTC: undo the heliocentric correction, then apply the barycentric one."""
    t = Time(hjd, format="jd", scale="utc", location=site)
    t_geo = t - t.light_travel_time(target, kind="heliocentric")      # TODO: iterate once more for accuracy
    return (t_geo.tdb + t_geo.light_travel_time(target, kind="barycentric")).jd

def epoch(tc, T0, P):
    return round((tc - T0) / P)

# TODO: read ExoClock / ETD / literature tables, convert all to BJD_TDB, drop duplicates of the same transit,
#       flag points with err_min > some cut, and save timing.csv. Record the time system of each source.
