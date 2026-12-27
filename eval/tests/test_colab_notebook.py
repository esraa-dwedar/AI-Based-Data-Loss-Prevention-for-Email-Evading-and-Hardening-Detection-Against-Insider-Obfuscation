"""The Colab notebook as far as it can be tested without Colab: valid, no leftovers, and its commands fit the runner."""
import json
import re
import subprocess
import sys
from pathlib import Path

import nbformat
import pytest

import run_all as R

NOTEBOOK = Path(R.__file__).parent / "colab_gpu_run.ipynb"
CELLS = [c for c in nbformat.read(NOTEBOOK, 4).cells if c.cell_type == "code"]
source = lambda text: next(c.source for c in CELLS if text in c.source)


@pytest.fixture
def helpers(tmp_path):
    space = dict(re=re, json=json, subprocess=subprocess, Path=Path, os=__import__("os"), PYTHON=sys.executable, REPO=tmp_path)
    exec(source('RUN_ID = "final"'), space)
    exec(source("STAGES = {"), space)
    return space


def test_valid_and_clean():
    nbformat.validate(nbformat.read(NOTEBOOK, 4))
    for i, c in enumerate(CELLS):
        compile(c.source, f"cell {i}", "exec")
        assert not c.outputs and c.execution_count is None
    assert re.search(r'^COMMIT = ""', source("RUN_ID ="), re.M)


def test_stages_cover_the_run_in_order_of_priority(helpers):
    assert list(helpers["STAGES"]) == ["none", "adv", "norm", "norm+adv", "external set", "adaptive attack"]
    regs, _ = R.load_registries()
    gpu = [s.name for s in regs["PIPELINES"].values() if s.needs_gpu]
    assert len(gpu) == helpers["N_PIPELINES"] and str(gpu)[1:-1].replace("'", '"') in source("expected = ")
    assert set(helpers["TRAIN"]) == set(regs["DEFENCES"])
    for name, args in helpers["STAGES"].items():
        a = R.parse_args([*args, "--out", "x"])
        assert a.only_gpu and a.seeds == ("42" if name == "adaptive attack" else "42,13,7") and a.pipelines == a.attacks == "all"
        assert (a.folds, bool(a.external)) == (("none", True) if name == "external set" else ("0,1,2,3,4", False))
        assert (a.adaptive == "all") == (name == "adaptive attack")
        assert a.defences == (name if name in regs["DEFENCES"] else "all")
        assert (R.ROOT / a.data).exists() and (not a.external or (R.ROOT / a.external).exists())


def test_progress_reads_the_runners_log(helpers, tmp_path, capsys):
    """run_stage with a stand-in runner that prints lines in the format of run_all.py and src/ml_detectors.py."""
    line = '"%s seed %d %s [%s]: %d records, %d parts computed, %d from cache, %.0f s"'
    assert line in Path(R.__file__).read_text()                                             # the format the notebook parses
    assert 'log(f"epoch {ep}: loss {total:.3f} | val span-F1 {m[\'span_f1\']:.3f} "' in (R.SRC / "ml_detectors.py").read_text()
    (tmp_path / "eval").mkdir()
    (tmp_path / "eval/run_all.py").write_text(
        "import sys\n"
        "log = lambda s: print('2026-12-27 10:00:00 INFO ' + s)\n"
        "for ep, f1 in ((1, .61), (2, .78), (3, .74)): log(f'tagger: epoch {ep}: loss 0.5 | val span-F1 {f1:.3f} (P 0.7 R 0.7) | val email macro-F1 0.8')\n"
        "for k in range(5):\n"
        "    for seed in (42, 13, 7):\n"
        "        for i, p in enumerate(('tagger', 'regex+tagger', 'regex+tagger+tfidf')): log(f'fold {k} seed {seed} {p} [none]: 6000 records, 24 parts computed, 0 from cache, {600 if i == 0 else 144} s')\n"
        "if 'boom' in sys.argv: sys.exit('it broke')\n")
    p = helpers["Progress"](helpers["STAGES"])
    before = p.hours()
    helpers["run_stage"]("none", [], p, tmp_path)
    out = capsys.readouterr().out
    assert p.best == 0.78 and "epoch 2: val span-F1 0.780" in out and "fold 4, seed 7, regex+tagger+tfidf [none]: 6000 emails, 2.4 min" in out
    planned, spent = helpers["stage_minutes"]("none"), 15 * (10 + 2.4 * 2)
    assert p.left["none"] == 0 and p.spent == pytest.approx(spent) and p.planned == pytest.approx(planned)
    assert p.hours() == pytest.approx((before - planned / 60) * spent / planned)            # the rest at the speed seen so far
    with pytest.raises(SystemExit, match="it broke"):
        helpers["run_stage"]("none", ["boom"], p, tmp_path)
    p2 = helpers["Progress"](helpers["STAGES"])
    p2.line("none", "2026-12-27 10:00:00 INFO fold 0 seed 42 tagger [none]: 6000 records, 0 parts computed, 24 from cache, 1 s")
    assert p2.spent == 0 and p2.left["none"] < planned                                      # cached work says nothing about the speed
    print("hours by stage", {s: round(helpers["stage_minutes"](s) / 60, 1) for s in helpers["STAGES"]})
