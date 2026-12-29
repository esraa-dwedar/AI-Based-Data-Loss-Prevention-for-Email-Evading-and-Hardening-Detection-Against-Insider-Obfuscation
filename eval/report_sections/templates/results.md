<!-- Edit this template, then run python eval/sections.py. Numbers in double braces are filled by code. Sentences with a
     direction or a verdict were written after looking at the final run: read them again if the run changes. -->
# Results

All results in this section are out-of-fold results on the main set, except those of the external test. Brackets give 95%
intervals. A difference is called significant only if its corrected p-value is below 0.05.

## Clean emails

**The RoBERTa tagger was the best single detector on clean email, with more detected emails and fewer false alarms than both
TF-IDF and Regex, but at a realistic share of sensitive email most of its alarms would still be false.** Without a defence, it
detected {{clean.tagger.none.tpr}} of the sensitive emails with a false-alarm rate of {{clean.tagger.none.fpr}} (Table R1).
TF-IDF detected {{clean.tfidf.none.tpr}} and Regex {{clean.regex.none.tpr}}, with false-alarm rates of
{{clean.tfidf.none.fpr}} and {{clean.regex.none.fpr}}. Macro-F1 was {{clean.tagger.none.macro_f1}} for the tagger,
{{clean.tfidf.none.macro_f1}} for TF-IDF and {{clean.regex.none.macro_f1}} for Regex. Against TF-IDF, the difference in the
detection rate is {{pair.tagger-tfidf.tpr.verdict}} ({{pair.tagger-tfidf.tpr}}; Table R1c), and so is that in the
false-alarm rate ({{pair.tagger-tfidf.fpr}}). Against Regex, both differences are significant as well. TF-IDF detected more than
Regex ({{pair.tfidf-regex.tpr}}), and the difference between their false-alarm rates is {{pair.tfidf-regex.fpr.verdict}}.

Combinations detected more, at a price. Regex + tagger detected {{clean.regex+tagger.none.tpr}} of the sensitive emails, but its
false-alarm rate was {{clean.regex+tagger.none.fpr}}. Compared with the tagger alone, the detection rate changed by
{{pair.regex+tagger-tagger.tpr}} and the false-alarm rate by {{pair.regex+tagger-tagger.fpr}}. Regex + tagger + TF-IDF
had the highest detection rate, {{clean.regex+tagger+tfidf.none.tpr}}, and the highest false-alarm rate,
{{clean.regex+tagger+tfidf.none.fpr}}. Presidio detected only {{clean.presidio.none.tpr}}; it can report two of the four
categories. Adding it to Regex made a difference in the detection rate that is {{pair.regex+presidio-regex.tpr.verdict}}
({{pair.regex+presidio-regex.tpr}}). The detector detect-secrets raised no false alarm, but it looks only for credentials and found
{{clean.detect_secrets.none.tpr}} of the sensitive emails. Decoding did not change any clean result.

At matched false-alarm rates, the tagger detected {{clean.tagger.none.tpr_at_fpr_1pct}} at 1% and
{{clean.tagger.none.tpr_at_fpr_5pct}} at 5%, and TF-IDF {{clean.tfidf.none.tpr_at_fpr_1pct}} and
{{clean.tfidf.none.tpr_at_fpr_5pct}} (Figure 1). Regex, Presidio and the combinations with Regex give too few different scores
to reach either rate. If 1% of all email is sensitive, the precision was {{clean.tagger.none.precision_at_1pct}} for the tagger,
{{clean.tfidf.none.precision_at_1pct}} for TF-IDF and {{clean.regex.none.precision_at_1pct}} for Regex, so most of their alarms
would be false (Figure 3).

The low false-alarm rates of v1 did not hold for the detectors without the tagger (Table R8, Figure 5). They were
{{v1.regex.fpr}} for Regex, {{v1.presidio.fpr}} for Presidio and {{v1.tfidf.fpr}} for TF-IDF, and the new rates of
{{v2.regex.fpr}}, {{v2.presidio.fpr}} and {{v2.tfidf.fpr}} all lie above those intervals. For the tagger, v1 could not say much:
its interval was {{v1.tagger.fpr}}, and the new rate is {{v2.tagger.fpr}}. The macro-F1 of Regex + tagger + TF-IDF was
{{v1.regex+tagger+tfidf.macro_f1}} in v1 and is now below that interval, at {{v2.regex+tagger+tfidf.macro_f1}}. The other
detection rates and macro-F1 scores lie inside the v1 intervals, but only because those were very wide. The data differ, so this is
not a change of the detectors.

## False alarms by origin

**The average false-alarm rate hides opposite weaknesses: the rules failed on real business mail, the trained detectors on
invented text that resembles a leak.** Regex raised an alarm on {{false_alarms.regex.none.real_negative.ceas_legit}} of the
normal CEAS emails but only on {{false_alarms.regex.none.real_negative.enron_clean}} of the normal Enron emails (Table R2).
Almost all alarms on CEAS emails were for personal data. Presidio showed the same pattern, and Regex + tagger inherited it from the rules
({{false_alarms.regex+tagger.none.real_negative.ceas_legit}} on CEAS emails).

The tagger alone raised an alarm on {{false_alarms.tagger.none.real_negative.ceas_legit}} of the CEAS emails and
{{false_alarms.tagger.none.real_negative.enron_clean}} of the Enron emails, but on
{{false_alarms.tagger.none.hard_negative.enron_injected}} of the hard negatives and
{{false_alarms.tagger.none.lookalike.enron_injected}} of the look-alikes. TF-IDF had the same weakness, with
{{false_alarms.tfidf.none.hard_negative.enron_injected}} and {{false_alarms.tfidf.none.lookalike.enron_injected}}. The rate in
use would therefore depend on the mix of email. We did not test the differences between origins.

## Attacks

**Simple edits hid many secrets from every undefended pipeline, and the best detector on clean email was not the most
robust one.** On the held-out attacks, the tagger without a defence detected only
{{pair.tagger-tfidf.attacked_detection_heldout_v1.first}} of the attacked emails, TF-IDF
{{pair.tagger-tfidf.attacked_detection_heldout_v1.second}} and Regex
{{pair.tfidf-regex.attacked_detection_heldout_v1.second}} (Table R3e). The difference between the tagger and TF-IDF is
{{pair.tagger-tfidf.attacked_detection_heldout_v1.verdict}} ({{pair.tagger-tfidf.attacked_detection_heldout_v1}}; Table R1c).
On the attacks of the group `post_freeze`, the three detected {{pair.tagger-tfidf.attacked_detection_post_freeze.first}},
{{pair.tagger-tfidf.attacked_detection_post_freeze.second}} and {{pair.tfidf-regex.attacked_detection_post_freeze.second}}.

The families differed strongly (Tables R3a to R3c, Figure 4). Zero-width characters (C5) reduced the tagger to
{{attacked.tagger.none.heldout_v1.Character.attacked_detection_rate}} and TF-IDF to
{{attacked.tfidf.none.heldout_v1.Character.attacked_detection_rate}}. Normalisation raised TF-IDF to
{{attacked.tfidf.norm.heldout_v1.Character.attacked_detection_rate}}, and adversarial training raised the tagger to
{{attacked.tagger.adv.heldout_v1.Character.attacked_detection_rate}}.

Filler text (S3) reduced Regex to {{attacked.regex.none.heldout_v1.Structural.attacked_detection_rate}}, the tagger to
{{attacked.tagger.none.heldout_v1.Structural.attacked_detection_rate}} and TF-IDF to
{{attacked.tfidf.none.heldout_v1.Structural.attacked_detection_rate}}. No defence helped TF-IDF much here. The tagger recovered
to {{attacked.tagger.adv.heldout_v1.Structural.attacked_detection_rate}} with `adv`, but only to
{{attacked.tagger.norm+adv.heldout_v1.Structural.attacked_detection_rate}} with `norm+adv`.

Moving the secret into a table row (P4) had little effect on Regex and TF-IDF. It reduced the tagger to
{{attacked.tagger.none.post_freeze.Structural.attacked_detection_rate}}, and neither defence repaired this: the rate was
{{attacked.tagger.adv.post_freeze.Structural.attacked_detection_rate}} with `adv` and
{{attacked.tagger.norm+adv.post_freeze.Structural.attacked_detection_rate}} with `norm+adv`. Synonym replacement (M3) had no
visible effect on the tagger, which still detected {{attacked.tagger.none.heldout_v1.Semantic.attacked_detection_rate}}.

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

**Adversarial training made the tagger robust to most attacks without a measurable cost on clean email, and adding
normalisation to it made the tagger less robust, not more.** With `adv`, the tagger detected
{{cost.tagger.adv-none.attacked_detection_heldout_v1.first}} of the emails with held-out attacks, a
{{cost.tagger.adv-none.attacked_detection_heldout_v1.verdict}} change of
{{cost.tagger.adv-none.attacked_detection_heldout_v1}} (Table R5). On `post_freeze`, the change is
{{cost.tagger.adv-none.attacked_detection_post_freeze}}. We found no significant change of its detection rate
({{cost.tagger.adv-none.tpr}}), false-alarm rate or macro-F1 on clean email.

With `norm+adv`, the tagger also gained ({{cost.tagger.norm+adv-none.attacked_detection_heldout_v1}}), but less. In the direct
test, `norm+adv` changed its detection rate on the held-out attacks by
{{cost.tagger.norm+adv-adv.attacked_detection_heldout_v1}} compared with `adv`, and on `post_freeze` by
{{cost.tagger.norm+adv-adv.attacked_detection_post_freeze}}. Both changes are significant, and Regex + tagger showed the same.
We do not know the cause. Each setting was trained once, so part of the difference can come from the training run.

For TF-IDF the order was the opposite. `norm+adv` changed its detection rate on the held-out attacks by
{{cost.tfidf.norm+adv-none.attacked_detection_heldout_v1}}, and by {{cost.tfidf.norm+adv-adv.attacked_detection_heldout_v1}}
compared with `adv`. The cost was a small loss of macro-F1 ({{cost.tfidf.norm+adv-none.macro_f1}}); the change of the
false-alarm rate is {{cost.tfidf.norm+adv-none.fpr.verdict}} ({{cost.tfidf.norm+adv-none.fpr}}). Normalisation alone gained almost as
much ({{cost.tfidf.norm-none.attacked_detection_heldout_v1}}), and we found no significant change on clean email. We did not
test `norm+adv` against `norm`.

The size of these effects should be read with care, because the training of the tagger is not exactly repeatable. We trained
the undefended tagger of one fold twice with the same seed (Table R9). The two models detected
{{repeat.tagger.heldout_v1.first}} and {{repeat.tagger.heldout_v1.repeat}} of the emails with held-out attacks, and
{{repeat.tagger.clean_sensitive.first}} and {{repeat.tagger.clean_sensitive.repeat}} of the clean sensitive emails. The gain from
`adv` is far larger than that.

One v1 conclusion did not hold: v1 found no significant effect of adversarial training alone on TF-IDF against held-out
attacks. With more data and the new measure, the change is
{{cost.tfidf.adv-none.attacked_detection_heldout_v1.verdict}} ({{cost.tfidf.adv-none.attacked_detection_heldout_v1}}). For the
rule-based detectors, normalisation raised the detection rate of Regex on held-out attacks by
{{cost.regex.norm-none.attacked_detection_heldout_v1}}, with no significant change on clean email (Table R5b).

## External test

**The advantage of the trained detectors did not carry over to documents by other authors, where the rules detected more. Regex +
tagger gave the best balance there.** Without a defence, the tagger detected {{external.tagger.none.tpr}} of the sensitive
documents of the external set, TF-IDF {{external.tfidf.none.tpr}} and Regex {{external.regex.none.tpr}} (Table R6). The tagger raised few false alarms
({{external.tagger.none.fpr}}); the rates of TF-IDF and Regex were {{external.tfidf.none.fpr}} and
{{external.regex.none.fpr}}. Regex + tagger detected {{external.regex+tagger.none.tpr}} with a false-alarm rate of
{{external.regex+tagger.none.fpr}}, and had the highest macro-F1 of the undefended pipelines ({{external.regex+tagger.none.macro_f1}}), closely followed by Regex + tagger + TF-IDF
({{external.regex+tagger+tfidf.none.macro_f1}}). We did not test
these differences, but the intervals of the detection rates of the tagger, TF-IDF and Regex do not overlap. The trained detectors probably learned the
wording of our scenarios as well as general signs of sensitive content. Their results on the main set are therefore probably too
optimistic for text from other sources.

The external documents were not attacked, so here the defences can only show their effect on normal text. The tagger detected
{{external.tagger.adv.tpr}} with `adv` and {{external.tagger.norm+adv.tpr}} with `norm+adv`, with false-alarm rates of
{{external.tagger.adv.fpr}} and {{external.tagger.norm+adv.fpr}}. Regex + tagger detected {{external.regex+tagger.adv.tpr}} and
{{external.regex+tagger.norm+adv.tpr}}. The effect of hardening on the tagger was therefore not consistent: its detection rate was lower than without a defence with
`adv` and higher with `norm+adv`. We do not attribute these changes to the defences: we did not test the differences, each setting
was trained only once, and repeated training gives different models (Table R9). Even the best of the three taggers detected less than
Regex. TF-IDF did not gain from hardening: its detection rate was {{external.tfidf.norm+adv.tpr}} with `norm+adv`.

The external set is also synthetic, consists of documents rather than emails, and has no confidential business content, so it tests only part of the task.

## Limitations

The scenarios were written by a language model, and the external set is synthetic too, so the results may differ on real leaks. The
tagger was trained with one seed, and its intervals do not cover the variation between training runs. The paraphrase attacks M1
and M2 are not scored, and the adaptive attack was not run against the pipelines with the tagger. For lack of GPU time, we also did not run
the tagger with normalisation alone.
