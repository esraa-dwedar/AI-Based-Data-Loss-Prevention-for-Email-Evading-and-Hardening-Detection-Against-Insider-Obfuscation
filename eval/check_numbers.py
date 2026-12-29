"""Checks that every number in the report sections comes from a generated table.

  python eval/check_numbers.py [--sections DIR] [--tables DIR]

Two checks of every section:
  1. a number typed into a template must be in TYPED below, which gives the reason for each;
  2. every other number of the filled section must occur in a CSV of report_tables/ or in fixed_values.csv.
Lists what does not match, and the placeholders that are still open. Exit code 1 if a number does not match.
"""
import argparse
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sections import COMMENT, OUT, PLACEHOLDER, SOURCES  # noqa: E402

NUMBER = re.compile(r"(?<![\w.])[+−-]?\d[\d,]*(?:\.\d+)?(?![\w]|\.\d)")
CODE = re.compile(r"`[^`]*`|\[TO FILL: [^\]]*\]")
TYPED = {"95": "level of the intervals", "0.05": "significance level", "1": "false-alarm rate, prevalence, or a rate of 1", "5": "false-alarm rate, prevalence, or the number of a "
         "review point or figure", "10": "prevalence, or query budget", "50": "query budget", "200": "query budget", "0": "a rate of 0", "2015": "Enron corpus version",
         "2008": "year of the CEAS corpus", "4.0": "licence version", "2.0": "licence version", "2000": "years of the Enron emails", "2002": "years of the Enron emails",
         "3": "figure", "4": "figure", "6": "review point", "7": "review point"}


def numbers(text):
    """Numbers as written, without sign and thousands separator."""
    return [m.group(0).lstrip("+−-").rstrip(",").replace(",", "") for m in NUMBER.finditer(CODE.sub(" ", text))]


def generated(folders):
    out = set()
    for folder in folders:
        for f in Path(folder).glob("*.csv"):
            for row in pd.read_csv(f, dtype=str, keep_default_na=False).itertuples(index=False):
                for value in row:
                    out.update(numbers(value))
    return out


def check(sections=OUT, tables=HERE / "report_tables", sources=SOURCES, say=print):
    known, bad = generated([sections, tables]), {}
    for source in sorted(Path(sources).glob("*.md")):
        template = PLACEHOLDER.sub(" ", COMMENT.sub("", source.read_text(encoding="utf-8")))
        typed = sorted(set(numbers(template)) - set(TYPED))
        filled = (Path(sections) / source.name).read_text(encoding="utf-8")
        unknown = sorted(set(numbers(filled)) - known - set(TYPED))
        open_ = sorted(set(re.findall(r"\[TO FILL: ([^\]]*)\]", filled)))
        say(f"{source.name}: {len(numbers(filled))} numbers, {len(set(typed) | set(unknown))} not from a generated table, {len(open_)} placeholders open")
        for x in typed:
            say(f"  typed by hand: {x}")
        for x in unknown:
            say(f"  in no table: {x}")
        if typed or unknown:
            bad[source.name] = sorted(set(typed) | set(unknown))
    return bad


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Check the numbers in the report sections.")
    parser.add_argument("--sections", default=OUT)
    parser.add_argument("--tables", default=HERE / "report_tables")
    a = parser.parse_args()
    sys.exit(1 if check(a.sections, a.tables) else 0)
