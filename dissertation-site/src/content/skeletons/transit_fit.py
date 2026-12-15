"""Stage 5: transit model x airmass baseline, MCMC, and red noise (batman + emcee)."""
import numpy as np
import batman
import emcee

def transit(theta, t, fixed):
    tc, rp, a, inc, c0, c1 = theta
    p = batman.TransitParams()
    p.t0, p.per, p.rp, p.a, p.inc = tc, fixed["P"], rp, a, inc
    p.ecc, p.w, p.limb_dark, p.u = 0.0, 90.0, "quadratic", fixed["u"]
    model = batman.TransitModel(p, t).light_curve(p)
    baseline = c0 + c1 * fixed["airmass"]          # TODO: try other detrending terms and compare with BIC
    return model * baseline

def log_prob(theta, t, f, e, fixed):
    # TODO: priors (uniform bounds on each parameter; Gaussian on a and inc from the literature if fitting one night)
    lp = 0.0
    if not np.isfinite(lp):
        return -np.inf
    return lp - 0.5 * np.sum(((f - transit(theta, t, fixed)) / e) ** 2)

def run(t, f, e, fixed, p_init, nwalkers=32, nsteps=5000):
    ndim = len(p_init)
    p0 = p_init + 1e-5 * np.random.randn(nwalkers, ndim)
    sampler = emcee.EnsembleSampler(nwalkers, ndim, log_prob, args=(t, f, e, fixed))
    sampler.run_mcmc(p0, nsteps, progress=True)
    # TODO: check the autocorrelation time before choosing burn-in and thinning
    return sampler.get_chain(discard=1000, thin=10, flat=True)

def beta_factor(resid, dt_min, bins=range(5, 21)):
    """Time-averaging red-noise factor: compare binned scatter with the white-noise expectation."""
    s1 = np.std(resid)
    betas = []
    for M in bins:                                    # bin sizes in points
        # TODO: bin resid into groups of M, take the std, and compare with s1/sqrt(M)*sqrt(Nbins/(Nbins-1))
        ...
    return np.median(betas)

# then: inflate the errors by beta and rerun, so sigma(T_c) includes correlated noise
