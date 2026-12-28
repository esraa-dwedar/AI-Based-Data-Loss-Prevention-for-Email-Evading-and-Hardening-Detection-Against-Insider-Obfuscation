"""Step 7: the hand check. Corrections go from the filled sheet into label_fixes.json, and render.py applies them.

  python data/v2/build/apply_fixes.py        after filling hand_check/sheet.xlsx, before render.py

label_fixes.json   which emails were read, and every label that the reviewer changed: old, new, note
summary.json       `result`: the label error rate with its Wilson interval, from the random emails only

The reviewer names categories, not the words that carry them, so a corrected email has no marked passage (spans "[]").
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "eval"))
import hand_check as HC  # noqa: E402
import reading_aid as RA  # noqa: E402
import xlsx  # noqa: E402

FIXES = HERE / "label_fixes.json"
SUMMARY = HC.OUT / "summary.json"
NOTE = "label corrected in the hand check"
CATEGORIES = ("BUSINESS_CONFIDENTIAL", "CREDENTIAL", "FINANCIAL", "PERSONAL_ID", "NON_SENSITIVE")


def check(sheet, expected):
    """The filled rows are the ones that were to be read, and every answer can be used."""
    read = sheet[sheet.label_ok != ""]
    if set(read.email_id) != set(expected):
        raise SystemExit(f"{len(set(expected) - set(read.email_id))} rows are not filled, {len(set(read.email_id) - set(expected))} others are")
    assert read.label_ok.isin(["True", "False"]).all() and read.meaning_ok.isin(["True", "False"]).all()
    for r in read.itertuples():
        new = r.correct_categories.split("|") if r.correct_categories else []
        assert (r.label_ok == "False") == bool(new) and set(new) <= set(CATEGORIES) and r.correct_categories != r.categories, r.email_id
    return read


def corrections(read):
    return [dict(email_id=r.email_id, old=r.categories, new="|".join(sorted(r.correct_categories.split("|"))), note=r.note)
            for r in read[read.label_ok == "False"].sort_values("email_id").itertuples()]


def result(read, chosen, flagged):
    from stats import wilson_ci
    def rate(g):
        wrong = int((g.label_ok == "False").sum())
        low, high = wilson_ci(wrong, len(g))
        return dict(read=len(g), errors=wrong, rate=wrong / len(g), low=round(low, 6), high=round(high, 6))
    random = read[read.email_id.isin(chosen)]
    inserted = random[random.source == "enron_injected"]
    return dict(reviewers=1, kappa=None, kappa_note="There was one reviewer: the second sheet was not filled, so agreement is not known.",
                sample=len(random), errors=int((random.label_ok == "False").sum()), error_rate=rate(random),
                error_rate_by_kind={k: rate(g) for k, g in random.groupby("kind")},
                disputed=len(read) - len(random), labels_changed=int((read.label_ok == "False").sum()),
                inserted=len(inserted), inserted_not_fitting=int((inserted.meaning_ok == "False").sum()),
                flagged=len(flagged), flagged_not_read=len(set(flagged) - set(read.email_id)))


def apply_fixes(df, fixes=None):
    """The data set with the corrected labels, and hand_checked for every email that was read."""
    from render import label
    fixes = fixes or json.loads(FIXES.read_text(encoding="utf-8"))
    df = df.copy()
    at = dict(zip(df.email_id, df.index))
    for f in fixes["corrections"]:
        i = at[f["email_id"]]
        assert df.categories[i] == f["old"] and df.spans[i] == "[]" and df.scenario_id[i] == "", f["email_id"]
        new = f["new"].split("|")
        categories, level, action = label(new, df.is_external[i])
        assert categories == f["new"]
        df.loc[i, ["categories", "sensitivity_level", "expected_action", "primary_category", "kind", "label_note"]] = \
            [categories, level, action, new[0], "sensitive", NOTE]
    df.loc[[at[e] for e in fixes["read"]], "hand_checked"] = True
    return df


def main():
    sheet = xlsx.read(HC.OUT / "sheet.xlsx")
    sample, sub = (json.loads((HC.OUT / f).read_text()) for f in ("sample.json", "subsample.json"))
    chosen = set(sub[str(RA.CHOSEN)])
    read = check(sheet, chosen | RA.disputed(sheet, chosen))
    FIXES.write_text(json.dumps(dict(read=sorted(read.email_id), corrections=corrections(read)), indent=1) + "\n", encoding="utf-8")
    out = dict(HC.summarise(sheet), result=result(read, chosen, sample["flagged"]))
    SUMMARY.write_text(json.dumps(out, indent=1) + "\n")
    print({k: v for k, v in out["result"].items() if k != "error_rate_by_kind"})


if __name__ == "__main__":
    main()
