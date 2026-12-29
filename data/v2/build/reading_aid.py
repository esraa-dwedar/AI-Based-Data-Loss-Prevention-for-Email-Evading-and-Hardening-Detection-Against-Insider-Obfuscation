"""Three aids for the hand check. Neither one changes a label, sheet.xlsx or summary.json.

  python data/v2/build/reading_aid.py

sheet_with_flags.xlsx  a copy of sheet.csv for reading, with ai_doubt and ai_reason from ai_flags.csv as the last two
                       columns and, inside each priority, the high-doubt rows first. The flags only order the rows;
                       hand_check.py never reads them, so no reported number uses them.
subsample.json         which rows of the random 10% to read if fewer than all of them are read: drawn with a fixed seed
                       before any row was read, from the kinds in proportion, each size inside the next larger one, and
                       the second reviewer's rows in all of them. "chosen" is the size in use: the label error rate is
                       estimated on those rows only
reading_list.xlsx      where the rows to read are in sheet.xlsx: the chosen rows, and the flagged emails whose proposed label is
                       sensitive but which the data calls NON_SENSITIVE. Those count in no error rate; no others are read
"""
import json

import numpy as np
import pandas as pd

import hand_check as hc
import xlsx

SIZES = (100, 150, 200)
CHOSEN = 200                       # decided before any row was read
DOUBT = ["high", "low", "none"]


def flag_sheet(sheet, flags):
    if list(flags.email_id) != list(sheet.email_id) or not flags.ai_doubt.isin(DOUBT).all():
        raise SystemExit("ai_flags.csv does not match sheet.csv")
    out = sheet.assign(ai_doubt=flags.ai_doubt, ai_reason=flags.ai_reason)
    order = out.assign(d=out.ai_doubt.map(DOUBT.index), n=range(len(out))).sort_values(["priority", "d", "n"]).index
    return out.loc[order]


def draw(sample, second, sizes, seed):
    """Nested random subsets of `sample`: per kind a random order with the second reviewer's rows first."""
    rng = np.random.default_rng(seed)
    order = {k: sorted(rng.permutation(np.sort(g.email_id)), key=lambda e: e not in second) for k, g in sample.groupby("kind")}
    counts = sample.kind.value_counts().sort_index()
    out = {}
    for n in sizes:
        exact = counts / len(sample) * n
        take = np.floor(exact).astype(int)
        for k in (exact - take).sort_values(ascending=False, kind="stable").index[:n - take.sum()]:
            take[k] += 1
        out[n] = sorted(str(e) for k in order for e in order[k][:take[k]])
    return out


def disputed(sheet, chosen):
    """Ids outside the chosen rows that the data calls NON_SENSITIVE against a sensitive proposed label."""
    other = ~sheet.proposed_label.isin(["", "NON_SENSITIVE"]) & (sheet.categories == "NON_SENSITIVE")
    return set(sheet.email_id[other]) - set(chosen)


def reading_list(sheet, chosen):
    """Row number in sheet.xlsx (the header is row 1), id, priority and why the row is read, in sheet order."""
    why = {**dict.fromkeys(disputed(sheet, chosen), "disputed label, not in the error rate"), **dict.fromkeys(chosen, "random sample")}
    out = pd.DataFrame(dict(sheet_row=[str(n + 2) for n in range(len(sheet))], email_id=sheet.email_id.to_numpy(), priority=sheet.priority.to_numpy(),
                            why=[why.get(e, "") for e in sheet.email_id]))
    return out[out.why != ""].reset_index(drop=True)


def main():
    read = lambda name: pd.read_csv(hc.OUT / name, keep_default_na=False, dtype=str, encoding="utf-8-sig")
    sheet = read("sheet.csv")
    copy = hc.OUT / "sheet_with_flags.xlsx"
    if copy.exists() and xlsx.read(copy).label_ok.ne("").any():
        raise SystemExit(f"{copy} is already being filled in; move it away first")
    flags = read("ai_flags.csv")
    xlsx.write(copy, flag_sheet(sheet, flags), dict(hc.WIDTHS, ai_doubt=10, ai_reason=50), hc.YES_NO)
    s = json.loads((hc.OUT / "sample.json").read_text())
    rows = sheet[sheet.email_id.isin(s["sample"])]
    subsets = draw(rows, set(s["second_reviewer"]), SIZES, hc.SEED)
    (hc.OUT / "subsample.json").write_text(json.dumps(dict(seed=hc.SEED, chosen=CHOSEN, **{str(n): ids for n, ids in subsets.items()}), indent=1) + "\n")
    todo = reading_list(sheet, set(subsets[CHOSEN]))
    xlsx.write(hc.OUT / "reading_list.xlsx", todo, dict(sheet_row=11, email_id=14, priority=10, why=38), {})
    print(len(todo), "rows to read:", todo.why.value_counts().to_dict())


if __name__ == "__main__":
    main()
