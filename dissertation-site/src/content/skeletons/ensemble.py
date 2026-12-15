"""Stage 3: ensemble differential photometry."""
import numpy as np

def differential(F_target, F_comps, E_target, E_comps, weights=None):
    """F_target: (n_frames,), F_comps: (n_frames, n_comps). Returns relative flux and error."""
    if weights is None:
        weights = np.ones(F_comps.shape[1])
    ref = (F_comps * weights).sum(axis=1)
    rel = F_target / ref
    # TODO: propagate E_target and E_comps into the error on rel
    err = ...
    return rel / np.median(rel), err / np.median(rel)

def choose_comparisons(F_comps, max_rms):
    # TODO: drop comparisons that are variable or much fainter/brighter than the target,
    #       e.g. by the scatter of each comp divided by the sum of the others
    ...
