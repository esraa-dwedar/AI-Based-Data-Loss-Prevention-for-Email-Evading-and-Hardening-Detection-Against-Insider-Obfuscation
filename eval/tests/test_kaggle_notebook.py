"""The Kaggle notebook as far as it can be tested without Kaggle: valid, no leftovers, same packages as Colab, and arguments that fit the runner."""
import json
import re
from pathlib import Path

import nbformat

import run_all as R

HERE = Path(R.__file__).parent
NOTEBOOK = nbformat.read(HERE / "kaggle_gpu_run.ipynb", 4)
CELLS = [c for c in NOTEBOOK.cells if c.cell_type == "code"]


def test_valid_and_clean():
    nbformat.validate(NOTEBOOK)
    for i, c in enumerate(CELLS):
        compile(c.source, f"cell {i}", "exec")
        assert not c.outputs and c.execution_count is None


def test_same_code_and_packages_as_the_colab_part():
    config = json.loads((R.ROOT / "results/v2/runs/final/config.json").read_text())
    commit = re.search(r'COMMIT = "([0-9a-f]{40})"', CELLS[0].source)[1]
    assert commit in {u["commit"] for name, u in config["units"].items() if name.startswith("tagger__")}
    colab = (HERE / "colab_gpu_run.ipynb").read_text()
    for package in ("torch==2.14.1", "pyarrow==27.0.0", "detect-secrets==1.5.0", "whl/cu126", "requirements-frozen.txt"):
        assert package in CELLS[1].source and package in colab


def test_arguments():
    space = dict(PYTHON="python", DEFENCES="adv,norm+adv", SEED="42", RUN="x")
    exec(CELLS[2].source.split("start, last")[0], space)
    a = R.parse_args([str(c) for c in space["command"][2:]])
    assert (a.folds, a.seeds, a.defences, a.pipelines, a.adaptive, a.only_gpu) == ("none", "42", "adv,norm+adv", "all", "none", True)
    assert (R.ROOT / a.data).exists() and (R.ROOT / a.external).exists()
