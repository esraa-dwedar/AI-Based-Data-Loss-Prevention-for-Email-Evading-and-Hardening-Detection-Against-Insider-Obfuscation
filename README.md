# AI-Based Data Loss Prevention for Email: Evading and Hardening Detection Against Insider Obfuscation

A university data security project by Esraa Hasan Dwedar, Belal Salah Hassan and Nouran Ahmed Elsheikh,
supervised by Dr. Ahmed Arafa.

**Full report:** [report/DLP report Final.pdf](report/DLP%20report%20Final.pdf)

## Overview

This project is a research prototype of a Data Loss Prevention (DLP) system for email. It examines email subjects
and bodies for sensitive information (credentials, financial details, personal identifiers, confidential business
information), assigns a sensitivity level (Public, Internal, Confidential, Restricted) and recommends a policy
action.

The project answers three questions:

1. How well do rule-based and machine-learning detectors find sensitive data in clean email?
2. How often does obfuscated sensitive email pass as Public?
3. How much do input normalisation and adversarial training reduce that, and at what cost in false alarms?

The system only recommends actions. It does not connect to a real mailbox, and every injected secret is fictional.
The emails that carry the secrets are real (see [Data](#data)).

**Threat model.** The attacker is an insider who rewrites an email so that it passes the DLP while the recipient
can still read the secret. A static attacker rewrites once; an adaptive attacker sees the predicted level and can
try 10, 50 or 200 times. Attachments, images and other exit channels are out of scope. Full text:
[attacks/threat_model.md](attacks/threat_model.md).

## Policy table

| Level | Internal recipient | External recipient |
|---|---|---|
| Public | Allow | Allow |
| Internal | Allow (logged) | Warn |
| Confidential | Warn | Mask |
| Restricted | Mask | Block |

The highest level reported by any detector wins. A sensitive email with more than one category is raised by one
level, and a low-confidence result is never silently allowed: it becomes a warning.

## Project structure

```
.
├── detectors/            Detector registry, decoding step, secret scanner, second NER, LLM classifier
├── defences/             Defence registry (normalisation, adversarial training)
├── attacks/              Threat model, attack families, adaptive attacker, red team, masking leakage
├── eval/                 Runner, cross-validation, statistics, tables, figures, GPU notebooks, tests
├── src/                  Policy table, core detectors, attacks, normaliser and hardening code
├── data/
│   ├── v2/               Current dataset, external test set, hand-check sheets
│   └── processed/, attacked/   First version (v1)
├── results/
│   ├── v2/runs/final/    Metrics and figures of the run used in the report
│   └── final/, tables/   Results of the first version (v1)
├── report/               Final report, policy-table check, masking and post-freeze summaries
├── docs/                 Project proposal
├── notebooks/            First version (v1), phases 2-8
├── gpu_setup/            NVIDIA driver and CUDA setup scripts
└── requirements-frozen.txt
```

### Source modules (`src/`)

| Module | Purpose |
|---|---|
| `policy.py` | DLP policy table: level and recipient give the action |
| `detectors.py` | Regex detector (Luhn, IBAN mod-97, keyword context) and Presidio wrapper |
| `ml_detectors.py` | TF-IDF + logistic regression classifier and RoBERTa span tagger |
| `attacks.py` | The 18 first-version obfuscation attacks |
| `evasion.py` | Evasion indicators and recoverability checks |
| `normalize.py` | Text normaliser (NFKC and confusables, zero-width, leet, spacing, spelled digits) |
| `harden.py` | Adversarial training data and hardened pipeline builders |
| `dlp_data.py`, `dlp_eval.py` | First-version data generator and metrics |

### Evaluation modules (`eval/`)

| Module | Purpose |
|---|---|
| `run_all.py` | Trains per fold and seed, predicts clean and attacked emails, resumes if interrupted |
| `dataset.py` | Loads the data and builds cluster-grouped folds |
| `metrics.py`, `stats.py` | Metrics, two-stage cluster bootstrap, permutation tests with Holm correction |
| `tables.py`, `figures.py` | Report tables R1-R9 and figures |
| `contract.md` | The shared interfaces between data, detectors, defences and attacks |

## Data

| Set | Contents |
|---|---|
| Main (`data/v2/dlp_v2.csv`) | 3,507 emails in 888 clusters and 5 folds; 1,272 sensitive, 2,235 normal |
| External test (`data/v2/external_pii.csv`) | 2,000 synthetic documents by other authors, half sensitive; never used for training or tuning |

The main set holds 1,707 real Enron emails with inserted text (569 scenarios, three emails each), 1,500 Enron
emails and 300 legitimate CEAS 2008 emails without inserted text. It includes hard negatives (public information
on a confidential-sounding topic) and look-alikes (harmless text that resembles a secret).

**Hand check.** One reviewer checked a random 200 emails and found no wrong label; 12 further disputed labels
were changed. Most other emails were not read by a person.

**Privacy.** Private details of real people that we found were replaced with fictional values. Some may remain, so
please do not redistribute the data more widely than needed. Sources and licences:
[data/v2/README.md](data/v2/README.md).

## Detectors

| Detector | Description | Gives spans (masking)? |
|---|---|---|
| Regex | Validated patterns and keyword context | Yes |
| Presidio | Microsoft Presidio (`en_core_web_sm`), financial and personal identifiers only | Yes |
| TF-IDF + LR | One classifier per category on word and character n-grams | No |
| RoBERTa tagger | Transformer that marks sensitive spans | Yes |
| detect-secrets | Off-the-shelf secret scanner, credentials only | Not measured |
| TruffleHog | Off-the-shelf secret scanner, credentials only, without online verification | Not measured |
| GLiNER | Second named-entity model (`gliner_multi_pii-v1`), no business-confidential category | Not measured |
| Decoding + Regex / Presidio | Base64, URL and hex text decoded before detection | Spans refer to the decoded text |

Combined pipelines (for example `Regex + tagger`) take the highest level any member reports. A zero- or few-shot LLM
classifier is implemented and switches on when available (see [detectors/registry.py](detectors/registry.py)); it was
not run.

## Defences

- **Normalisation** cleans each email before detection: invisible characters, look-alike letters, spacing,
  spelled-out symbols and numbers, and simple substitutions in trigger words.
- **Adversarial training** adds attacked copies of training emails. Held-out attacks are never used.

Both are fixed by the git tag `defences-frozen`.

## Attack suite

| Group | Attacks |
|---|---|
| Character | C1 letter spacing, C2 separators, C3 leetspeak, C4 look-alike letters, **C5 zero-width characters**, C6 typos |
| Encoding | E1 Base64, E2 reversed text, E3 numbers as words, **E4 spelled-out characters** |
| Structural | S1 line breaks, S2 secret moved between subject and body, **S3 filler text** |
| Semantic | M1 indirect reference, M2 paraphrase (not scored on v2), **M3 synonyms** |
| Hybrid | **H1 look-alikes + spacing**, H2 split Base64 |
| Later families | **P1 accent overlay**, **P2 invisible interleaving**, **P3 unusual spaces**, **P4 key-value table** |
| Adaptive | A1, label-only attacker with a query budget |

**Bold** attacks are never used in adversarial training. P1-P4 were committed on 24 December 2026, before the
freeze tag (25 December). An attack counts only if the secret can still be recovered.

## Results

All numbers are from `results/v2/runs/final/` (TruffleHog and GLiNER from
[the extra runs](results/v2/runs/EXTRA_BASELINES.md)), out-of-fold on the main set unless stated. 95% intervals are in
brackets; they come from a two-stage cluster bootstrap.

### Clean emails

| Pipeline | Macro-F1 | Detection rate | False-alarm rate |
|---|---|---|---|
| Regex | 0.558 [0.52, 0.59] | 0.540 [0.49, 0.59] | 0.098 [0.08, 0.12] |
| Presidio | 0.201 [0.17, 0.23] | 0.172 [0.14, 0.21] | 0.069 [0.05, 0.09] |
| Regex + Presidio | 0.560 [0.52, 0.59] | 0.545 [0.50, 0.59] | 0.099 [0.08, 0.12] |
| detect-secrets | 0.035 [0.01, 0.06] | 0.019 [0.01, 0.03] | 0.000 [0.000, 0.002] |
| TruffleHog | 0.014 [0.00, 0.03] | 0.007 [0.00, 0.02] | 0.000 |
| GLiNER | 0.457 [0.42, 0.49] | 0.587 [0.54, 0.63] | 0.183 [0.16, 0.21] |
| TF-IDF | 0.760 [0.73, 0.79] | 0.804 [0.77, 0.84] | 0.082 [0.06, 0.10] |
| RoBERTa tagger | 0.860 [0.83, 0.88] | 0.898 [0.87, 0.92] | 0.043 [0.03, 0.06] |
| Regex + tagger | 0.819 [0.79, 0.84] | 0.921 [0.90, 0.94] | 0.137 [0.11, 0.17] |
| Regex + tagger + TF-IDF | 0.779 [0.75, 0.80] | 0.967 [0.95, 0.98] | 0.198 [0.17, 0.23] |

![ROC curves](eval/report_figures/fig_1_roc.png)

### Attacked emails

Share of attacked sensitive emails still detected. Higher is better. "not run" and "n/a" mark settings without a
result.

**Held-out attacks**

| Pipeline | No defence | Normalisation | Adversarial training | Both |
|---|---|---|---|---|
| Regex | 0.221 | 0.425 | n/a | n/a |
| Presidio | 0.097 | 0.144 | n/a | n/a |
| Regex + Presidio | 0.229 | 0.427 | n/a | n/a |
| detect-secrets | 0.004 | 0.013 | n/a | n/a |
| TruffleHog | 0.000 | 0.005 | n/a | n/a |
| GLiNER | 0.340 | 0.546 | n/a | n/a |
| TF-IDF | 0.625 | 0.764 | 0.692 | 0.772 |
| RoBERTa tagger | 0.452 | not run | 0.948 | 0.836 |
| Regex + tagger | 0.476 | not run | 0.958 | 0.853 |
| Regex + tagger + TF-IDF | 0.730 | not run | 0.979 | 0.915 |

**Later families (P1-P4)**

| Pipeline | No defence | Normalisation | Adversarial training | Both |
|---|---|---|---|---|
| Regex | 0.249 | 0.330 | n/a | n/a |
| Presidio | 0.095 | 0.109 | n/a | n/a |
| Regex + Presidio | 0.251 | 0.336 | n/a | n/a |
| detect-secrets | 0.005 | 0.009 | n/a | n/a |
| TruffleHog | 0.002 | 0.003 | n/a | n/a |
| GLiNER | 0.362 | 0.449 | n/a | n/a |
| TF-IDF | 0.587 | 0.698 | 0.729 | 0.737 |
| RoBERTa tagger | 0.371 | not run | 0.897 | 0.812 |
| Regex + tagger | 0.412 | not run | 0.929 | 0.852 |
| Regex + tagger + TF-IDF | 0.672 | not run | 0.974 | 0.930 |

![Attacked detection by attack and pipeline](eval/report_figures/fig_4_attacked_detection.png)

### Adaptive attacker

Share of detected emails that the attacker turned into Public. Lower is better. Not run against the tagger.

| Pipeline | Defence | 10 queries | 50 queries | 200 queries |
|---|---|---|---|---|
| Regex | none | 0.619 [0.56, 0.67] | 0.656 [0.60, 0.71] | 0.672 [0.62, 0.73] |
| Regex | norm | 0.585 [0.53, 0.64] | 0.622 [0.57, 0.68] | 0.638 [0.58, 0.69] |
| Presidio | none | 0.484 [0.38, 0.58] | 0.571 [0.48, 0.67] | 0.616 [0.52, 0.71] |
| Presidio | norm | 0.310 [0.22, 0.41] | 0.403 [0.31, 0.50] | 0.444 [0.35, 0.55] |
| TF-IDF | none | 0.163 [0.13, 0.20] | 0.416 [0.37, 0.46] | 0.561 [0.52, 0.61] |
| TF-IDF | norm | 0.162 [0.13, 0.19] | 0.416 [0.37, 0.46] | 0.560 [0.51, 0.61] |
| TF-IDF | adv | 0.102 [0.08, 0.13] | 0.313 [0.28, 0.35] | 0.458 [0.41, 0.50] |
| TF-IDF | norm+adv | 0.121 [0.09, 0.15] | 0.397 [0.35, 0.44] | 0.578 [0.53, 0.62] |

### External test set

No defence, clean documents.

| Pipeline | Macro-F1 | Detection rate | False-alarm rate |
|---|---|---|---|
| Regex | 0.643 [0.61, 0.67] | 0.721 [0.69, 0.75] | 0.112 [0.09, 0.13] |
| Presidio | 0.322 [0.30, 0.34] | 0.427 [0.40, 0.46] | 0.056 [0.04, 0.07] |
| Regex + Presidio | 0.641 [0.61, 0.67] | 0.756 [0.73, 0.78] | 0.136 [0.11, 0.16] |
| detect-secrets | 0.020 [0.01, 0.03] | 0.009 [0.00, 0.02] | 0.004 [0.00, 0.01] |
| TruffleHog | 0.000 | 0.000 | 0.000 |
| GLiNER | 0.684 [0.66, 0.71] | 0.745 [0.72, 0.77] | 0.078 [0.06, 0.10] |
| TF-IDF | 0.361 [0.33, 0.39] | 0.400 [0.37, 0.43] | 0.088 [0.07, 0.11] |
| RoBERTa tagger | 0.396 [0.37, 0.42] | 0.552 [0.52, 0.58] | 0.019 [0.01, 0.03] |
| Regex + tagger | 0.688 [0.66, 0.71] | 0.815 [0.79, 0.84] | 0.123 [0.10, 0.14] |
| Regex + tagger + TF-IDF | 0.678 [0.65, 0.70] | 0.853 [0.83, 0.87] | 0.189 [0.16, 0.21] |

### Masking

Share of secrets still readable in full after masking (clean sensitive emails).

| Category | Regex | Presidio | TF-IDF |
|---|---|---|---|
| Credential | 57% | 100% | 100% |
| Financial | 52% | 77% | 100% |
| Personal identifier | 32% | 87% | 100% |
| Business confidential | 100% | 100% | 100% |

TF-IDF gives no positions, so it cannot mask. The tagger was not measured, and these figures come from a run
before 12 labels were corrected.

### Policy check

A team member who had not seen the policy table chose an action for 40 emails. It matched the table for 12 (30%),
Cohen's kappa 0.12. The table is therefore a design choice open to dispute, not a validated standard.

## Key findings

- **The RoBERTa tagger is the best single detector on clean email**, but if only 1% of email is sensitive, most of
  its alarms would still be false (precision 0.17).
- **Clean performance does not mean robustness.** Without a defence, the tagger detected only 45% of emails with
  held-out attacks.
- **Adversarial training is the strongest defence for the tagger** (45% to 95%) with no measurable cost on clean
  email. Adding normalisation lowered it to 84%; we do not know why.
- **For TF-IDF, normalisation helps** against static attacks, but not against the adaptive attacker.
- **False alarms depend on the kind of email.** Regex raised an alarm on 46% of normal CEAS emails and 4% of
  normal Enron emails.
- **Results do not transfer fully.** On the external documents, Regex detected more than the trained detectors.

## Reproducing the results

Python 3.13.

```bash
# 1. install
pip install -r requirements-frozen.txt detect-secrets==1.5.0 pyarrow

# 2. test
python -m pytest eval/tests attacks/tests

# 3. rebuild tables and figures from the saved metrics
python eval/tables.py results/v2/runs/final

# 4. rerun the pipelines that do not need a GPU
python eval/run_all.py --data data/v2/dlp_v2.csv --external data/v2/external_pii.csv \
    --no-gpu --out results/v2/runs/<run_id>

# 5. masking leakage of a finished run
python attacks/masking_leakage.py results/v2/runs/<run_id> --data data/v2/dlp_v2.csv
```

The tagger needs a GPU: use `eval/kaggle_gpu_run.ipynb` or `eval/colab_gpu_run.ipynb`. Trained models are not
included.

## Limitations

- A research prototype, not a production email gateway.
- The sensitive text was written by language models; real leaks may differ.
- One hand-check reviewer, and about 6% of emails checked at random.
- The tagger was trained with one seed, and training on a GPU is not exactly repeatable.
- The adaptive attacker was not run against the tagger; paraphrase attacks are not scored.
- The LLM classifier and the LLM red team were not run. TruffleHog and GLiNER were not run against the adaptive attacker.

