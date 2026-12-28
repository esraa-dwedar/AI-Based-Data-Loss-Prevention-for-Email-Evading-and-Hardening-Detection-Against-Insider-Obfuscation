"""Report tables, figures, section filler and number check on a small made-up run."""
import json
import re
import shutil
import zipfile
from xml.etree import ElementTree as ET

import numpy as np
import pandas as pd
import pytest

import check_numbers as N
import metrics as X
import sections as S
import stats as ST
import tables as T
from dataset import sha256_file
from test_metrics import run_folder  # noqa: F401  (a fixture)

PIPELINES = {"learned": "tfidf", "flat": "regex"}


@pytest.fixture
def run(run_folder, tmp_path):                                                    # noqa: F811
    """The run of test_metrics with real pipeline names, a data file and a log."""
    for f in (run_folder / "predictions").glob("*.parquet"):
        old = f.name.split("__")[0]
        pd.read_parquet(f).assign(pipeline=PIPELINES[old]).to_parquet(f.with_name(f.name.replace(old, PIPELINES[old], 1)))
        f.unlink()
    labels = pd.read_csv(run_folder / "labels.csv")
    first = pd.read_parquet(next((run_folder / "predictions").glob("tfidf__none__s42__f0*")))
    clean = pd.concat([pd.read_parquet(f) for f in (run_folder / "predictions").glob("tfidf__none__s42__*")]).query("attack_id == 'clean'")
    assert len(clean) == len(labels) and len(first)
    data = clean[["email_id", "group_id", "kind", "source"]].assign(sensitivity_level=clean.gold_level, categories=clean.gold_categories)
    path = run_folder / "data.csv"
    data.to_csv(path, index=False)
    config = dict(run_id="toy", data=dict(path=str(path), sha256=sha256_file(path)), external=None, git=dict(commit="abcdef1234567"),
                  defences_frozen=dict(status="same"), pipelines={p: dict(trainable=True, mapped_categories=X.CATEGORIES) for p in PIPELINES.values()})
    (run_folder / "config.json").write_text(json.dumps(config))
    fits = "INFO tfidf: 9 rows, C=2, thresholds {}\n"
    (run_folder / "log.txt").write_text(f"{fits}INFO fold 0 seed 42 tfidf [none]: 9 records\nINFO fold 0 seed 42 tfidf [norm]: 9 records\n{fits}"
                                        f"WARNING tfidf: chosen at the edge of the grid: C=4096\nINFO fold 1 seed 42 tfidf [none]: 9 records\n{fits}INFO fold 1 seed 42 regex+tfidf [none]: 9 records\n")
    X.main(run_folder, B=200, n_perm=500, say=lambda s: None)
    return run_folder


def hand(tmp_path, **result):
    f = tmp_path / "summary.json"
    f.write_text(json.dumps(dict(result=result) if result else {}))
    return f


DONE = dict(sample=200, errors=3, disputed=12, labels_changed=5, reviewers=1, flagged=344, flagged_not_read=317, inserted=97, inserted_not_fitting=18)


def test_cells_and_bounds():
    row = dict(x=0.9123, x_low=0.888, x_high=0.934)
    assert T.cell(row, "x") == "0.912 [0.89, 0.93]"
    assert T.cell(dict(x=0.004, x_low=0.0031, x_high=0.0049), "x") == "0.004 [0.003, 0.005]"              # two decimals would say [0.00, 0.00]
    low, high = ST.wilson_ci(0, 50)
    assert T.cell(dict(x=0.0, x_low=0.0, x_high=0.0), "x", 50) == f"0.000 [0.00, {high:.2f}]†" and low == 0
    assert T.cell(dict(x=np.nan, x_low=0, x_high=0), "x") == "–" == T.cell({}, "x")
    assert T.at_fpr(dict(k=0.0), "k") == "none‡"
    assert T.change(dict(difference=-0.0312, ci_low=-0.05, ci_high=0.012, significant=True)) == "−0.031 [−0.05, +0.01]*"
    assert (T.p_text(0.0004), T.p_text(0.0312)) == ("< 0.001", "0.031")


def test_bold_needs_a_gap_to_the_second_best():
    c = lambda v, low, high, good=1: T.Cell("t", v, low, high, good)
    assert T.best([dict(a=c(0.9, 0.85, 0.95)), dict(a=c(0.7, 0.6, 0.8)), dict(a=c(0.2, 0.1, 0.3))], ["a"]) == {(0, "a")}
    assert T.best([dict(a=c(0.9, 0.79, 0.95)), dict(a=c(0.7, 0.6, 0.8))], ["a"]) == set()                 # the intervals overlap
    assert T.best([dict(a=c(0.1, 0.05, 0.15, -1)), dict(a=c(0.3, 0.2, 0.4, -1))], ["a"]) == {(0, "a")}    # low is good
    assert T.best([dict(a=c(0.9, 0.85, 0.95, 0)), dict(a=c(0.1, 0, 0.2, 0))], ["a"]) == set() == T.best([dict(a=c(0.9, 0.8, 1))], ["a"])
    t = T.Table("R3a", "t", [dict(Metric=m, a=c(v, v - 0.01, v + 0.01)) for m, v in (("x", 0.1), ("x", 0.2), ("y", 0.8), ("y", 0.9))], groups="Metric")
    assert t.bold == {(1, "a"), (3, "a")}                                                                # each part on its own


def test_tables_say_what_the_metrics_say(run, tmp_path):
    tables, named = T.main(run, hand_file=hand(tmp_path), say=lambda s: None)
    by = {t.name: t for t in tables}
    assert list(by) == ["R1", "R1b", "R1c", "R2", "R3a", "R3b", "R3c", "R3e", "R4", "R5", "R7", "R7b", "R8"]
    cv = pd.read_csv(run / "metrics/clean_cv.csv").set_index(["pipeline", "defence"])
    folder = run / "export/report_tables"
    r1 = pd.read_csv(folder / "R1.csv").set_index("Pipeline")
    r = cv.loc[("tfidf", "none")]
    assert r1.loc["TF-IDF", "Detection rate"].startswith(f"{r.tpr:.3f} [") and named["clean.tfidf.none.tpr"] == r1.loc["TF-IDF", "Detection rate"]
    assert list(pd.read_csv(folder / "R1b.csv").Defence) == ["adv", "norm+adv"] * 2                       # Regex first, defences in a fixed order
    cost = pd.read_csv(run / "metrics/hardening_cost.csv").query("pipeline == 'tfidf' and defence == 'adv' and metric == 'tpr'").iloc[0]
    r5 = pd.read_csv(folder / "R5.csv").set_index(["Pipeline", "Difference"]).loc[("TF-IDF", "adv − none")]
    assert r5["Detection rate"].startswith(f"+{cost.difference:.3f}") and r5["Detection rate"].endswith("*") == cost.significant
    assert named["cost.tfidf.adv-none.tpr.verdict"] == ("significant" if cost.significant else "not significant")
    pair = pd.read_csv(run / "metrics/pairwise_pipelines.csv").query("metric == 'tpr'").iloc[0]             # Regex minus TF-IDF; the table turns it round
    assert (pair.pipeline, pair.minus) == ("regex", "tfidf") and by["R1c"].rows[0]["Difference"] == "TF-IDF − Regex"
    assert by["R1c"].rows[0]["Detection rate"].startswith(f"{T.signed(-pair.difference)} [{T.bounds(-pair.ci_high, -pair.ci_low, signed=True)[0]}")
    assert named["pair.tfidf-regex.tpr.first"] == named["clean.tfidf.none.tpr.point"]
    r3e = pd.read_csv(folder / "R3e.csv", dtype=str).set_index(["Pipeline", "Defence"])["Attacks held out"]
    assert r3e["TF-IDF", "none"] == named["pair.tfidf-regex.attacked_detection_heldout_v1.first"] and r3e["Regex", "none"] == named["pair.tfidf-regex.attacked_detection_heldout_v1.second"]
    assert r3e["TF-IDF", "adv"] == named["cost.tfidf.adv-none.attacked_detection_heldout_v1.first"]
    r7 = pd.read_csv(folder / "R7.csv", keep_default_na=False)
    assert r7.loc[0, "Emails"] == 240 or r7.loc[0, "Emails"] == "240"
    assert (r7.Group == "Level").sum() == 4 and "80 clusters" in by["R1"].caption and "40 of them" in by["R3a"].caption
    assert (named["tfidf.fits"], named["tfidf.fits_at_edge"]) == ("2", "1")                               # norm reuses a fit; the combination is not counted


def test_every_format_holds_the_same_table(run, tmp_path):
    tables, _ = T.main(run, hand_file=hand(tmp_path), say=lambda s: None)
    folder = run / "export/report_tables"
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    doc = ET.fromstring(zipfile.ZipFile(folder / "all_tables.docx").read("word/document.xml"))
    text = lambda e: "".join(t.text or "" for t in e.iter(w + "t"))
    assert len(list(doc.iter(w + "tbl"))) == len(tables)
    for t, x in zip(tables, doc.iter(w + "tbl")):
        rows = [[text(c) for c in r.iter(w + "tc")] for r in x.iter(w + "tr")]
        assert rows == [t.columns, *t.cells()]
        bold = {(i, t.columns[j]) for i, r in enumerate(list(x.iter(w + "tr"))[1:]) for j, c in enumerate(r.iter(w + "tc")) if c.find(f".//{w}b") is not None}
        assert bold == t.bold
        tex = (folder / f"{t.name}.tex").read_text()
        body = tex[tex.index(r"\midrule"):tex.index(r"\bottomrule")]
        assert body.count(r"\\") == len(t.rows) and body.count(r"\textbf") == len(t.bold)
        assert all(line.count(" & ") == len(t.columns) - 1 for line in body.splitlines() if line.endswith(r"\\"))
        assert not re.search(r"(?<!\\)[%_#&](?! )", body) and all(ord(c) < 128 for c in body)              # everything special is escaped
        assert tex.index(r"\bottomrule") < tex.index(r"\caption")                                         # caption under the table
    assert "PROVISIONAL" in text(doc)


def test_a_provisional_run_stays_out_of_the_report(run, tmp_path):
    before = T.HERE / "report_tables"
    stamp = before.stat().st_mtime if before.exists() else None
    said = []
    T.main(run, hand_file=hand(tmp_path), say=said.append)
    assert (before.stat().st_mtime if before.exists() else None) == stamp
    assert any("PROVISIONAL" in s for s in said) and any("tagger" in s for s in said) and any("2 of 3 seeds for tfidf" in s for s in said)
    names = {f.name for f in (run / "export/report_figures").iterdir()}
    assert names == {"captions.md", "fig_1_roc.png", "fig_2_operating_points.png", "fig_3_precision_prevalence.png", "fig_4_attacked_detection.png", "fig_5_v1_vs_v2.png"}
    import matplotlib.image as mpl
    assert len({mpl.imread(run / "export/report_figures" / n).shape[1] for n in names if n.endswith("png")}) == 1


def test_one_tagger_seed_is_allowed_and_said_under_the_table():
    cv = pd.DataFrame(dict(pipeline=["regex", "tfidf", "tagger"], defence="none", n_seeds=[3, 3, 1]))
    t, config = dict(clean_cv=cv), dict(pipelines={})
    assert not any("seeds" in n for n in T.state(config, t, True))
    assert any("Only 2 of 3 seeds for tfidf" in n for n in T.state(config, dict(clean_cv=cv.assign(n_seeds=[3, 2, 1])), True))
    row = lambda p: {"Pipeline": T.NAMES[p], "x": "1"}
    with_tagger, without = T.Table("R1", "t", [row("regex"), row("tagger")]), T.Table("R1", "t", [row("regex")])
    for x in (with_tagger, without):
        T.seed_note(x, t)
    assert "one training seed" in " ".join(with_tagger.notes) and not without.notes


def test_what_was_not_run_is_allowed_only_if_decided_and_is_said_under_the_table():
    models = [(p, d) for p in T.TAGGERS for d in T.DEFENCES if d != "norm"]
    cv = pd.DataFrame(models, columns=["pipeline", "defence"]).assign(n_seeds=1)
    t = dict(clean_cv=cv, external=cv[cv.defence == "none"], attacks=cv, adaptive=pd.DataFrame(dict(pipeline=["regex"], defence="none")))
    config = dict(pipelines={}, defences_frozen=dict(status="same"))
    assert T.state(config, t, True) == []
    assert any("Missing: tagger [adv]" in n for n in T.state(config, {**t, "clean_cv": cv[(cv.pipeline != "tagger") | (cv.defence != "adv")]}, True))
    def note(name, tables):
        x = T.Table(name, "t", [{"x": "1"}])
        T.not_run_note(x, tables)
        return " ".join(x.notes)
    assert "tagger with `norm` alone" in note("R5", t) and "`norm`, `adv` and `norm+adv`" in note("R6", t) and "GPU time" in note("R4", t)
    assert "tagger with `norm` alone." in note("R6", {**t, "external": cv})
    assert not note("R1", t) and not note("R8", t)
    every = pd.concat([cv, cv.assign(defence="norm")])
    assert not any(note(n, dict(clean_cv=every, external=every, adaptive=every)) for n in ("R4", "R5", "R6"))
    assert not note("R5", dict(clean_cv=cv.assign(pipeline="tfidf")))


def test_repeat_training(run, tmp_path):
    f = next((run / "predictions").glob("tfidf__none__s42__f0*"))
    (run / "predictions/repeat").mkdir()
    d = pd.read_parquet(f)
    normal = (d.attack_id == "clean") & (d.gold_level == "Public")
    d.assign(pred_action=d.pred_action.mask(normal, "Block")).to_parquet(run / "predictions/repeat" / f.name)
    got = X.repeat_training(run).set_index("group")
    assert got.loc["clean_normal", "repeat"] == 1 and got.loc["clean_normal", "agree"] == pytest.approx(got.loc["clean_normal", "first"])
    assert got.loc["clean_sensitive", "agree"] == 1 and got.loc["clean_sensitive", "n"] == ((d.attack_id == "clean") & (d.gold_level != "Public")).sum()
    table = T.r9(dict(repeat_training=got.reset_index()))[0]
    assert {r["Second training"] for r in table.rows if r["Metric"] == "False-alarm rate"} == {"1.000"}
    d.iloc[1:].to_parquet(run / "predictions/repeat" / f.name)
    with pytest.raises(ValueError, match="same emails"):
        X.repeat_training(run)


def test_stale_data_and_stale_metrics_are_refused(run, tmp_path):
    f = next((run / "predictions").glob("*.parquet"))
    import os
    os.utime(f, (2e9, 2e9))
    with pytest.raises(SystemExit, match="newer than its metrics"):
        T.main(run, say=lambda s: None)
    os.utime(f, (1e9, 1e9))
    with open(run / "data.csv", "a") as g:
        g.write("e999,g9,sensitive,enron_clean,Restricted,CREDENTIAL\n")
    with pytest.raises(SystemExit, match="has changed since this run"):
        T.main(run, say=lambda s: None)


def test_hand_check_values(tmp_path):
    assert T.hand_check_values({}) == {}
    v = T.hand_check_values(dict(result=DONE))
    low, high = ST.wilson_ci(3, 200)
    assert v["hand_check.error_rate"] == f"0.015 [{low:.2f}, {high:.2f}]" and "one reviewer" in v["hand_check.agreement"]
    v = T.hand_check_values(dict(result={**DONE, "reviewers": 2, "kappa": 0.8123, "kappa_rows": 60}))
    assert "0.81" in v["hand_check.agreement"] and v["hand_check.kappa"] == "0.81 on 60 emails"


# ----------------------------------------------------------------------------- sections
def test_fill():
    text, open_ = S.fill("<!-- note\n2 lines -->\n# A {{x}} and {{ y.z+w }}, {{y.z+w}}", {"x": "1"})
    assert text == "# A 1 and **[TO FILL: y.z+w]**, **[TO FILL: y.z+w]**" and open_ == ["y.z+w"]


def test_written_sections_are_up_to_date(tmp_path):
    """The two sections without results only depend on files in the repository."""
    S.main(out=tmp_path, say=lambda s: None)
    for name in ("dataset.md", "evaluation_method.md"):
        assert (tmp_path / name).read_text() == (S.OUT / name).read_text(), f"run python eval/sections.py ({name})"


def test_placeholders_have_names_that_a_full_run_gives():
    """A typing mistake in a name would otherwise show only after the final run."""
    p, d = "(regex|presidio|tfidf|tagger|regex\\+tagger|regex\\+tagger\\+tfidf)", "(none|norm|adv|norm\\+adv)"
    pipe = "(" + "|".join(map(re.escape, T.ORDER)) + ")"
    allowed = [rf"(clean|external)\.{pipe}\.{d}\.(tpr|fpr|macro_f1|auroc|precision_at_1pct|tpr_at_fpr_[15]pct)(\.point)?", rf"(v1|v2)\.{p}\.(tpr|fpr|macro_f1)(\.width)?",
               rf"cost\.{p}\.{d}-(none|adv)\.({'|'.join(T.COSTS)})(\.first|\.second|\.verdict)?",
               rf"pair\.{pipe}-{pipe}\.({'|'.join(T.COSTS)})(\.first|\.second|\.verdict)?", rf"adaptive\.{pipe}\.{d}\.A1\.(10|50|200)(\.after)?",
               rf"attacked\.{pipe}\.{d}\.(train|heldout_v1|post_freeze|not_decodable)\.({'|'.join(T.FAMILIES)})\.(attacked_detection_rate|conditional_evasion)",
               rf"false_alarms\.{p}\.{d}\.(real_negative\.(enron_clean|ceas_legit)|(hard_negative|lookalike)\.enron_injected)", r"tfidf\.fits(_at_edge)?",
               rf"repeat\.{pipe}\.({'|'.join(T.REPEATED)})\.(first|repeat|agree)"]
    known = {**S.fixed_values(), **T.hand_check_values(dict(result=DONE))}
    for f in S.SOURCES.glob("*.md"):
        for name in S.PLACEHOLDER.findall(S.COMMENT.sub("", f.read_text())):
            assert name in known or any(re.fullmatch(a, name) for a in allowed), f"{f.name}: {name}"


def test_number_check_finds_typed_and_unknown_numbers(tmp_path):
    for folder in ("templates", "tables"):
        (tmp_path / folder).mkdir()
    pd.DataFrame(dict(a=["0.912 [0.89, 0.93]", "3,507"])).to_csv(tmp_path / "tables/R1.csv", index=False)
    (tmp_path / "templates/a.md").write_text("R1 has {{x}} at 95%, `code 77`, P4 and v2.")
    (tmp_path / "a.md").write_text("R1 has 0.912 [0.89, 0.93] of 3,507 at 95%, `code 77`, P4 and v2.")
    quiet = dict(sections=tmp_path, tables=tmp_path / "tables", sources=tmp_path / "templates", say=lambda s: None)
    assert N.check(**quiet) == {}
    (tmp_path / "a.md").write_text("R1 has 0.913 [0.89, 0.93] at 95%.")
    assert N.check(**quiet) == {"a.md": ["0.913"]}
    (tmp_path / "templates/a.md").write_text("We found 3,507 emails.")                                    # right, but typed by hand
    (tmp_path / "a.md").write_text("We found 3,507 emails.")
    assert N.check(**quiet) == {"a.md": ["3507"]}


def test_grid_edge_counts_can_be_looked_up(run, tmp_path):
    """They come from the log, not from a table, so the section filler must write them down."""
    T.main(run, hand_file=hand(tmp_path), say=lambda s: None)
    S.main(run, preview=True, out=tmp_path / "s", say=lambda s: None)
    names = pd.read_csv(tmp_path / "s/fixed_values.csv").Name.tolist()
    assert "tfidf.fits" in names and "tfidf.fits_at_edge" in names


def test_the_sections_pass_the_number_check(tmp_path):
    out = tmp_path / "sections"
    S.main(out=out, say=lambda s: None)
    assert N.check(out, tmp_path / "none", say=lambda s: None) == {}
    shutil.rmtree(out)
