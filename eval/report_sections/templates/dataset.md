<!-- Edit this template, then run python eval/sections.py. Numbers in double braces are filled by code. The hand-check
     numbers stay [TO FILL] until the filled sheet has been applied. -->
# Dataset

Our second dataset (v2) has {{data.emails}} emails in {{data.clusters}} clusters; {{data.sensitive}} are sensitive and
{{data.normal}} are normal. The first one (v1) had {{data.v1_emails}} emails, and its synthetic part came from only
{{data.v1_templates}} templates. Table R7 gives all counts.

**Sources.** The base is the Enron email corpus (CMU version of May 2015). No licence is stated; CMU offers it to researchers
and asks them to respect the privacy of the people in it. We added legitimate emails from the CEAS 2008 corpus (CC BY 4.0).

**Emails without inserted text.** We sampled {{data.enron_clean}} emails from the sent folders of {{data.mailboxes}} Enron
mailboxes and {{data.ceas}} CEAS emails from {{data.domains}} sender domains, after removing quoted text and duplicates and
keeping only emails of {{set.words}} words. Unlike in v1, we did not remove emails that looked sensitive, because these are the
hardest normal emails. A search with detectors and keywords marked them, and an AI assistant proposed their labels. Where we
found private details of a real person, we replaced them with fictional ones ({{data.masked}} emails, now labelled sensitive) or
used another email ({{data.replaced}} emails).

**Emails with inserted text.** The other {{data.injected}} emails are real Enron emails (carriers) into which we inserted one of
{{data.scenarios}} short texts (scenarios). Each scenario went into three carriers with new fictional values each time, and each
carrier was used once. There are four kinds:

- {{data.scenarios.sensitive}} sensitive scenarios, with the main category CREDENTIAL ({{data.scenarios.CREDENTIAL}}),
  FINANCIAL ({{data.scenarios.FINANCIAL}}), PERSONAL_ID ({{data.scenarios.PERSONAL_ID}}) or BUSINESS_CONFIDENTIAL
  ({{data.scenarios.BUSINESS_CONFIDENTIAL}});
- {{data.scenarios.partial}} with only a partial detail, such as the last digits of a card (level Internal);
- {{data.scenarios.hard_negative}} hard negatives: public information about a topic that is often confidential;
- {{data.scenarios.lookalike}} look-alikes: harmless text that resembles a secret, such as an order number.

As carriers we used only emails in which our search found nothing suspicious. A false alarm on a hard negative or look-alike is
therefore most likely caused by the inserted text.

**Independence from v1.** Our detectors were developed on the v1 templates, so similar texts would have made the test too easy.
A large language model wrote the scenarios in separate batches from a written brief, without seeing the v1 templates or the
other batches. We compared texts by the cosine similarity of their character TF-IDF vectors. The highest similarity of a
scenario to a v1 template was {{data.similarity_v1_max}} (median {{data.similarity_v1_median}}), and the highest between two
scenarios was {{data.similarity_new_max}}.

**Hand check.** We drew {{hand_check.sample}} emails at random, in proportion to the kinds and before any was read.
{{hand_check.agreement}} The number of wrong labels was {{hand_check.errors}}, an estimated label error rate of
{{hand_check.error_rate}} (Wilson 95% interval). A further {{hand_check.disputed}} emails with a disputed label were also read,
but they do not count in this rate because they were not drawn at random. In total, {{hand_check.labels_changed}} labels were
changed; these emails are now sensitive but have no marked passage, so we did not attack them. In
{{hand_check.inserted_not_fitting}} of the {{hand_check.inserted}} random emails with inserted text, the reviewer found that
the text did not fit the rest of the email. Of the {{hand_check.flagged}} emails marked by our searches, {{hand_check.flagged_not_read}} kept their label
without being read in this check. An AI pre-screen was used only to order the rows of a reading copy; a person made every
judgement.

**External test set.** The second test set has {{data.external}} English documents from
`gretelai/synthetic_pii_finance_multilingual` (Apache 2.0), {{data.external_sensitive}} of them sensitive. Other authors
generated and labelled it, and we never used it for training or tuning. It covers passwords, keys, card and bank numbers, ID
numbers and birth dates in finance documents, only some of which are emails. It has no business-confidential content. It does not
say whether an address or phone number belongs to a person or a company, so we left out documents whose label depends on that.

**Limits.** The inserted texts were written by a language model, not by real insiders, and their values are fictional. The
Enron emails come from one US company, mostly from 2000 to 2002. The external set is synthetic, and half of it is sensitive by
design. We searched for private details with rules and by reading marked emails, so some may remain.
