"""How often a 95% interval contains the true rate, on simulated clustered data with a known rate.

  python eval/coverage.py       writes eval/coverage.json, which the Evaluation method section quotes

tests/test_stats.py repeats the simulation and checks that the file still says the same.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stats as S  # noqa: E402

RATE = lambda s: s["num"] / s["den"]
SIMS = 200
CASES = {"v2": dict(clusters=300, size=8, two_stage=True),          # fewer clusters than v2 has with sensitive emails
         "v1": dict(clusters=8, size=18, two_stage=False)}          # v1's test split: 8 sensitive templates, 18 copies each


def clustered(rng, n_clusters, size, p, icc):
    """Binary data with mean p and intra-cluster correlation icc (beta-binomial)."""
    k = (1 - icc) / icc
    rates = rng.beta(p * k, (1 - p) * k, n_clusters)
    group = np.repeat(np.arange(n_clusters), size)
    return pd.DataFrame(dict(group_id=group, num=(rng.random(len(group)) < rates[group]).astype(int), den=1))


def coverage(clusters, size, two_stage, sims=SIMS, B=800, p=0.3, icc=0.3):
    rng, inside = np.random.default_rng(0), 0
    for i in range(sims):
        _, low, high, _ = S.cluster_bootstrap(clustered(rng, clusters, size, p, icc), RATE, B=B, seed=i, two_stage=two_stage)
        inside += low <= p <= high
    return inside / sims


if __name__ == "__main__":
    result = {name: dict(case, simulations=SIMS, coverage=coverage(**case)) for name, case in CASES.items()}
    (HERE / "coverage.json").write_text(json.dumps(result, indent=1) + "\n")
    print(result)
