# Extra baselines: TruffleHog and GLiNER

Run on Kaggle on 30 December 2026 at commit `49bf20c`, with the same data, folds and attacks (held-out and later
families) as `final/`. Defences: none and normalisation. No adaptive attacker. Per-email predictions are not kept
in the repository.

Two changes were made for speed, in the notebook only:

- TruffleHog scanned all 22,034 distinct texts in one pass instead of one process per email. Ten texts scanned one
  by one gave the same findings.
- GLiNER (`urchade/gliner_multi_pii-v1`, threshold 0.5, not tuned) ran on the GPU and reused its answer for a
  repeated text. This edited `detectors/second_ner.py` in the notebook's copy, so `config.json` shows the tree as
  modified.
