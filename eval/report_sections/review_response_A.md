# Response to the review: data, evaluation and statistics

**Point 1, the evidence base is too small.** The review asked for hundreds of independently written, human-checked scenarios
in real emails, a second test set, and cross-validation as the main result. We built a new dataset of 3,507 emails
from 569 new scenarios and real Enron and CEAS emails. It has 888 clusters, of which
440 contain sensitive emails; the v1 test split had 8 sensitive templates. A
check of **[TO FILL: hand_check.sample]** random emails gave a label error rate of **[TO FILL: hand_check.error_rate]**. **[TO FILL: hand_check.agreement]** All
main results now come from 5-fold cross-validation, and 2,000 documents by other authors form a second
test set. For Regex + tagger without a defence, the detection rate is **[TO FILL: clean.regex+tagger.none.tpr]** on the main set and
**[TO FILL: external.regex+tagger.none.tpr]** on the second set. The width of the first interval was **[TO FILL: v1.regex+tagger.tpr.width]** in v1
and is **[TO FILL: v2.regex+tagger.tpr.width]** now (Tables R1, R6, R7 and R8, Figure 5). One weakness remains: the scenarios were written
by a language model, not taken from real leaks.

**Point 5, the evasion metric.** The review pointed out that evasion was measured only on emails caught without an attack,
which favours detectors that flag more. Our main measure is now the share of all attacked emails that are detected, by attack
family and group, with the old measure beside it (Table R3, Figure 4). On the attacks held out from training, Regex + tagger
detected **[TO FILL: cost.regex+tagger.norm+adv-none.attacked_detection_heldout_v1.second]** of the attacked emails without a defence and
**[TO FILL: cost.regex+tagger.norm+adv-none.attacked_detection_heldout_v1.first]** with normalisation and adversarial training, a
difference of **[TO FILL: cost.regex+tagger.norm+adv-none.attacked_detection_heldout_v1]** (Table R5). To compare detectors at the same
false-alarm rate, we added ROC curves (Figure 1) and matched thresholds: at a false-alarm rate of 1%, Regex + tagger detects
**[TO FILL: clean.regex+tagger.none.tpr_at_fpr_1pct]** of the sensitive emails (Table R1). One weakness remains: the paraphrase attacks M1
and M2 are not scored on the new data.

**Point 6, false-alarm rates are not deployable.** The review showed that precision is very low when few emails are
sensitive, and asked for false alarms by source. We now report the precision for realistic shares of sensitive email. If 1% of all
email is sensitive, the precision of Regex + tagger is **[TO FILL: clean.regex+tagger.none.precision_at_1pct]** (Table R1, Figure 3).
Its false-alarm rate is **[TO FILL: false_alarms.regex+tagger.none.real_negative.enron_clean]** on real Enron emails,
**[TO FILL: false_alarms.regex+tagger.none.real_negative.ceas_legit]** on real CEAS emails,
**[TO FILL: false_alarms.regex+tagger.none.hard_negative.enron_injected]** on hard negatives and
**[TO FILL: false_alarms.regex+tagger.none.lookalike.enron_injected]** on look-alikes (Table R2). We no longer remove real emails that look
sensitive. The synthetic everyday emails of v1 were replaced by real ones, so they have no row of their own. One weakness
remains: at this precision, most alarms would still be false. **Point 7, the cost of hardening.** The review asked for cross-validation of the hardened settings, several seeds, and a direct
test of `norm+adv` against `adv`. All four settings now run on the same folds with 3 seeds and are compared by
paired tests (Table R5). For Regex + tagger, adversarial training changed the clean detection rate by
**[TO FILL: cost.regex+tagger.adv-none.tpr]**, which is **[TO FILL: cost.regex+tagger.adv-none.tpr.verdict]**. On the held-out attacks, `norm+adv`
differed from `adv` by **[TO FILL: cost.regex+tagger.norm+adv-adv.attacked_detection_heldout_v1]**, which is
**[TO FILL: cost.regex+tagger.norm+adv-adv.attacked_detection_heldout_v1.verdict]**. One weakness remains: the attacked training copies are
the same for every seed, so the spread over seeds is probably somewhat too small.

**Statistics.** The review noted that a percentile bootstrap over so few clusters gives intervals that are too narrow, and that
the TF-IDF settings lay at the edge of their grid. We now use a two-stage cluster bootstrap, a permutation test over whole
clusters, and Holm's correction. In a simulation with a known rate, intervals of nominally 95% contained the true value in
0.970 of cases with 300 clusters, but only in 0.860 with the 8
clusters and the method of v1 (Evaluation method section). We widened the TF-IDF grid and now tune the regularisation and the
thresholds together; **[TO FILL: tfidf.fits_at_edge]** of **[TO FILL: tfidf.fits]** fits still chose a value at an edge. One weakness remains:
scenarios count as independent although their carrier emails can come from the same mailbox.
