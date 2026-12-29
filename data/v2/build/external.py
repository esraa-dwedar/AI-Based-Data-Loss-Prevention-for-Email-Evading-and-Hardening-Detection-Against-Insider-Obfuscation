"""Step 8: the second test set, from gretelai/synthetic_pii_finance_multilingual (Apache 2.0), English files.

  python data/v2/build/external.py       raw/gretel_English_*.parquet -> external_pii.csv, external_summary.json

ai4privacy/pii-masking-400k was the first choice. Its licence allows academic use, but it does not allow redistribution or
derivative works without written permission, and this file is published in a public repository.

external_mapping.json gives the category of every entity. The dataset does not say whether an address, phone number or email
address belongs to a person or to a company, and in our policy only a person's own is sensitive. So a row is only used if
its categories do not depend on that: it has none of the three, or it has an ID number or a birth date (PERSONAL_ID in any
case). Also left out: rows with a placeholder instead of a value ("MM/DD/YYYY"), rows with a key in the exact format of a
provider, and rows that state an account number without a FINANCIAL label, since the dataset has no entity for those.
No detector takes part in the choice: a clean row stays in even if a detector raises a false alarm on it.
"""
import hashlib
import json
import random
import re
import shutil
import sys
import urllib.request
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import privacy as PRIV  # noqa: E402
import render as R  # noqa: E402

DATA = HERE.parent
OUT = DATA / "external_pii.csv"
SUMMARY = DATA / "external_summary.json"
REVISION = "7b844d16738527a04264f50214cb426a4cea0897"
URL = "https://huggingface.co/datasets/gretelai/synthetic_pii_finance_multilingual/resolve/{}/data/English_{}-00000-of-00001.parquet"
SHA256 = dict(test="c02b06d3c5b7c375525136d6f74acc52ab8fc07fa863d0aa50734910ec0ef2ad",
              train="2858af81ec59d8528f81059facb099ac33e6b47caf2501da3eac113bccfee9c7")
SEED, N_ROWS, MIN_PER_CATEGORY = 0, 2000, 250
MIN_WORDS, MAX_WORDS = 25, 350                          # as for the Enron emails
MAPPING = json.loads((DATA / "external_mapping.json").read_text(encoding="utf-8"))
CATEGORY = {k: v["category"] for k, v in MAPPING["entities"].items()}
OWNER_UNKNOWN = set(MAPPING["owner_unknown"])
PLACEHOLDER = re.compile(r"([*xX#_])\1{2,}|(?i:MM/|/YY|YYYY|redacted)|^\W*$")

ACCOUNT = re.compile(r"(?i)\b(?:account|acct|a/c)\b[ _-]?(?:number|num|no|id|identification)?\b[\W_]{0,12}(?:is |number )?\d[\d -]{4,}")


def download(part):
    path = DATA / "raw" / f"gretel_English_{part}.parquet"
    if not path.exists():
        tmp = path.with_suffix(".partial")
        with urllib.request.urlopen(URL.format(REVISION, part), timeout=120) as r, open(tmp, "wb") as f:
            shutil.copyfileobj(r, f)
        tmp.rename(path)
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    if sha != SHA256[part]:
        raise SystemExit(f"{path.name} has SHA-256 {sha}, expected {SHA256[part]}")
    return pd.read_parquet(path)


def is_placeholder(label, value):
    """"[Date of Birth]", "****-**-1234" and the like: an entity without a value."""
    return bool(PLACEHOLDER.search(value)) or (label not in ("password", "api_key") and not re.search(r"\d", value)) or \
        bool(re.fullmatch(r"[\[(<{]?[A-Za-z]+(?:[ _-][A-Za-z]+)+[\])>}]?|[\[(<{][A-Za-z]+[\])>}]", value))


def spans_of(text, entities):
    """Mapped entities as gold spans, trimmed; where two overlap, the longer one stays."""
    out = []
    for e in sorted(entities, key=lambda e: (e["start"] - e["end"], e["start"])):
        a, b = e["start"], e["end"]
        a, b = a + len(text[a:b]) - len(text[a:b].lstrip()), b - len(text[a:b]) + len(text[a:b].rstrip())
        if CATEGORY[e["label"]] and a < b and all(b <= s["start"] or a >= s["end"] for s in out):
            out.append(dict(field="body", start=a, end=b, category=CATEGORY[e["label"]]))
    return sorted(out, key=lambda s: s["start"])


def status(text, entities):
    """"sensitive", "clean" or the reason why the row is not used."""
    if not MIN_WORDS <= len(text.split()) <= MAX_WORDS: return "out: length"
    if "\r" in text: return "out: line breaks that a CSV does not keep"
    if PRIV.provider_shaped(text): return "out: key in the format of a provider"
    sure = [e for e in entities if CATEGORY[e["label"]] and e["label"] not in OWNER_UNKNOWN]
    if any(is_placeholder(e["label"], text[e["start"]:e["end"]]) for e in sure): return "out: placeholder instead of a value"
    if all(CATEGORY[e["label"]] != "FINANCIAL" for e in sure) and ACCOUNT.search(text): return "out: account number without a label"
    contact = any(e["label"] in OWNER_UNKNOWN for e in entities)
    if not sure:
        return "out: only contact details, owner unknown" if contact else "clean"
    if contact and all(CATEGORY[e["label"]] != "PERSONAL_ID" for e in sure): return "out: PERSONAL_ID depends on an unknown owner"
    return "sensitive"


def choose(pool, rng):
    """Half sensitive, half clean, both at random. The sensitive half has at least MIN_PER_CATEGORY rows of each category
    (or all there are), because the two rarer ones would otherwise be too few to measure."""
    order = lambda d: d.index[rng.permutation(len(d))]
    sensitive, picked = pool[pool.status == "sensitive"], []
    for c in ("CREDENTIAL", "FINANCIAL", "PERSONAL_ID"):
        has = sensitive.cats.map(lambda s: c in s)
        need = max(0, MIN_PER_CATEGORY - int(has.loc[picked].sum()))
        picked += list(order(sensitive[has & ~sensitive.index.isin(picked)])[:need])
    picked += list(order(sensitive[~sensitive.index.isin(picked)])[:N_ROWS // 2 - len(picked)])
    clean = order(pool[pool.status == "clean"])[:N_ROWS - len(picked)]
    return pool.loc[[*picked, *clean]].sort_index()


def build():
    d = pd.concat([download(p) for p in SHA256], ignore_index=True)
    d = d.drop_duplicates("generated_text").reset_index(drop=True)
    entities = d.pii_spans.map(json.loads)
    pool = pd.DataFrame(dict(text=d.generated_text, type=d.document_type, entities=entities,
                             status=[status(t, e) for t, e in zip(d.generated_text, entities)]))
    pool["cats"] = [{CATEGORY[e["label"]] for e in es} - {None} for es in entities]
    chosen = choose(pool, np.random.default_rng(SEED))
    out = []
    for n, r in enumerate(chosen.itertuples(), 1):
        spans = spans_of(r.text, r.entities)
        cats = sorted({s["category"] for s in spans})
        assert set(cats) == r.cats, r.Index
        primary = max(cats, key=lambda c: (R.V1.LEVELS.index(R.V1.DEFAULT_LEVEL[c]), sum(s["category"] == c for s in spans))) if cats else "NON_SENSITIVE"
        out.append(dict(email_id=f"X_{n:06d}", **R.row(random.Random(f"{SEED}/external/{r.Index}"), subject="", body=r.text, spans=spans,
                                                       group=f"X_{n}", fold=-1, kind="external", source="external_pii", primary=primary)))
    return pd.DataFrame(out)[R.COLUMNS], pool, chosen


def main():
    df, pool, chosen = build()
    df.to_csv(OUT, index=False)
    back = pd.read_csv(OUT, keep_default_na=False, dtype=str)
    if list(back.body) != list(df.body):
        raise SystemExit("the CSV does not give back the same texts")
    summary = dict(rows=len(df), sensitive=int((df.sensitivity_level != "Public").sum()), clean=int((df.sensitivity_level == "Public").sum()),
                   rows_with_category={c: int(df.categories.str.contains(c).sum()) for c in ("CREDENTIAL", "FINANCIAL", "PERSONAL_ID")},
                   categories=df.categories.value_counts().to_dict(),
                   entities=dict(Counter(e["label"] for es in chosen.entities for e in es if CATEGORY[e["label"]]).most_common()),
                   document_types=int(chosen.type.nunique()), documents_read=len(pool), pool=pool.status.value_counts().to_dict())
    SUMMARY.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
