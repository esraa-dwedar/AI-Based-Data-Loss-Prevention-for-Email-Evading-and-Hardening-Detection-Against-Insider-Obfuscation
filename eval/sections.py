"""Fills the placeholders of the report sections with numbers that code has produced.

  python eval/sections.py                                 dataset, settings and hand check only
  python eval/sections.py results/v2/runs/final           also the results of the final run (after eval/tables.py)
  python eval/sections.py --preview <run>                 any run, to try it out: writes to <run>/export/report_sections/

reads eval/report_sections/templates/*.md and writes eval/report_sections/*.md. A placeholder is {{name}}; the names are
those of values.json (tables.py) and of fixed_values() below. One without a value becomes a bold [TO FILL: name], and the
exit code is 1, so an unfinished section cannot be mistaken for a finished one. Edit the templates, never the filled files.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stats as ST  # noqa: E402
import tables as T  # noqa: E402
from dataset import INNER_VAL_SHARE, N_FOLDS, sha256_file  # noqa: E402
from interfaces import ROOT  # noqa: E402

OUT = HERE / "report_sections"
SOURCES = OUT / "templates"
SEEDS = (42, 13, 7)
TAGGER_SEED = 42          # the tagger was trained once: GPU time was limited
DATA = ROOT / "data/v2"
PLACEHOLDER = re.compile(r"\{\{\s*([^{}\s]+)\s*\}\}")
COMMENT = re.compile(r"<!--.*?-->\n*", re.S)        # notes to the authors


def commit_date(*paths, ref="HEAD"):
    """Date of the last change of these files; without files, of the commit itself."""
    done = subprocess.run(["git", "log", "-1", "--no-merges", "--format=%ad", "--date=format:%d %B %Y", ref, "--", *paths], cwd=ROOT, capture_output=True, text=True)
    return done.stdout.strip().lstrip("0") or "unknown"


def settings():
    """Numbers of the method, read from the code that uses them and from git."""
    import builtin as B
    sys.path.insert(0, str(DATA / "build"))
    import ceas
    import enron
    n = lambda x: f"{x:,}"
    coverage = json.loads((HERE / "coverage.json").read_text())
    return {"set.folds": n(N_FOLDS), "set.seeds": ", ".join(map(str, SEEDS[:-1])) + f" and {SEEDS[-1]}", "set.n_seeds": n(len(SEEDS)), "set.tagger_seed": n(TAGGER_SEED),
            "set.inner_share": f"{100 * INNER_VAL_SHARE:.0f}%", "set.resamples": n(ST.B_DEFAULT), "set.permutations": n(ST.PERMUTATIONS),
            "set.C_low": f"{B.C_GRID[0]:.3f}", "set.C_high": n(int(B.C_GRID[-1])), "set.C_steps": n(len(B.C_GRID)),
            "set.t_low": f"{B.THRESHOLD_GRID[0]:.2f}", "set.t_high": f"{B.THRESHOLD_GRID[-1]:.2f}",
            "set.words": f"{enron.MIN_WORDS} to {enron.MAX_WORDS}", "set.mailbox_cap": n(enron.NEG_CAP), "set.domain_cap": n(ceas.DOMAIN_CAP),
            "date.frozen": commit_date(ref="defences-frozen"), "date.attacks": commit_date("attacks/post_freeze.py"),
            "date.normaliser": commit_date("src/normalize.py", "src/harden.py"),
            "set.epochs": n(B.TAGGER_FIT["epochs"]), "set.patience": n(B.TAGGER_FIT["patience"]),
            **{f"coverage.{k}": f"{v['coverage']:.3f}" for k, v in coverage.items()},
            **{f"coverage.{k}.clusters": n(v["clusters"]) for k, v in coverage.items()}, "coverage.sims": n(next(iter(coverage.values()))["simulations"])}


def dataset_values():
    """Numbers of the Dataset section, from the data files and the records of their build."""
    manifest = json.loads((DATA / "MANIFEST.json").read_text())
    for f in ("dlp_v2.csv", "external_pii.csv"):
        if sha256_file(DATA / f) != manifest["sha256"][f]:
            raise SystemExit(f"{f} is not the file that MANIFEST.json describes: run data/v2/build/manifest.py")
    data, external = (pd.read_csv(DATA / f, keep_default_na=False, dtype=str) for f in ("dlp_v2.csv", "external_pii.csv"))
    scenarios = json.loads((DATA / "scenarios/report.json").read_text())
    v1 = pd.read_csv(ROOT / "data/processed/dlp_dataset.csv", keep_default_na=False, dtype=str)
    m, n = manifest["dlp_v2"], lambda x: f"{x:,}"
    prefix = data.drop_duplicates("group_id").group_id.str.split("_").str[0].value_counts()
    v1_test = v1[(v1.split == "test") & (v1.sensitivity_level != "Public")]
    documents = json.loads((DATA / "external_summary.json").read_text())
    return {**T.data_values(data, external),
            "data.injected": n(m["source"]["enron_injected"]), "data.enron_clean": n(m["source"]["enron_clean"]), "data.ceas": n(m["source"]["ceas_legit"]),
            "data.scenarios": n(m["scenarios"]["total"]), **{f"data.scenarios.{k}": n(m["scenarios"][k]) for k in ("sensitive", "partial", "hard_negative", "lookalike")},
            **{f"data.scenarios.{k}": n(v) for k, v in m["sensitive_scenarios"].items()}, "data.scenarios.several": n(scenarios["multi_category"]),
            "data.scenarios.indirect": n(sum(v for k, v in scenarios["indirect"].items() if k.endswith("/True"))),
            "data.mailboxes": n(prefix["ENRON"]), "data.domains": n(prefix["CEAS"]),
            "data.similarity_v1_max": f"{scenarios['similarity_to_closest_v1_template']['max']:.2f}",
            "data.similarity_v1_median": f"{scenarios['similarity_to_closest_v1_template']['median']:.2f}",
            "data.similarity_new_max": f"{scenarios['similarity_to_closest_new_scenario']['max']:.2f}",
            "data.masked": n(m["privacy_fixes"]["emails_masked"]), "data.replaced": n(m["privacy_fixes"]["emails_replaced"]),
            "data.external_sensitive": n(documents["sensitive"]), "data.external_clean": n(documents["clean"]),
            "data.v1_emails": n(len(v1)), "data.v1_templates": n(v1.loc[v1.source == "synthetic", "template_id"].nunique()),
            "data.v1_test_templates": n(v1_test.template_id.nunique()), "data.v1_test_sensitive": n(len(v1_test)),
            "data.v1_test_share": f"{len(v1_test) / (v1.split == 'test').sum():.2f}"}


def fixed_values():
    hand = json.loads((DATA / "hand_check/summary.json").read_text())
    return {**settings(), **dataset_values(), **T.hand_check_values(hand)}


def fill(text, values):
    """(text, names without a value)"""
    open_ = []

    def value(m):
        if m[1] in values:
            return values[m[1]]
        open_.append(m[1])
        return f"**[TO FILL: {m[1]}]**"
    return PLACEHOLDER.sub(value, COMMENT.sub("", text)), list(dict.fromkeys(open_))


def main(run=None, preview=False, out=None, say=print):
    values, notes = fixed_values(), []
    if run:
        folder = Path(run) / "export/report_tables" if preview else HERE / "report_tables"
        if not (folder / "values.json").exists():
            raise SystemExit(f"{folder} has no values.json: run python eval/tables.py {run} first. A run that is not final needs --preview")
        known = json.loads((folder / "values.json").read_text(encoding="utf-8"))
        notes = known["state"]
        values = {**known["values"], **values}
    out = Path(out) if out else Path(run) / "export/report_sections" if preview else OUT
    out.mkdir(parents=True, exist_ok=True)
    missing = {}
    for source in sorted(SOURCES.glob("*.md")):
        text, open_ = fill(source.read_text(encoding="utf-8"), values)
        (out / source.name).write_text("".join(f"**{n}**\n\n" for n in notes) + text, encoding="utf-8")
        missing[source.name] = open_
        say(f"{source.name}: {'complete' if not open_ else f'{len(open_)} to fill: ' + ', '.join(open_)}")
    fits = {k: v for k, v in values.items() if k.startswith("tfidf.")}      # from the run's log; no table shows them
    table = pd.DataFrame(sorted({**fixed_values(), **fits}.items()), columns=["Name", "Value"])
    table.to_csv(out / "fixed_values.csv", index=False)          # the generated table that check_numbers.py looks these up in
    return missing


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fill the report sections with generated numbers.")
    parser.add_argument("run", nargs="?")
    parser.add_argument("--preview", action="store_true")
    a = parser.parse_args()
    if a.preview and not a.run:
        parser.error("--preview needs a run folder")
    sys.exit(1 if any(main(a.run, a.preview).values()) else 0)
