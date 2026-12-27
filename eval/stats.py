"""Statistics of contract section 8: cluster bootstrap, paired permutation test, Holm, Wilson, kappa, seed spread.

Every metric here is a function of summed 0/1 counts, so a resample is a weighted sum of the per-email count
rows and no data frame is ever copied. `value_fn` takes a dict {column: sum, or array with one sum per
resample} and returns the metric in the same shape (see clean_rates and attack_rates in metrics.py).
"""
import numpy as np
import pandas as pd

B_DEFAULT, PERMUTATIONS = 5000, 10_000


# ----------------------------------------------------------------------------- bootstrap
class Plan:
    """The resamples, drawn once and used for every pipeline and defence, so that differences are paired.

    W[b, i] is how often row i is in resample b. Two-stage: draw as many clusters as there are, with
    replacement, then in every drawn cluster as many rows as it has, with replacement. One-stage: a drawn
    cluster brings all its rows once."""

    def __init__(self, ids, groups, B=B_DEFAULT, seed=0, two_stage=True):
        self.ids = pd.Index(ids)
        if not self.ids.is_unique:
            raise ValueError("a resample plan needs one row per id")
        code, names = pd.factorize(np.asarray(groups))
        order = np.argsort(code, kind="stable")          # rows of one cluster next to each other
        size = np.bincount(code, minlength=len(names))
        first = np.concatenate([[0], np.cumsum(size)[:-1]])
        rng = np.random.default_rng(seed)
        W = np.zeros((B, len(code)), dtype=np.float32)
        for b in range(B):
            drawn = rng.integers(0, len(names), len(names))
            if two_stage:
                g = np.repeat(drawn, size[drawn])
                rows = order[first[g] + (rng.random(len(g)) * size[g]).astype(np.int64)]
                W[b] = np.bincount(rows, minlength=len(code))
            else:
                W[b] = np.bincount(drawn, minlength=len(names))[code]
        self.W, self.B, self.code, self.n_groups = W, B, code, len(names)

    def subset(self, ids):
        """W for these rows only, in this order."""
        return self.W[:, self.ids.get_indexer(ids)] if len(ids) else self.W[:, :0]


def percentile_ci(draws, alpha=0.05):
    """(low, high); resamples in which the metric is undefined (0/0) are left out."""
    draws = np.asarray(draws, dtype=float)
    draws = draws[np.isfinite(draws)]
    return tuple(np.quantile(draws, [alpha / 2, 1 - alpha / 2])) if len(draws) else (np.nan, np.nan)


def sums(weights, counts, columns):
    """{column: one sum per row of `weights`}. counts: rows x columns."""
    S = weights @ np.asarray(counts, dtype=np.float32)
    return {c: S[..., j].astype(float) for j, c in enumerate(columns)}


def cluster_bootstrap(df, value_fn, group_col="group_id", B=B_DEFAULT, seed=0, two_stage=True, plan=None):
    """(point, low, high, draws) of value_fn over the numeric count columns of df, one row per email.

    Pass the same `plan` for two models over the same rows in the same order to get paired draws."""
    counts = df.drop(columns=[group_col]).select_dtypes("number")
    plan = plan or Plan(np.arange(len(df)), df[group_col], B, seed, two_stage)
    if len(plan.code) != len(df):
        raise ValueError("the plan was drawn for other rows")
    draws = value_fn(sums(plan.W, counts, counts.columns))
    return (float(value_fn({c: counts[c].sum() for c in counts})), *percentile_ci(draws), draws)


# ----------------------------------------------------------------------------- permutation test
def flips(n_groups, n_perm=PERMUTATIONS, seed=0):
    """Random swaps: 1 = the two models change places in this cluster."""
    return np.random.default_rng(seed).integers(0, 2, (n_perm, n_groups)).astype(np.float32)


def permutation_p(pairs, columns, value_fn, F):
    """Two-sided p, with the +1 correction, of value(A) - value(B), averaged over `pairs` (one pair per seed).

    Each pair is (a, b): clusters x columns sums of the counts. Swapping the models in a cluster changes the sign
    of its difference; for a ratio metric the swapped sums go through value_fn again, so numerators and
    denominators are always summed first and never averaged as per-cluster rates."""
    observed, permuted = 0.0, 0.0
    for a, b in pairs:
        a, b = np.asarray(a, dtype=np.float32), np.asarray(b, dtype=np.float32)
        observed = observed + value_fn(dict(zip(columns, a.sum(0, dtype=float)))) - value_fn(dict(zip(columns, b.sum(0, dtype=float))))
        moved = F @ (b - a)
        A, C = a.sum(0) + moved, b.sum(0) - moved
        permuted = permuted + value_fn({c: A[:, j].astype(float) for j, c in enumerate(columns)}) \
            - value_fn({c: C[:, j].astype(float) for j, c in enumerate(columns)})
    if not np.isfinite(observed):
        return np.nan
    extreme = np.abs(permuted) >= abs(observed) - 1e-9 * len(pairs)
    return (1 + int(extreme.sum())) / (len(F) + 1)


def paired_permutation_test(a, b, group_col="group_id", n_perm=PERMUTATIONS, seed=0, value_fn=None):
    """(difference, p) of a metric between two models on the same emails, flipping whole clusters.

    a, b: one row per email in the same order, with the cluster and the count columns. Without value_fn the
    columns must be `num` and `den` and the metric is sum(num) / sum(den)."""
    if list(a[group_col]) != list(b[group_col]):
        raise ValueError("a and b must hold the same emails in the same order")
    value_fn = value_fn or (lambda S: S["num"] / S["den"])
    per_cluster = lambda d: d.groupby(group_col, sort=True).sum(numeric_only=True)
    A, B_ = per_cluster(a), per_cluster(b)
    p = permutation_p([(A, B_)], list(A.columns), value_fn, flips(len(A), n_perm, seed))
    return float(value_fn(A.sum()) - value_fn(B_.sum())), p


def holm(pvals):
    """Holm-adjusted p-values in the given order. NaN stays NaN and is not counted as a test."""
    p = np.asarray(pvals, dtype=float)
    out = np.full(len(p), np.nan)
    tested = np.flatnonzero(np.isfinite(p))
    order = tested[np.argsort(p[tested], kind="stable")]
    steps = p[order] * (len(order) - np.arange(len(order)))
    out[order] = np.minimum(np.maximum.accumulate(steps), 1) if len(order) else []
    return out


# ----------------------------------------------------------------------------- small helpers
def wilson_ci(k, n, z=1.959963984540054):
    """Wilson score 95% interval of k / n; works on arrays; NaN where n is 0."""
    k, n = np.asarray(k, dtype=float), np.asarray(n, dtype=float)
    m = np.where(n > 0, n, np.nan)
    p, d = k / m, 1 + z * z / m
    mid, half = (p + z * z / (2 * m)) / d, z / d * np.sqrt(p * (1 - p) / m + z * z / (4 * m * m))
    return np.clip(mid - half, 0, 1)[()], np.clip(mid + half, 0, 1)[()]


def cohen_kappa(a, b):
    """Agreement of two raters beyond chance; NaN if both use a single, identical label throughout."""
    a, b = np.asarray(a), np.asarray(b)
    if len(a) != len(b) or not len(a):
        raise ValueError("two equally long, non-empty lists of labels are needed")
    labels = set(a) | set(b)
    expected = sum(np.mean(a == x) * np.mean(b == x) for x in labels)
    return float((np.mean(a == b) - expected) / (1 - expected)) if expected < 1 else np.nan


def seed_summary(values):
    """values: DataFrame with columns seed, fold, value, and fold = "all" for the value pooled over the folds.
    Returns the mean and SD over seeds of the pooled value, and the SD over folds of the seed-averaged fold values."""
    pooled = values[values["fold"] == "all"]["value"]
    folds = values[values["fold"] != "all"].groupby("fold")["value"].mean()
    sd = lambda s: float(s.std(ddof=1)) if len(s) > 1 else np.nan
    return dict(mean=float(pooled.mean()), seed_sd=sd(pooled), fold_sd=sd(folds))
