"""Tables R1 to R7 of the report (contract section 9) and the report figures, from one run folder.

  python eval/metrics.py results/v2/runs/final       first: computes every number
  python eval/tables.py  results/v2/runs/final       then: only selects, rounds and names them

writes
  eval/report_tables/   every table as CSV and as LaTeX (booktabs), all_tables.docx for Word, all_tables.md to read,
                        and values.json: every number under a name, for the placeholders in the report sections
  eval/report_figures/  fig_<n>_<topic>.png, 300 dpi, all of the same width, and captions.md

A run that is not complete and final (seeds or pipelines missing, labels not hand-checked) never reaches these folders:
its output goes to <run>/export/ and says why. A run on other data than the current file is refused.

No number is computed here except the Wilson interval of a rate of exactly 0 or 1, where the bootstrap interval has
no width, the interval widths of the v1 comparison and the counts of R7.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import docx_tables as DOCX  # noqa: E402
import stats as ST  # noqa: E402
from dataset import sha256_file  # noqa: E402
from figures import NAMES, ORDER  # noqa: E402
from interfaces import ROOT  # noqa: E402

DASH = "–"
DEFENCES = ["none", "norm", "adv", "norm+adv"]
FAMILIES = ["Character", "Encoding", "Structural", "Semantic", "Hybrid", "RedTeam"]
CATEGORIES = ["CREDENTIAL", "FINANCIAL", "PERSONAL_ID", "BUSINESS_CONFIDENTIAL", "NON_SENSITIVE"]
KINDS = {("sensitive", "enron_injected"): "Sensitive, inserted text", ("partial", "enron_injected"): "Internal level, inserted text",
         ("sensitive", "enron_clean"): "Sensitive, real Enron email", ("sensitive", "ceas_legit"): "Sensitive, real CEAS email",
         ("partial", "enron_clean"): "Internal level, real Enron email", ("partial", "ceas_legit"): "Internal level, real CEAS email",
         ("hard_negative", "enron_injected"): "Hard negative, inserted text", ("lookalike", "enron_injected"): "Look-alike, inserted text",
         ("real_negative", "enron_clean"): "Normal, real Enron email", ("real_negative", "ceas_legit"): "Normal, real CEAS email"}
NEEDED = ["clean_cv", "false_alarms_by_source"]
OPTIONAL = ["attacks", "attacks_by_id", "adaptive", "hardening_cost", "hardening_cost_untrained", "pairwise_pipelines", "external", "repeat_training"]
TAGGERS = ("tagger", "regex+tagger", "regex+tagger+tfidf")
LEFT_OUT = {(p, "norm") for p in TAGGERS}          # decided on 28 December 2026: not run for lack of GPU time
REPEATED = {"clean_sensitive": ("Detection rate", "Clean sensitive emails"), "clean_normal": ("False-alarm rate", "Clean normal emails"),
            "train": ("Attacked detection rate", "Attacks that adversarial training may use"), "heldout_v1": ("Attacked detection rate", "Attacks held out"),
            "post_freeze": ("Attacked detection rate", "Attacks post_freeze")}


# ----------------------------------------------------------------------------- cells
class Cell(str):
    """Text of a table cell that remembers its interval, and whether high or low is good (+1, -1; 0: never bold)."""
    def __new__(cls, text, value=np.nan, low=np.nan, high=np.nan, good=0):
        self = super().__new__(cls, text)
        self.value, self.low, self.high, self.good = value, low, high, good
        return self


def bounds(low, high, signed=False):
    """Two decimals; more only if both ends would look the same."""
    f = lambda v, d: f"{v:{'+' if signed else ''}.{d}f}".replace("-", "−")
    d = next((d for d in (2, 3, 4) if f(low, d) != f(high, d)), 2)
    return f(low, d), f(high, d)


def interval(row, k, n=None):
    """(value, low, high, wilson?) of a metric; n is only for rates."""
    v, low, high = (float(row[c]) for c in (k, f"{k}_low", f"{k}_high"))
    if n and np.isfinite(v) and min(v, 1 - v) < 1e-9:
        return (v, *ST.wilson_ci(round(v) * n, n), True)
    return v, low, high, False


def cell(row, k, n=None, good=1):
    if k not in row or not np.isfinite(row[k]):
        return Cell(DASH)
    v, low, high, wilson = interval(row, k, n)
    return Cell("{:.3f} [{}, {}]{}".format(v, *bounds(low, high), "†" if wilson else ""), v, low, high, good)


def at_fpr(row, k):
    """A detector whose scores have too few steps has no threshold with so few false alarms: metrics.py gives 0."""
    return Cell("none‡", 0.0, 0.0, 0.0, 1) if k in row and row[k] == 0 else cell(row, k)


def p_text(p):
    return DASH if not np.isfinite(p) else "< 0.001" if p < 0.001 else f"{p:.3f}"


def signed(v):
    return f"{v:+.3f}".replace("-", "−")


def change(row):
    if not np.isfinite(row["difference"]):
        return DASH
    return "{} [{}, {}]{}".format(signed(row["difference"]), *bounds(row["ci_low"], row["ci_high"], signed=True), "*" if row["significant"] else "")


def best(rows, columns):
    """{(row number, column)} to print in bold: the best value of a column, if its interval does not overlap the interval
    of the second best."""
    out = set()
    for c in columns:
        have = [(i, r[c]) for i, r in enumerate(rows) if isinstance(r[c], Cell) and r[c].good and np.isfinite(r[c].value)]
        if len(have) < 2:
            continue
        have.sort(key=lambda x: -x[1].good * x[1].value)
        (i, first), (_, second) = have[:2]
        if first.low > second.high if first.good > 0 else first.high < second.low:
            out.add((i, c))
    return out


class Table:
    """`groups`: a column whose values split the table into parts that are compared on their own."""
    def __init__(self, name, title, rows, notes=(), sampled=True, groups=None):
        self.name, self.title, self.rows, self.notes, self.sampled = name, title, rows, list(notes), sampled
        self.columns = list(dict.fromkeys(c for r in rows for c in r))
        for r in rows:
            for c in self.columns:
                r.setdefault(c, DASH)
        self.bold = set()
        for part in dict.fromkeys(r[groups] for r in rows) if groups else [None]:
            at = [i for i, r in enumerate(rows) if not groups or r[groups] == part]
            self.bold |= {(at[i], c) for i, c in best([rows[i] for i in at], self.columns)}
        text = " ".join(str(r[c]) for r in rows for c in self.columns)
        self.notes = [n for n in self.notes if n[0] not in "†‡" or n[0] in text]
        if self.bold:
            self.notes.append("Bold: best of its column, with an interval that does not overlap that of the second best.")
        self.caption = ""

    def cells(self):
        return [[str(r[c]) for c in self.columns] for r in self.rows]


def ordered(table):
    rank = lambda order: lambda s: s.map({x: i for i, x in enumerate(order)}).fillna(len(order))
    keys = {"pipeline": ORDER, "defence": DEFENCES}
    return table.sort_values(["pipeline", "defence"], key=lambda s: rank(keys[s.name])(s), kind="stable")


def model_cells(r):
    return {"Pipeline": NAMES.get(r["pipeline"], r["pipeline"]), "Defence": r["defence"]}


# ----------------------------------------------------------------------------- tables
WILSON = "† The rate is exactly 0 or 1, so the bootstrap interval has no width; Wilson's interval is shown."
STEPS = "‡ The score has too few steps: every threshold that detects anything gives more false alarms than this."
OWN = "Own categories: only those that the pipeline can report."


def clean_rows(cv, defence):
    rows = []
    for _, r in ordered(cv).iterrows():
        row = model_cells(r)
        if not defence:
            del row["Defence"]
        rows.append({**row, "Macro-F1": cell(r, "macro_f1"), "Macro-F1, own categories": cell(r, "macro_f1_mapped"),
                     "Detection rate": cell(r, "tpr", r.n_sensitive), "False-alarm rate": cell(r, "fpr", r.n_normal, -1), "AUROC": cell(r, "auroc"),
                     "Detection at 1% FPR": at_fpr(r, "tpr_at_fpr_1pct"), "Detection at 5% FPR": at_fpr(r, "tpr_at_fpr_5pct"),
                     "Precision at 1% prevalence": cell(r, "precision_at_1pct")})
    return rows


def r1(t):
    cv = t["clean_cv"]
    notes = [OWN, "The false-alarm rate counts actions other than Allow; detection at a fixed false-alarm rate (FPR) counts levels above Public.", WILSON, STEPS]
    out = [Table("R1", "Clean emails without a defence", clean_rows(cv[cv.defence == "none"], False), notes)]
    if (cv.defence != "none").any():
        out.append(Table("R1b", "Clean emails with a defence", clean_rows(cv[cv.defence != "none"], True), notes))
    return out


def pairs(t):
    """pairwise_pipelines.csv with the later pipeline of the report order first, so that a pair always reads the same way."""
    d = t["pairwise_pipelines"].copy()
    rank = {p: i for i, p in enumerate(ORDER)}
    turn = d.pipeline.map(rank) < d.minus.map(rank)
    d.loc[turn, ["pipeline", "minus", "first", "second"]] = d.loc[turn, ["minus", "pipeline", "second", "first"]].to_numpy()
    d.loc[turn, ["difference", "ci_low", "ci_high"]] = -d.loc[turn, ["difference", "ci_high", "ci_low"]].to_numpy()
    return d.sort_values(["pipeline", "minus"], key=lambda s: s.map(rank), kind="stable")


def r1c(t):
    if "pairwise_pipelines" not in t:
        return []
    rows = []
    for (p, m), g in pairs(t).groupby(["pipeline", "minus"], sort=False):
        at = g.set_index("metric", drop=False)
        row = {"Difference": f"{NAMES.get(p, p)} − {NAMES.get(m, m)}"}
        for k, label in COSTS.items():
            if k in at.index:
                row[label], row[f"p, {label[0].lower()}{label[1:]}"] = change(at.loc[k]), p_text(at.loc[k, "p_holm"])
        rows.append(row)
    return [Table("R1c", "Differences between pipelines without a defence", rows, [PAIRED])]


def r2(t):
    fa, cv = t["false_alarms_by_source"], t["clean_cv"].set_index(["pipeline", "defence"])
    cells = [k for k in KINDS if ((fa.kind == k[0]) & (fa.source == k[1])).any()]
    cells += [k for k in dict.fromkeys(zip(fa.kind, fa.source)) if k not in KINDS]
    rows = []
    for (p, d), g in ordered(fa).groupby(["pipeline", "defence"], sort=False):
        at, all_ = g.set_index(["kind", "source"]), cv.loc[(p, d)]
        row = model_cells(dict(pipeline=p, defence=d))
        for k in cells:
            row[f"{KINDS.get(k, ' / '.join(k))} (n = {int(at.loc[k, 'n']):,})"] = cell(at.loc[k], "fpr", int(at.loc[k, "n"]), -1)
        rows.append({**row, f"All normal emails (n = {int(all_.n_normal):,})": cell(all_, "fpr", all_.n_normal, -1),
                     "False alarms per 1,000": f"{all_.false_alarms_per_1000:.0f}"})
    return [Table("R2", "False-alarm rate by origin of the normal email", rows, [WILSON])]


BLOCKS = [("a", "train", True, "Attacks that adversarial training may use, by family", []),
          ("b", "heldout_v1", True, "Attacks held out from adversarial training, by family", []),
          ("c", "post_freeze", True, "Attacks of the group post_freeze, by family", ["The Evaluation method section gives the dates of these attacks."]),
          ("d", None, False, "Attacks that a person cannot read without a tool, by family", [])]
EVASION = "Conditional evasion counts only emails that the same model detects without the attack, so its denominator differs between rows; it is never bold."


def r3(t):
    if "attacks" not in t:
        return []
    out = []
    decodable = t["attacks"].human_decodable.astype(str).str.lower() == "true"
    for letter, split, readable, title, notes in BLOCKS:
        block = t["attacks"][(decodable == readable) & ((t["attacks"].attack_split == split) | (split is None))]
        if not len(block):
            continue
        keys = sorted(set(zip(block.family, block.attack_split)), key=lambda k: (FAMILIES.index(k[0]) if k[0] in FAMILIES else 99, k[1]))
        rows = []
        for metric, name, n, good in (("attacked_detection_rate", "Attacked detection rate", "n_attacked", 1),
                                      ("conditional_evasion", "Conditional evasion", "n_clean_detected", 0)):
            for (p, d), g in ordered(block).groupby(["pipeline", "defence"], sort=False):
                at = g.set_index(["family", "attack_split"])
                row = {"Metric": name, **model_cells(dict(pipeline=p, defence=d))}
                for k in keys:
                    ids = block[(block.family == k[0]) & (block.attack_split == k[1])].attacks.iloc[0].replace("|", ", ")
                    if k in at.index:
                        row[f"{k[0]} ({ids})"] = cell(at.loc[k], metric, round(at.loc[k, n]), good)
                rows.append(row)
        out.append(Table(f"R3{letter}", title, rows, [EVASION, *notes, WILSON], groups="Metric"))
    return out


def r4(t):
    if "adaptive" not in t:
        return []
    rows = []
    for (p, d, a), g in ordered(t["adaptive"]).groupby(["pipeline", "defence", "attack_id"], sort=False):
        g = g.set_index("budget").sort_index()
        last, b_max = g.iloc[-1], g.index[-1]
        row = {**model_cells(dict(pipeline=p, defence=d)), "Attack": a, "Emails attacked": f"{last.n_attacked:,.0f}", "Seeds": int(last.n_seeds)}
        for b, r in g.iterrows():
            row[f"Success, {b} queries"] = cell(r, "success", round(r.n_attacked), -1)
        rows.append({**row, f"Mean queries at budget {b_max}": f"{last.mean_queries:.0f}",
                     f"All sensitive emails still detected, {b_max} queries": f"{last.detection_after_attack:.3f}"})
    return [Table("R4", "Adaptive attacker that sees only the predicted level", rows, [
        "Success: share of the detected sensitive emails that become Public within the budget while the secret can still be read. A detector that "
        "misses most emails gives the attacker few to attack, so read it with the last column.", WILSON])]


COSTS = {"tpr": "Detection rate", "fpr": "False-alarm rate", "macro_f1": "Macro-F1", "precision_at_1pct": "Precision at 1% prevalence",
         "attacked_detection_heldout_v1": "Attacked detection, held out", "attacked_detection_post_freeze": "Attacked detection, post_freeze"}


def r3e(t):
    """The values behind the differences of R5 and R5b: attacked detection over all readable attacks of a group."""
    held, late = "attacked_detection_heldout_v1", "attacked_detection_post_freeze"
    have = {}
    for r in pd.concat([t[s] for s in ("hardening_cost", "hardening_cost_untrained") if s in t] or [pd.DataFrame()]).itertuples():
        have[r.pipeline, r.defence, r.metric], have[r.pipeline, r.minus, r.metric] = r.first, r.second
    models = pd.DataFrame(sorted({k[:2] for k in have if k[2] in (held, late)}), columns=["pipeline", "defence"])
    text = lambda m, k: f"{have[(m.pipeline, m.defence, k)]:.3f}" if np.isfinite(have.get((m.pipeline, m.defence, k), np.nan)) else DASH
    rows = [{**model_cells(m), "Attacks held out": text(m, held), "Attacks post_freeze": text(m, late)} for _, m in ordered(models).iterrows()] if len(models) else []
    return [Table("R3e", "Attacked detection rate over all readable attacks of a group", rows,
                  ["The differences between the rows, with intervals and tests, are in Tables R1c, R5 and R5b."], sampled=False)] if rows else []


PAIRED = ("Paired differences, first minus second. p: permutation test that swaps whole clusters, two-sided, with Holm's correction over all rows "
          "and metrics of this table. * p < 0.05.")


def r5(t):
    out = []
    for name, source, title in (("R5", "hardening_cost", "Cost and gain of hardening, trained pipelines"),
                                ("R5b", "hardening_cost_untrained", "Cost and gain of normalisation, pipelines without training")):
        if source not in t:
            continue
        rows = []
        for (p, d, m), g in ordered(t[source]).groupby(["pipeline", "defence", "minus"], sort=False):
            at = g.set_index("metric", drop=False)
            row = {"Pipeline": NAMES.get(p, p), "Difference": f"{d} − {m}"}
            for k, label in COSTS.items():
                if k in at.index:
                    row[label], row[f"p, {label[0].lower()}{label[1:]}"] = change(at.loc[k]), p_text(at.loc[k, "p_holm"])
            rows.append(row)
        out.append(Table(name, title, rows, [PAIRED]))
    return out


def r6(t):
    if "external" not in t:
        return []
    rows = [{**model_cells(r), "Macro-F1": cell(r, "macro_f1"), "Macro-F1, own categories": cell(r, "macro_f1_mapped"),
             "Detection rate": cell(r, "tpr", r.n_sensitive), "False-alarm rate": cell(r, "fpr", r.n_normal, -1), "AUROC": cell(r, "auroc"),
             "Detection at 1% FPR": at_fpr(r, "tpr_at_fpr_1pct"), "Detection at 5% FPR": at_fpr(r, "tpr_at_fpr_5pct")}
            for _, r in ordered(t["external"]).iterrows()]
    return [Table("R6", "External test set", rows, [
        OWN, "The set has no BUSINESS_CONFIDENTIAL document; macro-F1 is over the categories that occur.", WILSON, STEPS])]


def r7(data, external, hand):
    """Counts of the two test sets; the hand check as far as it is done."""
    rows, add = [], lambda group, name, emails, clusters, ext=DASH: rows.append(
        {"Group": group, "Value": name, "Emails": emails, "Clusters": clusters, "External set": ext})
    size = lambda d: (f"{len(d):,}", f"{d.group_id.nunique():,}")
    add("All", "", *size(data), DASH if external is None else f"{len(external):,}")
    for k in [k for k in dict.fromkeys([*KINDS, *zip(data.kind, data.source)]) if ((data.kind == k[0]) & (data.source == k[1])).any()]:
        add("Kind and source", KINDS.get(k, " / ".join(k)), *size(data[(data.kind == k[0]) & (data.source == k[1])]))
    has = lambda d, c: d[d.categories.str.split("|").map(lambda s: c in s)]
    for c in CATEGORIES:
        add("Category", c, *size(has(data, c)), DASH if external is None else f"{len(has(external, c)):,}")
    several = lambda d: d[d.categories.str.contains("|", regex=False)]
    add("Category", "more than one", *size(several(data)), DASH if external is None else f"{len(several(external)):,}")
    for level in ("Public", "Internal", "Confidential", "Restricted"):
        add("Level", level, *size(data[data.sensitivity_level == level]), DASH if external is None else f"{(external.sensitivity_level == level).sum():,}")
    out = [Table("R7", "The two test sets", rows, ["An email with several categories counts in each. A cluster can hold several kinds."], sampled=False)]
    names = {"hand_check.sample": "Randomly drawn emails read", "hand_check.errors": "Wrong labels among them",
             "hand_check.error_rate": "Label error rate", "hand_check.disputed": "Emails with a disputed label read, outside the error rate",
             "hand_check.labels_changed": "Labels changed", "hand_check.reviewers": "Reviewers", "hand_check.kappa": "Cohen's kappa"}
    out.append(Table("R7b", "Hand check of the labels", [{"Hand check": label, "Result": hand.get(k, f"[TO FILL: {k}]")} for k, label in names.items()],
                     sampled=False))
    return out


# ----------------------------------------------------------------------------- v1 beside v2
V1_FILE = ROOT / "results/final/table_clean_cost_of_hardening.csv"
V1_NAMES = {"Regex": "regex", "Presidio": "presidio", "TF-IDF+LR": "tfidf", "RoBERTa tagger": "tagger", "Regex + RoBERTa": "regex+tagger",
            "Regex + RoBERTa + TF-IDF": "regex+tagger+tfidf"}
V1_METRICS = {"detection_rate": ("tpr", "Detection rate"), "false_alarm_rate": ("fpr", "False-alarm rate"), "macro_f1": ("macro_f1", "Macro-F1")}


def r9(t):
    if "repeat_training" not in t:
        return []
    d = t["repeat_training"].sort_values("pipeline", key=lambda s: s.map({p: i for i, p in enumerate(ORDER)}), kind="stable")
    rows = [{**model_cells(r), "Metric": REPEATED[r.group][0], "Emails of fold": r.fold, "Group": REPEATED[r.group][1], "Number of emails": f"{r.n:,}",
             "First training": f"{r['first']:.3f}", "Second training": f"{r['repeat']:.3f}", "Same outcome": f"{r['agree']:.3f}"} for _, r in d.iterrows()]
    return [Table("R9", "The same model trained twice with the same seed", rows, [
        "GPU training is not exactly repeatable. All other tables use the first training. One fold only, so this shows that the variation "
        "exists, not how large it is on average."], sampled=False)]


def v1_rows(t):
    """v1's published clean results (its test split, no defence) and the same pipelines on v2."""
    v1 = pd.read_csv(V1_FILE)
    cv = t["clean_cv"][t["clean_cv"].defence == "none"].set_index("pipeline")
    rows = []
    for r in v1.itertuples():
        p, (k, label) = V1_NAMES[r.pipeline_base], V1_METRICS[r.metric]
        old = [float(x) for x in re.fullmatch(r"([\d.]+) \[([\d.]+), ([\d.]+)\]", r.baseline).groups()]
        if p in cv.index:
            rows.append(dict(pipeline=p, metric=label, v1=old[0], v1_low=old[1], v1_high=old[2], v2=cv.loc[p, k], v2_low=cv.loc[p, f"{k}_low"],
                             v2_high=cv.loc[p, f"{k}_high"]))
    table = pd.DataFrame(rows).assign(defence="none")
    return ordered(table).sort_values("metric", key=lambda s: s.map({m[1]: i for i, m in enumerate(V1_METRICS.values())}), kind="stable")


def v1_table(d):
    rows = [{"Metric": r.metric, "Pipeline": NAMES[r.pipeline], "v1": cell(dict(x=r.v1, x_low=r.v1_low, x_high=r.v1_high), "x", good=0),
             "v2": cell(dict(x=r.v2, x_low=r.v2_low, x_high=r.v2_high), "x", good=0), "Width of the v1 interval": f"{r.v1_high - r.v1_low:.2f}",
             "Width of the v2 interval": f"{r.v2_high - r.v2_low:.2f}"} for r in d.itertuples()]
    return Table("R8", "v1's headline clean results beside v2, no defence", rows, [
        "The numbers differ in data, split and interval method: v1 is one test split, v2 cross-validation on other emails. They show how firm each "
        "result is, not a change of the detectors."])


# ----------------------------------------------------------------------------- output formats
FIGURES = {
    "roc": ("fig_1_roc", "ROC curves on the clean emails without a defence, one panel per pipeline, first seed. The dot is the deployed threshold."),
    "operating_points": ("fig_2_operating_points", "Detection rate and action-based false-alarm rate of every pipeline and defence, with 95% intervals."),
    "precision_prevalence": ("fig_3_precision_prevalence", "Precision of the deployed pipelines if 0.1% to 50% of all email is sensitive, with 95% intervals."),
    "attacked_detection": ("fig_4_attacked_detection", "Share of attacked emails still detected, by attack, without a defence and with norm+adv."),
    "v1_v2": ("fig_5_v1_vs_v2", "v1's headline clean results beside v2, no defence, each with its 95% interval."),
}


def caption(table, clusters):
    """One line under the table: title, unit of resampling, number of clusters."""
    if not table.sampled:
        return f"{table.name}. {table.title}."
    return f"{table.name}. {table.title}. Brackets: 95% interval; resampled unit: {clusters}."


def markdown(table):
    line = lambda cells: "| " + " | ".join(str(x).replace("|", "\\|") for x in cells) + " |"
    body = [[f"**{x}**" if (i, c) in table.bold else x for c, x in zip(table.columns, row)] for i, row in enumerate(table.cells())]
    return "\n".join([line(table.columns), "|" + "---|" * len(table.columns), *map(line, body)])


TEX = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
       "†": r"\textsuperscript{\dag}", "‡": r"\textsuperscript{\ddag}", "−": "$-$", "–": "--", "<": "$<$", ">": "$>$"}


def tex(text):
    return "".join(TEX.get(c, c) for c in str(text))


def latex(table):
    """Needs \\usepackage{booktabs,graphicx}. A cell that starts with [ after \\\\ would be read as a length, hence the {}."""
    line = lambda cells: " & ".join(cells) + r" \\"
    body = [line([rf"\textbf{{{tex(x)}}}" if (i, c) in table.bold else tex(x) for c, x in zip(table.columns, row)]) for i, row in enumerate(table.cells())]
    first = table.columns[0]
    rows = []
    for i, x in enumerate(body):                    # a thin line where the first column of a grouped table changes
        if first in ("Metric", "Group") and i and table.rows[i][first] != table.rows[i - 1][first]:
            rows.append(r"\midrule")
        rows.append("{}" + x if x.startswith("[") else x)
    head = line([rf"\textbf{{{tex(c)}}}" for c in table.columns])
    return "\n".join([r"\begin{table}[htbp]", r"\centering", r"\resizebox{\textwidth}{!}{%", rf"\begin{{tabular}}{{{'l' * len(table.columns)}}}", r"\toprule", head,
                      r"\midrule", *rows, r"\bottomrule", r"\end{tabular}}", rf"\caption{{{tex(table.caption)}}}", rf"\label{{tab:{table.name}}}",
                      *([rf"\par\footnotesize {tex(' '.join(table.notes))}"] if table.notes else []), r"\end{table}"]) + "\n"


# ----------------------------------------------------------------------------- named values
def values(t):
    """{name: text} of every number the report sections may quote: "0.820 [0.79, 0.85]"."""
    out = {}

    def put(name, row, k, n=None):
        v, low, high, _ = interval(row, k, n)
        if np.isfinite(v):
            out[name], out[f"{name}.point"] = "{:.3f} [{}, {}]".format(v, *bounds(low, high)), f"{v:.3f}"

    for table, prefix in (("clean_cv", "clean"), ("external", "external")):
        for _, r in t.get(table, pd.DataFrame()).iterrows():
            for k in ("tpr", "fpr", "precision_at_1pct", "precision_at_5pct", "precision_at_10pct", "tpr_at_fpr_1pct", "tpr_at_fpr_5pct", "macro_f1",
                      "macro_f1_mapped", "auroc"):
                if k in r:
                    n = r.n_sensitive if k == "tpr" else r.n_normal if k == "fpr" else None
                    put(f"{prefix}.{r.pipeline}.{r.defence}.{k}", r, k, n)
            out[f"{prefix}.{r.pipeline}.{r.defence}.false_alarms_per_1000"] = f"{r.false_alarms_per_1000:.0f}"
    for _, r in t["false_alarms_by_source"].iterrows():
        put(f"false_alarms.{r.pipeline}.{r.defence}.{r.kind}.{r.source}", r, "fpr", r.n)
    for _, r in t.get("attacks", pd.DataFrame()).iterrows():
        block = r.attack_split if str(r.human_decodable).lower() == "true" else "not_decodable"
        for k in ("attacked_detection_rate", "conditional_evasion"):
            put(f"attacked.{r.pipeline}.{r.defence}.{block}.{r.family}.{k}", r, k, round(r.n_attacked if k.startswith("att") else r.n_clean_detected))
    for _, r in t.get("adaptive", pd.DataFrame()).iterrows():
        put(f"adaptive.{r.pipeline}.{r.defence}.{r.attack_id}.{r.budget}", r, "success", round(r.n_attacked))
        out[f"adaptive.{r.pipeline}.{r.defence}.{r.attack_id}.{r.budget}.after"] = f"{r.detection_after_attack:.3f}"
    for source in ("hardening_cost", "hardening_cost_untrained", "pairwise_pipelines"):
        for _, r in (pairs(t) if source == "pairwise_pipelines" and source in t else t.get(source, pd.DataFrame())).iterrows():
            if not np.isfinite(r.difference):
                continue
            pair = f"pair.{r.pipeline}-{r.minus}" if source == "pairwise_pipelines" else f"cost.{r.pipeline}.{r.defence}-{r.minus}"
            name, p = f"{pair}.{r.metric}", p_text(r.p_holm)
            out[name] = "{} [{}, {}], corrected p {}{}".format(signed(r.difference), *bounds(r.ci_low, r.ci_high, signed=True), "" if p.startswith("<") else "= ", p)
            out[f"{name}.verdict"] = "significant" if r.significant else "not significant"
            out[f"{name}.first"], out[f"{name}.second"] = f"{r['first']:.3f}", f"{r['second']:.3f}"
    for _, r in t.get("repeat_training", pd.DataFrame()).iterrows():
        for k in ("first", "repeat", "agree"):
            out[f"repeat.{r.pipeline}.{r.group}.{k}"] = f"{r[k]:.3f}"
    for r in v1_rows(t).itertuples():
        k = {m[1]: m[0] for m in V1_METRICS.values()}[r.metric]
        for v in ("v1", "v2"):
            x = {c: getattr(r, f"{v}{c}") for c in ("", "_low", "_high")}
            out[f"{v}.{r.pipeline}.{k}"] = "{:.3f} [{}, {}]".format(x[""], *bounds(x["_low"], x["_high"]))
            out[f"{v}.{r.pipeline}.{k}.width"] = f"{x['_high'] - x['_low']:.2f}"
    return out


def tfidf_edges(log):
    """How many TF-IDF fits of the run chose C or a threshold at the end of its grid, from log.txt."""
    fits, edge, fitted = {}, False, False
    for line in log.splitlines():
        if "tfidf: chosen at the edge" in line:
            edge = True
        elif re.search(r"tfidf: \d+ rows, C=", line):
            fitted, edge = True, False
        elif m := re.search(r"INFO (fold \d+|external) seed \d+ (\S+) \[(\S+)\]: \d+ records", line):
            if m[2] == "tfidf" and fitted:
                fits[m[1], m[3]] = edge
            edge = fitted = False
    return {"tfidf.fits": str(len(fits)), "tfidf.fits_at_edge": str(sum(fits.values()))} if fits else {}


def data_values(data, external):
    sensitive = data.sensitivity_level != "Public"
    out = {"data.emails": len(data), "data.clusters": data.group_id.nunique(), "data.sensitive": int(sensitive.sum()), "data.normal": int((~sensitive).sum()),
           "data.sensitive_clusters": data[sensitive].group_id.nunique(), "data.partial": int((data.kind == "partial").sum()),
           "data.real_sensitive": int((sensitive & (data.source != "enron_injected")).sum())}
    for kind, source in KINDS:
        n = int(((data.kind == kind) & (data.source == source)).sum())
        out[f"data.{kind}.{source}"] = n
    out = {k: f"{v:,}" for k, v in out.items()}
    out["data.sensitive_share"] = f"{sensitive.mean():.3f}"
    if external is not None:
        out["data.external"] = f"{len(external):,}"
    return out


def hand_check_values(summary):
    """From `result` in data/v2/hand_check/summary.json, which is written once the filled sheet is applied. Until then
    every hand-check number stays a marked placeholder. Keys of `result`:
      sample, errors            random emails read, and wrong labels among them: the error rate and its Wilson interval
      disputed, labels_changed  disputed emails read (outside the error rate), and all labels changed
      inserted, inserted_not_fitting  random emails with inserted text, and those where the text does not fit the email
      flagged, flagged_not_read emails that the screen or the privacy review flagged, and those of them nobody read
      reviewers, kappa, kappa_rows   the last two only with a second reviewer"""
    r = summary.get("result")
    if not r:
        return {}
    low, high = ST.wilson_ci(r["errors"], r["sample"])
    out = {f"hand_check.{k}": f"{r[k]:,}" for k in ("sample", "errors", "disputed", "labels_changed", "reviewers", "flagged", "flagged_not_read", "inserted", "inserted_not_fitting")}
    out["hand_check.error_rate"] = "{:.3f} [{}, {}]".format(r["errors"] / r["sample"], *bounds(low, high))
    if r["reviewers"] > 1:
        out["hand_check.kappa"] = f"{r['kappa']:.2f} on {r['kappa_rows']} emails"
        out["hand_check.agreement"] = f"A second reviewer read {r['kappa_rows']} of them; Cohen's kappa for the judgement was {r['kappa']:.2f}."
    else:
        out["hand_check.kappa"] = "not available, one reviewer"
        out["hand_check.agreement"] = "There was one reviewer, so we cannot report agreement between reviewers."
    return out


# ----------------------------------------------------------------------------- run folder
def load_tables(run):
    folder = Path(run) / "metrics"
    missing = [n for n in NEEDED if not (folder / f"{n}.csv").exists()]
    if missing:
        raise SystemExit(f"{folder} has no {', '.join(missing)}: run python eval/metrics.py {run} first")
    newest = max((f.stat().st_mtime for f in (Path(run) / "predictions").glob("*.parquet")), default=0)
    if newest > (folder / "clean_cv.csv").stat().st_mtime:
        raise SystemExit(f"predictions in {run} are newer than its metrics: run python eval/metrics.py {run} again")
    return {n: pd.read_csv(folder / f"{n}.csv") for n in NEEDED + OPTIONAL if (folder / f"{n}.csv").exists()}


def load_data(info):
    """The dataset of the run, only if the file is still the one the run used."""
    if not info:
        return None
    path = Path(info["path"])
    path = path if path.is_absolute() else ROOT / path
    if sha256_file(path) != info["sha256"]:
        raise SystemExit(f"{path} has changed since this run, so its results do not belong to the current data. Repeat the run.")
    return pd.read_csv(path, keep_default_na=False, dtype=str)


def state(config, t, hand):
    """What a reader has to know before quoting a number; empty for a complete, final run."""
    notes = []
    if not hand:
        notes.append("PROVISIONAL: the hand check of the labels is not applied to this data.")
    have = set(zip(t["clean_cv"].pipeline, t["clean_cv"].defence))
    want = {(p, d) for p, s in config["pipelines"].items() for d in (DEFENCES if s.get("trainable") else DEFENCES[:2])}
    want |= {(p, d) for p in TAGGERS for d in DEFENCES}
    want -= LEFT_OUT
    if want - have:
        notes.append("Missing: " + ", ".join(f"{p} [{d}]" for p, d in sorted(want - have)) + ".")
    for name, what in (("attacks", "attacks"), ("adaptive", "the adaptive attack"), ("external", "the external set")):
        if name not in t:
            notes.append(f"No results for {what}.")
    for r in t["clean_cv"].drop_duplicates("pipeline").itertuples():
        lowest, planned = int(t["clean_cv"].n_seeds[t["clean_cv"].pipeline == r.pipeline].min()), 1 if "tagger" in r.pipeline else 3
        if lowest < planned:
            notes.append(f"Only {lowest} of {planned} seeds for {r.pipeline}.")
    if config.get("defences_frozen", {}).get("status") != "same":
        notes.append("The defence code is not that of the tag defences-frozen.")
    return notes


def seed_note(table, t):
    """Under every table with a tagger that was trained once only (GPU time): the reader must not take the interval for more."""
    one = [NAMES.get(p, p) for p in ORDER if "tagger" in p and (t["clean_cv"].n_seeds[t["clean_cv"].pipeline == p] == 1).any()]
    shown = [p for p in one if any(row.get("Pipeline") == p for row in table.rows)]
    if shown:
        table.notes.append(f"{', '.join(shown)}: one training seed, so the interval does not cover the variation between training runs.")


def not_run_note(table, t):
    """Under every table where a reader could look for results that were left out for lack of GPU time."""
    ran = lambda name: {(p, d) for p, d in zip(t[name].pipeline, t[name].defence)} if name in t else set()
    names = lambda ds: " and ".join(filter(None, [", ".join(f"`{d}`" for d in ds[:-1]), f"`{ds[-1]}`"]))
    if not ran("clean_cv") & {(p, "none") for p in TAGGERS}:
        return
    missing = lambda name: [d for d in DEFENCES if not any((p, d) in ran(name) for p in TAGGERS)]
    left = None
    if table.name in ("R1b", "R2", "R3a", "R3b", "R3c", "R3d", "R3e", "R5") and missing("clean_cv"):
        left = f"the three pipelines with the tagger with {names(missing('clean_cv'))}"
    elif table.name == "R6" and "external" in t and missing("external"):
        left = f"the three pipelines with the tagger with {names(missing('external'))}"
    elif table.name == "R4" and missing("adaptive"):
        left = "the three pipelines with the tagger"
    if left:
        left += " alone" if left.endswith("with `norm`") else ""
        table.notes.append(f"Not run for lack of GPU time: {left}.")


def write(tables, folder, notes, source):
    folder.mkdir(parents=True, exist_ok=True)
    for pattern in ("R*.csv", "R*.tex"):                        # no table of an earlier state may stay
        for f in folder.glob(pattern):
            f.unlink()
    text = ["# Tables", source, *(f"**{n}**" for n in notes)]
    for x in tables:
        pd.DataFrame(x.cells(), columns=x.columns).to_csv(folder / f"{x.name}.csv", index=False)
        (folder / f"{x.name}.tex").write_text("".join(f"% {n}\n" for n in notes) + latex(x), encoding="utf-8")
        text += [f"## {x.name}", markdown(x), x.caption, *x.notes]
    (folder / "all_tables.md").write_text("\n\n".join(text) + "\n", encoding="utf-8")
    DOCX.write(folder / "all_tables.docx", tables, [source, *notes])


def write_figures(run, comparison, folder, notes, say):
    import figures as FG
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    captions = []
    for source, (name, text) in FIGURES.items():
        if source == "v1_v2":
            FG.save(FG.v1_v2(comparison), folder / f"{name}.png")
        elif (Path(run) / "figures" / f"{source}.png").exists():
            shutil.copyfile(Path(run) / "figures" / f"{source}.png", folder / f"{name}.png")
        else:
            say(f"figure {source} is not in {Path(run) / 'figures'}")
            continue
        captions.append(f"**{name}.png**: {text}")
    (folder / "captions.md").write_text("\n\n".join(["# Figures", *(f"**{n}**" for n in notes), *captions]) + "\n", encoding="utf-8")
    return len(captions)


def main(run, out=None, hand_file=ROOT / "data/v2/hand_check/summary.json", say=print):
    run = Path(run)
    t, config = load_tables(run), json.loads((run / "config.json").read_text())
    data, external = load_data(config["data"]), load_data(config.get("external"))
    hand = hand_check_values(json.loads(Path(hand_file).read_text())) if Path(hand_file).exists() else {}
    comparison = v1_rows(t)
    tables = [*r1(t), *r1c(t), *r2(t), *r3(t), *r3e(t), *r4(t), *r5(t), *r6(t), *r7(data, external, hand), v1_table(comparison), *r9(t)]
    sensitive = data[data.sensitivity_level != "Public"].group_id.nunique()
    for x in tables:
        n = f"cluster (scenario, mailbox or sender domain), {data.group_id.nunique():,} clusters"
        if x.name[:2] in ("R3", "R4"):
            n += f", {sensitive:,} of them with sensitive emails"
        if x.name == "R6":
            n = f"document, {len(external):,} clusters of one document"
        if x.name == "R8":
            n = f"template in v1, cluster in v2 ({data.group_id.nunique():,} clusters)"
        x.caption = caption(x, n)
        seed_note(x, t)
        not_run_note(x, t)

    notes = state(config, t, hand)
    out = Path(out) if out else run / "export" if notes else HERE
    commit = (config.get("git") or {}).get("commit") or "unknown"
    source = f"Run {config.get('run_id', run.name)}, commit {commit[:10]}, data {config['data']['sha256'][:10]}. Written by eval/tables.py; do not edit by hand."
    write(tables, out / "report_tables", notes, source)
    n_figures = write_figures(run, comparison, out / "report_figures", notes, say)
    log = run / "log.txt"
    named = {**values(t), **(tfidf_edges(log.read_text(encoding="utf-8")) if log.exists() else {}), **data_values(data, external), **hand, "run.seeds": str(int(t["clean_cv"].n_seeds.max()))}
    (out / "report_tables/values.json").write_text(json.dumps(dict(state=notes, values=named), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for n in notes:
        say(n)
    say(f"{len(tables)} tables, {n_figures} figures, {len(named)} values -> {out / 'report_tables'}, {out / 'report_figures'}")
    return tables, named


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build the report tables and figures of a run.")
    parser.add_argument("run")
    main(parser.parse_args().run)
