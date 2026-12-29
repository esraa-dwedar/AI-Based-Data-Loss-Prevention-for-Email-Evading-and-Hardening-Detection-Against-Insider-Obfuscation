"""Check a registry against the contract (eval/contract.md, sections 3 to 5) before the full run.

  python eval/check_registry.py attacks/registry.py        (or detectors/registry.py, defences/registry.py)

Loads the file by path, exactly as the runner does, and tries it on a few emails of the dataset. Prints PASS,
FAIL (with the fix) or SKIP (cannot be tried on this machine) per check; the exit code is 1 if anything failed.
"""
import argparse
import functools
import importlib.util
import inspect
import json
import random
import re
import subprocess
import sys
import traceback
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import attacked as T            # noqa: E402
import builtin                  # noqa: E402
import dataset as DS            # noqa: E402
import detectors as D           # noqa: E402  (src/detectors.py; builtin has put src/ on the path)
from attacks import AttackResult, HELD_OUT  # noqa: E402  (src/attacks.py)
from interfaces import ROOT, AdaptiveSpec, AttackSpec, DefenceSpec, PipelineSpec, load_registry  # noqa: E402

DATA = ROOT / "data/v2/dlp_v2.csv"
TAG = "defences-frozen"
FROZEN = ["defences", "src/normalize.py", "src/harden.py"]
KEYS = {"categories": list, "level": str, "action": str, "detections": list, "masked": str, "explanation": str}
FAMILIES = {"Character", "Encoding", "Structural", "Semantic", "Hybrid", "RedTeam"}
SPLITS = ("train", "heldout_v1", "post_freeze")


class Skip(Exception):
    """This check cannot be done here."""


class Report:
    def __init__(self, say=print):
        self.rows, self.say = [], say

    def add(self, status, name, detail=""):
        self.rows.append((status, name, detail))
        self.say(f"{status}  {name}" + (f"\n      {detail}" if detail else ""))

    def check(self, name, fn):
        """fn returns None or a remark if all is well, and raises AssertionError with the fix if not."""
        try:
            remark = fn()
            self.add("PASS", name, remark or "")
        except Skip as e:
            self.add("SKIP", name, str(e))
        except AssertionError as e:
            self.add("FAIL", name, str(e) or "assertion failed in the registry's code: " + traceback.format_exc(limit=-2))
        except Exception as e:                  # a crash in a teammate's code is a finding, not a crash of this script
            where = traceback.extract_tb(e.__traceback__)[-1]
            self.add("FAIL", name, f"{type(e).__name__}: {e} ({Path(where.filename).name}:{where.lineno})")

    @property
    def failed(self):
        return [r for r in self.rows if r[0] == "FAIL"]


def git(*args):
    done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else None


# ----------------------------------------------------------------------------- shared checks
def check_entries(report, name, registry, cls):
    def entries():
        assert isinstance(registry, dict) and registry, f"{name} must be a non-empty dict"
        for key, spec in registry.items():
            assert isinstance(spec, cls), f"{name}[{key!r}] is a {type(spec).__name__}; import {cls.__name__} from `interfaces`"
            own = spec.attack_id if hasattr(spec, "attack_id") else spec.name
            assert key == own, f"{name}[{key!r}] calls itself {own!r}; use the same id"
            assert re.fullmatch(r"[\w+.-]+", key) and "__" not in key, f"{key!r}: only letters, digits and _ + . - in a name (it becomes a file name)"
        return ", ".join(registry)
    report.check(f"{name}: entries and ids", entries)


def takes(fn, n, what):
    assert callable(fn), f"{what} is not callable"
    try:
        inspect.signature(fn).bind(*range(n))
    except TypeError as e:
        raise AssertionError(f"{what} must accept {n} positional arguments: {e}") from None


def check_analysis(res, text):
    missing = set(KEYS) - set(res)
    assert not missing, f"analyze() must also return {sorted(missing)}"
    for k, t in KEYS.items():
        assert isinstance(res[k], t), f"analyze()[{k!r}] must be a {t.__name__}, not {type(res[k]).__name__}"
    assert res["level"] in D.LEVELS, f"unknown level {res['level']!r}; use one of {list(D.LEVELS)}"
    assert set(res["categories"]) <= set(D.CATEGORIES), f"unknown categories {set(res['categories']) - set(D.CATEGORIES)}"
    for d in res["detections"]:
        assert isinstance(d, D.Detection), "detections must be Detection objects from src/detectors.py"
        assert 0 <= d.start <= d.end, f"a detection has the span {d.start}..{d.end}"
        assert text is None or d.end <= len(text), f"a detection ends at {d.end}, after the end of the text ({len(text)})"


def try_analyzer(analyzer, rows, same_text):
    """same_text: spans refer to the original email (not to a normalised or decoded one)."""
    assert callable(getattr(analyzer, "analyze", None)), "the returned object has no analyze()"
    scored = hasattr(analyzer, "score")
    for r in rows.to_dict("records"):
        text = D.email_text(r["subject"], r["body"])
        res = analyzer.analyze(r["subject"], r["body"], bool(r["is_external"]))
        check_analysis(res, text if same_text else None)
        again = analyzer.analyze(r["subject"], r["body"], bool(r["is_external"]))
        assert (res["level"], res["action"], res["categories"]) == (again["level"], again["action"], again["categories"]), \
            f"{r['email_id']}: two calls give different answers"
        if scored:
            s = analyzer.score(r["subject"], r["body"])
            assert (s >= analyzer.threshold) == (res["level"] != "Public"), \
                f"{r['email_id']}: score {s:.3f} against threshold {analyzer.threshold} does not agree with level {res['level']} (section 3)"
    if scored:
        assert analyzer.threshold == 0.5, f"threshold is {analyzer.threshold}; rescale the score so that it is 0.5 (section 3)"
    return "" if scored else "no score(): no ROC curve and no detection at a matched false-alarm rate"


def samples(data):
    """(few rows to predict, small training frame, small validation frame) with different clusters."""
    fold = DS.assign_folds(data)
    test, rest = data[fold == 0], data[fold != 0]
    few = pd.concat([g.head(1) for _, g in test.groupby("kind")]).head(5).reset_index(drop=True)
    small = pd.concat([g.head(60) for _, g in rest.groupby("kind")] +
                      [rest[rest["categories"].str.contains(c)].head(25) for c in D.CATEGORIES]).drop_duplicates("email_id")
    return few, *DS.inner_split(small, seed=0)


# ----------------------------------------------------------------------------- attacks
def check_attacks(report, path, data):
    attacks = load_registry(path, "ATTACKS")
    adaptive = load_registry(path, "ADAPTIVE")
    check_entries(report, "ATTACKS", attacks, AttackSpec)
    few = data[DS.is_sensitive(data) & (data["spans"] != "[]")].groupby("primary_category" if "primary_category" in data else "categories").head(2)
    few = few.head(5).reset_index(drop=True)

    def fields():
        for a, s in attacks.items():
            assert s.split in SPLITS, f"{a}: split {s.split!r} is not one of {SPLITS}"
            assert s.family in FAMILIES, f"{a}: family {s.family!r} is not one of {sorted(FAMILIES)}"
            assert isinstance(s.human_decodable, bool), f"{a}: human_decodable must be True or False"
            assert isinstance(s.strengths, list) and s.strengths, f"{a}: strengths must be a non-empty list"
            if a in builtin.ATTACKS:
                old = builtin.ATTACKS[a]
                assert (s.split, s.family, s.human_decodable, s.strengths) == (old.split, old.family, old.human_decodable, old.strengths), \
                    f"{a} is a v1 attack; its split, family, human_decodable and strengths must stay {old.split}, {old.family}, {old.human_decodable}, {old.strengths}"
                assert (s.split == "heldout_v1") == (a in HELD_OUT)
            else:
                assert re.fullmatch(r"[PR]\d+", a), f"{a}: new attacks are called P1, P2, ... or, for the LLM red team, R1, R2, ..."
                assert s.split == "post_freeze", f"{a}: a new attack must have split='post_freeze'"
        gone = set(builtin.ATTACKS) - set(attacks)
        assert not gone, f"the v1 attacks {sorted(gone)} are missing; this file replaces the built-in list"
    report.check("ATTACKS: split, family, strengths; v1 suite unchanged", fields)

    def check_file(a, s):
        assert s.file, f"{a} has neither fn nor file"
        f = ROOT / s.file
        assert f.is_file(), f"{s.file} does not exist"
        columns = set(pd.read_csv(f, nrows=1, dtype=str).columns)
        v1_sheet = {"parent_id", "attack_id", "attacked_subject", "attacked_body", "reworded_body", "recoverable_student1", "recoverable_student2"}
        if not v1_sheet <= columns:
            need = {"email_id", "parent_id", "attack_id", "subject", "body", "spans"}
            assert need <= columns, f"{s.file} lacks the columns {sorted(need - columns)}"
            assert "recoverable" in columns or {"judge_meaning_ok", "judge_secret_ok"} <= columns, f"{s.file} needs `recoverable`, or both judge columns"
        rows, counts = T.load_file(s, data[DS.is_sensitive(data)])
        assert len(rows), (f"{s.file} has no scored row for this dataset ({counts.generated[0]} of its rows belong to it, "
                           f"{counts.needs_judging[0]} wait for judging): generate and judge it on this dataset, otherwise {a} is missing from the results")
        return f"{len(rows)} scored rows from {s.file}"

    for a, s in attacks.items():
        def dry_run(a=a, s=s):
            if s.fn is None:
                return check_file(a, s)
            takes(s.fn, 3, f"{a}.fn(row, rng, strength)")
            for strength in s.strengths:
                for row in few.to_dict("records"):
                    res, again = (s.fn(dict(row), random.Random(7), strength) for _ in range(2))
                    assert isinstance(res, AttackResult), f"fn must return AttackResult from src/attacks.py, not {type(res).__name__}"
                    assert res == again, "two calls with the same rng give different emails; use only the rng that is passed in"
                    assert res.recoverable in (True, False, None), "recoverable must be True, False or None"
                    for sp in res.spans:
                        assert {"start", "end", "category"} <= set(sp), "every span needs start, end and category"
                        assert 0 <= sp["start"] < sp["end"] <= len(res.body), f"span {sp['start']}..{sp['end']} lies outside the body ({len(res.body)})"
        report.check(f"{a}: dry run on {len(few)} emails" if s.fn else f"{a}: rows in its file", dry_run)

    def after_the_freeze():
        new = [a for a, s in attacks.items() if s.split == "post_freeze"]
        if not new:
            raise Skip("no post_freeze attack")
        frozen = git("log", "-1", "--format=%ct %cI", f"refs/tags/{TAG}")
        assert frozen, f"there are post_freeze attacks but no tag {TAG}"
        early = []
        for a in new:
            s = attacks[a]
            f = ROOT / s.file if s.fn is None else Path(inspect.getsourcefile(inspect.unwrap(s.fn)))
            first = (git("log", "--diff-filter=A", "--format=%ct %cI", "--", str(f)) or "").splitlines()
            assert first, f"{f.relative_to(ROOT)} is not committed"
            if int(first[-1].split()[0]) < int(frozen.split()[0]):
                early.append((a, first[-1].split()[1]))
        changed = git("log", "-1", "--format=%cI", f"refs/tags/{TAG}", "--", "src/normalize.py", "src/harden.py")
        assert not early, (f"{', '.join(a for a, _ in early)}: committed {early[0][1]}, before the frozen commit ({frozen.split()[1]}). "
                           f"src/normalize.py and src/harden.py last changed {changed}. Either write the attacks again after the tag, or say "
                           "in the report which code was fixed when the attacks were written.")
    report.check("post_freeze attacks were committed after the tag", after_the_freeze)

    check_entries(report, "ADAPTIVE", adaptive, AdaptiveSpec) if adaptive else report.add("SKIP", "ADAPTIVE", "empty")
    for a, s in adaptive.items():
        def dry_adaptive(a=a, s=s):
            assert re.fullmatch(r"A\d+", a), f"{a}: adaptive attacks are called A1, A2, ..."
            assert s.budgets and all(isinstance(b, int) and b > 0 for b in s.budgets), f"{a}: budgets must be positive whole numbers"
            takes(s.fn, 4, f"{a}.fn(row, oracle, budget, rng)")
            regex = builtin.PIPELINES["regex"].build(None, None, 0, {})
            for row in few.to_dict("records"):
                one, two = (T.run_adaptive(s, row, regex, min(s.budgets)) for _ in range(2))
                assert one == two, "two runs with the same rng give different results"
                assert one.queries_used <= min(s.budgets) and isinstance(one.body, str)
                assert one.stopped or all(0 <= sp["start"] < sp["end"] <= len(one.body) for sp in json.loads(one.spans)), "a span lies outside the body"
        report.check(f"{a}: dry run on {len(few)} emails with {min(s.budgets)} queries", dry_adaptive)


# ----------------------------------------------------------------------------- pipelines
def check_pipelines(report, path, data):
    pipelines = load_registry(path, "PIPELINES")
    check_entries(report, "PIPELINES", pipelines, PipelineSpec)
    few, train, val = samples(data)

    def fields():
        for p, s in pipelines.items():
            assert isinstance(s.trainable, bool) and isinstance(s.needs_gpu, bool), f"{p}: trainable and needs_gpu must be True or False"
            assert s.mapped_categories and set(s.mapped_categories) <= set(D.CATEGORIES), f"{p}: mapped_categories must be some of {list(D.CATEGORIES)}"
            takes(s.build, 4, f"{p}.build(train_df, val_df, seed, cfg)")
        gone = set(builtin.PIPELINES) - set(pipelines)
        assert not gone, f"the built-in pipelines {sorted(gone)} are missing; this file replaces the built-in list"
    report.check("PIPELINES: fields and signatures", fields)

    for p, s in pipelines.items():
        def dry_run(p=p, s=s):
            if s.needs_gpu:
                torch = importlib.util.find_spec("torch") and __import__("torch")
                if not torch or not torch.cuda.is_available():
                    raise Skip("needs a GPU; the notebook's one-fold trial covers it")
            before = [DS.frame_hash(d) for d in (train, val)]
            analyzer = s.build(train, val, 42, {"fold": 0})
            assert before == [DS.frame_hash(d) for d in (train, val)], "build() changes the training rows it is given; work on a copy"
            return try_analyzer(analyzer, few, same_text=not p.startswith("decode"))
        report.check(f"{p}: build and analyze {len(few)} emails", dry_run)


# ----------------------------------------------------------------------------- defences
def check_defences(report, path, data):
    defences = load_registry(path, "DEFENCES")
    check_entries(report, "DEFENCES", defences, DefenceSpec)
    few, train, val = samples(data)
    allowed = {a for a, s in builtin.ATTACKS.items() if s.split == "train"}

    def fields():
        gone = {"none", "norm", "adv", "norm+adv"} - set(defences)
        assert not gone, f"{sorted(gone)} missing"
        for d, s in defences.items():
            takes(s.wrap, 5, f"{d}.wrap(spec, train_df, val_df, seed, cfg)")
            assert s.trainable_only == ("adv" in d), f"{d}: trainable_only must be {'adv' in d}"
    report.check("DEFENCES: names, fields and signatures", fields)

    @functools.lru_cache(maxsize=None)
    def tfidf():
        return builtin.PIPELINES["tfidf"]

    for d, s in defences.items():
        def dry_run(d=d, s=s):
            seen = []

            def spy(train_df, val_df, seed, cfg):
                seen.append((train_df, val_df))
                return tfidf().build(train_df, val_df, seed, cfg)
            before = [DS.frame_hash(x) for x in (train, val)]
            analyzer = s.wrap(PipelineSpec("spy", spy, trainable=True), train, val, 42, {"fold": 0})
            assert before == [DS.frame_hash(x) for x in (train, val)], "wrap() changes the training rows it is given; work on a copy"
            assert seen, "wrap() never calls spec.build"
            for got, given, part in ((seen[-1][0], train, "training"), (seen[-1][1], val, "validation")):
                extra = got[~got["email_id"].isin(given["email_id"])]
                parents = set(extra["parent_id"]) if "parent_id" in extra else set(extra["email_id"])
                assert parents <= set(given["email_id"]), f"the {part} rows contain emails that were not in the {part} rows given to wrap()"
                used = {str(a).split("_")[0] for a in extra["attack_id"]} if len(extra) else set()
                assert used <= allowed, f"trains on {sorted(used - allowed)}; only attacks with split='train' are allowed"
                assert bool(len(extra)) == ("adv" in d), f"{d}: {'no attacked copies were added to' if 'adv' in d else 'extra rows in'} the {part} rows"
            return try_analyzer(analyzer, few, same_text="norm" not in d)
        report.check(f"{d}: build on a small training set and analyze {len(few)} emails", dry_run)
        if not s.trainable_only:
            report.check(f"{d}: around an untrained pipeline",
                         lambda s=s, d=d: try_analyzer(s.wrap(builtin.PIPELINES["regex"], train, val, 42, {}), few, same_text="norm" not in d))

    def frozen():
        if git("rev-parse", "--verify", "--quiet", f"refs/tags/{TAG}") is None:
            raise Skip(f"no tag {TAG} yet")
        files = (git("diff", "--name-only", TAG, "--", *FROZEN) or "").split() + (git("ls-files", "--others", "--exclude-standard", "--", *FROZEN) or "").split()
        assert not files, f"{files} differ from the tag {TAG}; the run cannot be used for post_freeze results"
    report.check(f"defence code is still that of {TAG}", frozen)


CHECKS = {"ATTACKS": check_attacks, "PIPELINES": check_pipelines, "DEFENCES": check_defences}


def run(path, data=DATA, say=print):
    """Report of one registry; the kind is found by what the file defines."""
    report = Report(say)
    found = []

    def load():
        for attr in CHECKS:
            try:
                load_registry(path, attr)
                found.append(attr)
            except AttributeError as e:
                if f"does not define {attr}" not in str(e):
                    raise
        assert found, f"{path} defines none of {list(CHECKS)}"
    report.check(f"{path} loads as the runner loads it", load)
    if found:
        frame = data if isinstance(data, pd.DataFrame) else DS.load_dataset(data)
        for attr in found:
            try:
                CHECKS[attr](report, path, frame)
            except Exception as e:
                report.add("FAIL", f"{attr}: the checks could not be finished", f"{type(e).__name__}: {e}")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Check a registry against the contract.")
    parser.add_argument("registry", nargs="+")
    parser.add_argument("--data", default=DATA)
    a = parser.parse_args()
    bad = 0
    for i, p in enumerate(a.registry):
        print("\n" * bool(i) + f"=== {p}")
        r = run(p, a.data)
        n = {s: sum(x[0] == s for x in r.rows) for s in ("PASS", "FAIL", "SKIP")}
        print(f"--- {n['PASS']} passed, {n['FAIL']} failed, {n['SKIP']} skipped")
        bad += n["FAIL"]
    sys.exit(bool(bad))
