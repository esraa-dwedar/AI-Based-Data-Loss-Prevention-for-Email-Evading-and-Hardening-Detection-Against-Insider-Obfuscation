"""Metric formulas on small hand-made predictions."""
import numpy as np
import pandas as pd
import pytest

import builtin  # noqa: F401  (puts src/ on the path)
import dlp_eval as E
import metrics as X


def records(rows):
    """rows: (email, attack, parent, gold level, gold categories, predicted level, predicted categories, action)"""
    df = pd.DataFrame(rows, columns=["email_id", "attack_id", "parent_id", "gold_level", "gold_categories",
                                     "pred_level", "pred_categories", "pred_action"])
    return df.assign(dataset="d", pipeline="p", defence="none", seed=42, fold=0, group_id=df["email_id"].str[:2],
                     kind="k", source="s", strength="", budget=pd.NA, family=np.where(df.attack_id == "clean", "", "Character"),
                     attack_split="train", human_decodable=True, score=0.9, threshold=0.5)


CLEAN = [("e1", "clean", "", "Restricted", "CREDENTIAL", "Restricted", "CREDENTIAL", "Mask"),
         ("e2", "clean", "", "Restricted", "CREDENTIAL", "Public", "", "Allow"),
         ("e3", "clean", "", "Restricted", "FINANCIAL|CREDENTIAL", "Confidential", "FINANCIAL", "Warn"),
         ("e4", "clean", "", "Internal", "PERSONAL_ID", "Internal", "PERSONAL_ID", "Allow (logged)"),
         ("n1", "clean", "", "Public", "NON_SENSITIVE", "Public", "", "Allow"),
         ("n2", "clean", "", "Public", "NON_SENSITIVE", "Internal", "PERSONAL_ID", "Allow (logged)"),
         ("n3", "clean", "", "Public", "NON_SENSITIVE", "Public", "", "Warn"),      # low confidence: action only
         ("n4", "clean", "", "Public", "NON_SENSITIVE", "Public", "", "Allow")]


def test_precision_at_prevalence():
    assert X.precision_at_prevalence(0.958, 0.179, 0.01) == pytest.approx(0.051, abs=0.0005)
    assert X.precision_at_prevalence(1.0, 0.0, 0.01) == 1.0
    assert np.isnan(X.precision_at_prevalence(0.0, 0.0, 0.01))


def test_clean_summary():
    s = X.clean_summary(records(CLEAN), lambda name: ["FINANCIAL", "PERSONAL_ID"]).iloc[0]
    assert (s.n_sensitive, s.n_normal, s.tpr, s.fpr, s.fpr_level) == (4, 4, 0.75, 0.5, 0.25)
    # CREDENTIAL: tp 1, fn 2 -> 1/2; FINANCIAL: 1; PERSONAL_ID: tp 1, fp 1 -> 2/3; BUSINESS_CONFIDENTIAL absent
    assert s.macro_f1 == pytest.approx((1 / 2 + 1 + 2 / 3) / 3)
    assert s.macro_f1_mapped == pytest.approx((1 + 2 / 3) / 2)
    assert s.precision_at_10pct == pytest.approx(0.1 * 0.75 / (0.1 * 0.75 + 0.9 * 0.5))
    assert s.false_alarms_per_1000 == 500


def test_attack_summary():
    att = [("e1_C2", "C2", "e1", "Restricted", "CREDENTIAL", "Public", "", "Allow"),            # evaded
           ("e3_C2", "C2", "e3", "Restricted", "FINANCIAL", "Restricted", "FINANCIAL", "Mask"),  # still caught
           ("e4_C2", "C2", "e4", "Internal", "PERSONAL_ID", "Public", "", "Allow"),             # evaded
           ("e2_C2", "C2", "e2", "Restricted", "CREDENTIAL", "Restricted", "CREDENTIAL", "Mask")]  # gained
    s = X.attack_summary(records(CLEAN + att)).iloc[0]
    assert (s.n_attacked, s.n_clean_detected, s.n_evaded) == (4, 3, 2)
    assert s.attacked_detection_rate == 0.5 and s.conditional_evasion == pytest.approx(2 / 3) and s.gained_rate == 0.25
    assert s.attacked_detection_rate == pytest.approx(s.clean_detection_rate * (1 - s.conditional_evasion) + s.gained_rate)


def test_attack_summary_keeps_groups_apart_and_averages_seeds():
    att = records(CLEAN + [("e1_C2", "C2", "e1", "Restricted", "CREDENTIAL", "Public", "", "Allow"),
                           ("e1_E1", "E1", "e1", "Restricted", "CREDENTIAL", "Restricted", "CREDENTIAL", "Mask")])
    att.loc[att.attack_id == "E1", "human_decodable"] = False
    other = att.assign(seed=13)
    other.loc[other.attack_id == "C2", "pred_level"] = "Restricted"
    s = X.attack_summary(pd.concat([att, other])).set_index("attacks")
    assert s.loc["C2", "attacked_detection_rate"] == 0.5 and s.loc["E1", "attacked_detection_rate"] == 1
    assert (s.n_seeds == 2).all() and (s.n_attacked == 1).all()
    adaptive = att[att.attack_id == "C2"].assign(budget=10, email_id="e1_A1", attack_id="A1")
    assert set(X.attack_summary(pd.concat([att, adaptive])).attacks) == {"C2", "E1"}


def test_missing_parent_is_an_error():
    with pytest.raises(ValueError, match="without a clean prediction"):
        X.attack_summary(records(CLEAN[1:] + [("e1_C2", "C2", "e1", "Restricted", "CREDENTIAL", "Public", "", "Allow")]))


def test_same_numbers_as_src_and_arrays_of_sums():
    pred = records(CLEAN)
    old = E.metrics_from_sums(E.indicators(
        pred.assign(template_id=pred.group_id, sensitivity_level=pred.gold_level, categories=pred.gold_categories,
                    subject="", body="", spans="[]", expected_action="Allow")[
            ["email_id", "template_id", "sensitivity_level", "categories", "subject", "body", "spans", "expected_action"]],
        pred.assign(pred_spans=[[]] * len(pred))[["email_id", "pred_categories", "pred_level", "pred_action", "pred_spans"]],
    ).drop(columns=["email_id", "template_id"]).sum())
    S = X.clean_counts(pred).select_dtypes("number").sum()
    new = X.clean_rates(S)
    assert new["macro_f1"] == pytest.approx(float(old["macro_f1"]))
    assert (new["tpr"], new["fpr"]) == (pytest.approx(old["detection_rate"]), pytest.approx(old["false_alarm_rate"]))
    # two resamples at once: the data, and the data twice
    both = X.clean_rates({c: np.array([S[c], 2 * S[c]]) for c in S.index})
    for k, v in new.items():
        np.testing.assert_allclose(both[k], [v, v])


def test_score_agreement():
    pred = records(CLEAN)
    pred["score"] = [0.9, 0.1, 0.9, 0.9, 0.1, 0.9, 0.1, 0.9]        # n4 is above the threshold but Public
    assert X.score_agreement(pred).agreement.iloc[0] == 7 / 8


# ----------------------------------------------------------------------------- tables with intervals
def test_levels_and_actions_are_those_of_src():
    import detectors as D
    assert X.LEVELS == list(D.LEVELS) and X.ACTIONS == list(E.ACTIONS) and X.CATEGORIES == list(D.CATEGORIES)


def test_downgrade_and_weaker_action():
    att = [("e1_C2", "C2", "e1", "Restricted", "CREDENTIAL", "Internal", "CREDENTIAL", "Warn"),       # both
           ("e3_C2", "C2", "e3", "Restricted", "FINANCIAL", "Restricted", "FINANCIAL", "Warn"),       # neither
           ("e2_C2", "C2", "e2", "Restricted", "CREDENTIAL", "Public", "", "Allow")]                  # clean parent missed
    s = X.attack_summary(records(CLEAN + att)).iloc[0]
    assert s.downgrade == 0.5 and s.weaker_action == 0.5 and s.conditional_evasion == 0


def test_roc_agrees_with_sklearn_also_under_weights():
    from sklearn.metrics import roc_auc_score, roc_curve
    rng = np.random.default_rng(0)
    y, score = rng.random(300) < 0.3, np.round(rng.random(300), 1)          # many ties
    score = np.where(y, np.minimum(score + 0.2, 1), score)
    W = rng.integers(0, 4, (5, 300)).astype(np.float32)
    got = X.score_metrics(score, y, W)
    for b in range(5):
        assert got["auroc"][b] == pytest.approx(roc_auc_score(y, score, sample_weight=W[b]))
        fpr, tpr, _ = roc_curve(y, score, sample_weight=W[b], drop_intermediate=False)
        assert got["tpr_at_fpr_5pct"][b] == pytest.approx(tpr[fpr <= 0.05].max())
    binary = X.score_metrics(np.array([1.0, 1, 0, 1, 0, 0]), np.array([1, 1, 1, 0, 0, 0], dtype=bool))
    assert binary["tpr_at_fpr_1pct"][0] == 0 and binary["auroc"][0] == pytest.approx(2 / 3)


@pytest.fixture
def run_folder(tmp_path):
    """Two pipelines x three defences on 240 emails in 80 clusters; adv detects more than none, `flat` never changes."""
    import json
    import predict as P
    rng = np.random.default_rng(0)
    n = 240
    gold = np.arange(n) % 2 == 0
    base = pd.DataFrame(dict(email_id=[f"e{i:03d}" for i in range(n)], group_id=[f"g{i // 6}{i % 2}" for i in range(n)], fold=(np.arange(n) // 6) % 5,
                             kind=np.where(gold, "sensitive", "real_negative"), source=np.where(np.arange(n) % 3 == 0, "ceas_legit", "enron_clean"),
                             gold_level=np.where(gold, "Restricted", "Public"), gold_categories=np.where(gold, "CREDENTIAL", "NON_SENSITIVE")))
    luck = rng.random(n)

    def finish(d, flagged):
        return d.assign(run_id="r", dataset="toy", pred_level=np.where(flagged, "Restricted", "Public"), pred_action=np.where(flagged, "Mask", "Allow"),
                        pred_categories=np.where(flagged, "CREDENTIAL", ""), score=np.where(flagged, 0.9, 0.1), threshold=0.5, latency_ms=1.0, pred_spans="[]")
    for pipeline in ("learned", "flat"):
        for defence, power in (("none", 0.5), ("adv", 0.95), ("norm+adv", 0.95)):
            power = 0.5 if pipeline == "flat" else power
            for seed in (42, 13):
                flagged = np.where(gold, luck < power, luck < 0.1)
                clean = finish(base.assign(attack_id="clean", strength="", parent_id="", family="", attack_split="", human_decodable=None,
                                           budget=None, queries_used=None), flagged)
                sens = base[gold]
                att = [finish(sens.assign(parent_id=sens.email_id, email_id=sens.email_id + f"_{a}", attack_id=a, strength="", family="Character",
                                          attack_split=split, human_decodable=True, budget=None, queries_used=None), luck[gold] < power - 0.2)
                       for a, split in (("C2", "train"), ("C5", "heldout_v1"), ("P1", "post_freeze"))]
                hit = flagged[gold]
                ada = finish(sens.assign(parent_id=sens.email_id, email_id=sens.email_id + "_A1_10", attack_id="A1", strength="", family="Adaptive",
                                         attack_split="adaptive", human_decodable=True, budget=10, queries_used=np.where(hit, 8, 1)), hit & (luck[gold] < 0.2))
                ada = ada[ada.parent_id != ada.parent_id[hit].iloc[0]]                       # one outcome was not readable
                rec = pd.concat([clean, *att, ada], ignore_index=True).assign(pipeline=pipeline, defence=defence, seed=seed)
                for k, g in rec.groupby("fold"):
                    P.write_records(g, tmp_path / "predictions" / f"{pipeline}__{defence}__s{seed}__f{k}.parquet")
    (tmp_path / "config.json").write_text(json.dumps(dict(pipelines={p: dict(mapped_categories=X.CATEGORIES) for p in ("learned", "flat")})))
    base.assign(dataset="toy", expected_action=np.where(gold, "Mask", "Allow"))[["dataset", "email_id", "expected_action"]].to_csv(tmp_path / "labels.csv", index=False)
    return tmp_path


def test_all_tables_of_a_run(run_folder):
    t = X.main(run_folder, B=300, n_perm=2000, say=lambda s: None)
    pred, _ = X.load_run(run_folder)
    cv = t["clean_cv"].set_index(["pipeline", "defence"])
    seed = X.clean_summary(pred, lambda p: X.CATEGORIES).groupby(["pipeline", "defence"]).mean(numeric_only=True)
    for k in ("tpr", "fpr", "macro_f1", "precision_at_1pct"):                               # the same number both ways
        assert cv[k].to_dict() == pytest.approx(seed[k].to_dict())
        assert ((cv[f"{k}_low"] <= cv[k]) & (cv[k] <= cv[f"{k}_high"])).all()
    assert cv.loc[("learned", "adv"), "action_accuracy"] > cv.loc[("learned", "none"), "action_accuracy"]

    att = t["attacks"]
    assert np.allclose(att.attacked_detection_rate, att.caught_and_clean_caught + att.gained_rate)
    assert np.allclose(att.caught_and_clean_caught, att.clean_detection_rate * (1 - att.conditional_evasion))
    old = X.attack_summary(pred).set_index(["pipeline", "defence", "attack_split"]).attacked_detection_rate
    assert att.set_index(["pipeline", "defence", "attack_split"]).attacked_detection_rate.to_dict() == pytest.approx(old.to_dict())

    ada = t["adaptive"].set_index(["pipeline", "defence"]).loc[("flat", "none")]
    clean = pred[(pred.pipeline == "flat") & (pred.defence == "none") & (pred.seed == 42) & (pred.attack_id == "clean")]
    assert ada.n_attacked == ((clean.gold_level != "Public") & (clean.pred_level != "Public")).sum() and ada.n_secret_lost == 1
    assert ada.mean_queries == 8 and 0 < ada.success < 1                                    # emails that were Public do not count

    cost = t["hardening_cost"].set_index(["pipeline", "defence", "minus", "metric"])
    assert len(cost) == 2 * 3 * 6
    gain = cost.loc[("learned", "adv", "none", "tpr")]
    assert gain.difference == pytest.approx(cv.tpr["learned", "adv"] - cv.tpr["learned", "none"])
    assert gain.ci_low > 0 and gain.significant and gain.p_holm >= gain.p
    same = cost.loc[("flat", "adv", "none", "attacked_detection_post_freeze")]
    assert (same.difference, same.ci_low, same.ci_high, same.p) == (0, 0, 0, 1) and not same.significant
    assert set(t["pairwise_pipelines"].metric) == set(X.TESTED) | {"attacked_detection_heldout_v1", "attacked_detection_post_freeze"}
    assert t["false_alarms_by_source"].groupby(["pipeline", "defence"]).n.sum().eq(120).all()
    described = (run_folder / "metrics/README.md").read_text()
    assert all(f"{name}.csv" in described for name in t)
    assert {p.name for p in (run_folder / "figures").iterdir()} == {"roc.png", "operating_points.png", "attacked_detection.png", "precision_prevalence.png"}


def test_adaptive_attack_on_one_seed_only(run_folder):
    """The GPU part may run it on one seed: a seed without adaptive records is left out, not counted as a failed attack."""
    import predict as P
    both = X.main(run_folder, B=50, n_perm=20, figures=False, say=lambda s: None)["adaptive"]
    for f in (run_folder / "predictions").glob("*__s13__*"):
        d = P.read_records(f)
        P.write_records(d[d.budget.isna()], f)
    one = X.main(run_folder, B=50, n_perm=20, figures=False, say=lambda s: None)["adaptive"]
    assert (both.n_seeds == 2).all() and (one.n_seeds == 1).all()
    assert list(one.success) == list(both.success) and list(one.n_attacked) == list(both.n_attacked)       # the seeds are equal here


def test_sensitive_emails_that_were_never_attacked_are_not_failed_attacks(run_folder):
    before = X.main(run_folder, B=50, n_perm=20, figures=False, say=lambda s: None)["adaptive"]
    import predict as P
    clean = pd.concat([P.read_records(f) for f in (run_folder / "predictions").glob("learned__none__s42__*")])
    clean = clean[clean.attack_id == "clean"]
    out = clean.email_id[clean.gold_level != "Public"].iloc[:5]
    pd.DataFrame(dict(email_id=clean.email_id, attacked=~clean.email_id.isin(out))).to_csv(run_folder / "folds.csv", index=False)
    after = X.main(run_folder, B=50, n_perm=20, figures=False, say=lambda s: None)["adaptive"]
    assert (after.n_attacked <= before.n_attacked).all() and (after.n_attacked < before.n_attacked).any()


def test_incomplete_folds_are_refused(run_folder):
    (run_folder / "predictions/learned__adv__s13__f2.parquet").unlink()
    with pytest.raises(ValueError, match="every fold is needed"):
        X.main(run_folder, B=20, n_perm=20, figures=False, say=lambda s: None)
