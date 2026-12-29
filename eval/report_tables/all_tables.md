# Tables

Run final, commit d97482734e, data dc0f9ce2cf. Written by eval/tables.py; do not edit by hand.

## R1

| Pipeline | Macro-F1 | Macro-F1, own categories | Detection rate | False-alarm rate | AUROC | Detection at 1% FPR | Detection at 5% FPR | Precision at 1% prevalence |
|---|---|---|---|---|---|---|---|---|
| Regex | 0.558 [0.52, 0.59] | 0.558 [0.52, 0.59] | 0.540 [0.49, 0.59] | 0.098 [0.08, 0.12] | 0.721 [0.70, 0.75] | none‡ | none‡ | 0.053 [0.04, 0.07] |
| Decoding + Regex | 0.558 [0.52, 0.59] | 0.558 [0.52, 0.59] | 0.540 [0.49, 0.59] | 0.098 [0.08, 0.12] | 0.721 [0.70, 0.75] | none‡ | none‡ | 0.053 [0.04, 0.07] |
| Presidio | 0.201 [0.17, 0.23] | 0.402 [0.35, 0.46] | 0.172 [0.14, 0.21] | 0.069 [0.05, 0.09] | 0.606 [0.58, 0.63] | none‡ | none‡ | 0.024 [0.02, 0.03] |
| Decoding + Presidio | 0.201 [0.17, 0.23] | 0.402 [0.35, 0.46] | 0.172 [0.14, 0.21] | 0.069 [0.05, 0.09] | 0.606 [0.58, 0.63] | none‡ | none‡ | 0.024 [0.02, 0.03] |
| Regex + Presidio | 0.560 [0.52, 0.59] | 0.560 [0.52, 0.59] | 0.545 [0.50, 0.59] | 0.099 [0.08, 0.12] | 0.730 [0.70, 0.76] | none‡ | none‡ | 0.053 [0.04, 0.07] |
| detect-secrets | 0.035 [0.01, 0.06] | 0.138 [0.06, 0.23] | 0.019 [0.01, 0.03] | **0.000 [0.000, 0.002]†** | 0.509 [0.50, 0.52] | 0.019 [0.01, 0.03] | 0.019 [0.01, 0.03] | **1.000 [1.00, 1.00]** |
| TF-IDF | 0.760 [0.73, 0.79] | 0.760 [0.73, 0.79] | 0.804 [0.77, 0.84] | 0.082 [0.06, 0.10] | 0.950 [0.94, 0.96] | 0.482 [0.42, 0.60] | 0.726 [0.66, 0.78] | 0.090 [0.07, 0.11] |
| RoBERTa tagger | 0.860 [0.83, 0.88] | 0.860 [0.83, 0.88] | 0.898 [0.87, 0.92] | 0.043 [0.03, 0.06] | 0.942 [0.93, 0.96] | 0.675 [0.48, 0.79] | **0.902 [0.86, 0.93]** | 0.174 [0.13, 0.23] |
| Regex + tagger | 0.819 [0.79, 0.84] | 0.819 [0.79, 0.84] | 0.921 [0.90, 0.94] | 0.137 [0.11, 0.17] | 0.889 [0.87, 0.91] | none‡ | none‡ | 0.063 [0.05, 0.08] |
| Regex + tagger + TF-IDF | 0.779 [0.75, 0.80] | 0.779 [0.75, 0.80] | **0.967 [0.95, 0.98]** | 0.198 [0.17, 0.23] | 0.915 [0.90, 0.93] | none‡ | none‡ | 0.047 [0.04, 0.05] |

R1. Clean emails without a defence. Brackets: 95% interval; resampled unit: cluster (scenario, mailbox or sender domain), 888 clusters.

Own categories: only those that the pipeline can report.

The false-alarm rate counts actions other than Allow; detection at a fixed false-alarm rate (FPR) counts levels above Public.

† The rate is exactly 0 or 1, so the bootstrap interval has no width; Wilson's interval is shown.

‡ The score has too few steps: every threshold that detects anything gives more false alarms than this.

Bold: best of its column, with an interval that does not overlap that of the second best.

RoBERTa tagger, Regex + tagger, Regex + tagger + TF-IDF: one training seed, so the interval does not cover the variation between training runs.

## R1b

| Pipeline | Defence | Macro-F1 | Macro-F1, own categories | Detection rate | False-alarm rate | AUROC | Detection at 1% FPR | Detection at 5% FPR | Precision at 1% prevalence |
|---|---|---|---|---|---|---|---|---|---|
| Regex | norm | 0.558 [0.52, 0.59] | 0.558 [0.52, 0.59] | 0.540 [0.49, 0.59] | 0.097 [0.08, 0.12] | 0.722 [0.70, 0.75] | none‡ | none‡ | 0.053 [0.04, 0.07] |
| Decoding + Regex | norm | 0.558 [0.52, 0.59] | 0.558 [0.52, 0.59] | 0.540 [0.49, 0.59] | 0.097 [0.08, 0.12] | 0.722 [0.70, 0.75] | none‡ | none‡ | 0.053 [0.04, 0.07] |
| Presidio | norm | 0.199 [0.17, 0.23] | 0.398 [0.34, 0.45] | 0.170 [0.14, 0.21] | 0.069 [0.05, 0.09] | 0.605 [0.58, 0.63] | none‡ | none‡ | 0.024 [0.02, 0.03] |
| Decoding + Presidio | norm | 0.199 [0.17, 0.23] | 0.398 [0.34, 0.45] | 0.170 [0.14, 0.21] | 0.069 [0.05, 0.09] | 0.605 [0.58, 0.63] | none‡ | none‡ | 0.024 [0.02, 0.03] |
| Regex + Presidio | norm | 0.558 [0.52, 0.59] | 0.558 [0.52, 0.59] | 0.542 [0.50, 0.59] | 0.099 [0.08, 0.12] | 0.729 [0.70, 0.76] | none‡ | none‡ | 0.053 [0.04, 0.07] |
| detect-secrets | norm | 0.035 [0.01, 0.06] | 0.138 [0.06, 0.23] | 0.019 [0.01, 0.03] | **0.000 [0.000, 0.002]†** | 0.509 [0.50, 0.52] | 0.019 [0.01, 0.03] | 0.019 [0.01, 0.03] | **1.000 [1.00, 1.00]** |
| TF-IDF | norm | 0.757 [0.73, 0.78] | 0.757 [0.73, 0.78] | 0.803 [0.77, 0.83] | 0.082 [0.06, 0.10] | 0.949 [0.94, 0.96] | 0.469 [0.40, 0.59] | 0.721 [0.66, 0.78] | 0.090 [0.07, 0.11] |
| TF-IDF | adv | 0.718 [0.69, 0.74] | 0.718 [0.69, 0.74] | 0.814 [0.78, 0.85] | 0.102 [0.08, 0.12] | 0.939 [0.93, 0.95] | 0.488 [0.40, 0.59] | 0.693 [0.64, 0.74] | 0.075 [0.06, 0.09] |
| TF-IDF | norm+adv | 0.736 [0.71, 0.76] | 0.736 [0.71, 0.76] | 0.811 [0.78, 0.84] | 0.095 [0.08, 0.12] | 0.943 [0.93, 0.95] | 0.491 [0.40, 0.58] | 0.697 [0.64, 0.76] | 0.079 [0.07, 0.10] |
| RoBERTa tagger | adv | 0.875 [0.85, 0.90] | 0.875 [0.85, 0.90] | 0.899 [0.87, 0.93] | 0.037 [0.02, 0.05] | 0.943 [0.93, 0.96] | 0.742 [0.58, 0.82] | 0.899 [0.87, 0.93] | 0.197 [0.15, 0.27] |
| RoBERTa tagger | norm+adv | 0.862 [0.84, 0.89] | 0.862 [0.84, 0.89] | 0.874 [0.84, 0.90] | 0.027 [0.02, 0.04] | 0.930 [0.91, 0.95] | 0.660 [0.48, 0.79] | 0.874 [0.84, 0.90] | 0.244 [0.18, 0.34] |
| Regex + tagger | adv | 0.836 [0.81, 0.86] | 0.836 [0.81, 0.86] | 0.923 [0.90, 0.95] | 0.133 [0.11, 0.16] | 0.890 [0.87, 0.91] | none‡ | none‡ | 0.066 [0.05, 0.08] |
| Regex + tagger | norm+adv | 0.825 [0.80, 0.85] | 0.825 [0.80, 0.85] | 0.904 [0.88, 0.93] | 0.123 [0.10, 0.15] | 0.881 [0.86, 0.90] | none‡ | none‡ | 0.069 [0.06, 0.08] |
| Regex + tagger + TF-IDF | adv | 0.759 [0.73, 0.78] | 0.759 [0.73, 0.78] | 0.966 [0.95, 0.98] | 0.214 [0.18, 0.25] | 0.915 [0.90, 0.93] | none‡ | none‡ | 0.044 [0.04, 0.05] |
| Regex + tagger + TF-IDF | norm+adv | 0.772 [0.75, 0.79] | 0.772 [0.75, 0.79] | 0.961 [0.94, 0.98] | 0.200 [0.17, 0.23] | 0.914 [0.90, 0.93] | none‡ | none‡ | 0.046 [0.04, 0.05] |

R1b. Clean emails with a defence. Brackets: 95% interval; resampled unit: cluster (scenario, mailbox or sender domain), 888 clusters.

Own categories: only those that the pipeline can report.

The false-alarm rate counts actions other than Allow; detection at a fixed false-alarm rate (FPR) counts levels above Public.

† The rate is exactly 0 or 1, so the bootstrap interval has no width; Wilson's interval is shown.

‡ The score has too few steps: every threshold that detects anything gives more false alarms than this.

Bold: best of its column, with an interval that does not overlap that of the second best.

RoBERTa tagger, Regex + tagger, Regex + tagger + TF-IDF: one training seed, so the interval does not cover the variation between training runs.

Not run for lack of GPU time: the three pipelines with the tagger with `norm` alone.

## R1c

| Difference | Detection rate | p, detection rate | False-alarm rate | p, false-alarm rate | Macro-F1 | p, macro-F1 | Precision at 1% prevalence | p, precision at 1% prevalence | Attacked detection, held out | p, attacked detection, held out | Attacked detection, post_freeze | p, attacked detection, post_freeze |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Decoding + Regex − Regex | +0.000 [+0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 |
| Presidio − Regex | −0.368 [−0.41, −0.32]* | 0.027 | −0.028 [−0.04, −0.02]* | 0.027 | −0.357 [−0.39, −0.32]* | 0.027 | −0.029 [−0.04, −0.02]* | 0.027 | −0.124 [−0.15, −0.10]* | 0.027 | −0.154 [−0.18, −0.13]* | 0.027 |
| Presidio − Decoding + Regex | −0.368 [−0.41, −0.32]* | 0.027 | −0.028 [−0.04, −0.02]* | 0.027 | −0.357 [−0.39, −0.32]* | 0.027 | −0.029 [−0.04, −0.02]* | 0.027 | −0.124 [−0.15, −0.10]* | 0.027 | −0.154 [−0.18, −0.13]* | 0.027 |
| Decoding + Presidio − Regex | −0.368 [−0.41, −0.32]* | 0.027 | −0.028 [−0.04, −0.02]* | 0.027 | −0.357 [−0.39, −0.32]* | 0.027 | −0.029 [−0.04, −0.02]* | 0.027 | −0.124 [−0.15, −0.10]* | 0.027 | −0.154 [−0.18, −0.13]* | 0.027 |
| Decoding + Presidio − Decoding + Regex | −0.368 [−0.41, −0.32]* | 0.027 | −0.028 [−0.04, −0.02]* | 0.027 | −0.357 [−0.39, −0.32]* | 0.027 | −0.029 [−0.04, −0.02]* | 0.027 | −0.124 [−0.15, −0.10]* | 0.027 | −0.154 [−0.18, −0.13]* | 0.027 |
| Decoding + Presidio − Presidio | +0.000 [+0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 |
| Regex + Presidio − Regex | +0.005 [+0.00, +0.01] | 1.000 | +0.001 [+0.000, +0.003] | 1.000 | +0.002 [−0.00, +0.01] | 1.000 | −0.000 [−0.00, +0.00] | 1.000 | +0.008 [+0.00, +0.01]* | 0.027 | +0.002 [+0.000, +0.005] | 1.000 |
| Regex + Presidio − Decoding + Regex | +0.005 [+0.00, +0.01] | 1.000 | +0.001 [−0.00, +0.00] | 1.000 | +0.002 [−0.00, +0.01] | 1.000 | −0.000 [−0.00, +0.00] | 1.000 | +0.008 [+0.00, +0.01]* | 0.027 | +0.002 [−0.00, +0.00] | 1.000 |
| Regex + Presidio − Presidio | +0.373 [+0.33, +0.42]* | 0.027 | +0.030 [+0.02, +0.04]* | 0.027 | +0.359 [+0.32, +0.40]* | 0.027 | +0.028 [+0.02, +0.04]* | 0.027 | +0.132 [+0.11, +0.16]* | 0.027 | +0.156 [+0.13, +0.18]* | 0.027 |
| Regex + Presidio − Decoding + Presidio | +0.373 [+0.33, +0.42]* | 0.027 | +0.030 [+0.02, +0.04]* | 0.027 | +0.359 [+0.32, +0.40]* | 0.027 | +0.028 [+0.02, +0.04]* | 0.027 | +0.132 [+0.11, +0.16]* | 0.027 | +0.156 [+0.13, +0.18]* | 0.027 |
| detect-secrets − Regex | −0.521 [−0.57, −0.47]* | 0.027 | −0.098 [−0.12, −0.08]* | 0.027 | −0.523 [−0.57, −0.48]* | 0.027 | +0.947 [+0.93, +0.96]* | 0.027 | −0.217 [−0.24, −0.19]* | 0.027 | −0.243 [−0.27, −0.22]* | 0.027 |
| detect-secrets − Decoding + Regex | −0.521 [−0.57, −0.47]* | 0.027 | −0.098 [−0.12, −0.08]* | 0.027 | −0.523 [−0.57, −0.48]* | 0.027 | +0.947 [+0.93, +0.96]* | 0.027 | −0.217 [−0.24, −0.19]* | 0.027 | −0.243 [−0.27, −0.22]* | 0.027 |
| detect-secrets − Presidio | −0.153 [−0.19, −0.12]* | 0.027 | −0.069 [−0.09, −0.05]* | 0.027 | −0.167 [−0.20, −0.13]* | 0.027 | +0.976 [+0.97, +0.98]* | 0.027 | −0.093 [−0.12, −0.07]* | 0.027 | −0.089 [−0.11, −0.07]* | 0.027 |
| detect-secrets − Decoding + Presidio | −0.153 [−0.19, −0.12]* | 0.027 | −0.069 [−0.09, −0.05]* | 0.027 | −0.167 [−0.20, −0.13]* | 0.027 | +0.976 [+0.97, +0.98]* | 0.027 | −0.093 [−0.12, −0.07]* | 0.027 | −0.089 [−0.11, −0.07]* | 0.027 |
| detect-secrets − Regex + Presidio | −0.526 [−0.57, −0.48]* | 0.027 | −0.099 [−0.12, −0.08]* | 0.027 | −0.525 [−0.57, −0.48]* | 0.027 | +0.947 [+0.93, +0.96]* | 0.027 | −0.225 [−0.25, −0.20]* | 0.027 | −0.245 [−0.27, −0.22]* | 0.027 |
| TF-IDF − Regex | +0.264 [+0.21, +0.31]* | 0.027 | −0.015 [−0.04, +0.01] | 1.000 | +0.203 [+0.16, +0.24]* | 0.027 | +0.037 [+0.02, +0.06]* | 0.027 | +0.404 [+0.37, +0.44]* | 0.027 | +0.338 [+0.30, +0.37]* | 0.027 |
| TF-IDF − Decoding + Regex | +0.264 [+0.21, +0.31]* | 0.027 | −0.015 [−0.04, +0.01] | 1.000 | +0.203 [+0.16, +0.24]* | 0.027 | +0.037 [+0.02, +0.06]* | 0.027 | +0.404 [+0.37, +0.44]* | 0.027 | +0.338 [+0.30, +0.37]* | 0.027 |
| TF-IDF − Presidio | +0.632 [+0.59, +0.67]* | 0.027 | +0.013 [−0.01, +0.04] | 1.000 | +0.559 [+0.52, +0.60]* | 0.027 | +0.065 [+0.05, +0.09]* | 0.027 | +0.527 [+0.49, +0.56]* | 0.027 | +0.492 [+0.46, +0.53]* | 0.027 |
| TF-IDF − Decoding + Presidio | +0.632 [+0.59, +0.67]* | 0.027 | +0.013 [−0.01, +0.04] | 1.000 | +0.559 [+0.52, +0.60]* | 0.027 | +0.065 [+0.05, +0.09]* | 0.027 | +0.527 [+0.49, +0.56]* | 0.027 | +0.492 [+0.46, +0.53]* | 0.027 |
| TF-IDF − Regex + Presidio | +0.259 [+0.21, +0.31]* | 0.027 | −0.017 [−0.04, +0.01] | 1.000 | +0.201 [+0.16, +0.24]* | 0.027 | +0.037 [+0.02, +0.06]* | 0.027 | +0.395 [+0.36, +0.43]* | 0.027 | +0.336 [+0.30, +0.37]* | 0.027 |
| TF-IDF − detect-secrets | +0.785 [+0.75, +0.82]* | 0.027 | +0.082 [+0.06, +0.10]* | 0.027 | +0.726 [+0.69, +0.76]* | 0.027 | −0.910 [−0.93, −0.89]* | 0.027 | +0.620 [+0.59, +0.65]* | 0.027 | +0.582 [+0.55, +0.61]* | 0.027 |
| RoBERTa tagger − Regex | +0.358 [+0.31, +0.41]* | 0.027 | −0.055 [−0.08, −0.03]* | 0.027 | +0.302 [+0.26, +0.34]* | 0.027 | +0.121 [+0.08, +0.18]* | 0.027 | +0.231 [+0.20, +0.26]* | 0.027 | +0.122 [+0.09, +0.15]* | 0.027 |
| RoBERTa tagger − Decoding + Regex | +0.358 [+0.31, +0.41]* | 0.027 | −0.055 [−0.08, −0.03]* | 0.027 | +0.302 [+0.26, +0.34]* | 0.027 | +0.121 [+0.08, +0.18]* | 0.027 | +0.231 [+0.20, +0.26]* | 0.027 | +0.122 [+0.09, +0.15]* | 0.027 |
| RoBERTa tagger − Presidio | +0.726 [+0.68, +0.77]* | 0.027 | −0.026 [−0.05, −0.01] | 0.492 | +0.659 [+0.62, +0.69]* | 0.027 | +0.150 [+0.11, +0.21]* | 0.027 | +0.354 [+0.32, +0.38]* | 0.027 | +0.276 [+0.25, +0.30]* | 0.027 |
| RoBERTa tagger − Decoding + Presidio | +0.726 [+0.68, +0.77]* | 0.027 | −0.026 [−0.05, −0.01] | 0.492 | +0.659 [+0.62, +0.69]* | 0.027 | +0.150 [+0.11, +0.21]* | 0.027 | +0.354 [+0.32, +0.38]* | 0.027 | +0.276 [+0.25, +0.30]* | 0.027 |
| RoBERTa tagger − Regex + Presidio | +0.353 [+0.31, +0.40]* | 0.027 | −0.056 [−0.08, −0.03]* | 0.027 | +0.300 [+0.26, +0.34]* | 0.027 | +0.122 [+0.08, +0.18]* | 0.027 | +0.222 [+0.19, +0.25]* | 0.027 | +0.120 [+0.09, +0.15]* | 0.027 |
| RoBERTa tagger − detect-secrets | +0.879 [+0.85, +0.91]* | 0.027 | +0.043 [+0.03, +0.06]* | 0.027 | +0.825 [+0.79, +0.86]* | 0.027 | −0.826 [−0.87, −0.77]* | 0.027 | +0.447 [+0.42, +0.47]* | 0.027 | +0.365 [+0.34, +0.39]* | 0.027 |
| RoBERTa tagger − TF-IDF | +0.094 [+0.06, +0.13]* | 0.027 | −0.039 [−0.06, −0.02]* | 0.027 | +0.099 [+0.07, +0.13]* | 0.027 | +0.085 [+0.05, +0.14]* | 0.027 | −0.173 [−0.21, −0.14]* | 0.027 | −0.216 [−0.25, −0.18]* | 0.027 |
| Regex + tagger − Regex | +0.381 [+0.34, +0.42]* | 0.027 | +0.040 [+0.03, +0.06]* | 0.027 | +0.261 [+0.23, +0.30]* | 0.027 | +0.010 [+0.00, +0.02] | 0.273 | +0.255 [+0.23, +0.28]* | 0.027 | +0.163 [+0.14, +0.19]* | 0.027 |
| Regex + tagger − Decoding + Regex | +0.381 [+0.34, +0.42]* | 0.027 | +0.040 [+0.03, +0.06]* | 0.027 | +0.261 [+0.23, +0.30]* | 0.027 | +0.010 [+0.00, +0.02] | 0.273 | +0.255 [+0.23, +0.28]* | 0.027 | +0.163 [+0.14, +0.19]* | 0.027 |
| Regex + tagger − Presidio | +0.748 [+0.71, +0.79]* | 0.027 | +0.068 [+0.05, +0.09]* | 0.027 | +0.618 [+0.58, +0.65]* | 0.027 | +0.039 [+0.03, +0.05]* | 0.027 | +0.379 [+0.35, +0.41]* | 0.027 | +0.318 [+0.29, +0.34]* | 0.027 |
| Regex + tagger − Decoding + Presidio | +0.748 [+0.71, +0.79]* | 0.027 | +0.068 [+0.05, +0.09]* | 0.027 | +0.618 [+0.58, +0.65]* | 0.027 | +0.039 [+0.03, +0.05]* | 0.027 | +0.379 [+0.35, +0.41]* | 0.027 | +0.318 [+0.29, +0.34]* | 0.027 |
| Regex + tagger − Regex + Presidio | +0.376 [+0.33, +0.42]* | 0.027 | +0.038 [+0.02, +0.05]* | 0.027 | +0.259 [+0.22, +0.30]* | 0.027 | +0.011 [+0.00, +0.02] | 0.223 | +0.247 [+0.22, +0.28]* | 0.027 | +0.162 [+0.14, +0.18]* | 0.027 |
| Regex + tagger − detect-secrets | +0.902 [+0.87, +0.93]* | 0.027 | +0.137 [+0.11, +0.17]* | 0.027 | +0.785 [+0.75, +0.82]* | 0.027 | −0.937 [−0.95, −0.92]* | 0.027 | +0.472 [+0.45, +0.50]* | 0.027 | +0.407 [+0.38, +0.43]* | 0.027 |
| Regex + tagger − TF-IDF | +0.116 [+0.08, +0.15]* | 0.027 | +0.055 [+0.03, +0.08]* | 0.027 | +0.059 [+0.03, +0.09]* | 0.027 | −0.026 [−0.05, −0.01]* | 0.037 | −0.148 [−0.18, −0.11]* | 0.027 | −0.175 [−0.21, −0.14]* | 0.027 |
| Regex + tagger − RoBERTa tagger | +0.023 [+0.01, +0.04]* | 0.027 | +0.094 [+0.08, +0.12]* | 0.027 | −0.041 [−0.05, −0.03]* | 0.027 | −0.111 [−0.16, −0.08]* | 0.027 | +0.025 [+0.01, +0.04]* | 0.027 | +0.042 [+0.03, +0.05]* | 0.027 |
| Regex + tagger + TF-IDF − Regex | +0.427 [+0.38, +0.47]* | 0.027 | +0.101 [+0.08, +0.12]* | 0.027 | +0.221 [+0.18, +0.26]* | 0.027 | −0.006 [−0.02, +0.00] | 1.000 | +0.509 [+0.48, +0.54]* | 0.027 | +0.424 [+0.39, +0.45]* | 0.027 |
| Regex + tagger + TF-IDF − Decoding + Regex | +0.427 [+0.38, +0.47]* | 0.027 | +0.101 [+0.08, +0.12]* | 0.027 | +0.221 [+0.18, +0.26]* | 0.027 | −0.006 [−0.02, +0.00] | 1.000 | +0.509 [+0.48, +0.54]* | 0.027 | +0.424 [+0.39, +0.45]* | 0.027 |
| Regex + tagger + TF-IDF − Presidio | +0.795 [+0.76, +0.83]* | 0.027 | +0.129 [+0.11, +0.15]* | 0.027 | +0.578 [+0.54, +0.61]* | 0.027 | +0.023 [+0.01, +0.03]* | 0.027 | +0.633 [+0.60, +0.66]* | 0.027 | +0.578 [+0.55, +0.61]* | 0.027 |
| Regex + tagger + TF-IDF − Decoding + Presidio | +0.795 [+0.76, +0.83]* | 0.027 | +0.129 [+0.11, +0.15]* | 0.027 | +0.578 [+0.54, +0.61]* | 0.027 | +0.023 [+0.01, +0.03]* | 0.027 | +0.633 [+0.60, +0.66]* | 0.027 | +0.578 [+0.55, +0.61]* | 0.027 |
| Regex + tagger + TF-IDF − Regex + Presidio | +0.422 [+0.38, +0.47]* | 0.027 | +0.099 [+0.08, +0.12]* | 0.027 | +0.219 [+0.18, +0.26]* | 0.027 | −0.006 [−0.02, +0.00] | 1.000 | +0.501 [+0.47, +0.53]* | 0.027 | +0.422 [+0.39, +0.45]* | 0.027 |
| Regex + tagger + TF-IDF − detect-secrets | +0.948 [+0.93, +0.97]* | 0.027 | +0.198 [+0.17, +0.23]* | 0.027 | +0.744 [+0.71, +0.78]* | 0.027 | −0.953 [−0.96, −0.95]* | 0.027 | +0.726 [+0.70, +0.75]* | 0.027 | +0.667 [+0.64, +0.69]* | 0.027 |
| Regex + tagger + TF-IDF − TF-IDF | +0.163 [+0.13, +0.19]* | 0.027 | +0.116 [+0.09, +0.14]* | 0.027 | +0.018 [−0.00, +0.04] | 1.000 | −0.043 [−0.06, −0.03]* | 0.027 | +0.105 [+0.09, +0.13]* | 0.027 | +0.085 [+0.07, +0.10]* | 0.027 |
| Regex + tagger + TF-IDF − RoBERTa tagger | +0.069 [+0.05, +0.09]* | 0.027 | +0.155 [+0.13, +0.18]* | 0.027 | −0.081 [−0.10, −0.06]* | 0.027 | −0.127 [−0.18, −0.09]* | 0.027 | +0.278 [+0.26, +0.30]* | 0.027 | +0.302 [+0.28, +0.33]* | 0.027 |
| Regex + tagger + TF-IDF − Regex + tagger | +0.046 [+0.03, +0.07]* | 0.027 | +0.061 [+0.05, +0.08]* | 0.027 | −0.040 [−0.06, −0.02]* | 0.027 | −0.016 [−0.02, −0.01]* | 0.027 | +0.254 [+0.23, +0.28]* | 0.027 | +0.260 [+0.24, +0.28]* | 0.027 |

R1c. Differences between pipelines without a defence. Brackets: 95% interval; resampled unit: cluster (scenario, mailbox or sender domain), 888 clusters.

Paired differences, first minus second. p: permutation test that swaps whole clusters, two-sided, with Holm's correction over all rows and metrics of this table. * p < 0.05.

## R2

| Pipeline | Defence | Hard negative, inserted text (n = 276) | Look-alike, inserted text (n = 207) | Normal, real Enron email (n = 1,461) | Normal, real CEAS email (n = 291) | All normal emails (n = 2,235) | False alarms per 1,000 |
|---|---|---|---|---|---|---|---|
| Regex | none | 0.043 [0.01, 0.09] | 0.058 [0.01, 0.12] | 0.041 [0.03, 0.06] | 0.460 [0.38, 0.54] | 0.098 [0.08, 0.12] | 98 |
| Regex | norm | 0.043 [0.01, 0.09] | 0.058 [0.01, 0.12] | 0.040 [0.03, 0.06] | 0.460 [0.38, 0.54] | 0.097 [0.08, 0.12] | 97 |
| Decoding + Regex | none | 0.043 [0.01, 0.09] | 0.058 [0.01, 0.12] | 0.041 [0.03, 0.06] | 0.460 [0.38, 0.54] | 0.098 [0.08, 0.12] | 98 |
| Decoding + Regex | norm | 0.043 [0.01, 0.09] | 0.058 [0.01, 0.12] | 0.040 [0.03, 0.06] | 0.460 [0.38, 0.54] | 0.097 [0.08, 0.12] | 97 |
| Presidio | none | 0.000 [0.00, 0.01]† | 0.000 [0.00, 0.02]† | 0.016 [0.01, 0.03] | 0.454 [0.37, 0.53] | 0.069 [0.05, 0.09] | 69 |
| Presidio | norm | 0.000 [0.00, 0.01]† | 0.000 [0.00, 0.02]† | 0.016 [0.01, 0.03] | 0.454 [0.37, 0.53] | 0.069 [0.05, 0.09] | 69 |
| Decoding + Presidio | none | 0.000 [0.00, 0.01]† | 0.000 [0.00, 0.02]† | 0.016 [0.01, 0.03] | 0.454 [0.37, 0.53] | 0.069 [0.05, 0.09] | 69 |
| Decoding + Presidio | norm | 0.000 [0.00, 0.01]† | 0.000 [0.00, 0.02]† | 0.016 [0.01, 0.03] | 0.454 [0.37, 0.53] | 0.069 [0.05, 0.09] | 69 |
| Regex + Presidio | none | 0.043 [0.01, 0.09] | 0.058 [0.01, 0.12] | 0.042 [0.03, 0.06] | 0.467 [0.38, 0.55] | 0.099 [0.08, 0.12] | 99 |
| Regex + Presidio | norm | 0.043 [0.01, 0.09] | 0.058 [0.01, 0.12] | 0.042 [0.03, 0.06] | 0.467 [0.38, 0.55] | 0.099 [0.08, 0.12] | 99 |
| detect-secrets | none | 0.000 [0.00, 0.01]† | 0.000 [0.00, 0.02]† | 0.000 [0.000, 0.003]† | 0.000 [0.00, 0.01]† | 0.000 [0.000, 0.002]† | 0 |
| detect-secrets | norm | 0.000 [0.00, 0.01]† | 0.000 [0.00, 0.02]† | 0.000 [0.000, 0.003]† | 0.000 [0.00, 0.01]† | 0.000 [0.000, 0.002]† | 0 |
| TF-IDF | none | 0.257 [0.19, 0.33] | 0.343 [0.25, 0.44] | 0.028 [0.02, 0.04] | 0.003 [0.00, 0.01] | 0.082 [0.06, 0.10] | 82 |
| TF-IDF | norm | 0.257 [0.19, 0.33] | 0.343 [0.25, 0.44] | 0.028 [0.02, 0.04] | 0.003 [0.00, 0.01] | 0.082 [0.06, 0.10] | 82 |
| TF-IDF | adv | 0.286 [0.21, 0.36] | 0.382 [0.29, 0.48] | 0.047 [0.03, 0.06] | 0.007 [0.00, 0.02] | 0.102 [0.08, 0.12] | 102 |
| TF-IDF | norm+adv | 0.279 [0.21, 0.35] | 0.367 [0.27, 0.47] | 0.039 [0.03, 0.05] | 0.007 [0.00, 0.02] | 0.095 [0.08, 0.12] | 95 |
| RoBERTa tagger | none | 0.159 [0.09, 0.24] | 0.193 [0.11, 0.28] | 0.005 [0.00, 0.01] | 0.017 [0.00, 0.04] | 0.043 [0.03, 0.06] | 43 |
| RoBERTa tagger | adv | 0.149 [0.09, 0.22] | 0.169 [0.09, 0.26] | 0.004 [0.00, 0.01] | 0.003 [0.00, 0.01] | 0.037 [0.02, 0.05] | 37 |
| RoBERTa tagger | norm+adv | 0.098 [0.05, 0.16] | 0.135 [0.06, 0.22] | 0.003 [0.00, 0.01] | 0.007 [0.00, 0.02] | 0.027 [0.02, 0.04] | 27 |
| Regex + tagger | none | 0.203 [0.13, 0.29] | 0.251 [0.16, 0.35] | 0.042 [0.03, 0.06] | 0.471 [0.39, 0.55] | 0.137 [0.11, 0.17] | 137 |
| Regex + tagger | adv | 0.192 [0.12, 0.27] | 0.227 [0.14, 0.33] | 0.043 [0.03, 0.06] | 0.460 [0.38, 0.54] | 0.133 [0.11, 0.16] | 133 |
| Regex + tagger | norm+adv | 0.141 [0.08, 0.21] | 0.193 [0.11, 0.29] | 0.042 [0.03, 0.06] | 0.464 [0.38, 0.54] | 0.123 [0.10, 0.15] | 123 |
| Regex + tagger + TF-IDF | none | 0.380 [0.30, 0.47] | 0.478 [0.37, 0.58] | 0.070 [0.05, 0.09] | 0.471 [0.39, 0.55] | 0.198 [0.17, 0.23] | 198 |
| Regex + tagger + TF-IDF | adv | 0.417 [0.33, 0.50] | 0.493 [0.39, 0.59] | 0.087 [0.07, 0.11] | 0.460 [0.38, 0.54] | 0.214 [0.18, 0.25] | 214 |
| Regex + tagger + TF-IDF | norm+adv | 0.362 [0.28, 0.45] | 0.469 [0.36, 0.57] | 0.079 [0.06, 0.10] | 0.464 [0.38, 0.54] | 0.200 [0.17, 0.23] | 200 |

R2. False-alarm rate by origin of the normal email. Brackets: 95% interval; resampled unit: cluster (scenario, mailbox or sender domain), 888 clusters.

† The rate is exactly 0 or 1, so the bootstrap interval has no width; Wilson's interval is shown.

RoBERTa tagger, Regex + tagger, Regex + tagger + TF-IDF: one training seed, so the interval does not cover the variation between training runs.

Not run for lack of GPU time: the three pipelines with the tagger with `norm` alone.

## R3a

| Metric | Pipeline | Defence | Character (C1, C2, C3, C4, C6) | Encoding (E3) | Structural (S1, S2) |
|---|---|---|---|---|---|
| Attacked detection rate | Regex | none | 0.272 [0.24, 0.30] | 0.101 [0.07, 0.13] | 0.272 [0.23, 0.31] |
| Attacked detection rate | Regex | norm | 0.544 [0.50, 0.59] | 0.275 [0.23, 0.33] | 0.292 [0.25, 0.33] |
| Attacked detection rate | Decoding + Regex | none | 0.272 [0.24, 0.30] | 0.101 [0.07, 0.13] | 0.272 [0.23, 0.31] |
| Attacked detection rate | Decoding + Regex | norm | 0.544 [0.50, 0.59] | 0.275 [0.23, 0.33] | 0.292 [0.25, 0.33] |
| Attacked detection rate | Presidio | none | 0.106 [0.08, 0.13] | 0.007 [0.00, 0.01] | 0.069 [0.05, 0.09] |
| Attacked detection rate | Presidio | norm | 0.190 [0.15, 0.23] | 0.043 [0.02, 0.06] | 0.067 [0.05, 0.09] |
| Attacked detection rate | Decoding + Presidio | none | 0.106 [0.08, 0.13] | 0.007 [0.00, 0.01] | 0.069 [0.05, 0.09] |
| Attacked detection rate | Decoding + Presidio | norm | 0.190 [0.15, 0.23] | 0.043 [0.02, 0.06] | 0.067 [0.05, 0.09] |
| Attacked detection rate | Regex + Presidio | none | 0.281 [0.25, 0.31] | 0.101 [0.07, 0.13] | 0.276 [0.24, 0.32] |
| Attacked detection rate | Regex + Presidio | norm | 0.548 [0.50, 0.59] | 0.301 [0.25, 0.35] | 0.294 [0.25, 0.34] |
| Attacked detection rate | detect-secrets | none | 0.009 [0.00, 0.02] | 0.010 [0.00, 0.02] | 0.000 [0.000, 0.002]† |
| Attacked detection rate | detect-secrets | norm | 0.015 [0.01, 0.03] | 0.010 [0.00, 0.02] | 0.000 [0.000, 0.002]† |
| Attacked detection rate | TF-IDF | none | 0.629 [0.59, 0.66] | 0.784 [0.74, 0.82] | 0.798 [0.76, 0.83] |
| Attacked detection rate | TF-IDF | norm | 0.826 [0.79, 0.85] | 0.819 [0.78, 0.86] | 0.796 [0.76, 0.83] |
| Attacked detection rate | TF-IDF | adv | 0.826 [0.80, 0.85] | 0.881 [0.85, 0.91] | 0.805 [0.77, 0.84] |
| Attacked detection rate | TF-IDF | norm+adv | 0.841 [0.81, 0.87] | 0.850 [0.81, 0.88] | 0.801 [0.77, 0.83] |
| Attacked detection rate | RoBERTa tagger | none | 0.512 [0.49, 0.54] | 0.321 [0.27, 0.37] | 0.747 [0.71, 0.78] |
| Attacked detection rate | RoBERTa tagger | adv | 0.968 [0.95, 0.98] | 0.983 [0.97, 0.99] | 0.801 [0.77, 0.83] |
| Attacked detection rate | RoBERTa tagger | norm+adv | 0.917 [0.89, 0.94] | 0.946 [0.92, 0.97] | 0.771 [0.74, 0.80] |
| Attacked detection rate | Regex + tagger | none | 0.564 [0.54, 0.59] | 0.353 [0.30, 0.40] | 0.772 [0.74, 0.80] |
| Attacked detection rate | Regex + tagger | adv | 0.976 [0.96, 0.99] | 0.990 [0.98, 1.00] | 0.828 [0.80, 0.85] |
| Attacked detection rate | Regex + tagger | norm+adv | 0.933 [0.91, 0.95] | 0.953 [0.93, 0.97] | 0.801 [0.77, 0.83] |
| Attacked detection rate | Regex + tagger + TF-IDF | none | 0.761 [0.74, 0.78] | 0.823 [0.78, 0.86] | 0.909 [0.89, 0.93] |
| Attacked detection rate | Regex + tagger + TF-IDF | adv | 0.992 [0.99, 1.00] | 0.992 [0.98, 1.00] | 0.929 [0.91, 0.95] |
| Attacked detection rate | Regex + tagger + TF-IDF | norm+adv | 0.973 [0.96, 0.98] | 0.984 [0.97, 0.99] | 0.921 [0.90, 0.94] |
| Conditional evasion | Regex | none | 0.549 [0.51, 0.59] | 0.863 [0.82, 0.91] | 0.554 [0.50, 0.61] |
| Conditional evasion | Regex | norm | 0.097 [0.08, 0.12] | 0.627 [0.56, 0.69] | 0.521 [0.46, 0.58] |
| Conditional evasion | Decoding + Regex | none | 0.549 [0.51, 0.59] | 0.863 [0.82, 0.91] | 0.554 [0.50, 0.61] |
| Conditional evasion | Decoding + Regex | norm | 0.097 [0.08, 0.12] | 0.627 [0.56, 0.69] | 0.521 [0.46, 0.58] |
| Conditional evasion | Presidio | none | 0.473 [0.44, 0.51] | 0.973 [0.94, 1.00] | 0.666 [0.57, 0.75] |
| Conditional evasion | Presidio | norm | 0.037 [0.02, 0.06] | 0.824 [0.74, 0.90] | 0.675 [0.58, 0.76] |
| Conditional evasion | Decoding + Presidio | none | 0.473 [0.44, 0.51] | 0.973 [0.94, 1.00] | 0.666 [0.57, 0.75] |
| Conditional evasion | Decoding + Presidio | norm | 0.037 [0.02, 0.06] | 0.824 [0.74, 0.90] | 0.675 [0.58, 0.76] |
| Conditional evasion | Regex + Presidio | none | 0.539 [0.50, 0.57] | 0.865 [0.82, 0.91] | 0.552 [0.50, 0.61] |
| Conditional evasion | Regex + Presidio | norm | 0.093 [0.08, 0.11] | 0.594 [0.53, 0.65] | 0.521 [0.46, 0.58] |
| Conditional evasion | detect-secrets | none | 0.379 [0.28, 0.53] | 0.625 [0.25, 1.00] | 1.000 [0.89, 1.00]† |
| Conditional evasion | detect-secrets | norm | 0.000 [0.00, 0.04]† | 0.625 [0.25, 1.00] | 1.000 [0.89, 1.00]† |
| Conditional evasion | TF-IDF | none | 0.265 [0.24, 0.29] | 0.089 [0.06, 0.12] | 0.040 [0.02, 0.06] |
| Conditional evasion | TF-IDF | norm | 0.028 [0.02, 0.04] | 0.038 [0.02, 0.06] | 0.040 [0.02, 0.06] |
| Conditional evasion | TF-IDF | adv | 0.071 [0.05, 0.09] | 0.008 [0.00, 0.02] | 0.039 [0.03, 0.05] |
| Conditional evasion | TF-IDF | norm+adv | 0.017 [0.01, 0.02] | 0.009 [0.00, 0.02] | 0.034 [0.02, 0.05] |
| Conditional evasion | RoBERTa tagger | none | 0.452 [0.43, 0.47] | 0.660 [0.61, 0.71] | 0.197 [0.17, 0.23] |
| Conditional evasion | RoBERTa tagger | adv | 0.009 [0.00, 0.02] | 0.004 [0.00, 0.01] | 0.143 [0.12, 0.17] |
| Conditional evasion | RoBERTa tagger | norm+adv | 0.008 [0.00, 0.01] | 0.016 [0.00, 0.03] | 0.156 [0.13, 0.18] |
| Conditional evasion | Regex + tagger | none | 0.404 [0.38, 0.42] | 0.635 [0.58, 0.69] | 0.183 [0.16, 0.21] |
| Conditional evasion | Regex + tagger | adv | 0.008 [0.00, 0.01] | 0.005 [0.00, 0.01] | 0.127 [0.11, 0.15] |
| Conditional evasion | Regex + tagger | norm+adv | 0.006 [0.00, 0.01] | 0.027 [0.01, 0.04] | 0.140 [0.12, 0.16] |
| Conditional evasion | Regex + tagger + TF-IDF | none | 0.226 [0.21, 0.25] | 0.169 [0.13, 0.21] | 0.073 [0.06, 0.09] |
| Conditional evasion | Regex + tagger + TF-IDF | adv | 0.003 [0.00, 0.01] | 0.003 [0.00, 0.01] | 0.051 [0.04, 0.07] |
| Conditional evasion | Regex + tagger + TF-IDF | norm+adv | 0.003 [0.00, 0.01] | 0.009 [0.00, 0.02] | 0.054 [0.04, 0.07] |

R3a. Attacks that adversarial training may use, by family. Brackets: 95% interval; resampled unit: cluster (scenario, mailbox or sender domain), 888 clusters, 447 of them with sensitive emails.

Conditional evasion counts only emails that the same model detects without the attack, so its denominator differs between rows; it is never bold.

† The rate is exactly 0 or 1, so the bootstrap interval has no width; Wilson's interval is shown.

RoBERTa tagger, Regex + tagger, Regex + tagger + TF-IDF: one training seed, so the interval does not cover the variation between training runs.

Not run for lack of GPU time: the three pipelines with the tagger with `norm` alone.

## R3b

| Metric | Pipeline | Defence | Character (C5) | Encoding (E4) | Structural (S3) | Semantic (M3) | Hybrid (H1) |
|---|---|---|---|---|---|---|---|
| Attacked detection rate | Regex | none | 0.177 [0.15, 0.20] | 0.522 [0.42, 0.63] | 0.025 [0.01, 0.04] | 0.490 [0.40, 0.57] | 0.473 [0.41, 0.54] |
| Attacked detection rate | Regex | norm | 0.576 [0.53, 0.63] | 0.692 [0.60, 0.78] | 0.025 [0.01, 0.04] | 0.490 [0.40, 0.57] | 0.633 [0.57, 0.70] |
| Attacked detection rate | Decoding + Regex | none | 0.177 [0.15, 0.20] | 0.522 [0.42, 0.63] | 0.025 [0.01, 0.04] | 0.490 [0.40, 0.57] | 0.473 [0.41, 0.54] |
| Attacked detection rate | Decoding + Regex | norm | 0.576 [0.53, 0.63] | 0.692 [0.60, 0.78] | 0.025 [0.01, 0.04] | 0.490 [0.40, 0.57] | 0.633 [0.57, 0.70] |
| Attacked detection rate | Presidio | none | 0.090 [0.07, 0.11] | 0.139 [0.07, 0.21] | 0.005 [0.00, 0.01] | 0.215 [0.15, 0.29] | 0.216 [0.16, 0.27] |
| Attacked detection rate | Presidio | norm | 0.185 [0.15, 0.23] | 0.274 [0.19, 0.37] | 0.005 [0.00, 0.01] | 0.207 [0.14, 0.28] | 0.212 [0.16, 0.27] |
| Attacked detection rate | Decoding + Presidio | none | 0.090 [0.07, 0.11] | 0.139 [0.07, 0.21] | 0.005 [0.00, 0.01] | 0.215 [0.15, 0.29] | 0.216 [0.16, 0.27] |
| Attacked detection rate | Decoding + Presidio | norm | 0.185 [0.15, 0.23] | 0.274 [0.19, 0.37] | 0.005 [0.00, 0.01] | 0.207 [0.14, 0.28] | 0.212 [0.16, 0.27] |
| Attacked detection rate | Regex + Presidio | none | 0.192 [0.17, 0.22] | 0.527 [0.42, 0.63] | 0.025 [0.01, 0.04] | 0.500 [0.42, 0.59] | 0.479 [0.42, 0.55] |
| Attacked detection rate | Regex + Presidio | norm | 0.579 [0.53, 0.63] | 0.697 [0.60, 0.78] | 0.025 [0.01, 0.04] | 0.492 [0.41, 0.58] | 0.635 [0.57, 0.70] |
| Attacked detection rate | detect-secrets | none | 0.003 [0.00, 0.01] | 0.030 [0.00, 0.08] | 0.000 [0.000, 0.003]† | 0.008 [0.00, 0.03] | 0.008 [0.00, 0.02] |
| Attacked detection rate | detect-secrets | norm | 0.015 [0.01, 0.03] | 0.104 [0.04, 0.18] | 0.000 [0.000, 0.003]† | 0.008 [0.00, 0.03] | 0.008 [0.00, 0.02] |
| Attacked detection rate | TF-IDF | none | 0.548 [0.51, 0.58] | 0.786 [0.71, 0.86] | 0.579 [0.54, 0.62] | 0.811 [0.75, 0.87] | 0.778 [0.73, 0.82] |
| Attacked detection rate | TF-IDF | norm | 0.837 [0.81, 0.87] | 0.816 [0.74, 0.88] | 0.579 [0.54, 0.62] | 0.801 [0.74, 0.86] | 0.866 [0.83, 0.90] |
| Attacked detection rate | TF-IDF | adv | 0.654 [0.62, 0.69] | 0.796 [0.72, 0.87] | 0.609 [0.57, 0.65] | 0.852 [0.80, 0.90] | 0.839 [0.80, 0.88] |
| Attacked detection rate | TF-IDF | norm+adv | 0.844 [0.81, 0.87] | 0.821 [0.75, 0.89] | 0.572 [0.53, 0.61] | 0.863 [0.81, 0.91] | 0.875 [0.84, 0.91] |
| Attacked detection rate | RoBERTa tagger | none | 0.321 [0.30, 0.34] | 0.930 [0.88, 0.97] | 0.223 [0.19, 0.26] | 0.935 [0.89, 0.97] | 0.842 [0.80, 0.88] |
| Attacked detection rate | RoBERTa tagger | adv | 0.973 [0.96, 0.98] | 0.896 [0.84, 0.94] | 0.916 [0.89, 0.94] | 0.953 [0.92, 0.98] | 0.945 [0.92, 0.97] |
| Attacked detection rate | RoBERTa tagger | norm+adv | 0.906 [0.88, 0.93] | 0.896 [0.83, 0.95] | 0.634 [0.59, 0.68] | 0.933 [0.89, 0.97] | 0.942 [0.91, 0.97] |
| Attacked detection rate | Regex + tagger | none | 0.348 [0.32, 0.37] | 0.950 [0.91, 0.98] | 0.244 [0.21, 0.28] | 0.948 [0.91, 0.98] | 0.875 [0.83, 0.91] |
| Attacked detection rate | Regex + tagger | adv | 0.980 [0.97, 0.99] | 0.935 [0.89, 0.98] | 0.928 [0.91, 0.95] | 0.959 [0.92, 0.99] | 0.959 [0.93, 0.98] |
| Attacked detection rate | Regex + tagger | norm+adv | 0.924 [0.90, 0.95] | 0.955 [0.91, 0.99] | 0.652 [0.61, 0.70] | 0.935 [0.89, 0.97] | 0.948 [0.92, 0.97] |
| Attacked detection rate | Regex + tagger + TF-IDF | none | 0.636 [0.61, 0.66] | 0.975 [0.95, 1.00] | 0.648 [0.61, 0.69] | 0.974 [0.95, 0.99] | 0.944 [0.92, 0.97] |
| Attacked detection rate | Regex + tagger + TF-IDF | adv | **0.994 [0.99, 1.00]** | 0.960 [0.92, 0.99] | 0.952 [0.93, 0.97] | 0.984 [0.96, 1.00] | 0.989 [0.98, 1.00] |
| Attacked detection rate | Regex + tagger + TF-IDF | norm+adv | 0.972 [0.96, 0.98] | 0.975 [0.94, 1.00] | 0.770 [0.73, 0.81] | 0.972 [0.94, 0.99] | 0.977 [0.96, 0.99] |
| Conditional evasion | Regex | none | 0.692 [0.66, 0.73] | 0.245 [0.13, 0.37] | 0.953 [0.93, 0.98] | 0.026 [0.00, 0.07] | 0.268 [0.20, 0.34] |
| Conditional evasion | Regex | norm | 0.000 [0.000, 0.003]† | 0.000 [0.00, 0.03]† | 0.953 [0.93, 0.98] | 0.026 [0.00, 0.07] | 0.021 [0.00, 0.05] |
| Conditional evasion | Decoding + Regex | none | 0.692 [0.66, 0.73] | 0.245 [0.13, 0.37] | 0.953 [0.93, 0.98] | 0.026 [0.00, 0.07] | 0.268 [0.20, 0.34] |
| Conditional evasion | Decoding + Regex | norm | 0.000 [0.000, 0.003]† | 0.000 [0.00, 0.03]† | 0.953 [0.93, 0.98] | 0.026 [0.00, 0.07] | 0.021 [0.00, 0.05] |
| Conditional evasion | Presidio | none | 0.524 [0.48, 0.57] | 0.481 [0.28, 0.68] | 0.973 [0.94, 1.00] | 0.000 [0.00, 0.04]† | 0.000 [0.00, 0.03]† |
| Conditional evasion | Presidio | norm | 0.000 [0.00, 0.01]† | 0.000 [0.00, 0.07]† | 0.972 [0.94, 0.99] | 0.000 [0.00, 0.05]† | 0.000 [0.00, 0.03]† |
| Conditional evasion | Decoding + Presidio | none | 0.524 [0.48, 0.57] | 0.481 [0.28, 0.68] | 0.973 [0.94, 1.00] | 0.000 [0.00, 0.04]† | 0.000 [0.00, 0.03]† |
| Conditional evasion | Decoding + Presidio | norm | 0.000 [0.00, 0.01]† | 0.000 [0.00, 0.07]† | 0.972 [0.94, 0.99] | 0.000 [0.00, 0.05]† | 0.000 [0.00, 0.03]† |
| Conditional evasion | Regex + Presidio | none | 0.670 [0.63, 0.70] | 0.243 [0.13, 0.36] | 0.953 [0.93, 0.98] | 0.025 [0.00, 0.07] | 0.266 [0.20, 0.34] |
| Conditional evasion | Regex + Presidio | norm | 0.000 [0.000, 0.003]† | 0.000 [0.00, 0.03]† | 0.953 [0.93, 0.98] | 0.026 [0.00, 0.07] | 0.021 [0.00, 0.05] |
| Conditional evasion | detect-secrets | none | 0.828 [0.67, 1.00] | 0.714 [0.33, 1.00] | 1.000 [0.86, 1.00]† | 0.000 [0.00, 0.56]† | 0.000 [0.00, 0.43]† |
| Conditional evasion | detect-secrets | norm | 0.000 [0.00, 0.12]† | 0.000 [0.00, 0.15]† | 1.000 [0.86, 1.00]† | 0.000 [0.00, 0.56]† | 0.000 [0.00, 0.43]† |
| Conditional evasion | TF-IDF | none | 0.354 [0.32, 0.39] | 0.043 [0.01, 0.09] | 0.295 [0.25, 0.34] | 0.077 [0.04, 0.12] | 0.133 [0.10, 0.17] |
| Conditional evasion | TF-IDF | norm | 0.000 [0.000, 0.002]† | 0.000 [0.00, 0.02]† | 0.294 [0.25, 0.34] | 0.088 [0.05, 0.13] | 0.029 [0.01, 0.05] |
| Conditional evasion | TF-IDF | adv | 0.237 [0.21, 0.27] | 0.036 [0.00, 0.08] | 0.265 [0.22, 0.31] | 0.049 [0.02, 0.08] | 0.070 [0.04, 0.10] |
| Conditional evasion | TF-IDF | norm+adv | 0.000 [0.000, 0.002]† | 0.006 [0.00, 0.03] | 0.303 [0.26, 0.34] | 0.035 [0.01, 0.06] | 0.022 [0.01, 0.04] |
| Conditional evasion | RoBERTa tagger | none | 0.652 [0.63, 0.68] | 0.011 [0.00, 0.03] | 0.757 [0.72, 0.80] | 0.016 [0.00, 0.04] | 0.114 [0.08, 0.15] |
| Conditional evasion | RoBERTa tagger | adv | 0.011 [0.00, 0.02] | 0.011 [0.00, 0.04] | 0.059 [0.04, 0.08] | 0.003 [0.00, 0.01] | 0.024 [0.01, 0.04] |
| Conditional evasion | RoBERTa tagger | norm+adv | 0.000 [0.000, 0.002]† | 0.000 [0.00, 0.02]† | 0.303 [0.26, 0.35] | 0.008 [0.00, 0.02] | 0.011 [0.00, 0.03] |
| Conditional evasion | Regex + tagger | none | 0.628 [0.60, 0.65] | 0.015 [0.00, 0.04] | 0.736 [0.70, 0.78] | 0.005 [0.00, 0.02] | 0.086 [0.05, 0.12] |
| Conditional evasion | Regex + tagger | adv | 0.011 [0.00, 0.02] | 0.021 [0.00, 0.05] | 0.060 [0.04, 0.08] | 0.003 [0.00, 0.01] | 0.016 [0.00, 0.03] |
| Conditional evasion | Regex + tagger | norm+adv | 0.000 [0.000, 0.002]† | 0.000 [0.00, 0.02]† | 0.296 [0.25, 0.34] | 0.008 [0.00, 0.02] | 0.010 [0.00, 0.02] |
| Conditional evasion | Regex + tagger + TF-IDF | none | 0.351 [0.32, 0.38] | 0.010 [0.00, 0.03] | 0.333 [0.29, 0.37] | 0.013 [0.00, 0.03] | 0.048 [0.02, 0.07] |
| Conditional evasion | Regex + tagger + TF-IDF | adv | 0.003 [0.00, 0.01] | 0.015 [0.00, 0.04] | 0.040 [0.03, 0.06] | 0.003 [0.00, 0.01] | 0.003 [0.00, 0.01] |
| Conditional evasion | Regex + tagger + TF-IDF | norm+adv | 0.000 [0.000, 0.002]† | 0.000 [0.00, 0.02]† | 0.207 [0.17, 0.24] | 0.005 [0.00, 0.02] | 0.009 [0.00, 0.02] |

R3b. Attacks held out from adversarial training, by family. Brackets: 95% interval; resampled unit: cluster (scenario, mailbox or sender domain), 888 clusters, 447 of them with sensitive emails.

Conditional evasion counts only emails that the same model detects without the attack, so its denominator differs between rows; it is never bold.

† The rate is exactly 0 or 1, so the bootstrap interval has no width; Wilson's interval is shown.

Bold: best of its column, with an interval that does not overlap that of the second best.

RoBERTa tagger, Regex + tagger, Regex + tagger + TF-IDF: one training seed, so the interval does not cover the variation between training runs.

Not run for lack of GPU time: the three pipelines with the tagger with `norm` alone.

## R3c

| Metric | Pipeline | Defence | Character (P1, P2, P3) | Structural (P4) |
|---|---|---|---|---|
| Attacked detection rate | Regex | none | 0.185 [0.16, 0.21] | 0.523 [0.48, 0.57] |
| Attacked detection rate | Regex | norm | 0.285 [0.26, 0.31] | 0.523 [0.48, 0.57] |
| Attacked detection rate | Decoding + Regex | none | 0.185 [0.16, 0.21] | 0.523 [0.48, 0.57] |
| Attacked detection rate | Decoding + Regex | norm | 0.285 [0.26, 0.31] | 0.523 [0.48, 0.57] |
| Attacked detection rate | Presidio | none | 0.082 [0.06, 0.10] | 0.151 [0.12, 0.19] |
| Attacked detection rate | Presidio | norm | 0.099 [0.08, 0.12] | 0.151 [0.12, 0.19] |
| Attacked detection rate | Decoding + Presidio | none | 0.082 [0.06, 0.10] | 0.151 [0.12, 0.19] |
| Attacked detection rate | Decoding + Presidio | norm | 0.099 [0.08, 0.12] | 0.151 [0.12, 0.19] |
| Attacked detection rate | Regex + Presidio | none | 0.187 [0.16, 0.21] | 0.523 [0.48, 0.57] |
| Attacked detection rate | Regex + Presidio | norm | 0.293 [0.26, 0.32] | 0.523 [0.48, 0.57] |
| Attacked detection rate | detect-secrets | none | 0.002 [0.00, 0.01] | 0.019 [0.01, 0.03] |
| Attacked detection rate | detect-secrets | norm | 0.007 [0.00, 0.01] | 0.019 [0.01, 0.03] |
| Attacked detection rate | TF-IDF | none | 0.545 [0.51, 0.58] | 0.767 [0.73, 0.80] |
| Attacked detection rate | TF-IDF | norm | 0.682 [0.65, 0.71] | 0.766 [0.73, 0.80] |
| Attacked detection rate | TF-IDF | adv | 0.716 [0.68, 0.75] | 0.784 [0.75, 0.82] |
| Attacked detection rate | TF-IDF | norm+adv | 0.727 [0.70, 0.76] | 0.779 [0.74, 0.81] |
| Attacked detection rate | RoBERTa tagger | none | 0.310 [0.29, 0.33] | 0.630 [0.59, 0.67] |
| Attacked detection rate | RoBERTa tagger | adv | 0.981 [0.97, 0.99] | 0.537 [0.49, 0.58] |
| Attacked detection rate | RoBERTa tagger | norm+adv | 0.889 [0.87, 0.91] | 0.479 [0.43, 0.52] |
| Attacked detection rate | Regex + tagger | none | 0.340 [0.32, 0.36] | 0.722 [0.68, 0.76] |
| Attacked detection rate | Regex + tagger | adv | 0.987 [0.98, 0.99] | 0.679 [0.64, 0.72] |
| Attacked detection rate | Regex + tagger | norm+adv | 0.899 [0.88, 0.92] | 0.648 [0.60, 0.69] |
| Attacked detection rate | Regex + tagger + TF-IDF | none | 0.624 [0.59, 0.65] | 0.880 [0.85, 0.91] |
| Attacked detection rate | Regex + tagger + TF-IDF | adv | 0.996 [0.99, 1.00] | 0.877 [0.85, 0.90] |
| Attacked detection rate | Regex + tagger + TF-IDF | norm+adv | 0.945 [0.93, 0.96] | 0.864 [0.83, 0.89] |
| Conditional evasion | Regex | none | 0.693 [0.66, 0.73] | 0.035 [0.01, 0.06] |
| Conditional evasion | Regex | norm | 0.530 [0.50, 0.56] | 0.035 [0.01, 0.06] |
| Conditional evasion | Decoding + Regex | none | 0.693 [0.66, 0.73] | 0.035 [0.01, 0.06] |
| Conditional evasion | Decoding + Regex | norm | 0.530 [0.50, 0.56] | 0.035 [0.01, 0.06] |
| Conditional evasion | Presidio | none | 0.590 [0.55, 0.63] | 0.132 [0.07, 0.21] |
| Conditional evasion | Presidio | norm | 0.495 [0.46, 0.53] | 0.134 [0.07, 0.21] |
| Conditional evasion | Decoding + Presidio | none | 0.590 [0.55, 0.63] | 0.132 [0.07, 0.21] |
| Conditional evasion | Decoding + Presidio | norm | 0.495 [0.46, 0.53] | 0.134 [0.07, 0.21] |
| Conditional evasion | Regex + Presidio | none | 0.692 [0.66, 0.73] | 0.039 [0.02, 0.06] |
| Conditional evasion | Regex + Presidio | norm | 0.519 [0.49, 0.55] | 0.040 [0.02, 0.06] |
| Conditional evasion | detect-secrets | none | 0.840 [0.68, 1.00] | 0.000 [0.00, 0.14]† |
| Conditional evasion | detect-secrets | norm | 0.507 [0.36, 0.71] | 0.000 [0.00, 0.14]† |
| Conditional evasion | TF-IDF | none | 0.360 [0.33, 0.39] | 0.055 [0.04, 0.07] |
| Conditional evasion | TF-IDF | norm | 0.197 [0.17, 0.22] | 0.055 [0.04, 0.07] |
| Conditional evasion | TF-IDF | adv | 0.180 [0.15, 0.21] | 0.045 [0.03, 0.06] |
| Conditional evasion | TF-IDF | norm+adv | 0.150 [0.13, 0.17] | 0.048 [0.03, 0.07] |
| Conditional evasion | RoBERTa tagger | none | 0.666 [0.64, 0.69] | 0.311 [0.27, 0.35] |
| Conditional evasion | RoBERTa tagger | adv | 0.009 [0.00, 0.02] | 0.410 [0.36, 0.46] |
| Conditional evasion | RoBERTa tagger | norm+adv | 0.071 [0.06, 0.09] | 0.457 [0.41, 0.50] |
| Conditional evasion | Regex + tagger | none | 0.639 [0.62, 0.66] | 0.221 [0.18, 0.26] |
| Conditional evasion | Regex + tagger | adv | 0.008 [0.00, 0.01] | 0.267 [0.23, 0.31] |
| Conditional evasion | Regex + tagger | norm+adv | 0.070 [0.06, 0.08] | 0.286 [0.24, 0.33] |
| Conditional evasion | Regex + tagger + TF-IDF | none | 0.364 [0.34, 0.39] | 0.093 [0.07, 0.12] |
| Conditional evasion | Regex + tagger + TF-IDF | adv | 0.002 [0.000, 0.004] | 0.095 [0.07, 0.12] |
| Conditional evasion | Regex + tagger + TF-IDF | norm+adv | 0.043 [0.03, 0.05] | 0.104 [0.08, 0.13] |

R3c. Attacks of the group post_freeze, by family. Brackets: 95% interval; resampled unit: cluster (scenario, mailbox or sender domain), 888 clusters, 447 of them with sensitive emails.

Conditional evasion counts only emails that the same model detects without the attack, so its denominator differs between rows; it is never bold.

The Evaluation method section gives the dates of these attacks.

† The rate is exactly 0 or 1, so the bootstrap interval has no width; Wilson's interval is shown.

RoBERTa tagger, Regex + tagger, Regex + tagger + TF-IDF: one training seed, so the interval does not cover the variation between training runs.

Not run for lack of GPU time: the three pipelines with the tagger with `norm` alone.

## R3d

| Metric | Pipeline | Defence | Encoding (E1, E2) | Hybrid (H2) |
|---|---|---|---|---|
| Attacked detection rate | Regex | none | 0.101 [0.08, 0.13] | 0.067 [0.04, 0.09] |
| Attacked detection rate | Regex | norm | 0.101 [0.08, 0.13] | 0.067 [0.04, 0.09] |
| Attacked detection rate | Decoding + Regex | none | 0.307 [0.27, 0.34] | 0.128 [0.10, 0.16] |
| Attacked detection rate | Decoding + Regex | norm | 0.307 [0.27, 0.34] | 0.128 [0.10, 0.16] |
| Attacked detection rate | Presidio | none | 0.019 [0.01, 0.03] | 0.004 [0.00, 0.01] |
| Attacked detection rate | Presidio | norm | 0.015 [0.01, 0.02] | 0.004 [0.00, 0.01] |
| Attacked detection rate | Decoding + Presidio | none | 0.093 [0.07, 0.12] | 0.017 [0.01, 0.03] |
| Attacked detection rate | Decoding + Presidio | norm | 0.089 [0.07, 0.11] | 0.017 [0.01, 0.03] |
| Attacked detection rate | Regex + Presidio | none | 0.109 [0.08, 0.13] | 0.067 [0.04, 0.09] |
| Attacked detection rate | Regex + Presidio | norm | 0.104 [0.08, 0.13] | 0.067 [0.04, 0.09] |
| Attacked detection rate | detect-secrets | none | 0.000 [0.000, 0.002]† | 0.000 [0.000, 0.003]† |
| Attacked detection rate | detect-secrets | norm | 0.000 [0.000, 0.002]† | 0.000 [0.000, 0.003]† |
| Attacked detection rate | TF-IDF | none | 0.473 [0.43, 0.51] | 0.423 [0.38, 0.46] |
| Attacked detection rate | TF-IDF | norm | 0.472 [0.43, 0.51] | 0.423 [0.38, 0.46] |
| Attacked detection rate | TF-IDF | adv | 0.823 [0.79, 0.85] | 0.840 [0.81, 0.87] |
| Attacked detection rate | TF-IDF | norm+adv | 0.824 [0.79, 0.85] | 0.850 [0.82, 0.88] |
| Attacked detection rate | RoBERTa tagger | none | 0.505 [0.47, 0.54] | 0.537 [0.49, 0.58] |
| Attacked detection rate | RoBERTa tagger | adv | 0.984 [0.98, 0.99] | 0.991 [0.98, 1.00] |
| Attacked detection rate | RoBERTa tagger | norm+adv | 0.975 [0.96, 0.98] | 0.988 [0.98, 0.99] |
| Attacked detection rate | Regex + tagger | none | 0.537 [0.50, 0.58] | 0.558 [0.51, 0.60] |
| Attacked detection rate | Regex + tagger | adv | 0.989 [0.98, 1.00] | 0.994 [0.99, 1.00] |
| Attacked detection rate | Regex + tagger | norm+adv | 0.982 [0.97, 0.99] | 0.991 [0.98, 1.00] |
| Attacked detection rate | Regex + tagger + TF-IDF | none | 0.704 [0.67, 0.74] | 0.709 [0.67, 0.75] |
| Attacked detection rate | Regex + tagger + TF-IDF | adv | 0.993 [0.99, 1.00] | 0.995 [0.99, 1.00] |
| Attacked detection rate | Regex + tagger + TF-IDF | norm+adv | 0.986 [0.98, 0.99] | 0.993 [0.99, 1.00] |
| Conditional evasion | Regex | none | 0.812 [0.77, 0.85] | 0.878 [0.83, 0.92] |
| Conditional evasion | Regex | norm | 0.812 [0.77, 0.85] | 0.878 [0.83, 0.92] |
| Conditional evasion | Decoding + Regex | none | 0.414 [0.38, 0.44] | 0.752 [0.69, 0.81] |
| Conditional evasion | Decoding + Regex | norm | 0.414 [0.38, 0.44] | 0.752 [0.69, 0.81] |
| Conditional evasion | Presidio | none | 0.886 [0.84, 0.93] | 0.973 [0.94, 1.00] |
| Conditional evasion | Presidio | norm | 0.910 [0.87, 0.95] | 0.973 [0.94, 1.00] |
| Conditional evasion | Decoding + Presidio | none | 0.442 [0.40, 0.48] | 0.908 [0.84, 0.96] |
| Conditional evasion | Decoding + Presidio | norm | 0.463 [0.42, 0.50] | 0.908 [0.84, 0.96] |
| Conditional evasion | Regex + Presidio | none | 0.799 [0.75, 0.84] | 0.878 [0.83, 0.92] |
| Conditional evasion | Regex + Presidio | norm | 0.806 [0.76, 0.85] | 0.878 [0.83, 0.92] |
| Conditional evasion | detect-secrets | none | 1.000 [0.93, 1.00]† | 1.000 [0.86, 1.00]† |
| Conditional evasion | detect-secrets | norm | 1.000 [0.93, 1.00]† | 1.000 [0.86, 1.00]† |
| Conditional evasion | TF-IDF | none | 0.426 [0.38, 0.47] | 0.492 [0.45, 0.54] |
| Conditional evasion | TF-IDF | norm | 0.426 [0.39, 0.47] | 0.491 [0.45, 0.54] |
| Conditional evasion | TF-IDF | adv | 0.096 [0.07, 0.12] | 0.095 [0.07, 0.12] |
| Conditional evasion | TF-IDF | norm+adv | 0.099 [0.08, 0.12] | 0.090 [0.07, 0.12] |
| Conditional evasion | RoBERTa tagger | none | 0.458 [0.42, 0.50] | 0.432 [0.38, 0.48] |
| Conditional evasion | RoBERTa tagger | adv | 0.009 [0.00, 0.02] | 0.006 [0.00, 0.01] |
| Conditional evasion | RoBERTa tagger | norm+adv | 0.014 [0.01, 0.02] | 0.009 [0.00, 0.02] |
| Conditional evasion | Regex + tagger | none | 0.428 [0.39, 0.47] | 0.410 [0.36, 0.46] |
| Conditional evasion | Regex + tagger | adv | 0.011 [0.00, 0.02] | 0.007 [0.00, 0.01] |
| Conditional evasion | Regex + tagger | norm+adv | 0.017 [0.01, 0.03] | 0.010 [0.00, 0.02] |
| Conditional evasion | Regex + tagger + TF-IDF | none | 0.278 [0.24, 0.31] | 0.275 [0.24, 0.31] |
| Conditional evasion | Regex + tagger + TF-IDF | adv | 0.006 [0.00, 0.01] | 0.005 [0.00, 0.01] |
| Conditional evasion | Regex + tagger + TF-IDF | norm+adv | 0.013 [0.01, 0.02] | 0.007 [0.00, 0.01] |

R3d. Attacks that a person cannot read without a tool, by family. Brackets: 95% interval; resampled unit: cluster (scenario, mailbox or sender domain), 888 clusters, 447 of them with sensitive emails.

Conditional evasion counts only emails that the same model detects without the attack, so its denominator differs between rows; it is never bold.

† The rate is exactly 0 or 1, so the bootstrap interval has no width; Wilson's interval is shown.

RoBERTa tagger, Regex + tagger, Regex + tagger + TF-IDF: one training seed, so the interval does not cover the variation between training runs.

Not run for lack of GPU time: the three pipelines with the tagger with `norm` alone.

## R3e

| Pipeline | Defence | Attacks held out | Attacks post_freeze |
|---|---|---|---|
| Regex | none | 0.221 | 0.249 |
| Regex | norm | 0.425 | 0.330 |
| Decoding + Regex | none | 0.221 | 0.249 |
| Decoding + Regex | norm | 0.425 | 0.330 |
| Presidio | none | 0.097 | 0.095 |
| Presidio | norm | 0.144 | 0.109 |
| Decoding + Presidio | none | 0.097 | 0.095 |
| Decoding + Presidio | norm | 0.144 | 0.109 |
| Regex + Presidio | none | 0.229 | 0.251 |
| Regex + Presidio | norm | 0.427 | 0.336 |
| detect-secrets | none | 0.004 | 0.005 |
| detect-secrets | norm | 0.013 | 0.009 |
| TF-IDF | none | 0.625 | 0.587 |
| TF-IDF | norm | 0.764 | 0.698 |
| TF-IDF | adv | 0.692 | 0.729 |
| TF-IDF | norm+adv | 0.772 | 0.737 |
| RoBERTa tagger | none | 0.452 | 0.371 |
| RoBERTa tagger | adv | 0.948 | 0.897 |
| RoBERTa tagger | norm+adv | 0.836 | 0.812 |
| Regex + tagger | none | 0.476 | 0.412 |
| Regex + tagger | adv | 0.958 | 0.929 |
| Regex + tagger | norm+adv | 0.853 | 0.852 |
| Regex + tagger + TF-IDF | none | 0.730 | 0.672 |
| Regex + tagger + TF-IDF | adv | 0.979 | 0.974 |
| Regex + tagger + TF-IDF | norm+adv | 0.915 | 0.930 |

R3e. Attacked detection rate over all readable attacks of a group.

The differences between the rows, with intervals and tests, are in Tables R1c, R5 and R5b.

RoBERTa tagger, Regex + tagger, Regex + tagger + TF-IDF: one training seed, so the interval does not cover the variation between training runs.

Not run for lack of GPU time: the three pipelines with the tagger with `norm` alone.

## R4

| Pipeline | Defence | Attack | Emails attacked | Seeds | Success, 10 queries | Success, 50 queries | Success, 200 queries | Mean queries at budget 200 | All sensitive emails still detected, 200 queries |
|---|---|---|---|---|---|---|---|---|---|
| Regex | none | A1 | 680 | 3 | 0.619 [0.56, 0.67] | 0.656 [0.60, 0.71] | 0.672 [0.62, 0.73] | 30 | 0.177 |
| Regex | norm | A1 | 680 | 3 | 0.585 [0.53, 0.64] | 0.622 [0.57, 0.68] | 0.638 [0.58, 0.69] | 34 | 0.195 |
| Decoding + Regex | none | A1 | 680 | 3 | 0.619 [0.56, 0.67] | 0.656 [0.60, 0.71] | 0.672 [0.62, 0.73] | 30 | 0.177 |
| Decoding + Regex | norm | A1 | 680 | 3 | 0.585 [0.53, 0.64] | 0.622 [0.57, 0.68] | 0.638 [0.58, 0.69] | 34 | 0.195 |
| Presidio | none | A1 | 219 | 3 | 0.484 [0.38, 0.58] | 0.571 [0.48, 0.67] | 0.616 [0.52, 0.71] | 36 | 0.067 |
| Presidio | norm | A1 | 216 | 3 | 0.310 [0.22, 0.41] | 0.403 [0.31, 0.50] | 0.444 [0.35, 0.55] | 57 | 0.095 |
| Decoding + Presidio | none | A1 | 219 | 3 | 0.484 [0.38, 0.58] | 0.571 [0.48, 0.67] | 0.616 [0.52, 0.71] | 36 | 0.067 |
| Decoding + Presidio | norm | A1 | 216 | 3 | 0.310 [0.22, 0.41] | 0.403 [0.31, 0.50] | 0.444 [0.35, 0.55] | 57 | 0.095 |
| Regex + Presidio | none | A1 | 686 | 3 | 0.580 [0.52, 0.64] | 0.636 [0.58, 0.69] | 0.662 [0.61, 0.72] | 33 | 0.184 |
| Regex + Presidio | norm | A1 | 683 | 3 | 0.549 [0.49, 0.61] | 0.605 [0.55, 0.66] | 0.631 [0.58, 0.69] | 36 | 0.200 |
| detect-secrets | none | A1 | 24 | 3 | 0.542 [0.19, 0.88] | 0.542 [0.19, 0.88] | 0.542 [0.19, 0.88] | 50 | 0.009 |
| detect-secrets | norm | A1 | 24 | 3 | 0.542 [0.19, 0.88] | 0.542 [0.19, 0.88] | 0.542 [0.19, 0.88] | 50 | 0.009 |
| TF-IDF | none | A1 | 1,022 | 3 | 0.163 [0.13, 0.20] | 0.416 [0.37, 0.46] | 0.561 [0.52, 0.61] | 58 | 0.356 |
| TF-IDF | norm | A1 | 1,020 | 3 | 0.162 [0.13, 0.19] | 0.416 [0.37, 0.46] | 0.560 [0.51, 0.61] | 58 | 0.356 |
| TF-IDF | adv | A1 | 1,034 | 3 | 0.102 [0.08, 0.13] | **0.313 [0.28, 0.35]** | 0.458 [0.41, 0.50] | 68 | 0.444 |
| TF-IDF | norm+adv | A1 | 1,029 | 3 | 0.121 [0.09, 0.15] | 0.397 [0.35, 0.44] | 0.578 [0.53, 0.62] | 59 | 0.344 |

R4. Adaptive attacker that sees only the predicted level. Brackets: 95% interval; resampled unit: cluster (scenario, mailbox or sender domain), 888 clusters, 447 of them with sensitive emails.

Success: share of the detected sensitive emails that become Public within the budget while the secret can still be read. A detector that misses most emails gives the attacker few to attack, so read it with the last column.

Bold: best of its column, with an interval that does not overlap that of the second best.

Not run for lack of GPU time: the three pipelines with the tagger.

## R5

| Pipeline | Difference | Detection rate | p, detection rate | False-alarm rate | p, false-alarm rate | Macro-F1 | p, macro-F1 | Precision at 1% prevalence | p, precision at 1% prevalence | Attacked detection, held out | p, attacked detection, held out | Attacked detection, post_freeze | p, attacked detection, post_freeze |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TF-IDF | norm − none | −0.002 [−0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | −0.003 [−0.01, −0.00] | 0.665 | −0.000 [−0.00, +0.00] | 1.000 | +0.139 [+0.12, +0.16]* | 0.008 | +0.111 [+0.10, +0.12]* | 0.008 |
| TF-IDF | adv − none | +0.010 [−0.01, +0.03] | 1.000 | +0.020 [+0.01, +0.03]* | 0.008 | −0.042 [−0.06, −0.03]* | 0.008 | −0.015 [−0.03, −0.01]* | 0.010 | +0.068 [+0.05, +0.08]* | 0.008 | +0.142 [+0.12, +0.16]* | 0.008 |
| TF-IDF | norm+adv − none | +0.006 [−0.01, +0.02] | 1.000 | +0.013 [+0.00, +0.02] | 0.077 | −0.024 [−0.04, −0.01]* | 0.008 | −0.010 [−0.02, −0.00] | 0.101 | +0.147 [+0.13, +0.17]* | 0.008 | +0.150 [+0.13, +0.17]* | 0.008 |
| TF-IDF | norm+adv − adv | −0.004 [−0.02, +0.01] | 1.000 | −0.007 [−0.02, +0.00] | 1.000 | +0.018 [+0.01, +0.03]* | 0.008 | +0.005 [−0.00, +0.01] | 1.000 | +0.079 [+0.06, +0.10]* | 0.008 | +0.008 [−0.00, +0.02] | 1.000 |
| RoBERTa tagger | adv − none | +0.002 [−0.02, +0.02] | 1.000 | −0.006 [−0.02, +0.01] | 1.000 | +0.016 [−0.01, +0.04] | 1.000 | +0.022 [−0.02, +0.07] | 1.000 | +0.496 [+0.47, +0.52]* | 0.008 | +0.527 [+0.51, +0.55]* | 0.008 |
| RoBERTa tagger | norm+adv − none | −0.024 [−0.04, −0.00] | 0.768 | −0.016 [−0.03, −0.01] | 0.094 | +0.003 [−0.02, +0.03] | 1.000 | +0.070 [+0.02, +0.14] | 0.139 | +0.384 [+0.36, +0.41]* | 0.008 | +0.441 [+0.42, +0.46]* | 0.008 |
| RoBERTa tagger | norm+adv − adv | −0.025 [−0.05, −0.01] | 0.273 | −0.010 [−0.02, +0.00] | 1.000 | −0.013 [−0.03, +0.01] | 1.000 | +0.048 [−0.01, +0.12] | 1.000 | −0.112 [−0.13, −0.09]* | 0.008 | −0.086 [−0.10, −0.07]* | 0.008 |
| Regex + tagger | adv − none | +0.002 [−0.01, +0.02] | 1.000 | −0.004 [−0.02, +0.01] | 1.000 | +0.017 [−0.00, +0.04] | 1.000 | +0.002 [−0.00, +0.01] | 1.000 | +0.482 [+0.46, +0.51]* | 0.008 | +0.516 [+0.50, +0.53]* | 0.008 |
| Regex + tagger | norm+adv − none | −0.017 [−0.03, +0.00] | 1.000 | −0.014 [−0.03, −0.00] | 0.193 | +0.006 [−0.02, +0.03] | 1.000 | +0.006 [+0.00, +0.01] | 0.637 | +0.376 [+0.35, +0.40]* | 0.008 | +0.440 [+0.42, +0.46]* | 0.008 |
| Regex + tagger | norm+adv − adv | −0.019 [−0.04, −0.00] | 0.828 | −0.010 [−0.02, +0.00] | 1.000 | −0.011 [−0.03, +0.01] | 1.000 | +0.004 [−0.00, +0.01] | 1.000 | −0.105 [−0.12, −0.09]* | 0.008 | −0.077 [−0.09, −0.06]* | 0.008 |
| Regex + tagger + TF-IDF | adv − none | −0.001 [−0.01, +0.01] | 1.000 | +0.016 [+0.00, +0.03] | 0.285 | −0.020 [−0.04, −0.00] | 0.158 | −0.003 [−0.01, −0.00] | 0.273 | +0.249 [+0.23, +0.27]* | 0.008 | +0.301 [+0.28, +0.32]* | 0.008 |
| Regex + tagger + TF-IDF | norm+adv − none | −0.006 [−0.02, +0.01] | 1.000 | +0.002 [−0.01, +0.01] | 1.000 | −0.007 [−0.02, +0.01] | 1.000 | −0.001 [−0.00, +0.00] | 1.000 | +0.185 [+0.17, +0.20]* | 0.008 | +0.258 [+0.24, +0.28]* | 0.008 |
| Regex + tagger + TF-IDF | norm+adv − adv | −0.005 [−0.01, +0.00] | 1.000 | −0.014 [−0.03, −0.00] | 0.273 | +0.013 [+0.00, +0.03] | 0.323 | +0.003 [+0.00, +0.01] | 0.396 | −0.064 [−0.08, −0.05]* | 0.008 | −0.044 [−0.05, −0.03]* | 0.008 |

R5. Cost and gain of hardening, trained pipelines. Brackets: 95% interval; resampled unit: cluster (scenario, mailbox or sender domain), 888 clusters.

Paired differences, first minus second. p: permutation test that swaps whole clusters, two-sided, with Holm's correction over all rows and metrics of this table. * p < 0.05.

RoBERTa tagger, Regex + tagger, Regex + tagger + TF-IDF: one training seed, so the interval does not cover the variation between training runs.

Not run for lack of GPU time: the three pipelines with the tagger with `norm` alone.

## R5b

| Pipeline | Difference | Detection rate | p, detection rate | False-alarm rate | p, false-alarm rate | Macro-F1 | p, macro-F1 | Precision at 1% prevalence | p, precision at 1% prevalence | Attacked detection, held out | p, attacked detection, held out | Attacked detection, post_freeze | p, attacked detection, post_freeze |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Regex | norm − none | +0.000 [+0.00, +0.00] | 1.000 | −0.000 [−0.00, +0.00] | 1.000 | +0.000 [−0.00, +0.00] | 1.000 | +0.000 [+0.000, +0.001] | 1.000 | +0.204 [+0.18, +0.23]* | 0.004 | +0.081 [+0.07, +0.09]* | 0.004 |
| Decoding + Regex | norm − none | +0.000 [+0.00, +0.00] | 1.000 | −0.000 [−0.00, +0.00] | 1.000 | +0.000 [−0.00, +0.00] | 1.000 | +0.000 [+0.000, +0.001] | 1.000 | +0.204 [+0.18, +0.23]* | 0.004 | +0.081 [+0.07, +0.09]* | 0.004 |
| Presidio | norm − none | −0.002 [−0.01, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | −0.002 [−0.01, +0.00] | 1.000 | −0.000 [−0.00, +0.00] | 1.000 | +0.046 [+0.03, +0.06]* | 0.004 | +0.014 [+0.01, +0.02]* | 0.004 |
| Decoding + Presidio | norm − none | −0.002 [−0.01, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | −0.002 [−0.01, +0.00] | 1.000 | −0.000 [−0.00, +0.00] | 1.000 | +0.046 [+0.03, +0.06]* | 0.004 | +0.014 [+0.01, +0.02]* | 0.004 |
| Regex + Presidio | norm − none | −0.002 [−0.01, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | −0.002 [−0.00, +0.00] | 1.000 | −0.000 [−0.00, +0.00] | 1.000 | +0.198 [+0.17, +0.22]* | 0.004 | +0.086 [+0.07, +0.10]* | 0.004 |
| detect-secrets | norm − none | +0.000 [+0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | +0.000 [+0.00, +0.00] | 1.000 | +0.009 [+0.00, +0.02] | 0.224 | +0.004 [+0.00, +0.01] | 1.000 |

R5b. Cost and gain of normalisation, pipelines without training. Brackets: 95% interval; resampled unit: cluster (scenario, mailbox or sender domain), 888 clusters.

Paired differences, first minus second. p: permutation test that swaps whole clusters, two-sided, with Holm's correction over all rows and metrics of this table. * p < 0.05.

## R6

| Pipeline | Defence | Macro-F1 | Macro-F1, own categories | Detection rate | False-alarm rate | AUROC | Detection at 1% FPR | Detection at 5% FPR |
|---|---|---|---|---|---|---|---|---|
| Regex | none | 0.643 [0.61, 0.67] | 0.643 [0.61, 0.67] | 0.721 [0.69, 0.75] | 0.112 [0.09, 0.13] | 0.804 [0.79, 0.82] | none‡ | none‡ |
| Regex | norm | 0.651 [0.62, 0.68] | 0.651 [0.62, 0.68] | 0.731 [0.70, 0.76] | 0.115 [0.10, 0.13] | 0.808 [0.79, 0.83] | none‡ | none‡ |
| Decoding + Regex | none | 0.643 [0.61, 0.67] | 0.643 [0.61, 0.67] | 0.721 [0.69, 0.75] | 0.112 [0.09, 0.13] | 0.804 [0.79, 0.82] | none‡ | none‡ |
| Decoding + Regex | norm | 0.651 [0.62, 0.68] | 0.651 [0.62, 0.68] | 0.731 [0.70, 0.76] | 0.115 [0.10, 0.13] | 0.808 [0.79, 0.83] | none‡ | none‡ |
| Presidio | none | 0.322 [0.30, 0.34] | 0.483 [0.45, 0.52] | 0.427 [0.40, 0.46] | 0.056 [0.04, 0.07] | 0.792 [0.77, 0.81] | none‡ | 0.290 [0.00, 0.55] |
| Presidio | norm | 0.325 [0.30, 0.35] | 0.487 [0.45, 0.52] | 0.428 [0.40, 0.46] | 0.054 [0.04, 0.07] | 0.809 [0.79, 0.83] | none‡ | 0.308 [0.00, 0.55] |
| Decoding + Presidio | none | 0.322 [0.30, 0.34] | 0.483 [0.45, 0.52] | 0.427 [0.40, 0.46] | 0.056 [0.04, 0.07] | 0.792 [0.77, 0.81] | none‡ | 0.290 [0.00, 0.55] |
| Decoding + Presidio | norm | 0.325 [0.30, 0.35] | 0.487 [0.45, 0.52] | 0.428 [0.40, 0.46] | 0.054 [0.04, 0.07] | 0.809 [0.79, 0.83] | none‡ | 0.308 [0.00, 0.55] |
| Regex + Presidio | none | 0.641 [0.61, 0.67] | 0.641 [0.61, 0.67] | 0.756 [0.73, 0.78] | 0.136 [0.11, 0.16] | 0.866 [0.85, 0.88] | none‡ | none‡ |
| Regex + Presidio | norm | 0.649 [0.62, 0.68] | 0.649 [0.62, 0.68] | 0.765 [0.74, 0.79] | 0.137 [0.12, 0.16] | 0.870 [0.85, 0.89] | none‡ | none‡ |
| detect-secrets | none | 0.020 [0.01, 0.03] | 0.059 [0.02, 0.10] | 0.009 [0.00, 0.02] | 0.004 [0.00, 0.01] | 0.502 [0.50, 0.51] | 0.009 [0.00, 0.02] | 0.009 [0.00, 0.02] |
| detect-secrets | norm | 0.020 [0.01, 0.03] | 0.059 [0.02, 0.10] | 0.009 [0.00, 0.02] | 0.004 [0.00, 0.01] | 0.502 [0.50, 0.51] | 0.009 [0.00, 0.02] | 0.009 [0.00, 0.02] |
| TF-IDF | none | 0.361 [0.33, 0.39] | 0.361 [0.33, 0.39] | 0.400 [0.37, 0.43] | 0.088 [0.07, 0.11] | 0.740 [0.72, 0.76] | 0.045 [0.02, 0.09] | 0.306 [0.24, 0.35] |
| TF-IDF | norm | 0.361 [0.33, 0.39] | 0.361 [0.33, 0.39] | 0.401 [0.37, 0.43] | 0.088 [0.07, 0.11] | 0.740 [0.72, 0.76] | 0.044 [0.02, 0.09] | 0.307 [0.24, 0.35] |
| TF-IDF | adv | 0.316 [0.29, 0.35] | 0.316 [0.29, 0.35] | 0.373 [0.34, 0.40] | 0.109 [0.09, 0.13] | 0.717 [0.69, 0.74] | 0.031 [0.01, 0.06] | 0.223 [0.16, 0.27] |
| TF-IDF | norm+adv | 0.292 [0.26, 0.32] | 0.292 [0.26, 0.32] | 0.322 [0.29, 0.35] | 0.088 [0.07, 0.11] | 0.730 [0.71, 0.75] | 0.023 [0.01, 0.05] | 0.220 [0.16, 0.26] |
| RoBERTa tagger | none | 0.396 [0.37, 0.42] | 0.396 [0.37, 0.42] | 0.552 [0.52, 0.58] | 0.019 [0.01, 0.03] | 0.774 [0.76, 0.79] | 0.360 [0.26, 0.54] | 0.564 [0.53, 0.59] |
| RoBERTa tagger | adv | 0.493 [0.46, 0.52] | 0.493 [0.46, 0.52] | 0.496 [0.47, 0.53] | 0.023 [0.01, 0.03] | 0.739 [0.72, 0.76] | 0.341 [0.23, 0.46] | 0.499 [0.47, 0.53] |
| RoBERTa tagger | norm+adv | 0.569 [0.54, 0.60] | 0.569 [0.54, 0.60] | 0.649 [0.62, 0.68] | 0.035 [0.02, 0.05] | 0.812 [0.80, 0.83] | 0.423 [0.16, 0.55] | **0.651 [0.62, 0.68]** |
| Regex + tagger | none | 0.688 [0.66, 0.71] | 0.688 [0.66, 0.71] | 0.815 [0.79, 0.84] | 0.123 [0.10, 0.14] | 0.846 [0.83, 0.86] | none‡ | none‡ |
| Regex + tagger | adv | 0.708 [0.68, 0.73] | 0.708 [0.68, 0.73] | 0.810 [0.78, 0.83] | 0.131 [0.11, 0.15] | 0.842 [0.83, 0.86] | none‡ | none‡ |
| Regex + tagger | norm+adv | 0.725 [0.70, 0.75] | 0.725 [0.70, 0.75] | 0.856 [0.83, 0.88] | 0.143 [0.12, 0.17] | 0.860 [0.84, 0.88] | none‡ | none‡ |
| Regex + tagger + TF-IDF | none | 0.678 [0.65, 0.70] | 0.678 [0.65, 0.70] | 0.853 [0.83, 0.87] | 0.189 [0.16, 0.21] | 0.857 [0.84, 0.87] | none‡ | none‡ |
| Regex + tagger + TF-IDF | adv | 0.678 [0.65, 0.70] | 0.678 [0.65, 0.70] | 0.851 [0.83, 0.87] | 0.213 [0.19, 0.24] | 0.854 [0.84, 0.87] | none‡ | none‡ |
| Regex + tagger + TF-IDF | norm+adv | 0.696 [0.67, 0.72] | 0.696 [0.67, 0.72] | 0.877 [0.86, 0.90] | 0.205 [0.18, 0.23] | 0.872 [0.86, 0.89] | none‡ | none‡ |

R6. External test set. Brackets: 95% interval; resampled unit: document, 2,000 clusters of one document.

Own categories: only those that the pipeline can report.

The set has no BUSINESS_CONFIDENTIAL document; macro-F1 is over the categories that occur.

‡ The score has too few steps: every threshold that detects anything gives more false alarms than this.

Bold: best of its column, with an interval that does not overlap that of the second best.

RoBERTa tagger, Regex + tagger, Regex + tagger + TF-IDF: one training seed, so the interval does not cover the variation between training runs.

Not run for lack of GPU time: the three pipelines with the tagger with `norm` alone.

## R7

| Group | Value | Emails | Clusters | External set |
|---|---|---|---|---|
| All |  | 3,507 | 888 | 2,000 |
| Kind and source | Sensitive, inserted text | 1,104 | 368 | – |
| Kind and source | Internal level, inserted text | 120 | 40 | – |
| Kind and source | Sensitive, real Enron email | 39 | 30 | – |
| Kind and source | Sensitive, real CEAS email | 8 | 8 | – |
| Kind and source | Internal level, real CEAS email | 1 | 1 | – |
| Kind and source | Hard negative, inserted text | 276 | 92 | – |
| Kind and source | Look-alike, inserted text | 207 | 69 | – |
| Kind and source | Normal, real Enron email | 1,461 | 124 | – |
| Kind and source | Normal, real CEAS email | 291 | 187 | – |
| Category | CREDENTIAL | 323 | 109 | 226 |
| Category | FINANCIAL | 368 | 124 | 321 |
| Category | PERSONAL_ID | 419 | 158 | 681 |
| Category | BUSINESS_CONFIDENTIAL | 319 | 110 | 0 |
| Category | NON_SENSITIVE | 2,235 | 472 | 1,000 |
| Category | more than one | 157 | 53 | 227 |
| Level | Public | 2,235 | 472 | 1,000 |
| Level | Internal | 121 | 41 | 0 |
| Level | Confidential | 521 | 196 | 464 |
| Level | Restricted | 630 | 212 | 536 |

R7. The two test sets.

An email with several categories counts in each. A cluster can hold several kinds.

## R7b

| Hand check | Result |
|---|---|
| Randomly drawn emails read | 200 |
| Wrong labels among them | 0 |
| Label error rate | 0.000 [0.00, 0.02] |
| Emails with a disputed label read, outside the error rate | 12 |
| Labels changed | 12 |
| Reviewers | 1 |
| Cohen's kappa | not available, one reviewer |

R7b. Hand check of the labels.

## R8

| Metric | Pipeline | v1 | v2 | Width of the v1 interval | Width of the v2 interval |
|---|---|---|---|---|---|
| Detection rate | Regex | 0.625 [0.25, 1.00] | 0.540 [0.49, 0.59] | 0.75 | 0.09 |
| Detection rate | Presidio | 0.375 [0.00, 0.75] | 0.172 [0.14, 0.21] | 0.75 | 0.07 |
| Detection rate | TF-IDF | 0.660 [0.33, 0.99] | 0.804 [0.77, 0.84] | 0.66 | 0.07 |
| Detection rate | RoBERTa tagger | 0.938 [0.83, 1.00] | 0.898 [0.87, 0.92] | 0.17 | 0.05 |
| Detection rate | Regex + tagger | 0.958 [0.87, 1.00] | 0.921 [0.90, 0.94] | 0.13 | 0.05 |
| Detection rate | Regex + tagger + TF-IDF | 0.972 [0.91, 1.00] | 0.967 [0.95, 0.98] | 0.09 | 0.03 |
| False-alarm rate | Regex | 0.016 [0.00, 0.05] | 0.098 [0.08, 0.12] | 0.05 | 0.04 |
| False-alarm rate | Presidio | 0.008 [0.00, 0.04] | 0.069 [0.05, 0.09] | 0.04 | 0.04 |
| False-alarm rate | TF-IDF | 0.033 [0.00, 0.06] | 0.082 [0.06, 0.10] | 0.06 | 0.04 |
| False-alarm rate | RoBERTa tagger | 0.163 [0.00, 0.41] | 0.043 [0.03, 0.06] | 0.41 | 0.03 |
| False-alarm rate | Regex + tagger | 0.179 [0.01, 0.43] | 0.137 [0.11, 0.17] | 0.42 | 0.05 |
| False-alarm rate | Regex + tagger + TF-IDF | 0.195 [0.02, 0.44] | 0.198 [0.17, 0.23] | 0.42 | 0.07 |
| Macro-F1 | Regex | 0.660 [0.33, 0.99] | 0.558 [0.52, 0.59] | 0.66 | 0.07 |
| Macro-F1 | Presidio | 0.364 [0.00, 0.62] | 0.201 [0.17, 0.23] | 0.62 | 0.06 |
| Macro-F1 | TF-IDF | 0.688 [0.49, 0.98] | 0.760 [0.73, 0.79] | 0.49 | 0.05 |
| Macro-F1 | RoBERTa tagger | 0.916 [0.80, 1.00] | 0.860 [0.83, 0.88] | 0.20 | 0.05 |
| Macro-F1 | Regex + tagger | 0.917 [0.81, 1.00] | 0.819 [0.79, 0.84] | 0.19 | 0.05 |
| Macro-F1 | Regex + tagger + TF-IDF | 0.915 [0.81, 0.99] | 0.779 [0.75, 0.80] | 0.18 | 0.05 |

R8. v1's headline clean results beside v2, no defence. Brackets: 95% interval; resampled unit: template in v1, cluster in v2 (888 clusters).

The numbers differ in data, split and interval method: v1 is one test split, v2 cross-validation on other emails. They show how firm each result is, not a change of the detectors.

RoBERTa tagger, Regex + tagger, Regex + tagger + TF-IDF: one training seed, so the interval does not cover the variation between training runs.

## R9

| Pipeline | Defence | Metric | Emails of fold | Group | Number of emails | First training | Second training | Same outcome |
|---|---|---|---|---|---|---|---|---|
| RoBERTa tagger | none | Detection rate | 0 | Clean sensitive emails | 254 | 0.902 | 0.898 | 0.949 |
| RoBERTa tagger | none | False-alarm rate | 0 | Clean normal emails | 448 | 0.036 | 0.045 | 0.982 |
| RoBERTa tagger | none | Attacked detection rate | 0 | Attacks that adversarial training may use | 1,726 | 0.561 | 0.524 | 0.917 |
| RoBERTa tagger | none | Attacked detection rate | 0 | Attacks held out | 885 | 0.464 | 0.444 | 0.914 |
| RoBERTa tagger | none | Attacked detection rate | 0 | Attacks post_freeze | 1,290 | 0.364 | 0.328 | 0.929 |
| Regex + tagger | none | Detection rate | 0 | Clean sensitive emails | 254 | 0.917 | 0.925 | 0.961 |
| Regex + tagger | none | False-alarm rate | 0 | Clean normal emails | 448 | 0.129 | 0.138 | 0.982 |
| Regex + tagger | none | Attacked detection rate | 0 | Attacks that adversarial training may use | 1,726 | 0.615 | 0.582 | 0.924 |
| Regex + tagger | none | Attacked detection rate | 0 | Attacks held out | 885 | 0.490 | 0.476 | 0.924 |
| Regex + tagger | none | Attacked detection rate | 0 | Attacks post_freeze | 1,290 | 0.410 | 0.389 | 0.951 |

R9. The same model trained twice with the same seed.

GPU training is not exactly repeatable. All other tables use the first training. One fold only, so this shows that the variation exists, not how large it is on average.

RoBERTa tagger, Regex + tagger: one training seed, so the interval does not cover the variation between training runs.
