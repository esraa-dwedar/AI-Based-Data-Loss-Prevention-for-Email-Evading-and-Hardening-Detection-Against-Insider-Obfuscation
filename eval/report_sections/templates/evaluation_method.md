<!-- Edit this template, then run python eval/sections.py. Numbers in double braces are filled by code.
     If the post-freeze attacks are written again after the tag, change the paragraph "Defences and attacks". -->
# Evaluation method

**Cross-validation.** Our main result is a grouped {{set.folds}}-fold cross-validation on the main set. A group, or cluster, is
the three emails made from one scenario, all unmodified Enron emails from one mailbox, or all CEAS emails from one sender
domain. No cluster is divided between folds, and the Enron emails that carry a scenario come only from mailboxes of the same
fold. Neither the wording of a scenario nor the author of an email therefore occurs in both training and test data. We computed
each metric on the predictions of all folds together.

**Training and tuning.** All choices were made inside the training folds. About {{set.inner_share}} of the training clusters of
each kind stopped the training of the RoBERTa tagger early (at most {{set.epochs}} epochs, patience {{set.patience}}). For
TF-IDF, an inner grouped cross-validation chose the regularisation strength C ({{set.C_low}} to {{set.C_high}}) together with
one threshold per category ({{set.t_low}} to {{set.t_high}}). This grid was widened on v1 data and then fixed. Regex, Presidio
and detect-secrets are not trained. TF-IDF training is deterministic. The training of the tagger depends on
a random seed. Because our GPU time was limited, we trained the tagger with one seed ({{set.tagger_seed}}) in every fold. Training on a GPU is not exactly
repeatable even with a fixed seed. We trained one fold twice, which shows that the results vary but not by how much on average.

**Defences and attacks.** We compared no defence, input normalisation (`norm`), adversarial training (`adv`), and both
(`norm+adv`). We report attacks by family in three groups: those that adversarial training may use, those held out from it
since v1, and new ones (P1 to P4, group `post_freeze`). Attacks that a person cannot read without a tool, such as Base64, have
their own table. An attacked email counts only if a program confirmed that the secret can still be read; sensitive
emails without a marked passage were therefore not attacked. The paraphrase attacks
M1 and M2 need a judge instead. No judged copies existed for v2, so they are not scored. The adaptive attacker sees only the
predicted level and may query the detector 10, 50 or 200 times per email. For lack of GPU time, we did not run it against pipelines
with the tagger, and we did not run the tagger with `norm` alone. The two hardened taggers for the external set were trained on the
same type of GPU as the others, with the same code and seed, but in a separate session.

The defence code was fixed with the git tag `defences-frozen`, and every run checks it against the tag. The tagged commit dates
from {{date.frozen}}. The new attacks were committed on {{date.attacks}}, before the tag, but after the last change of the
normalisation and hardening code on {{date.normaliser}}. They are new to the defences, but they were not written after the tag,
as we had planned, and their author is a member of our team.

**Detection and false alarms.** The *detection rate* (TPR) is the share of sensitive emails with a predicted level above Public.
The *false-alarm rate* (FPR) is the share of normal emails for which the system does anything other than allow the email. We
report it separately for each origin of the normal emails. *Macro-F1* is the mean F1 score over the categories, given also over
only those categories that a detector can report. To compare detectors that flag different amounts of email, we give the ROC
curve and the detection rate at false-alarm rates of 1% and 5%, based on the predicted level. These thresholds are chosen on
the test predictions, so they compare detectors and do not predict deployed performance. Sensitive emails are far more common
in our data than in real traffic. We therefore also report the precision if a share π of all email is sensitive, for π = 1%, 5%
and 10%:

precision(π) = π · TPR / (π · TPR + (1 − π) · FPR)

**Robustness.** Our main measure is the *attacked detection rate*: the share of all scored attacked emails that are detected.
In v1 we used *conditional evasion*: of the attacked emails whose original was detected, the share that became Public. That
measure favours detectors that flag more. A detector is not charged for emails that it misses even without an attack, each
detector is measured on different emails, and one that flags everything has an evasion of zero. The two are related by

attacked detection = clean detection · (1 − conditional evasion) + gain,

where the gain is the share of attacked emails that are detected although their original was missed. *Adaptive success* is the
share of the detected sensitive emails that the adaptive attacker turned Public with the secret still readable.

**Statistics.** Emails of one cluster are not independent. Our 95% intervals come from a two-stage bootstrap with
{{set.resamples}} resamples, which draws clusters and then emails within each drawn cluster. All models use the same resamples,
so differences are paired. On simulated clustered data with a known rate, {{coverage.v2}} of {{coverage.sims}} intervals
contained the true rate with {{coverage.v2.clusters}} clusters. With {{coverage.v1.clusters}} clusters and the method of v1,
only {{coverage.v1}} did. For a rate of exactly 0 or 1 we give the Wilson interval. We tested differences with a two-sided
permutation test that swaps two models for whole clusters ({{set.permutations}} permutations) and applied Holm's correction
within each table. We call a difference significant only if the corrected p-value is below 0.05. The intervals cover the
choice of test emails, not that of training emails. They treat scenarios as independent, although two scenarios can have
carrier emails from the same mailbox.
