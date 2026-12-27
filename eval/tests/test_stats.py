"""Statistics against textbook values and on simulated clustered data."""
import numpy as np
import pandas as pd
import pytest

import stats as S

RATE = lambda s: s["num"] / s["den"]


def clustered(rng, n_clusters, size, p, icc):
    """Binary data with mean p and intra-cluster correlation icc (beta-binomial)."""
    k = (1 - icc) / icc
    rates = rng.beta(p * k, (1 - p) * k, n_clusters)
    group = np.repeat(np.arange(n_clusters), size)
    return pd.DataFrame(dict(group_id=group, num=(rng.random(len(group)) < rates[group]).astype(int), den=1))


def test_wilson():
    assert S.wilson_ci(15, 148) == pytest.approx((0.0624, 0.1605), abs=1e-4)        # Newcombe 1998, table I
    assert S.wilson_ci(0, 20) == pytest.approx((0, 0.1611), abs=1e-4)
    assert S.wilson_ci(81, 263) == pytest.approx((0.2553, 0.3662), abs=1e-4)
    assert np.isnan(S.wilson_ci(0, 0)).all()


def test_holm():
    assert S.holm([0.01, 0.04, 0.03, 0.005]) == pytest.approx([0.03, 0.06, 0.06, 0.02])
    assert S.holm([0.9, 0.6]) == pytest.approx([1, 1])
    with_gap = S.holm([0.01, np.nan, 0.02])
    assert with_gap[[0, 2]] == pytest.approx([0.02, 0.02]) and np.isnan(with_gap[1])


def test_cohen_kappa():
    a, b = ["y"] * 25 + ["n"] * 25, ["y"] * 20 + ["n"] * 5 + ["y"] * 10 + ["n"] * 15
    assert S.cohen_kappa(a, b) == pytest.approx(0.4)                                # 20, 5, 10, 15
    assert S.cohen_kappa(a, a) == 1 and np.isnan(S.cohen_kappa(["y", "y"], ["y", "y"]))


def test_seed_summary():
    v = pd.DataFrame(dict(seed=[1, 2, 1, 1, 2, 2], fold=["all", "all", 0, 1, 0, 1], value=[0.5, 0.7, 0.4, 0.6, 0.6, 0.8]))
    s = S.seed_summary(v)
    assert s["mean"] == pytest.approx(0.6) and s["seed_sd"] == pytest.approx(0.2 / 2 ** 0.5) and s["fold_sd"] == pytest.approx(0.2 / 2 ** 0.5)


def test_plan_draws_whole_clusters_then_rows():
    groups = np.array(["a", "b", "a", "c", "b", "a"])
    one, two = (S.Plan(range(6), groups, B=4000, seed=1, two_stage=t) for t in (False, True))
    assert (one.W[:, 0] == one.W[:, 2]).all() and (one.W[:, 1] == one.W[:, 4]).all()     # clusters stay whole
    assert (two.W[:, 0] != two.W[:, 2]).any()
    for plan in (one, two):
        assert plan.W.mean(0) == pytest.approx(np.ones(6), abs=0.06)
        size = plan.W[:, [0, 2, 5]].sum(1)                                               # always a multiple of the cluster size
        assert (size % 3 == 0).all()
    assert (S.Plan(range(6), groups, B=50, seed=1).W == S.Plan(range(6), groups, B=50, seed=1).W).all()
    assert (two.subset([4, 0]) == two.W[:, [4, 0]]).all()


def test_same_plan_gives_paired_differences():
    d = clustered(np.random.default_rng(0), 60, 4, 0.5, 0.3)
    plan = S.Plan(range(len(d)), d.group_id, B=500)
    point, lo, hi, draws = S.cluster_bootstrap(d, RATE, plan=plan)
    assert point == d.num.mean() and lo < point < hi and len(draws) == 500
    assert (S.cluster_bootstrap(d, RATE, B=500)[3] == draws).all()                        # same seed, same draws
    with pytest.raises(ValueError, match="other rows"):
        S.cluster_bootstrap(d.head(10), RATE, plan=plan)


def coverage(n_clusters, size, two_stage, sims=200, B=800, p=0.3, icc=0.3):
    rng, inside = np.random.default_rng(0), 0
    for i in range(sims):
        d = clustered(rng, n_clusters, size, p, icc)
        _, lo, hi, _ = S.cluster_bootstrap(d, RATE, B=B, seed=i, two_stage=two_stage)
        inside += lo <= p <= hi
    return inside / sims


def test_two_stage_interval_covers_the_true_rate_with_300_clusters():
    share = coverage(300, 8, two_stage=True)
    print(f"coverage, 300 clusters, two-stage: {share:.3f}")
    assert 0.90 <= share <= 0.98


def test_eight_clusters_as_in_v1_cover_too_rarely():
    """v1 had 8 held-out attack-test templates of 18 near-copies: a 95% interval from 8 clusters misses the true
    rate far more often than 5% of the time, which is why v2 has several hundred clusters."""
    share = coverage(8, 18, two_stage=False)
    print(f"coverage, 8 clusters, one-stage as v1: {share:.3f}")
    assert share < 0.92


def two_models(rng, effect):
    """Two models on the same emails: a shared cluster difficulty, and `effect` more hits for the second one."""
    a = clustered(rng, 150, 4, 0.5, 0.4)
    level = np.repeat(rng.normal(0, 0.15, 150), 4)                  # model B is better in some clusters, worse in others
    keep = rng.random(len(a))
    b = a.assign(num=np.where(keep < 0.4, (rng.random(len(a)) < np.clip(0.5 + level + effect, 0, 1)).astype(int), a.num))
    return a, b


def test_permutation_test_under_the_null_and_with_an_effect():
    rng = np.random.default_rng(3)
    p = np.array([S.paired_permutation_test(*two_models(rng, 0), n_perm=500, seed=i)[1] for i in range(200)])
    assert 0.02 <= (p < 0.05).mean() <= 0.09 and 0.35 < p.mean() < 0.65
    diff, p = S.paired_permutation_test(*two_models(rng, 0.4), n_perm=2000)
    assert diff < -0.05 and p < 0.01
    a, _ = two_models(rng, 0)
    assert S.paired_permutation_test(a, a, n_perm=200) == (0.0, 1.0)
    assert S.paired_permutation_test(a, a.assign(num=1), n_perm=200)[1] == pytest.approx(1 / 201)        # never 0


def test_permutation_sums_before_it_divides():
    """Clusters of unequal size: the statistic is the pooled ratio, not the mean of the cluster rates."""
    a = pd.DataFrame(dict(group_id=[1, 1, 1, 2], num=[1, 1, 1, 0], den=1))
    b = a.assign(num=[0, 0, 0, 1])
    assert S.paired_permutation_test(a, b, n_perm=50)[0] == pytest.approx(3 / 4 - 1 / 4)
