"""The registry checker on small registries with one mistake each."""
import textwrap

import pandas as pd
import pytest

import check_registry as C
import dataset as DS

HEAD = "from interfaces import AttackSpec, AdaptiveSpec, PipelineSpec, DefenceSpec\nimport builtin as B\nimport attacks as A\nimport dataclasses\n"


@pytest.fixture(scope="module")
def data():
    df = DS.load_dataset(C.DATA)
    keep = df.groupby(["fold", "kind"])["template_id"].transform(lambda s: s.isin(s.drop_duplicates().head(12)))
    return df[keep.astype(bool)].reset_index(drop=True)


@pytest.fixture
def failures(tmp_path, data):
    def check(code, **changes):
        folder = tmp_path / f"r{len(list(tmp_path.iterdir()))}"
        folder.mkdir()
        (folder / "registry.py").write_text(HEAD + textwrap.dedent(code))
        report = C.run(folder / "registry.py", data, say=lambda s: None)
        return {name: detail for status, name, detail in report.rows if status == "FAIL"}
    return check


ATTACKS = "ATTACKS = {k: v for k, v in B.ATTACKS.items() if k not in ('M1', 'M2')} | {k: dataclasses.replace(B.ATTACKS['C2'], attack_id=k) for k in ()}\nADAPTIVE = {}\n"


def test_attack_mistakes_are_found(failures):
    only = failures(ATTACKS)
    assert list(only) == ["ATTACKS: split, family, strengths; v1 suite unchanged"] and "'M1', 'M2'" in str(only)   # they are left out here
    bad = failures(ATTACKS + textwrap.dedent("""
        def outside(row, rng, strength):
            return A.AttackResult("P1", row["subject"], "short", [dict(start=0, end=99, category="CREDENTIAL")], True)
        def own_dice(row, rng, strength):
            import random
            return A.AttackResult("P2", row["subject"], row["body"] + str(random.random()), [], True)
        ATTACKS["P1"] = AttackSpec("P1", "Character", outside, ["full"], "post_freeze", True)
        ATTACKS["P2"] = AttackSpec("P2", "Character", own_dice, ["full"], "post_freeze", True)
        ATTACKS["P3"] = AttackSpec("P9", "Character", own_dice, ["full"], "post_freeze", True)
        ATTACKS["R1"] = AttackSpec("R1", "RedTeam", None, [""], "post_freeze", True, file="attacks/generated/none.csv")
        def greedy(row, oracle, budget):
            pass
        ADAPTIVE = {"A1": AdaptiveSpec("A1", greedy)}
    """))
    text = {k.split(":")[0] if k[0] in "PRA" and k[1].isdigit() else k: v for k, v in bad.items()}
    assert "outside the body" in text["P1"] and "same rng" in text["P2"] and "does not exist" in text["R1"]
    assert "'P9'" in bad["ATTACKS: entries and ids"] and "4 positional arguments" in text["A1"]


def test_v1_review_file_has_no_row_for_v2(failures):
    """M1/M2 of v1 were judged by hand for v1 emails; on v2 they silently give no row, so the checker says so."""
    bad = failures("ATTACKS = B.ATTACKS\nADAPTIVE = {}\n")
    assert set(bad) == {"M1: rows in its file", "M2: rows in its file"} and "no scored row" in bad["M1: rows in its file"]


def test_pipeline_mistakes_are_found(failures):
    bad = failures("""
        class Wrong:
            threshold = 0.5
            def __init__(self, inner): self.inner = inner
            def analyze(self, s, b, e): return self.inner.analyze(s, b, e)
            def score(self, s, b): return 0.9
        class Short(Wrong):
            def analyze(self, s, b, e): return dict(level="Public")
        regex = B.PIPELINES["regex"].build
        def spoils(train_df, val_df, seed, cfg):
            train_df["subject"] = ""
            return regex(train_df, val_df, seed, cfg)
        PIPELINES = {k: v for k, v in B.PIPELINES.items() if k == "regex"}
        PIPELINES["score"] = PipelineSpec("score", lambda t, v, s, c: Wrong(regex(t, v, s, c)), False)
        PIPELINES["short"] = PipelineSpec("short", lambda t, v, s, c: Short(None), False)
        PIPELINES["spoils"] = PipelineSpec("spoils", spoils, False)
    """)
    by = {k.split(":")[0]: v for k, v in bad.items()}
    assert "does not agree with level" in by["score"] and "must also return" in by["short"] and "changes the training rows" in by["spoils"]
    assert "are missing" in by["PIPELINES"] and "regex" not in by


def test_defence_mistakes_are_found(failures):
    bad = failures("""
        import pandas as pd
        def leaks(spec, train, val, seed, cfg):
            copy = train.head(5).assign(parent_id=train.email_id.head(5), attack_id="C5_full", email_id=train.email_id.head(5) + "_C5")
            return spec.build(pd.concat([train, copy]), pd.concat([val, copy]), seed, cfg)
        DEFENCES = {k: v for k, v in B.DEFENCES.items() if k == "none"} | {"adv": DefenceSpec("adv", leaks, True)}
    """)
    by = {k.split(":")[0]: v for k, v in bad.items()}
    assert "'norm', 'norm+adv'" in by["DEFENCES"] and "C5" in by["adv"] and "none" not in by


def test_a_file_that_does_not_load(failures):
    assert "ZeroDivisionError" in str(failures("1 / 0"))
    assert "defines none of" in str(failures("x = 1"))
