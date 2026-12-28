"""Checks of data/v2/dlp_v2.csv and of the labelling rule that built it."""
import json
import random
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
V2 = ROOT / "data/v2"
sys.path.insert(0, str(V2 / "build"))
import dataset as DS                                   # noqa: E402
import apply_fixes as AF                               # noqa: E402
import detectors as D                                  # noqa: E402
import dlp_data as V1                                  # noqa: E402
import external as X                                   # noqa: E402
import manifest as MF                                  # noqa: E402
import render as R                                     # noqa: E402
import scenarios as SC                                 # noqa: E402

CATEGORIES = {"CREDENTIAL", "FINANCIAL", "PERSONAL_ID", "BUSINESS_CONFIDENTIAL"}
KINDS = {"sensitive", "partial", "hard_negative", "lookalike", "real_negative"}


@pytest.fixture(scope="module")
def df():
    return DS.load_dataset(V2 / "dlp_v2.csv")


@pytest.fixture(scope="module")
def injected(df):
    return df[df.source == "enron_injected"]


# ------------------------------------------------------------------ labels
@pytest.mark.parametrize("t", V1.T, ids=lambda t: t["template_id"])
def test_label_rule_is_the_one_of_v1(t):
    for seed in range(6):                              # both internal and external recipients
        e = V1.make_email(t, random.Random(seed), 1)
        cats = {s["category"] for s in json.loads(e["spans"])} - {"NON_SENSITIVE"}
        assert R.label(cats, e["is_external"], t["level"]) == (e["categories"], e["sensitivity_level"], e["expected_action"])


def test_labels_follow_from_spans_and_kind(df):
    for r in df[df.label_note != AF.NOTE].itertuples():
        cats = {s["category"] for s in json.loads(r.spans)}
        level = "Internal" if r.kind == "partial" else None
        assert R.label(cats, r.is_external, level) == (r.categories, r.sensitivity_level, r.expected_action), r.email_id


# ------------------------------------------------------------------ columns
def test_columns_and_types(df):
    raw = pd.read_csv(V2 / "dlp_v2.csv", keep_default_na=False, dtype=str)
    assert list(raw.columns) == R.COLUMNS
    assert raw.email_id.str.fullmatch(r"V2_\d{6}").all() and raw.email_id.is_unique
    assert set(raw.kind) == KINDS and set(raw.source) == {"enron_injected", "enron_clean", "ceas_legit"}
    assert set(raw.fold) == set("01234")
    assert set(raw.is_external) | set(raw.hand_checked) <= {"True", "False"}
    assert set(raw.sensitivity_level) <= set(V1.LEVELS) and set(raw.expected_action) <= set(V1.EXTERNAL_ACTION.values()) | set(V1.BASE_ACTION.values())
    assert {c for x in raw.categories for c in x.split("|")} <= CATEGORIES | {"NON_SENSITIVE"}
    assert set(raw.primary_category) <= CATEGORIES | {"NON_SENSITIVE"}
    assert (raw[["split", "attack_id", "parent_id", "recoverable"]] == "").all().all()
    assert (raw.template_id == raw.group_id).all()
    assert ((raw.recipient_domain == V1.COMPANY_DOMAIN) == (raw.is_external == "False")).all()
    assert (raw.body.str.strip() != "").all()


def test_cluster_ids_match_their_source(df):
    pattern = dict(enron_injected=r"SCN_\d{4}", enron_clean=r"ENRON_.+", ceas_legit=r"CEAS_.+")
    for source, g in df.groupby("source"):
        assert g.group_id.str.fullmatch(pattern[source]).all()
    inj = df[df.source == "enron_injected"]
    assert (inj.group_id == inj.scenario_id).all() and (df[df.source != "enron_injected"].scenario_id == "").all()


# ------------------------------------------------------------------ spans
def test_spans(df):
    for r in df.itertuples():
        spans = json.loads(r.spans)
        assert all(s["field"] == "body" and s["category"] in CATEGORIES for s in spans)
        assert all(0 <= s["start"] < s["end"] <= len(r.body) and r.body[s["start"]:s["end"]].strip() == r.body[s["start"]:s["end"]] != ""
                   for s in spans), r.email_id
        assert all(a["end"] <= b["start"] for a, b in zip(spans, spans[1:]))
        if r.sensitivity_level != "Public" and r.source == "enron_injected":
            assert spans, r.email_id
        if r.kind in ("hard_negative", "lookalike"):
            assert not spans and r.sensitivity_level == "Public"


def test_subject_never_holds_a_gold_span(injected):
    for r in injected.itertuples():
        for s in json.loads(r.spans):
            text = r.body[s["start"]:s["end"]]
            assert len(text) < 8 or text not in r.subject


# ------------------------------------------------------------------ folds and leakage
def test_no_cluster_scenario_carrier_or_mailbox_crosses_folds(df, injected):
    assert (df.groupby("group_id").fold.nunique() == 1).all()
    assert (injected.groupby("scenario_id").fold.nunique() == 1).all()
    assert df.carrier_id.is_unique and (df.carrier_id != "").all()          # no carrier twice, none is also a negative
    pool = V2 / "raw/enron_carriers.parquet"
    if not pool.exists():
        pytest.skip("data/v2/raw is not in the repository: carrier mailboxes cannot be checked")
    mailbox = pd.read_parquet(pool).set_index("message_id").mailbox
    boxes = pd.concat([injected.assign(box=injected.carrier_id.map(mailbox)),
                       df[df.source == "enron_clean"].assign(box=lambda d: d.group_id.str[len("ENRON_"):])])
    assert boxes.box.notna().all() and (boxes.groupby("box").fold.nunique() == 1).all()


def test_folds_are_balanced(df):
    size = df.fold.value_counts()
    assert ((size / size.mean() - 1).abs() <= 0.15).all(), size.to_dict()
    assert (pd.crosstab(df.kind, df.fold) > 0).all().all()


def test_no_near_duplicate_injected_text_across_folds(injected):
    fold = injected.groupby("scenario_id").fold.first()
    rows = [s for s in SC.load_scenarios() if s["scenario_id"] in fold.index]
    sim, _ = SC.similarities([SC.plain(s["text"]) for s in rows])
    f = fold.loc[[s["scenario_id"] for s in rows]].to_numpy()
    assert sim[f[:, None] != f[None, :]].max() <= 0.9


# ------------------------------------------------------------------ every injected value is fictional
def test_cards_and_ibans_are_reserved_values(injected):
    regex, cards, ibans = D.RegexDetector(), 0, 0
    for body in injected.body:
        for d in regex.detect(body):
            text = body[d.start:d.end]
            if d.rule == "card":
                cards += 1
                assert re.sub(r"\D", "", text) in V1.TEST_CARDS
            elif d.rule == "iban":
                ibans += 1
                assert re.sub(r"\s", "", text)[4:8] == "0000"
    assert cards > 50 and ibans > 30


# ------------------------------------------------------------------ targets of the contract
def test_size_targets(df):
    scenarios = df[df.scenario_id != ""].drop_duplicates("scenario_id")
    sensitive = scenarios[scenarios.kind == "sensitive"].primary_category.value_counts()
    assert set(sensitive.index) == CATEGORIES and (sensitive >= 80).all()
    kind = scenarios.kind.value_counts()
    assert kind["partial"] >= 30 and kind["hard_negative"] >= 80 and kind["lookalike"] >= 60
    assert (scenarios.categories.str.contains("|", regex=False)).sum() >= 20
    enron = df[df.source == "enron_clean"]
    assert len(enron) >= 1500 and enron.group_id.nunique() >= 100 and enron.group_id.value_counts().max() <= 40


# ------------------------------------------------------------------ the second test set
@pytest.fixture(scope="module")
def external():
    return DS.load_dataset(V2 / "external_pii.csv")


def test_external_columns_and_size(external, df):
    raw = pd.read_csv(V2 / "external_pii.csv", keep_default_na=False, dtype=str)
    assert list(raw.columns) == R.COLUMNS and len(raw) == X.N_ROWS
    assert list(raw.email_id) == [f"X_{n:06d}" for n in range(1, len(raw) + 1)]
    assert list(raw.group_id) == list(raw.template_id) == [f"X_{n}" for n in range(1, len(raw) + 1)]
    assert set(raw.kind) == {"external"} and set(raw.source) == {"external_pii"} and set(raw.fold) == {"-1"}
    assert (raw[["subject", "split", "attack_id", "parent_id", "recoverable", "scenario_id", "carrier_id"]] == "").all().all()
    assert 0.45 <= (raw.sensitivity_level != "Public").mean() <= 0.55
    assert raw.body.is_unique and not set(raw.body) & set(df.body)


def test_external_labels_follow_from_spans(external):
    for r in external.itertuples():
        spans = json.loads(r.spans)
        assert R.label({s["category"] for s in spans}, r.is_external) == (r.categories, r.sensitivity_level, r.expected_action), r.email_id
        assert r.primary_category in r.categories and "BUSINESS_CONFIDENTIAL" not in r.categories
        assert all(r.body[s["start"]:s["end"]].strip() == r.body[s["start"]:s["end"]] != "" for s in spans)
        assert all(a["end"] <= b["start"] for a, b in zip(spans, spans[1:]))


def test_external_mapping_gives_a_reason_for_every_entity():
    entities = X.MAPPING["entities"]
    assert all(set(v) == {"category", "reason"} and v["reason"] and v["category"] in CATEGORIES | {None} for v in entities.values())
    assert X.OWNER_UNKNOWN <= {k for k, v in entities.items() if v["category"] == "PERSONAL_ID"}


@pytest.mark.parametrize("extra, label, expected", [
    ("", None, "clean"),
    ("4111 1111 1111 1111", "credit_card_number", "sensitive"),
    ("12 High Street", "street_address", "out: only contact details, owner unknown"),
    ("****-**-1234", "ssn", "out: placeholder instead of a value"),
    ("[Date of Birth]", "date_of_birth", "out: placeholder instead of a value"),
    ("Account Number: 123456789", None, "out: account number without a label"),
])
def test_external_rows_with_an_unclear_label_are_left_out(extra, label, expected):
    text = "word " * 30 + extra
    entities = [dict(label=label, start=150, end=len(text))] if label else []
    assert X.status(text, entities) == expected


def test_external_contact_details_only_count_beside_an_id_number():
    text = "word " * 30 + "12 High Street 000-12-3456 GB00"
    address, ssn, iban = (dict(label=l, start=a, end=b) for l, a, b in (("street_address", 150, 164), ("ssn", 165, 176), ("iban", 177, 181)))
    assert X.status(text, [address, ssn]) == "sensitive" == X.status(text, [iban])
    assert X.status(text, [address, iban]) == "out: PERSONAL_ID depends on an unknown owner"


@pytest.mark.skipif(not (V2 / "raw/gretel_English_train.parquet").exists(), reason="data/v2/raw is not in the repository")
def test_external_file_is_what_the_script_builds(external):
    built, _, _ = X.build()
    assert list(built.body) == list(external.body) and list(built.spans) == list(external.spans) and list(built.categories) == list(external.categories)


# ------------------------------------------------------------------ hand check
@pytest.fixture(scope="module")
def filled():
    return AF.xlsx.read(V2 / "hand_check/sheet.xlsx")


def test_fix_file_and_summary_come_from_the_filled_sheet(filled):
    sample, sub = (json.loads((V2 / "hand_check" / f).read_text()) for f in ("sample.json", "subsample.json"))
    chosen = set(sub["200"])
    read = AF.check(filled, chosen | AF.RA.disputed(filled, chosen))
    fixes = json.loads(AF.FIXES.read_text())
    assert fixes == dict(read=sorted(read.email_id), corrections=AF.corrections(read)) and len(read) == 212
    r = json.loads(AF.SUMMARY.read_text())["result"]
    assert r == json.loads(json.dumps(AF.result(read, chosen, sample["flagged"])))
    assert r["sample"] == 200 and r["disputed"] == 12 and r["reviewers"] == 1 and r["kappa"] is None
    assert not chosen & {f["email_id"] for f in fixes["corrections"]} or r["errors"] > 0          # an error among the 200 is counted


def test_only_the_corrected_labels_changed(df):
    fixes = json.loads(AF.FIXES.read_text())
    assert set(df.email_id[df.hand_checked.astype(str) == "True"]) == set(fixes["read"])
    fixed = df[df.label_note == AF.NOTE].set_index("email_id")
    assert set(fixed.index) == {f["email_id"] for f in fixes["corrections"]}
    for f in fixes["corrections"]:
        r = fixed.loc[f["email_id"]]
        assert (r.categories, r.sensitivity_level, r.expected_action) == R.label(f["new"].split("|"), r.is_external)
        assert r.spans == "[]" and r.kind == "sensitive" and not DS.can_be_attacked(fixed).any()


def test_a_wrong_random_label_counts_as_an_error_and_a_gap_is_refused(filled):
    sub = json.loads((V2 / "hand_check/subsample.json").read_text())["200"]
    i = filled.index[filled.email_id == sub[0]][0]
    wrong = filled.copy()
    wrong.loc[i, ["label_ok", "correct_categories"]] = ["False", "FINANCIAL|CREDENTIAL"]
    read = wrong[wrong.label_ok != ""]
    r = AF.result(read, set(sub), [])
    assert r["errors"] == 1 and r["error_rate"]["rate"] == 1 / 200 and AF.corrections(read)[0]["new"] in ("CREDENTIAL|FINANCIAL", "BUSINESS_CONFIDENTIAL")
    wrong.loc[i, "label_ok"] = ""
    with pytest.raises(SystemExit, match="1 rows are not filled"):
        AF.check(wrong, set(read.email_id))


def test_readme_gives_the_result_of_the_hand_check():
    r, text = json.loads(AF.SUMMARY.read_text())["result"], " ".join((V2 / "README.md").read_text(encoding="utf-8").split())
    e = r["error_rate"]
    for part in ("There was one reviewer", f"{r['errors']} wrong labels in the {r['sample']} random emails",
                 f"{e['rate']:.1%} (Wilson 95% interval {e['low']:.1%} to {e['high']:.1%})", f"All {r['labels_changed']} disputed labels were changed",
                 f"In {r['inserted_not_fitting']} of the {r['inserted']} random emails with inserted text"):
        assert part in text, part


# ------------------------------------------------------------------ manifest
def test_manifest_describes_the_files_that_are_here():
    m = json.loads((V2 / "MANIFEST.json").read_text(encoding="utf-8"))
    assert m["sha256"] == {f: MF.digest(V2 / f) for f in MF.OUTPUTS}
    for part, file in (("dlp_v2", "dlp_v2.csv"), ("external_pii", "external_pii.csv")):
        now = MF.counts(pd.read_csv(V2 / file, keep_default_na=False, dtype=str))
        assert {k: m[part][k] for k in now} == now
    assert re.fullmatch(r"[0-9a-f]{40}", m["build_commit"])


def test_readme_gives_the_numbers_of_the_manifest():
    text, m = (V2 / "README.md").read_text(encoding="utf-8"), json.loads((V2 / "MANIFEST.json").read_text(encoding="utf-8"))
    v2, fixes = m["dlp_v2"], m["dlp_v2"]["privacy_fixes"]
    for part in (f"{v2['rows']:,} emails in {v2['clusters']} clusters", f"{v2['source']['enron_injected']:,} are real Enron emails",
                 f"{m['external_pii']['rows']:,} synthetic documents", f"{v2['scenarios']['total']} short texts",
                 f"({fixes['emails_masked']} emails", f"another email ({fixes['emails_replaced']})", f"random {m['hand_check']['random_rows_read']} emails",
                 f"flagged {m['hand_check']['flagged']} emails", f"The other {m['hand_check']['flagged_not_read']} were left out",
                 f"{m['hand_check']['disputed_rows_read']} more emails"):
        assert part in text, part
