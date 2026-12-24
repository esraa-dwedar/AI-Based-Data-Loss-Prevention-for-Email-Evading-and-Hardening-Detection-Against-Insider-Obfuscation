"""Step 9: data/v2/MANIFEST.json: counts, checksums, sources, licences, seeds and the commit of the build code.

  python data/v2/build/manifest.py        run it after every rebuild, with the build code committed
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ceas  # noqa: E402
import enron  # noqa: E402
import external as X  # noqa: E402
import hand_check as HC  # noqa: E402
import privacy as PRIV  # noqa: E402
import reading_aid as RA  # noqa: E402
import render as R  # noqa: E402

DATA = HERE.parent
ROOT = DATA.parents[1]
OUT = DATA / "MANIFEST.json"
BUILD = ["data/v2/build", "data/v2/scenarios", "data/v2/external_mapping.json", ":!data/v2/build/manifest.py"]
# sheet.xlsx and sheet_reviewer2.xlsx are being filled in by hand, so only the empty sheets (.csv) have a checksum here
OUTPUTS = ["dlp_v2.csv", "external_pii.csv", "external_mapping.json", "external_summary.json", "external_LICENSE.txt",
           "hand_check/sheet.csv", "hand_check/sheet_reviewer2.csv", "hand_check/sample.json", "hand_check/subsample.json"]


def digest(path, kind="sha256"):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, kind).hexdigest()


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def counts(df):
    n = lambda s: {str(k): int(v) for k, v in s.value_counts().sort_index().items()}
    return dict(rows=len(df), clusters=int(df.group_id.nunique()), kind=n(df.kind), source=n(df.source), categories=n(df.categories),
                sensitivity_level=n(df.sensitivity_level), expected_action=n(df.expected_action), fold=n(df.fold))


def sources():
    def file(name, url, **more):
        path = DATA / "raw" / name
        return dict(file=name, url=url, bytes=path.stat().st_size, sha256=digest(path), **more)
    return dict(
        enron=file(enron.URL.rsplit("/", 1)[1], enron.URL,
                   licence="None stated. CMU distributes it 'as a resource for researchers' and asks users to respect the privacy of the people in it."),
        ceas=file("CEAS_08.csv", ceas.URL, md5=ceas.MD5, licence="CC BY 4.0 (Zenodo record 8339691)"),
        external=dict(files=[file(f"gretel_English_{p}.parquet", X.URL.format(X.REVISION, p)) for p in X.SHA256], revision=X.REVISION,
                      licence="Apache 2.0 (copy in external_LICENSE.txt); rows were selected and labels converted by build/external.py"),
        not_used=dict(name="ai4privacy/pii-masking-400k", reason="Its licence allows academic, non-commercial use, but redistribution and derivative "
                      "works need written permission, and this repository is public."))


def main():
    if git("status", "--porcelain", "--", *BUILD):
        raise SystemExit("commit the build code first: the manifest names the commit that built the files")
    df, ext = (pd.read_csv(DATA / f, keep_default_na=False, dtype=str) for f in ("dlp_v2.csv", "external_pii.csv"))
    scenarios = df[df.scenario_id != ""].drop_duplicates("scenario_id")
    fixes = pd.Series([f["action"] for f in PRIV.load().values()]).value_counts()
    drawn, picked = (json.loads((DATA / "hand_check" / f).read_text()) for f in ("sample.json", "subsample.json"))
    chosen = set(picked[str(RA.CHOSEN)])
    disputed = RA.disputed(pd.read_csv(DATA / "hand_check/sheet.csv", keep_default_na=False, dtype=str, encoding="utf-8-sig"), chosen)
    unread = set(drawn["flagged"]) - chosen - disputed
    manifest = dict(
        build_commit=git("log", "-1", "--format=%H", "--", *BUILD),
        seeds=dict(folds_and_sampling=R.SEED, hand_check=HC.SEED, external=X.SEED),
        dlp_v2=dict(counts(df), scenarios=dict(total=len(scenarios), **{k: int(v) for k, v in scenarios.kind.value_counts().sort_index().items()}),
                    sensitive_scenarios={k: int(v) for k, v in scenarios[scenarios.kind == "sensitive"].primary_category.value_counts().sort_index().items()},
                    privacy_fixes=dict(emails_masked=int(fixes["mask"]), emails_replaced=int(fixes["replace"]))),
        external_pii=counts(ext),
        hand_check=dict(status="done" if (df.hand_checked == "True").any() else "in progress", random_rows_read=RA.CHOSEN, disputed_rows_read=len(disputed),
                        flagged=len(drawn["flagged"]), flagged_not_read=len(unread)),
        sha256={f: digest(DATA / f) for f in OUTPUTS},
        sources=sources())
    OUT.write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(OUT, manifest["build_commit"][:7])


if __name__ == "__main__":
    main()
