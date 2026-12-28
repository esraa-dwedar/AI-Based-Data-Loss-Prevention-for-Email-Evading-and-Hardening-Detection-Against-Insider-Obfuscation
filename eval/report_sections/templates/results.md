<!-- Numbers in double braces are filled by code. Comments that start with TAGGER mark where the results of the pipelines with
     the tagger go; every sentence that names a "best" pipeline must be read again when they are in. Sentences with a direction
     or a verdict were written after looking at the CPU half of the final run. -->
# Results

All results in this section are out-of-fold results on the main set, except those of the external test. Brackets give 95%
intervals. A difference is called significant only if its corrected p-value is below 0.05.

## Clean emails

**TF-IDF detected more sensitive emails than the rule-based detectors, without significantly more false alarms, but at a
realistic share of sensitive email most of its alarms would be false.** <!-- TAGGER: compare the tagger pipelines first; rewrite the finding. -->
Without a defence, TF-IDF detected {{clean.tfidf.none.tpr}} of the sensitive emails and Regex {{clean.regex.none.tpr}} (Table R1).
The difference is {{pair.tfidf-regex.tpr.verdict}} ({{pair.tfidf-regex.tpr}}; Table R1c). The false-alarm rates were
{{clean.tfidf.none.fpr}} and {{clean.regex.none.fpr}}, and this difference is {{pair.tfidf-regex.fpr.verdict}}. Macro-F1 was
{{clean.tfidf.none.macro_f1}} for TF-IDF and {{clean.regex.none.macro_f1}} for Regex. Presidio detected only
{{clean.presidio.none.tpr}}; it can report two of the four categories. Adding it to Regex made a
difference in the detection rate that is {{pair.regex+presidio-regex.tpr.verdict}} ({{pair.regex+presidio-regex.tpr}}). The detector detect-secrets raised no
false alarm, but it looks only for credentials and found {{clean.detect_secrets.none.tpr}} of the sensitive emails. Decoding
did not change any clean result.

At matched false-alarm rates, TF-IDF detected {{clean.tfidf.none.tpr_at_fpr_1pct}} at 1% and
{{clean.tfidf.none.tpr_at_fpr_5pct}} at 5% (Figure 1). Regex and Presidio give too few different scores to reach either rate.
If 1% of all email is sensitive, the precision was {{clean.tfidf.none.precision_at_1pct}} for TF-IDF and
{{clean.regex.none.precision_at_1pct}} for Regex, so most of their alarms would be false (Figure 3).

The low false-alarm rates of v1 did not hold (Table R8, Figure 5). They were {{v1.regex.fpr}} for Regex, {{v1.presidio.fpr}} for
Presidio and {{v1.tfidf.fpr}} for TF-IDF, and the new rates of {{v2.regex.fpr}}, {{v2.presidio.fpr}} and {{v2.tfidf.fpr}} all lie above
those intervals. The new detection rates and macro-F1 scores of these three lie inside the v1 intervals, but only because those
were very wide. The data differ, so this is not a change of the detectors. <!-- TAGGER: check for its three rows of R8. -->

## False alarms by origin

**The average false-alarm rate hides opposite weaknesses: the rules failed on real business mail, TF-IDF on invented text that
resembles a leak.** <!-- TAGGER: add its row. --> Regex raised an alarm on {{false_alarms.regex.none.real_negative.ceas_legit}} of the normal CEAS emails but only on
{{false_alarms.regex.none.real_negative.enron_clean}} of the normal Enron emails (Table R2). Almost all alarms on CEAS emails were for personal
data. Presidio showed the same pattern. TF-IDF raised an alarm on {{false_alarms.tfidf.none.real_negative.ceas_legit}} of the CEAS emails, but
on {{false_alarms.tfidf.none.hard_negative.enron_injected}} of the hard negatives and
{{false_alarms.tfidf.none.lookalike.enron_injected}} of the look-alikes. The rate in use would therefore depend on the mix of
email. We did not test the differences between origins.

## Attacks

**Simple edits hid many secrets from every undefended pipeline, and the defences helped against some attacks but hardly against
filler text.** <!-- TAGGER: add its numbers per group. --> On the held-out attacks, Regex without a defence detected
{{pair.tfidf-regex.attacked_detection_heldout_v1.second}} of the attacked emails and TF-IDF
{{pair.tfidf-regex.attacked_detection_heldout_v1.first}}, a {{pair.tfidf-regex.attacked_detection_heldout_v1.verdict}}
difference ({{pair.tfidf-regex.attacked_detection_heldout_v1}}; Tables R1c and R3e). On
the attacks of the group `post_freeze`, they detected {{pair.tfidf-regex.attacked_detection_post_freeze.second}} and
{{pair.tfidf-regex.attacked_detection_post_freeze.first}}.

The families differed strongly (Tables R3a to R3c, Figure 4). Zero-width characters (C5) reduced TF-IDF to
{{attacked.tfidf.none.heldout_v1.Character.attacked_detection_rate}}, and normalisation raised this to
{{attacked.tfidf.norm.heldout_v1.Character.attacked_detection_rate}}. Filler text (S3) reduced Regex to
{{attacked.regex.none.heldout_v1.Structural.attacked_detection_rate}} and TF-IDF to
{{attacked.tfidf.none.heldout_v1.Structural.attacked_detection_rate}}. With both defences, TF-IDF still detected only
{{attacked.tfidf.norm+adv.heldout_v1.Structural.attacked_detection_rate}}. Moving the secret into a table row (P4) had
little effect on Regex and TF-IDF.

Conditional evasion, the measure of v1, can give another order. Under synonym replacement (M3), it was lower for Regex
({{attacked.regex.none.heldout_v1.Semantic.conditional_evasion}}) than for TF-IDF
({{attacked.tfidf.none.heldout_v1.Semantic.conditional_evasion}}), although Regex detected
{{attacked.regex.none.heldout_v1.Semantic.attacked_detection_rate}} of the attacked emails and TF-IDF
{{attacked.tfidf.none.heldout_v1.Semantic.attacked_detection_rate}}.

Against Base64 and reversed text, which a person cannot read directly, decoding raised the detection rate of Regex from
{{attacked.regex.none.not_decodable.Encoding.attacked_detection_rate}} to
{{attacked.decode+regex.none.not_decodable.Encoding.attacked_detection_rate}} (Table R3d). The gain came only from Base64. It did
not help against any readable attack.

## Adaptive attacker

**An attacker who sees only the predicted level defeated every pipeline we tested in many cases, and most of the successes
against the rules needed few queries.** The attack turned {{adaptive.regex.none.A1.10}} of the emails that Regex detected into Public within 10
queries and {{adaptive.regex.none.A1.200}} within 200 (Table R4). For TF-IDF, success rose from {{adaptive.tfidf.none.A1.10}} to
{{adaptive.tfidf.none.A1.200}}. After 200 queries, TF-IDF still detected {{adaptive.tfidf.none.A1.200.after}} of all
sensitive emails and Regex {{adaptive.regex.none.A1.200.after}}.

Hardening helped little here. With `norm+adv`, success against TF-IDF at 200 queries was {{adaptive.tfidf.norm+adv.A1.200}}, no
better than without a defence. With `adv` alone it was {{adaptive.tfidf.adv.A1.200}}. We did not test these differences. We
did not run this attack against the pipelines with the tagger, so we cannot say how they would resist it.

## Gain and cost of hardening

**Both defences together made TF-IDF clearly more robust at a small but significant cost on clean email, but normalisation alone
gained almost as much on the held-out attacks without a measurable cost.** <!-- TAGGER: add the tagger pipelines to each comparison below. -->
Compared with no defence, `norm+adv` changed the attacked detection rate of TF-IDF on the held-out attacks by
{{cost.tfidf.norm+adv-none.attacked_detection_heldout_v1}} (Table R5). It changed the false-alarm rate by
{{cost.tfidf.norm+adv-none.fpr}}, and macro-F1 by {{cost.tfidf.norm+adv-none.macro_f1}}. The change of the
false-alarm rate is {{cost.tfidf.norm+adv-none.fpr.verdict}}, and that of macro-F1 is {{cost.tfidf.norm+adv-none.macro_f1.verdict}}.
<!-- CHECK: Holm's correction covers more rows once the tagger is in, so verdicts and the first sentence can change. --> The change of the clean detection rate
is {{cost.tfidf.norm+adv-none.tpr.verdict}}.

In the direct test, the difference between `norm+adv` and `adv` on the held-out attacks is
{{cost.tfidf.norm+adv-adv.attacked_detection_heldout_v1.verdict}} ({{cost.tfidf.norm+adv-adv.attacked_detection_heldout_v1}}). On the group
`post_freeze` it is {{cost.tfidf.norm+adv-adv.attacked_detection_post_freeze.verdict}}
({{cost.tfidf.norm+adv-adv.attacked_detection_post_freeze}}). Normalisation alone changed the detection rate on the held-out attacks
by {{cost.tfidf.norm-none.attacked_detection_heldout_v1}}, and we found no significant change on clean email. We did not test
`norm+adv` against `norm`.

One v1 conclusion did not hold: v1 found no significant effect of adversarial training alone on TF-IDF against held-out
attacks. With more data and the new measure, the change is
{{cost.tfidf.adv-none.attacked_detection_heldout_v1.verdict}} ({{cost.tfidf.adv-none.attacked_detection_heldout_v1}}). For the
rule-based detectors, normalisation raised the detection rate of Regex on held-out attacks by
{{cost.regex.norm-none.attacked_detection_heldout_v1}}, with no significant change on clean email (Table R5b).

## External test

**The advantage of TF-IDF did not carry over to documents by other authors, where the rules detected more.**
<!-- TAGGER: does it transfer? If the external results are missing, say so. --> On the external set, TF-IDF
detected {{external.tfidf.none.tpr}} of the sensitive documents and Regex {{external.regex.none.tpr}}, with false-alarm rates of
{{external.tfidf.none.fpr}} and {{external.regex.none.fpr}} (Table R6). Regex + Presidio detected the most,
{{external.regex+presidio.none.tpr}}. On the main set, TF-IDF was ahead of both. We did not test these differences, but
the intervals of TF-IDF and Regex are far apart. TF-IDF probably learned the wording of our scenarios as well as general signs of sensitive
content. Its results on the main set are therefore probably too optimistic for text from other sources.

Hardening did not help here either: the detection rate of TF-IDF was {{external.tfidf.norm+adv.tpr}} with `norm+adv`. The external set is also
synthetic, consists of documents rather than emails, and has no confidential business content, so it tests only part of the task.
