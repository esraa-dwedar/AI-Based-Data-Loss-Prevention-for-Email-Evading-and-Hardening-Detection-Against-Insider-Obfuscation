# Response to the review: data, evaluation and statistics

**Point 1, the evidence base is too small.** The review asked for hundreds of independently written, human-checked scenarios
in real emails, a second test set, and cross-validation as the main result. We built a new dataset of 3,507 emails
from 569 new scenarios and real Enron and CEAS emails. It has 888 clusters, of which
447 contain sensitive emails; the v1 test split had 8 sensitive templates. A
check of 200 random emails gave a label error rate of 0.000 [0.00, 0.02]. There was one reviewer, so we cannot report agreement between reviewers. All
main results now come from 5-fold cross-validation, and 2,000 documents by other authors form a second
test set. For Regex + tagger without a defence, the detection rate is 0.921 [0.90, 0.94] on the main set and
0.815 [0.79, 0.84] on the second set. The width of the first interval was 0.13 in v1
and is 0.05 now (Tables R1, R6, R7 and R8, Figure 5). One weakness remains: the scenarios were written
by a language model, not taken from real leaks.

**Point 5, the evasion metric.** The review pointed out that evasion was measured only on emails caught without an attack,
which favours detectors that flag more. Our main measure is now the share of all attacked emails that are detected, by attack
family and group, with the old measure beside it (Table R3, Figure 4). On the attacks held out from training, Regex + tagger
detected 0.476 of the attacked emails without a defence and
0.853 with normalisation and adversarial training, a
difference of +0.376 [+0.35, +0.40], corrected p = 0.008 (Table R5). To compare detectors at the same
false-alarm rate, we added ROC curves (Figure 1) and matched thresholds: at a false-alarm rate of 1%, the tagger alone detects
0.675 [0.48, 0.79] of the sensitive emails (Table R1). The scores of Regex + tagger have too few steps to
reach that rate. One weakness remains: the paraphrase attacks M1
and M2 are not scored on the new data.

**Point 6, false-alarm rates are not deployable.** The review showed that precision is very low when few emails are
sensitive, and asked for false alarms by source. We now report the precision for realistic shares of sensitive email. If 1% of all
email is sensitive, the precision of Regex + tagger is 0.063 [0.05, 0.08] (Table R1, Figure 3).
Its false-alarm rate is 0.042 [0.03, 0.06] on real Enron emails,
0.471 [0.39, 0.55] on real CEAS emails,
0.203 [0.13, 0.29] on hard negatives and
0.251 [0.16, 0.35] on look-alikes (Table R2). We no longer remove real emails that look
sensitive. The synthetic everyday emails of v1 were replaced by real ones, so they have no row of their own. One weakness
remains: at this precision, most alarms would still be false.

**Point 7, the cost of hardening.** The review asked for cross-validation of the hardened settings, several seeds, and a direct
test of `norm+adv` against `adv`. The settings now run on the same folds and are compared by paired tests (Table R5). For Regex + tagger, adversarial training changed the clean detection rate by
+0.002 [−0.01, +0.02], corrected p = 1.000, which is not significant. On the held-out attacks, `norm+adv`
differed from `adv` by −0.105 [−0.12, −0.09], corrected p = 0.008, which is
significant. Normalisation therefore made the
hardened tagger less robust, not more. One weakness remains: our GPU time allowed only one training seed for the tagger, and
training one fold again with the same seed gave a slightly different model (Table R9). For lack of GPU time, we also did not run the
tagger with normalisation alone. On the external set, Regex + tagger detected 0.815 [0.79, 0.84] without a defence,
0.810 [0.78, 0.83] with `adv` and 0.856 [0.83, 0.88] with `norm+adv`; we did not test these differences.

**Statistics.** The review noted that a percentile bootstrap over so few clusters gives intervals that are too narrow, and that
the TF-IDF settings lay at the edge of their grid. We now use a two-stage cluster bootstrap, a permutation test over whole
clusters, and Holm's correction. In a simulation with a known rate, intervals of nominally 95% contained the true value in
0.970 of cases with 300 clusters, but only in 0.860 with the 8
clusters and the method of v1 (Evaluation method section). We widened the TF-IDF grid and now tune the regularisation and the
thresholds together; 0 of 18 fits still chose a value at an edge. One weakness remains:
scenarios count as independent although their carrier emails can come from the same mailbox.
