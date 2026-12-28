# Columns of the metric tables

Written by `eval/metrics.py` from `predictions/`, `labels.csv` and `config.json` only. Definitions: `eval/contract.md`, sections 7 and 8.

**In every table**

| Column | Meaning |
|---|---|
| `dataset`, `pipeline`, `defence` | The model and the emails it was tested on. Main-set results are out-of-fold: no model saw the email's cluster. |
| `<metric>` | Computed per seed on all folds together, then averaged over the seeds. |
| `<metric>_low`, `<metric>_high` | 95% interval: two-stage cluster bootstrap, the same resamples for every model. |
| `<metric>_seed_sd`, `<metric>_fold_sd` | SD over the seeds, and over the folds. 0 over seeds for pipelines that do not depend on the seed. |
| `wilson_low`, `wilson_high` | Wilson 95% interval of the rate. It ignores the clusters; use it for small cells and rates of exactly 0 or 1, where the bootstrap interval has no width. |
| `n_sensitive`, `n_normal`, `n_clusters`, `n_seeds` | Emails, clusters and seeds behind the row. |

**`clean_cv.csv`** (main set) and **`external.csv`** (external set, every row its own cluster)

| Column | Meaning |
|---|---|
| `tpr` | Detection rate: sensitive emails with a predicted level above Public. |
| `fpr` | False-alarm rate: normal emails with an action other than Allow. |
| `fpr_level` | The same with a predicted level above Public. Curves and matched-FPR results use this one. |
| `macro_f1` | Mean F1 of the categories that occur in the data. |
| `macro_f1_mapped` | The same over the categories the pipeline can report at all. |
| `precision_at_1pct`, `_5pct`, `_10pct` | Share of alarms that are real if 1%, 5% or 10% of all email is sensitive. |
| `false_alarms_per_1000` | False alarms per 1,000 normal emails. |
| `action_accuracy` | Emails with exactly the expected action. |
| `auroc` | Area under the ROC curve of the score. |
| `tpr_at_fpr_1pct`, `_5pct` | Best detection rate of any threshold with a level-based false-alarm rate of at most 1% or 5%. The threshold is chosen on the same out-of-fold emails. 0 if the detector's score has too few steps for such a threshold. |

**`false_alarms_by_source.csv`**: `kind`, `source`: kind and origin of the normal emails. `n`, `n_false_alarms`: emails and mean false alarms. `fpr`, `fpr_level`: as above.

**`attacks.csv`** (per family) and **`attacks_by_id.csv`** (per attack)

| Column | Meaning |
|---|---|
| `family`, `attack_split`, `human_decodable`, `attacks` | The group. Attacks that a person cannot read have rows of their own. |
| `n_attacked`, `n_parents` | Attacked emails that were scored, and the sensitive emails they come from. |
| `n_detected`, `n_clean_detected` | Mean over the seeds: attacked emails detected, and attacked emails whose clean version is detected. |
| `attacked_detection_rate` | **Primary metric**: attacked emails that are detected. Equals `caught_and_clean_caught` + `gained_rate`. |
| `caught_and_clean_caught` | Detected, and the clean version is too: `clean_detection_rate` x (1 - `conditional_evasion`). |
| `gained_rate` | Detected although the clean version is missed. |
| `clean_detection_rate` | Attacked emails whose clean version is detected. |
| `conditional_evasion` | Of those, the share that becomes Public. The metric of v1. |
| `downgrade`, `weaker_action` | Of those, the share that gets a lower level or a weaker action. |

**`adaptive.csv`**

| Column | Meaning |
|---|---|
| `budget` | Queries the attacker may make per email. |
| `n_attacked` | Sensitive emails that are detected before the attack; the others need no attack. |
| `success` | Share of them that the attacker turned Public within the budget, with the secret still readable. |
| `detection_after_attack` | Share of all sensitive emails that is still detected. |
| `mean_queries`, `median_queries` | Queries used, over the emails with a recorded outcome. |
| `n_secret_lost` | Attacked emails without a recorded outcome because the secret could no longer be read. They count as failed attacks. |

**`hardening_cost.csv`** (trained pipelines), **`hardening_cost_untrained.csv`** and **`pairwise_pipelines.csv`** (no defence)

| Column | Meaning |
|---|---|
| `minus` | What is subtracted: the other defence, or the other pipeline. |
| `metric` | A clean metric, or the attacked detection rate over the human-decodable attacks of one split. |
| `first`, `second`, `difference` | The two values, and first minus second. |
| `ci_low`, `ci_high` | Paired bootstrap 95% interval of the difference. |
| `p`, `p_holm` | Two-sided permutation test that swaps whole clusters, and Holm's correction over all rows of the table. |
| `significant` | `p_holm` < 0.05. |

**`repeat_training.csv`**: models trained a second time with the same seed, compared email by email (`n` emails of one fold).
`first` and `repeat` are the detection rates (the false-alarm rate for `clean_normal`), `agree` the share of emails with the same outcome.

**`clean_by_seed.csv`**: the clean metrics of every seed, without intervals. **`score_agreement.csv`**: how often score >= threshold says the same as a level above Public.
