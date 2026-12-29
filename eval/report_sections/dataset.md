# Dataset

Our second dataset (v2) has 3,507 emails in 888 clusters; 1,272 are sensitive and
2,235 are normal. The first one (v1) had 1,524 emails, and its synthetic part came from only
68 templates. Table R7 gives all counts.

**Sources.** The base is the Enron email corpus (CMU version of May 2015). No licence is stated; CMU offers it to researchers
and asks them to respect the privacy of the people in it. We added legitimate emails from the CEAS 2008 corpus (CC BY 4.0).

**Emails without inserted text.** We sampled 1,500 emails from the sent folders of 125 Enron
mailboxes and 300 CEAS emails from 194 sender domains, after removing quoted text and duplicates and
keeping only emails of 25 to 350 words. Unlike in v1, we did not remove emails that looked sensitive, because these are the
hardest normal emails. A search with detectors and keywords marked them, and an AI assistant proposed their labels. Where we
found private details of a real person, we replaced them with fictional ones (36 emails, now labelled sensitive) or
used another email (8 emails).

**Emails with inserted text.** The other 1,707 emails are real Enron emails (carriers) into which we inserted one of
569 short texts (scenarios). Each scenario went into three carriers with new fictional values each time, and each
carrier was used once. There are four kinds:

- 368 sensitive scenarios, with the main category CREDENTIAL (96),
  FINANCIAL (88), PERSONAL_ID (88) or BUSINESS_CONFIDENTIAL
  (96);
- 40 with only a partial detail, such as the last digits of a card (level Internal);
- 92 hard negatives: public information about a topic that is often confidential;
- 69 look-alikes: harmless text that resembles a secret, such as an order number.

As carriers we used only emails in which our search found nothing suspicious. A false alarm on a hard negative or look-alike is
therefore most likely caused by the inserted text.

**Independence from v1.** Our detectors were developed on the v1 templates, so similar texts would have made the test too easy.
A large language model wrote the scenarios in separate batches from a written brief, without seeing the v1 templates or the
other batches. We compared texts by the cosine similarity of their character TF-IDF vectors. The highest similarity of a
scenario to a v1 template was 0.53 (median 0.15), and the highest between two
scenarios was 0.42.

**Hand check.** We drew 200 emails at random, in proportion to the kinds and before any was read.
There was one reviewer, so we cannot report agreement between reviewers. The number of wrong labels was 0, an estimated label error rate of
0.000 [0.00, 0.02] (Wilson 95% interval). A further 12 emails with a disputed label were also read,
but they do not count in this rate because they were not drawn at random. In total, 12 labels were
changed; these emails are now sensitive but have no marked passage, so we did not attack them. In
18 of the 99 random emails with inserted text, the reviewer found that
the text did not fit the rest of the email. Of the 344 emails marked by our searches, 317 kept their label
without being read in this check. An AI pre-screen was used only to order the rows of a reading copy; a person made every
judgement.

**External test set.** The second test set has 2,000 English documents from
`gretelai/synthetic_pii_finance_multilingual` (Apache 2.0), 1,000 of them sensitive. Other authors
generated and labelled it, and we never used it for training or tuning. It covers passwords, keys, card and bank numbers, ID
numbers and birth dates in finance documents, only some of which are emails. It has no business-confidential content. It does not
say whether an address or phone number belongs to a person or a company, so we left out documents whose label depends on that.

**Limits.** The inserted texts were written by a language model, not by real insiders, and their values are fictional. The
Enron emails come from one US company, mostly from 2000 to 2002. The external set is synthetic, and half of it is sensitive by
design. We searched for private details with rules and by reading marked emails, so some may remain.
