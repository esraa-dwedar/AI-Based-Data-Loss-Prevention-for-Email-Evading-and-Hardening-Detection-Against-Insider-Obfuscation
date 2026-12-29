"""Metrics of a run (contract sections 7 and 8), computed only from the run folder.

  python eval/metrics.py results/v2/runs/<run_id> [--resamples 5000] [--no-figures]

writes the tables that <run>/metrics/README.md describes, and the figures of figures.py to <run>/figures/.

Structure: clean_counts() and attack_counts() give one row of 0/1 counts per email; clean_rates() and
attack_rates() turn sums of those counts into metrics and also accept arrays of sums. The bootstrap and the
permutation test in stats.py only reweight the per-email rows and call the same functions, so a confidence
interval always belongs to exactly the number in the table. An attacked email has the weight of its clean parent.
The predictions are read model by model and reduced to counts at once: a full run has millions of records.
"""
import argparse
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stats as ST  # noqa: E402
from predict import RECORD_COLUMNS, read_records  # noqa: E402

CATEGORIES = ["CREDENTIAL", "FINANCIAL", "PERSONAL_ID", "BUSINESS_CONFIDENTIAL"]
PREVALENCES = (0.01, 0.05, 0.10)
MODEL = ["dataset", "pipeline", "defence"]
LEVELS = ["Public", "Internal", "Confidential", "Restricted"]           # weakest first, as src/detectors.py
ACTIONS = ["Allow", "Allow (logged)", "Warn", "Mask", "Block"]          # weakest first, as src/dlp_eval.py


def _divide(a, b):
    """a / b, NaN where b is 0; works on numbers and arrays."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    return np.where(b > 0, a / np.where(b > 0, b, 1), np.nan)[()]


def precision_at_prevalence(tpr, fpr, pi):
    """Share of alarms that are real if a fraction `pi` of all email is sensitive."""
    return _divide(pi * np.asarray(tpr), pi * np.asarray(tpr) + (1 - pi) * np.asarray(fpr))


# ----------------------------------------------------------------------------- clean emails
def clean_counts(pred):
    """One row of counts per clean prediction. A false alarm is a normal email whose action is not Allow."""
    sensitive, flagged = pred["gold_level"] != "Public", pred["pred_level"] != "Public"
    out = pred[MODEL + ["seed", "fold", "email_id", "group_id", "kind", "source"]].copy()
    out["sensitive"], out["normal"] = sensitive.astype(int), (~sensitive).astype(int)
    out["hit"] = (sensitive & flagged).astype(int)
    out["false_alarm"] = (~sensitive & (pred["pred_action"] != "Allow")).astype(int)
    out["false_flag"] = (~sensitive & flagged).astype(int)
    if "expected_action" in pred:
        known = pred["expected_action"].notna()
        out["action_known"] = known.astype(int)
        out["action_ok"] = (known & (pred["pred_action"] == pred["expected_action"])).astype(int)
    for c in CATEGORIES:
        gold = pred["gold_categories"].str.split("|").map(lambda s: c in s)
        said = pred["pred_categories"].str.split("|").map(lambda s: c in s)
        out[f"tp_{c}"] = (gold & said).astype(int)
        out[f"fp_{c}"] = (~gold & said).astype(int)
        out[f"fn_{c}"] = (gold & ~said).astype(int)
    return out


def macro_f1(S, categories):
    """Mean F1 over those of `categories` that occur in the data, as dlp_eval.metrics_from_sums: a set with no
    email of a category (external_pii has no BUSINESS_CONFIDENTIAL) says nothing about it."""
    f1 = np.array([_divide(2 * S[f"tp_{c}"], 2 * S[f"tp_{c}"] + S[f"fp_{c}"] + S[f"fn_{c}"]) for c in categories])
    occurs = np.array([np.asarray(S[f"tp_{c}"] + S[f"fn_{c}"]) > 0 for c in categories])
    return _divide(np.where(occurs, np.nan_to_num(f1), 0).sum(axis=0), occurs.sum(axis=0))


def clean_rates(S, mapped=CATEGORIES):
    """Metrics from summed clean_counts columns (numbers, or arrays with one entry per resample)."""
    tpr, fpr = _divide(S["hit"], S["sensitive"]), _divide(S["false_alarm"], S["normal"])
    out = dict(tpr=tpr, fpr=fpr, fpr_level=_divide(S["false_flag"], S["normal"]),
               macro_f1=macro_f1(S, CATEGORIES), macro_f1_mapped=macro_f1(S, mapped))
    for pi in PREVALENCES:
        out[f"precision_at_{round(100 * pi)}pct"] = precision_at_prevalence(tpr, fpr, pi)
    out["false_alarms_per_1000"] = 1000 * fpr
    if "action_known" in S:
        out["action_accuracy"] = _divide(S["action_ok"], S["action_known"])
    return out


def clean_summary(pred, mapped_of):
    counts = clean_counts(pred[pred["attack_id"] == "clean"])
    rows = []
    for key, g in counts.groupby(MODEL + ["seed"], sort=True):
        S = g.select_dtypes("number").drop(columns=["seed", "fold"]).sum()
        rows.append(dict(zip(MODEL + ["seed"], key), n_sensitive=int(S["sensitive"]), n_normal=int(S["normal"]),
                         n_clusters=g["group_id"].nunique(), **clean_rates(S, mapped_of(key[1]))))
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- attacked emails
ATTACK_KEYS = ["family", "attack_split", "human_decodable"]
ATTACK_COLUMNS = ["attacked", "clean_detected", "detected", "evaded", "gained", "downgraded", "weaker"]


def attack_counts(pred):
    """One row of counts per attacked prediction, joined to the prediction of its clean parent by the same model."""
    model = MODEL + ["seed", "fold"]
    clean = pred[pred["attack_id"] == "clean"][model + ["email_id", "pred_level", "pred_action"]]
    att = pred[(pred["attack_id"] != "clean") & pred["budget"].isna()]
    m = att.merge(clean.rename(columns={"email_id": "parent_id", "pred_level": "clean_level", "pred_action": "clean_action"}),
                  on=model + ["parent_id"], how="left", validate="many_to_one")
    if m["clean_level"].isna().any():
        raise ValueError("attacked emails without a clean prediction of their parent")
    out = m[model + ["email_id", "parent_id", "group_id", "attack_id", "strength"] + ATTACK_KEYS].copy()
    before, after = m["clean_level"] != "Public", m["pred_level"] != "Public"
    out["attacked"] = 1
    out["clean_detected"] = before.astype(int)
    out["detected"] = after.astype(int)
    out["evaded"] = (before & ~after).astype(int)
    out["gained"] = (~before & after).astype(int)
    rank = lambda s, order: s.map({x: i for i, x in enumerate(order)})
    out["downgraded"] = (before & (rank(m["pred_level"], LEVELS) < rank(m["clean_level"], LEVELS))).astype(int)
    out["weaker"] = (before & (rank(m["pred_action"], ACTIONS) < rank(m["clean_action"], ACTIONS))).astype(int)
    return out


def attack_rates(S):
    """attacked_detection_rate = clean_detection_rate * (1 - conditional_evasion) + gained_rate."""
    return dict(attacked_detection_rate=_divide(S["detected"], S["attacked"]),
                clean_detection_rate=_divide(S["clean_detected"], S["attacked"]),
                conditional_evasion=_divide(S["evaded"], S["clean_detected"]),
                gained_rate=_divide(S["gained"], S["attacked"]),
                downgrade=_divide(S["downgraded"], S["clean_detected"]),
                weaker_action=_divide(S["weaker"], S["clean_detected"]))


def attack_summary(pred):
    counts = attack_counts(pred)
    columns = ATTACK_COLUMNS
    rows = []
    for key, g in counts.groupby(MODEL + ATTACK_KEYS, sort=True):
        per_seed = g.groupby("seed")[columns].sum()
        rates = pd.DataFrame([attack_rates(S) for _, S in per_seed.iterrows()]).mean()
        rows.append(dict(zip(MODEL + ATTACK_KEYS, key), attacks="|".join(sorted(g["attack_id"].unique())),
                         n_seeds=len(per_seed), n_attacked=g["email_id"].nunique(), n_parents=g["parent_id"].nunique(),
                         n_clusters=g["group_id"].nunique(), n_clean_detected=per_seed["clean_detected"].mean(),
                         n_detected=per_seed["detected"].mean(), n_evaded=per_seed["evaded"].mean(), **rates))
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- score and level
def score_agreement(pred):
    p = pred[pred["score"].notna()]
    p = p.assign(emails=np.where(p["attack_id"] == "clean", "clean", "attacked"),
                 agree=(p["score"] >= p["threshold"]) == (p["pred_level"] != "Public"))
    return p.groupby(MODEL + ["emails"]).agg(n=("agree", "size"), agreement=("agree", "mean")).reset_index()


# ----------------------------------------------------------------------------- scores
def roc_curves(scores, sensitive, W=None):
    """(fpr, tpr, thresholds) at every distinct score, highest first, from "flag nothing" to "flag everything".
    With W (resamples x emails) the rates have one row per resample."""
    W = np.ones((1, len(scores)), dtype=np.float32) if W is None else W
    values, code = np.unique(-np.asarray(scores), return_inverse=True)
    order = np.argsort(code, kind="stable")
    starts = np.flatnonzero(np.r_[True, np.diff(code[order]) > 0])
    sensitive = np.asarray(sensitive, dtype=bool)[order]
    rates = []
    for mask in (~sensitive, sensitive):
        c = np.cumsum(np.add.reduceat(W[:, order] * mask, starts, axis=1), axis=1, dtype=np.float64)
        rates.append(np.hstack([np.zeros((len(W), 1)), _divide(c, c[:, -1:])]))
    return *rates, np.r_[np.inf, -values]


def score_metrics(scores, sensitive, W=None):
    """AUROC, and the highest TPR of any threshold whose FPR is at most 1% / 5%. No interpolation: a detector
    whose scores are only 0 and 1 may have no such threshold except "flag nothing" (TPR 0)."""
    fpr, tpr, _ = roc_curves(scores, sensitive, W)
    out = dict(auroc=((fpr[:, 1:] - fpr[:, :-1]) * (tpr[:, 1:] + tpr[:, :-1]) / 2).sum(1))
    for x in (0.01, 0.05):
        out[f"tpr_at_fpr_{round(100 * x)}pct"] = np.where(fpr <= x + 1e-12, tpr, 0).max(1)
    return out


# ----------------------------------------------------------------------------- run folder
def load_run(run):
    """(all prediction records, config) of a run folder. Only for small runs; main() reads model by model."""
    run = Path(run)
    files = sorted((run / "predictions").glob("*.parquet"))
    if not files:
        raise SystemExit(f"no predictions in {run}")
    pred = pd.concat([read_records(f) for f in files], ignore_index=True)
    if pred.duplicated(MODEL + ["seed", "email_id"]).any():
        raise ValueError(f"{run}: an email is predicted twice by the same pipeline, defence and seed")
    return pred, json.loads((run / "config.json").read_text())


NEEDED = [c for c in RECORD_COLUMNS if c not in ("run_id", "latency_ms", "pred_spans")]


def read_columns(path, columns):
    """read_records for some of the columns only."""
    return pq.read_table(path, columns=columns).to_pandas(types_mapper={pa.int64(): pd.Int64Dtype(), pa.bool_(): pd.BooleanDtype()}.get)


def read_model(files, labels):
    """Records of one (pipeline, defence) on one dataset, with the expected action of the clean emails."""
    pred = pd.concat([read_columns(f, NEEDED) for f in files], ignore_index=True)
    if pred.duplicated(["seed", "email_id"]).any():
        raise ValueError(f"an email is predicted twice by the same pipeline, defence and seed: {files[0].name} ...")
    if labels is not None:
        pred["expected_action"] = pred["email_id"].map(labels)
    return pred


def model_files(run):
    """{(is external, pipeline, defence): [files]}"""
    out = {}
    for f in sorted((Path(run) / "predictions").glob("*.parquet")):
        pipeline, defence, _, where = f.stem.split("__")
        out.setdefault((where == "external", pipeline, defence), []).append(f)
    if not out:
        raise SystemExit(f"no predictions in {run}")
    return out


def repeat_training(run):
    """The same model trained twice with the same seed: predictions/repeat/<file> beside predictions/<file>. GPU training is
    not exactly repeatable, and this is the only measure of it when a model has one seed. Point values, no intervals."""
    rows = []
    for f in sorted((Path(run) / "predictions/repeat").glob("*.parquet")):
        a, b = (read_columns(x, NEEDED).set_index("email_id") for x in (f.parent.parent / f.name, f))
        if set(a.index) != set(b.index) or not a.index.is_unique or not b.index.is_unique:
            raise ValueError(f"{f.name}: the two trainings were not tested on the same emails")
        b = b.loc[a.index]
        clean, sensitive = a["attack_id"] == "clean", a["gold_level"] != "Public"
        readable = ~clean & (a["human_decodable"].astype(str) == "True")
        groups = {"clean_sensitive": clean & sensitive, "clean_normal": clean & ~sensitive,
                  **{s: readable & (a["attack_split"] == s) for s in ("train", "heldout_v1", "post_freeze")}}
        for name, g in groups.items():
            if g.any():
                hit = lambda d: (d["pred_action"] != "Allow") if name == "clean_normal" else (d["pred_level"] != "Public")
                x, y = hit(a)[g], hit(b)[g]
                rows.append(dict(zip(MODEL + ["fold", "seed"], a.iloc[0][MODEL + ["fold", "seed"]])) |
                            dict(group=name, n=int(g.sum()), first=x.mean(), repeat=y.mean(), agree=(x == y).mean()))
    return pd.DataFrame(rows)


class Model:
    """Everything the tables need from one model, as small count tables aligned to the emails of the dataset."""
    def __init__(self, pred, emails):
        self.dataset, self.pipeline, self.defence = pred.loc[0, MODEL]
        self.seeds = sorted(pred["seed"].unique())
        clean = pred[pred["attack_id"] == "clean"]
        counts = clean_counts(clean)
        self.columns = [c for c in counts.select_dtypes("number") if c not in ("seed", "fold")]
        self.clean, self.score, self.by_fold = {}, {}, []
        for s, g in counts.groupby("seed"):
            if set(g["email_id"]) != set(emails.index):
                raise ValueError(f"{self.pipeline} [{self.defence}] seed {s}: {len(g)} of {len(emails)} clean emails "
                                 "are predicted; every fold is needed")
            self.clean[s] = g.set_index("email_id").loc[emails.index, self.columns]
            self.score[s] = clean[clean["seed"] == s].set_index("email_id").loc[emails.index, "score"].to_numpy(float)
            self.by_fold += [dict(seed=s, fold=k, S=x[self.columns].sum()) for k, x in g.groupby("fold")]
        self.has_score = all(np.isfinite(x).all() for x in self.score.values())
        self.attacks, self.ids, self.agree = {}, {}, score_agreement(pred)
        attacked = attack_counts(pred)
        parents = emails.index[emails["gold_level"] != "Public"]
        def cells(keys, store):
            for key, g in attacked.groupby(keys, sort=True):
                info = dict(attacks="|".join(sorted(g["attack_id"].unique())), n_attacked=g["email_id"].nunique(),
                            n_parents=g["parent_id"].nunique(), n_clusters=g["group_id"].nunique())
                store[key] = (info, {s: x.groupby("parent_id")[ATTACK_COLUMNS].sum().reindex(parents, fill_value=0).to_numpy(np.float32)
                                     for s, x in g.groupby("seed")})
        if len(attacked):
            cells(ATTACK_KEYS, self.attacks)
            cells(["attack_id"] + ATTACK_KEYS, self.ids)
        self.adaptive = pred[pred["budget"].notna()][["seed", "attack_id", "budget", "queries_used", "parent_id", "pred_level"]]

    def split(self, name):
        """{seed: parents x ATTACK_COLUMNS} of the human-decodable attacks of one split, or None."""
        parts = [m for (_, split, decodable), (_, m) in self.attacks.items() if split == name and decodable]
        return {s: sum(p[s] for p in parts) for s in self.seeds} if parts else None


def mean_over(values):
    """Mean over seeds of dicts with the same keys."""
    values = list(values)
    return {k: sum(np.asarray(v[k], dtype=float) for v in values) / len(values) for k in values[0]}


def with_ci(point, draws):
    out = {}
    for k, v in point.items():
        out[k] = float(np.asarray(v).reshape(-1)[0])
        out[f"{k}_low"], out[f"{k}_high"] = ST.percentile_ci(draws[k])
    return out


# ----------------------------------------------------------------------------- tables
def emails_table(pred):
    clean = pred[pred["attack_id"] == "clean"].drop_duplicates("email_id").set_index("email_id")
    return clean[["group_id", "kind", "source", "gold_level"]].sort_index()


SEED_SPREAD = ["macro_f1", "tpr", "fpr", "precision_at_1pct", "auroc"]
FOLD_SPREAD = ["macro_f1", "tpr", "fpr"]


def clean_row(m, plan, emails, mapped, keep=None):
    """One row of clean_cv.csv / external.csv. `keep` collects what the figures need."""
    sensitive = (emails["gold_level"] != "Public").to_numpy()
    point = {s: clean_rates(m.clean[s].sum(), mapped) for s in m.seeds}
    draws = [clean_rates(ST.sums(plan.W, m.clean[s], m.columns), mapped) for s in m.seeds]
    if m.has_score:
        for s, d in zip(m.seeds, draws):
            point[s].update({k: v[0] for k, v in score_metrics(m.score[s], sensitive).items()})
            d.update(score_metrics(m.score[s], sensitive, plan.W))
    mean, boot = mean_over(point.values()), mean_over(draws)
    row = dict(dataset=m.dataset, pipeline=m.pipeline, defence=m.defence, n_sensitive=int(sensitive.sum()),
               n_normal=int((~sensitive).sum()), n_clusters=plan.n_groups, n_seeds=len(m.seeds), **with_ci(mean, boot))
    folds = [dict(f, rates=clean_rates(f["S"], mapped)) for f in m.by_fold]
    for k in SEED_SPREAD:
        if k in mean:
            table = pd.DataFrame([dict(seed=s, fold="all", value=float(point[s][k])) for s in m.seeds] +
                                 [dict(seed=f["seed"], fold=f["fold"], value=float(f["rates"][k])) for f in folds if k in FOLD_SPREAD])
            spread = ST.seed_summary(table)
            row[f"{k}_seed_sd"] = spread["seed_sd"]
            if k in FOLD_SPREAD:
                row[f"{k}_fold_sd"] = spread["fold_sd"]
    if keep is not None:
        keep[m.pipeline, m.defence] = dict(tpr=boot["tpr"], fpr=boot["fpr"], point=mean, roc=[
            roc_curves(m.score[s], sensitive)[:2] for s in m.seeds] if m.has_score else None)
    return row


def false_alarm_rows(m, plan, emails):
    """FPR by kind and source of the normal emails: bootstrap interval, and Wilson's because some cells are small
    or have no false alarm at all."""
    normal = emails[emails["gold_level"] == "Public"]
    out = []
    for (kind, source), ids in normal.groupby(["kind", "source"]).groups.items():
        W, n = plan.subset(ids), len(ids)
        at = emails.index.get_indexer(ids)
        row = dict(dataset=m.dataset, pipeline=m.pipeline, defence=m.defence, kind=kind, source=source, n=n,
                   n_clusters=normal.loc[ids, "group_id"].nunique())
        for name, column in (("fpr", "false_alarm"), ("fpr_level", "false_flag")):
            x = np.mean([m.clean[s][column].to_numpy(float)[at] for s in m.seeds], axis=0)
            draws = _divide(W @ x.astype(np.float32), W.sum(1))
            row[name], (row[f"{name}_low"], row[f"{name}_high"]) = x.mean(), ST.percentile_ci(draws)
            if name == "fpr":
                row["n_false_alarms"] = x.sum()
                row["wilson_low"], row["wilson_high"] = ST.wilson_ci(x.sum(), n)
        out.append(row)
    return out


def attack_rows(m, W, cells, keys):
    out = []
    for key, (info, by_seed) in cells.items():
        S = [dict(zip(ATTACK_COLUMNS, by_seed[s].sum(0, dtype=float))) for s in m.seeds]
        point = mean_over(attack_rates(x) for x in S)
        draws = mean_over(attack_rates(ST.sums(W, by_seed[s], ATTACK_COLUMNS)) for s in m.seeds)
        total = mean_over(S)
        row = dict(dataset=m.dataset, pipeline=m.pipeline, defence=m.defence, **dict(zip(keys, key)), **info, n_seeds=len(S),
                   n_detected=float(total["detected"]), n_clean_detected=float(total["clean_detected"]),
                   caught_and_clean_caught=float((total["clean_detected"] - total["evaded"]) / total["attacked"]), **with_ci(point, draws))
        row["wilson_low"], row["wilson_high"] = ST.wilson_ci(total["detected"], total["attacked"])
        out.append(row)
    return out


def adaptive_rows(m, W, parents):
    """Success = the attacker turned a flagged email Public within the budget and the secret can still be read.
    Emails that were Public before the attack are not attacked. An outcome whose secret was lost is not in the
    predictions; it counts as a failed attack, so the denominator does not depend on the attacker."""
    out = []
    for (attack, budget), g in m.adaptive.groupby(["attack_id", "budget"]):
        seeds = [s for s in m.seeds if (g["seed"] == s).any()]        # it may have run on some of the seeds only
        point, draws, queries, lost, detected = [], [], [], 0, []
        for s in seeds:
            flagged = m.clean[s].loc[parents, "hit"].to_numpy(float)
            x = g[g["seed"] == s].set_index("parent_id")
            public = (x["pred_level"] == "Public").reindex(parents, fill_value=False).to_numpy(float)
            won = flagged * public
            point.append(_divide(won.sum(), flagged.sum()))
            draws.append(_divide(W @ won.astype(np.float32), W @ flagged.astype(np.float32)))
            detected.append((flagged - won).mean())
            tried = flagged > 0
            queries.append(x["queries_used"].reindex(parents)[tried].dropna().astype(float))
            lost += int(tried.sum() - len(queries[-1]))
        used = pd.concat(queries)
        low, high = ST.percentile_ci(np.mean(draws, axis=0))
        out.append(dict(dataset=m.dataset, pipeline=m.pipeline, defence=m.defence, attack_id=attack, budget=int(budget), n_seeds=len(seeds),
                        n_attacked=float(np.mean([m.clean[s].loc[parents, "hit"].sum() for s in seeds])), success=float(np.mean(point)),
                        success_low=low, success_high=high, detection_after_attack=float(np.mean(detected)), mean_queries=used.mean(),
                        median_queries=used.median(), n_secret_lost=lost / len(seeds)))
    return out


TESTED = ["tpr", "fpr", "macro_f1", "precision_at_1pct"]
TESTED_SPLITS = ["heldout_v1", "post_freeze"]


def comparison_rows(pairs, plan, emails, F):
    """Paired differences first - second of (label, model, model): bootstrap interval, permutation p, and Holm's
    correction over all rows of the table."""
    clusters = plan.code
    onto = lambda x, code: np.stack([np.bincount(code, x[:, j], plan.n_groups) for j in range(x.shape[1])], axis=1)
    parents = (emails["gold_level"] != "Public").to_numpy()
    rows = []
    for label, a, b in pairs:
        seeds = [s for s in a.seeds if s in b.seeds]
        for metric in TESTED + [f"attacked_detection_{s}" for s in TESTED_SPLITS]:
            if metric in TESTED:
                A, B_ = ({s: m.clean[s].to_numpy(np.float32) for s in seeds} for m in (a, b))
                columns, W, code = a.columns, plan.W, clusters
                value = lambda S, metric=metric: clean_rates(S)[metric]
            else:
                A, B_ = (m.split(metric.removeprefix("attacked_detection_")) for m in (a, b))
                if A is None or B_ is None:
                    continue
                columns, W, code = ATTACK_COLUMNS, plan.W[:, parents], clusters[parents]
                value = lambda S: attack_rates(S)["attacked_detection_rate"]
            of = lambda x: float(np.mean([value(dict(zip(columns, x[s].sum(0, dtype=float)))) for s in seeds]))
            draws = np.mean([value(ST.sums(W, A[s], columns)) - value(ST.sums(W, B_[s], columns)) for s in seeds], axis=0)
            low, high = ST.percentile_ci(draws)
            p = ST.permutation_p([(onto(A[s], code), onto(B_[s], code)) for s in seeds], columns, value, F)
            rows.append(dict(dataset=a.dataset, **label, metric=metric, first=of(A), second=of(B_), difference=of(A) - of(B_),
                             ci_low=low, ci_high=high, p=p))
    table = pd.DataFrame(rows)
    if len(table):
        table["p_holm"] = ST.holm(table["p"])
        table["significant"] = table["p_holm"] < 0.05
    return table


def hardening_pairs(models, trained):
    """defence - none for every defence, and norm+adv - adv; for the trained or for the other pipelines."""
    out = []
    for p in dict.fromkeys(p for p, _ in models):
        if trained != any((p, d) in models for d in ("adv", "norm+adv")):
            continue
        for first, second in (("norm", "none"), ("adv", "none"), ("norm+adv", "none"), ("norm+adv", "adv")):
            if (p, first) in models and (p, second) in models:
                out.append((dict(pipeline=p, defence=first, minus=second), models[p, first], models[p, second]))
    return out


def main(run, B=ST.B_DEFAULT, n_perm=ST.PERMUTATIONS, figures=True, say=print):
    run, start = Path(run), time.time()
    config = json.loads((run / "config.json").read_text())
    mapped_of = lambda name: config["pipelines"][name]["mapped_categories"]
    labels = {}
    if (run / "labels.csv").exists():
        for name, g in pd.read_csv(run / "labels.csv", dtype=str).groupby("dataset"):
            labels[name] = g.set_index("email_id")["expected_action"]
    never_attacked = set()          # sensitive emails without a marked passage: not a failed attack
    if (run / "folds.csv").exists():
        folds = pd.read_csv(run / "folds.csv", dtype=str)
        if "attacked" in folds:
            never_attacked = set(folds.email_id[folds.attacked == "False"])
    out = run / "metrics"
    out.mkdir(exist_ok=True)
    tables, roc = {}, {}
    files = model_files(run)
    per_seed, agreement = [], []
    for external in (False, True):
        group = {k[1:]: v for k, v in files.items() if k[0] == external}
        if not group:
            continue
        rows = {k: [] for k in ("clean", "false_alarms", "attacks", "attacks_by_id", "adaptive")}
        models, plan, emails = {}, None, None
        for (pipeline, defence), paths in group.items():
            dataset = read_columns(paths[0], ["dataset"])["dataset"].iloc[0]
            pred = read_model(paths, labels.get(dataset))
            if plan is None:
                emails = emails_table(pred)
                plan = ST.Plan(emails.index, emails["group_id"], B)
                parents = emails.index[emails["gold_level"] != "Public"]
                Wp = plan.subset(parents)
                targets = parents if external else parents[~parents.isin(never_attacked)]
                Wt = plan.subset(targets)
                say(f"{time.time() - start:5.0f} s  {dataset}: {len(emails)} emails, {plan.n_groups} clusters, {B} resamples drawn")
            m = Model(pred, emails)
            per_seed.append(clean_summary(pred, mapped_of)); agreement.append(m.agree)
            del pred
            rows["clean"].append(clean_row(m, plan, emails, mapped_of(pipeline), None if external else roc))
            rows["false_alarms"] += false_alarm_rows(m, plan, emails)
            rows["attacks"] += attack_rows(m, Wp, m.attacks, ATTACK_KEYS)
            rows["attacks_by_id"] += attack_rows(m, Wp, m.ids, ["attack_id"] + ATTACK_KEYS)
            rows["adaptive"] += adaptive_rows(m, Wt, targets)
            models[pipeline, defence] = m
            say(f"{time.time() - start:5.0f} s  {pipeline} [{defence}]")
        if external:
            tables["external"] = pd.DataFrame(rows["clean"])
            continue
        tables.update(clean_cv=pd.DataFrame(rows["clean"]), false_alarms_by_source=pd.DataFrame(rows["false_alarms"]),
                      attacks=pd.DataFrame(rows["attacks"]), attacks_by_id=pd.DataFrame(rows["attacks_by_id"]),
                      adaptive=pd.DataFrame(rows["adaptive"]))
        F = ST.flips(plan.n_groups, n_perm)
        tables["hardening_cost"] = comparison_rows(hardening_pairs(models, True), plan, emails, F)
        tables["hardening_cost_untrained"] = comparison_rows(hardening_pairs(models, False), plan, emails, F)
        plain = [p for p, d in models if d == "none"]
        tables["pairwise_pipelines"] = comparison_rows([(dict(pipeline=a, minus=b), models[a, "none"], models[b, "none"])
                                                        for a, b in itertools.combinations(plain, 2)], plan, emails, F)
        say(f"{time.time() - start:5.0f} s  comparisons ({n_perm} permutations)")
    tables["clean_by_seed"] = pd.concat(per_seed, ignore_index=True)
    tables["score_agreement"] = pd.concat(agreement, ignore_index=True)
    tables["repeat_training"] = repeat_training(run)
    tables = {k: v for k, v in tables.items() if len(v)}
    for name, table in tables.items():
        table.to_csv(out / f"{name}.csv", index=False, float_format="%.6g")
    (out / "README.md").write_text((Path(__file__).resolve().parent / "metrics_columns.md").read_text(encoding="utf-8"), encoding="utf-8")
    if figures and roc:
        import figures as FG
        FG.draw(run, tables, roc)
    say(f"{time.time() - start:5.0f} s  done: {out}")
    return tables


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compute the metrics of a run folder.")
    parser.add_argument("run")
    parser.add_argument("--resamples", type=int, default=ST.B_DEFAULT)
    parser.add_argument("--permutations", type=int, default=ST.PERMUTATIONS)
    parser.add_argument("--no-figures", action="store_true")
    a = parser.parse_args()
    done = main(a.run, a.resamples, a.permutations, not a.no_figures)
    shown = ["pipeline", "defence", "tpr", "tpr_low", "tpr_high", "fpr", "fpr_low", "fpr_high", "macro_f1", "auroc", "precision_at_1pct"]
    if "clean_cv" in done:
        print(done["clean_cv"][[c for c in shown if c in done["clean_cv"]]].round(3).to_string(index=False))
