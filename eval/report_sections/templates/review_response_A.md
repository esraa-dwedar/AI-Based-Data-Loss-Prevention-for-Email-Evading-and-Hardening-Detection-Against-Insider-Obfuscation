<!-- Numbers in double braces are filled by code. Regex + tagger is used throughout because the
     review quotes its v1 numbers. -->
# Response to the review: data, evaluation and statistics

**Point 1, the evidence base is too small.** The review asked for hundreds of independently written, human-checked scenarios
in real emails, a second test set, and cross-validation as the main result. We built a new dataset of {{data.emails}} emails
from {{data.scenarios}} new scenarios and real Enron and CEAS emails. It has {{data.clusters}} clusters, of which
{{data.sensitive_clusters}} contain sensitive emails; the v1 test split had {{data.v1_test_templates}} sensitive templates. A
check of {{hand_check.sample}} random emails gave a label error rate of {{hand_check.error_rate}}. {{hand_check.agreement}} All
main results now come from {{set.folds}}-fold cross-validation, and {{data.external}} documents by other authors form a second
test set. For Regex + tagger without a defence, the detection rate is {{clean.regex+tagger.none.tpr}} on the main set and
{{external.regex+tagger.none.tpr}} on the second set. The width of the first interval was {{v1.regex+tagger.tpr.width}} in v1
and is {{v2.regex+tagger.tpr.width}} now (Tables R1, R6, R7 and R8, Figure 5). One weakness remains: the scenarios were written
by a language model, not taken from real leaks.

**Point 5, the evasion metric.** The review pointed out that evasion was measured only on emails caught without an attack,
which favours detectors that flag more. Our main measure is now the share of all attacked emails that are detected, by attack
family and group, with the old measure beside it (Table R3, Figure 4). On the attacks held out from training, Regex + tagger
detected {{cost.regex+tagger.norm+adv-none.attacked_detection_heldout_v1.second}} of the attacked emails without a defence and
{{cost.regex+tagger.norm+adv-none.attacked_detection_heldout_v1.first}} with normalisation and adversarial training, a
difference of {{cost.regex+tagger.norm+adv-none.attacked_detection_heldout_v1}} (Table R5). To compare detectors at the same
false-alarm rate, we added ROC curves (Figure 1) and matched thresholds: at a false-alarm rate of 1%, the tagger alone detects
{{clean.tagger.none.tpr_at_fpr_1pct}} of the sensitive emails (Table R1). The scores of Regex + tagger have too few steps to
reach that rate. One weakness remains: the paraphrase attacks M1
and M2 are not scored on the new data.

**Point 6, false-alarm rates are not deployable.** The review showed that precision is very low when few emails are
sensitive, and asked for false alarms by source. We now report the precision for realistic shares of sensitive email. If 1% of all
email is sensitive, the precision of Regex + tagger is {{clean.regex+tagger.none.precision_at_1pct}} (Table R1, Figure 3).
Its false-alarm rate is {{false_alarms.regex+tagger.none.real_negative.enron_clean}} on real Enron emails,
{{false_alarms.regex+tagger.none.real_negative.ceas_legit}} on real CEAS emails,
{{false_alarms.regex+tagger.none.hard_negative.enron_injected}} on hard negatives and
{{false_alarms.regex+tagger.none.lookalike.enron_injected}} on look-alikes (Table R2). We no longer remove real emails that look
sensitive. The synthetic everyday emails of v1 were replaced by real ones, so they have no row of their own. One weakness
remains: at this precision, most alarms would still be false.

**Point 7, the cost of hardening.** The review asked for cross-validation of the hardened settings, several seeds, and a direct
test of `norm+adv` against `adv`. The settings now run on the same folds and are compared by paired tests (Table R5). For Regex + tagger, adversarial training changed the clean detection rate by
{{cost.regex+tagger.adv-none.tpr}}, which is {{cost.regex+tagger.adv-none.tpr.verdict}}. On the held-out attacks, `norm+adv`
differed from `adv` by {{cost.regex+tagger.norm+adv-adv.attacked_detection_heldout_v1}}, which is
{{cost.regex+tagger.norm+adv-adv.attacked_detection_heldout_v1.verdict}}. Normalisation therefore made the
hardened tagger less robust, not more. One weakness remains: our GPU time allowed only one training seed for the tagger, and
training one fold again with the same seed gave a slightly different model (Table R9). For lack of GPU time, we also did not run the
tagger with normalisation alone. On the external set, Regex + tagger detected {{external.regex+tagger.none.tpr}} without a defence,
{{external.regex+tagger.adv.tpr}} with `adv` and {{external.regex+tagger.norm+adv.tpr}} with `norm+adv`; we did not test these differences.

**Statistics.** The review noted that a percentile bootstrap over so few clusters gives intervals that are too narrow, and that
the TF-IDF settings lay at the edge of their grid. We now use a two-stage cluster bootstrap, a permutation test over whole
clusters, and Holm's correction. In a simulation with a known rate, intervals of nominally 95% contained the true value in
{{coverage.v2}} of cases with {{coverage.v2.clusters}} clusters, but only in {{coverage.v1}} with the {{coverage.v1.clusters}}
clusters and the method of v1 (Evaluation method section). We widened the TF-IDF grid and now tune the regularisation and the
thresholds together; {{tfidf.fits_at_edge}} of {{tfidf.fits}} fits still chose a value at an edge. One weakness remains:
scenarios count as independent although their carrier emails can come from the same mailbox.
