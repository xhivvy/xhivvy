"""Stage 4: frame mid-times on BJD_TDB (astropy.time)."""
import astropy.units as u
from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation

SITE = EarthLocation.from_geodetic(lon=-2.5461 * u.deg, lat=37.2236 * u.deg, height=0 * u.m)   # TODO: real site and height (assumed)
TARGET = SkyCoord("06h30m32.79s", "+29d40m20.4s", frame="icrs")                                # WASP-12

def bjd_tdb(date_obs, exptime_s):
    """DATE-OBS is usually the start of the exposure, in UTC: check the header convention!"""
    t = Time(date_obs, format="isot", scale="utc", location=SITE)
    t_mid = t + 0.5 * exptime_s * u.s
    ltt = t_mid.light_travel_time(TARGET, kind="barycentric")
    return (t_mid.tdb + ltt).jd

# TODO: check the result against an online converter for one frame (Eastman et al. 2010 describe one)
