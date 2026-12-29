# Checking your registry

Run this before you push, from the root of the repository, with your branch checked out:

```bash
python eval/check_registry.py attacks/registry.py      # Belal
python eval/check_registry.py detectors/registry.py    # Esraa
python eval/check_registry.py defences/registry.py     # Esraa
```

It loads your file the way `eval/run_all.py` does and tries every entry on a few emails of `data/v2/dlp_v2.csv`. It changes
nothing and takes less than a minute per file.

- **PASS**: fine. A line below it is only a remark.
- **FAIL**: the full run would crash, or its result could not be used. The line below says what to change.
- **SKIP**: cannot be tried on this machine, for example a pipeline that needs a GPU.

The exit code is 1 if anything failed.

## What it checks

| Registry | Checks |
|---|---|
| all | loads by path; ids are unique, match the entry and are safe as file names; functions take the right arguments; same input, same answer |
| `ATTACKS` | the v1 attacks are all there and unchanged; new ones are called P* or R* and are `post_freeze`; spans lie inside the text; files have the right columns and rows for this dataset; new attacks were committed after the tag `defences-frozen` |
| `ADAPTIVE` | ids A*; stays within the query budget; spans lie inside the text |
| `PIPELINES` | the built-in ones are all there; `analyze()` returns every key; `score() >= threshold` says the same as the level; `build()` leaves the training rows alone |
| `DEFENCES` | the four names are there; only training rows and only attacks with `split="train"` are used; the code is still that of the tag |

The rules are in `eval/contract.md`, sections 3 to 5. If you think a FAIL is wrong, tell Nouran instead of working around it.
