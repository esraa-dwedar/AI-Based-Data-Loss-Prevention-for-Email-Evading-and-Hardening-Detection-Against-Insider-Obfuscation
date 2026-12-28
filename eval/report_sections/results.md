# Results

All results in this section are out-of-fold results on the main set, except those of the external test. Brackets give 95%
intervals. A difference is called significant only if its corrected p-value is below 0.05.

## Clean emails

**The RoBERTa tagger was the best single detector on clean email, with more detected emails and fewer false alarms than both
TF-IDF and Regex, but at a realistic share of sensitive email most of its alarms would still be false.** Without a defence, it
detected 0.898 [0.87, 0.92] of the sensitive emails with a false-alarm rate of 0.043 [0.03, 0.06] (Table R1).
TF-IDF detected 0.804 [0.77, 0.84] and Regex 0.540 [0.49, 0.59], with false-alarm rates of
0.082 [0.06, 0.10] and 0.098 [0.08, 0.12]. Macro-F1 was 0.860 [0.83, 0.88] for the tagger,
0.760 [0.73, 0.79] for TF-IDF and 0.558 [0.52, 0.59] for Regex. Against TF-IDF, the difference in the
detection rate is significant (+0.094 [+0.06, +0.13], corrected p = 0.027; Table R1c), and so is that in the
false-alarm rate (−0.039 [−0.06, −0.02], corrected p = 0.027). Against Regex, both differences are significant as well. TF-IDF detected more than
Regex (+0.264 [+0.21, +0.31], corrected p = 0.027), and the difference between their false-alarm rates is not significant.

Combinations detected more, at a price. Regex + tagger detected 0.921 [0.90, 0.94] of the sensitive emails, but its
false-alarm rate was 0.137 [0.11, 0.17]. Compared with the tagger alone, the detection rate changed by
+0.023 [+0.01, +0.04], corrected p = 0.027 and the false-alarm rate by +0.094 [+0.08, +0.12], corrected p = 0.027. Regex + tagger + TF-IDF
had the highest detection rate, 0.967 [0.95, 0.98], and the highest false-alarm rate,
0.198 [0.17, 0.23]. Presidio detected only 0.172 [0.14, 0.21]; it can report two of the four
categories. Adding it to Regex made a difference in the detection rate that is not significant
(+0.005 [+0.00, +0.01], corrected p = 1.000). The detector detect-secrets raised no false alarm, but it looks only for credentials and found
0.019 [0.01, 0.03] of the sensitive emails. Decoding did not change any clean result.

At matched false-alarm rates, the tagger detected 0.675 [0.48, 0.79] at 1% and
0.902 [0.86, 0.93] at 5%, and TF-IDF 0.482 [0.42, 0.60] and
0.726 [0.66, 0.78] (Figure 1). Regex, Presidio and the combinations with Regex give too few different scores
to reach either rate. If 1% of all email is sensitive, the precision was 0.174 [0.13, 0.23] for the tagger,
0.090 [0.07, 0.11] for TF-IDF and 0.053 [0.04, 0.07] for Regex, so most of their alarms
would be false (Figure 3).

The low false-alarm rates of v1 did not hold for the detectors without the tagger (Table R8, Figure 5). They were
0.016 [0.00, 0.05] for Regex, 0.008 [0.00, 0.04] for Presidio and 0.033 [0.00, 0.06] for TF-IDF, and the new rates of
0.098 [0.08, 0.12], 0.069 [0.05, 0.09] and 0.082 [0.06, 0.10] all lie above those intervals. For the tagger, v1 could not say much:
its interval was 0.163 [0.00, 0.41], and the new rate is 0.043 [0.03, 0.06]. The macro-F1 of Regex + tagger + TF-IDF was
0.915 [0.81, 0.99] in v1 and is now below that interval, at 0.779 [0.75, 0.80]. The other
detection rates and macro-F1 scores lie inside the v1 intervals, but only because those were very wide. The data differ, so this is
not a change of the detectors.

## False alarms by origin

**The average false-alarm rate hides opposite weaknesses: the rules failed on real business mail, the trained detectors on
invented text that resembles a leak.** Regex raised an alarm on 0.460 [0.38, 0.54] of the
normal CEAS emails but only on 0.041 [0.03, 0.06] of the normal Enron emails (Table R2).
Almost all alarms on CEAS emails were for personal data. Presidio showed the same pattern, and Regex + tagger inherited it from the rules
(0.471 [0.39, 0.55] on CEAS emails).

The tagger alone raised an alarm on 0.017 [0.00, 0.04] of the CEAS emails and
0.005 [0.00, 0.01] of the Enron emails, but on
0.159 [0.09, 0.24] of the hard negatives and
0.193 [0.11, 0.28] of the look-alikes. TF-IDF had the same weakness, with
0.257 [0.19, 0.33] and 0.343 [0.25, 0.44]. The rate in
use would therefore depend on the mix of email. We did not test the differences between origins.

## Attacks

**Simple edits hid many secrets from every undefended pipeline, and the best detector on clean email was not the most
robust one.** On the held-out attacks, the tagger without a defence detected only
0.452 of the attacked emails, TF-IDF
0.625 and Regex
0.221 (Table R3e). The difference between the tagger and TF-IDF is
significant (−0.173 [−0.21, −0.14], corrected p = 0.027; Table R1c).
On the attacks of the group `post_freeze`, the three detected 0.371,
0.587 and 0.249.

The families differed strongly (Tables R3a to R3c, Figure 4). Zero-width characters (C5) reduced the tagger to
0.321 [0.30, 0.34] and TF-IDF to
0.548 [0.51, 0.58]. Normalisation raised TF-IDF to
0.837 [0.81, 0.87], and adversarial training raised the tagger to
0.973 [0.96, 0.98].

Filler text (S3) reduced Regex to 0.025 [0.01, 0.04], the tagger to
0.223 [0.19, 0.26] and TF-IDF to
0.579 [0.54, 0.62]. No defence helped TF-IDF much here. The tagger recovered
to 0.916 [0.89, 0.94] with `adv`, but only to
0.634 [0.59, 0.68] with `norm+adv`.

Moving the secret into a table row (P4) had little effect on Regex and TF-IDF. It reduced the tagger to
0.630 [0.59, 0.67], and neither defence repaired this: the rate was
0.537 [0.49, 0.58] with `adv` and
0.479 [0.43, 0.52] with `norm+adv`. Synonym replacement (M3) had no
visible effect on the tagger, which still detected 0.935 [0.89, 0.97].

Conditional evasion, the measure of v1, can give another order. Under synonym replacement (M3), it was lower for Regex
(0.026 [0.00, 0.07]) than for TF-IDF
(0.077 [0.04, 0.12]), although Regex detected
0.490 [0.40, 0.57] of the attacked emails and TF-IDF
0.811 [0.75, 0.87].

Against Base64 and reversed text, which a person cannot read directly, decoding raised the detection rate of Regex from
0.101 [0.08, 0.13] to
0.307 [0.27, 0.34] (Table R3d). The gain came only from Base64. It did
not help against any readable attack.

## Adaptive attacker

**An attacker who sees only the predicted level defeated every pipeline we tested in many cases, and most of the successes
against the rules needed few queries.** The attack turned 0.619 [0.56, 0.67] of the emails that Regex detected into Public within 10
queries and 0.672 [0.62, 0.73] within 200 (Table R4). For TF-IDF, success rose from 0.163 [0.13, 0.20] to
0.561 [0.52, 0.61]. After 200 queries, TF-IDF still detected 0.356 of all
sensitive emails and Regex 0.177.

Hardening helped little here. With `norm+adv`, success against TF-IDF at 200 queries was 0.578 [0.53, 0.62], no
better than without a defence. With `adv` alone it was 0.458 [0.41, 0.50]. We did not test these differences. We
did not run this attack against the pipelines with the tagger, so we cannot say how they would resist it.

## Gain and cost of hardening

**Adversarial training made the tagger robust to most attacks without a measurable cost on clean email, and adding
normalisation to it made the tagger less robust, not more.** With `adv`, the tagger detected
0.948 of the emails with held-out attacks, a
significant change of
+0.496 [+0.47, +0.52], corrected p = 0.008 (Table R5). On `post_freeze`, the change is
+0.527 [+0.51, +0.55], corrected p = 0.008. We found no significant change of its detection rate
(+0.002 [−0.02, +0.02], corrected p = 1.000), false-alarm rate or macro-F1 on clean email.

With `norm+adv`, the tagger also gained (+0.384 [+0.36, +0.41], corrected p = 0.008), but less. In the direct
test, `norm+adv` changed its detection rate on the held-out attacks by
−0.112 [−0.13, −0.09], corrected p = 0.008 compared with `adv`, and on `post_freeze` by
−0.086 [−0.10, −0.07], corrected p = 0.008. Both changes are significant, and Regex + tagger showed the same.
We do not know the cause. Each setting was trained once, so part of the difference can come from the training run.

For TF-IDF the order was the opposite. `norm+adv` changed its detection rate on the held-out attacks by
+0.147 [+0.13, +0.17], corrected p = 0.008, and by +0.079 [+0.06, +0.10], corrected p = 0.008
compared with `adv`. The cost was a small loss of macro-F1 (−0.024 [−0.04, −0.01], corrected p = 0.008); the change of the
false-alarm rate is not significant (+0.013 [+0.00, +0.02], corrected p = 0.077). Normalisation alone gained almost as
much (+0.139 [+0.12, +0.16], corrected p = 0.008), and we found no significant change on clean email. We did not
test `norm+adv` against `norm`.

The size of these effects should be read with care, because the training of the tagger is not exactly repeatable. We trained
the undefended tagger of one fold twice with the same seed (Table R9). The two models detected
0.464 and 0.444 of the emails with held-out attacks, and
0.902 and 0.898 of the clean sensitive emails. The gain from
`adv` is far larger than that.

One v1 conclusion did not hold: v1 found no significant effect of adversarial training alone on TF-IDF against held-out
attacks. With more data and the new measure, the change is
significant (+0.068 [+0.05, +0.08], corrected p = 0.008). For the
rule-based detectors, normalisation raised the detection rate of Regex on held-out attacks by
+0.204 [+0.18, +0.23], corrected p = 0.004, with no significant change on clean email (Table R5b).

## External test

**The advantage of the trained detectors did not carry over to documents by other authors, where the rules detected more. Regex +
tagger gave the best balance there.** Without a defence, the tagger detected 0.552 [0.52, 0.58] of the sensitive
documents of the external set, TF-IDF 0.400 [0.37, 0.43] and Regex 0.721 [0.69, 0.75] (Table R6). The tagger raised few false alarms
(0.019 [0.01, 0.03]); the rates of TF-IDF and Regex were 0.088 [0.07, 0.11] and
0.112 [0.09, 0.13]. Regex + tagger detected 0.815 [0.79, 0.84] with a false-alarm rate of
0.123 [0.10, 0.14], and had the highest macro-F1 of the undefended pipelines (0.688 [0.66, 0.71]), closely followed by Regex + tagger + TF-IDF
(0.678 [0.65, 0.70]). We did not test
these differences, but the intervals of the detection rates of the tagger, TF-IDF and Regex do not overlap. The trained detectors probably learned the
wording of our scenarios as well as general signs of sensitive content. Their results on the main set are therefore probably too
optimistic for text from other sources.

The external documents were not attacked, so here the defences can only show their effect on normal text. The tagger detected
0.496 [0.47, 0.53] with `adv` and 0.649 [0.62, 0.68] with `norm+adv`, with false-alarm rates of
0.023 [0.01, 0.03] and 0.035 [0.02, 0.05]. Regex + tagger detected 0.810 [0.78, 0.83] and
0.856 [0.83, 0.88]. The effect of hardening on the tagger was therefore not consistent: its detection rate was lower than without a defence with
`adv` and higher with `norm+adv`. We do not attribute these changes to the defences: we did not test the differences, each setting
was trained only once, and repeated training gives different models (Table R9). Even the best of the three taggers detected less than
Regex. TF-IDF did not gain from hardening: its detection rate was 0.322 [0.29, 0.35] with `norm+adv`.

The external set is also synthetic, consists of documents rather than emails, and has no confidential business content, so it tests only part of the task.

## Limitations

The scenarios were written by a language model, and the external set is synthetic too, so the results may differ on real leaks. The
tagger was trained with one seed, and its intervals do not cover the variation between training runs. The paraphrase attacks M1
and M2 are not scored, and the adaptive attack was not run against the pipelines with the tagger. For lack of GPU time, we also did not run
the tagger with normalisation alone.
