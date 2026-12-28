# Dataset v2

Test data for the email DLP system. Columns and labels follow `eval/contract.md`, section 2. Exact counts,
checksums and seeds are in `MANIFEST.json`.

| File | Contents |
|---|---|
| `dlp_v2.csv` | Main set: 3,507 emails in 888 clusters and 5 folds. 1,707 are real Enron emails with inserted text, 1,500 are Enron emails and 300 are legitimate CEAS emails, all without inserted text. |
| `external_pii.csv` | Second test set: 2,000 synthetic documents by other authors, half of them sensitive. Never used for training or tuning. |
| `hand_check/` | Sheets for the human check of the labels. |

## Sources and licences

- **Enron**, CMU version of 7 May 2015. No licence is stated. CMU offers it "as a resource for researchers" and asks users to
  respect the privacy of the people in it.
- **CEAS 2008**, from Zenodo record 8339691, CC BY 4.0. Cite Champa, Rabbi and Zibran, "Why Phishing Emails Escape
  Detection" (ISDFS 2024) and "Curated Datasets and Feature Analysis for Phishing Email Detection with Machine Learning"
  (ICMI 2024).
- **External set**: `gretelai/synthetic_pii_finance_multilingual`, Apache 2.0 (`external_LICENSE.txt`). Cite Watson et al., 2024.
  We selected rows and converted the labels. `ai4privacy/pii-masking-400k` was the first choice, but its licence does not
  allow redistribution without written permission.

## How the main set was made

- **Scenarios.** 569 short texts were written by LLM agents in separate batches, from a written brief
  (`scenarios/AUTHORING.md`) and without seeing the v1 templates. The closest match to a v1 template has a similarity of
  0.53 (median 0.15, TF-IDF cosine on characters). Each text is inserted into 3 different real emails with new fictional
  values. The text and its emails always stay in one fold.
- **Real negatives.** 1,500 Enron emails from 125 mailboxes and 300 CEAS emails, sampled without removing the ones that look
  sensitive. Those were given a proposed label, but most of them are not checked by hand (see below).
- **Private details.** Where we found a real person's private details in a real email, we replaced the values with fictional
  ones (36 emails, now labelled sensitive) or used another email (8). Names and office contact details in the real emails
  stay as they are. We add nothing about those people.

## Hand check

**Only a random 200 emails and 12 more emails with a disputed label were checked by hand.** The 200 were drawn with a
fixed seed before any was read and in proportion to each kind. **There was one reviewer.** A second sheet with 60 of the 200
was not filled, so we cannot report agreement between reviewers (kappa). The label error rate comes from the 200 only and is
an estimate for the whole set.

Result: 0 wrong labels in the 200 random emails, an error rate of 0.0% (Wilson 95% interval 0.0% to 1.9%). All 12 disputed
labels were changed to BUSINESS_CONFIDENTIAL (`build/label_fixes.json`). The reviewer gave categories, not passages, so these
12 emails have no spans; the evaluation does not attack them and the tagger is not trained on them. In 18 of the 99 random
emails with inserted text, the reviewer found that the text did not fit the rest of the email.

A search with detectors and keywords, and the review for private details, flagged 344 emails. Their proposed labels were
made with an AI assistant. 15 of them are in the random 200. The 12 disputed ones were labelled NON_SENSITIVE although their
proposed label was BUSINESS_CONFIDENTIAL. The reviewer decided their label, and they count in no error rate.
The other 317 were left out of the hand check, and so were the spot checks first planned for some of them:

- 36 emails with masked private details, now labelled as containing sensitive data.
- 281 emails with the proposed label NON_SENSITIVE, which is also their label in the data.

An AI pre-screen was used only to order the rows in a separate reading copy. It chose none of the 200 and is in no
reported number. Every label judgement in the hand check was made by the reviewer.

## What the external set covers

- Passwords, PINs, keys, card and bank numbers, ID numbers and birth dates, in finance documents such as statements,
  forms and messages. Only some of them are emails. It has **no business-confidential labels**.
- The source does not say whether an address, phone number or email address belongs to a person or a company. Rows whose
  label depends on that were left out, so the set does not measure detection of contact details alone.
- Rows with a placeholder instead of a value, an unlabelled account number, or a key in a real provider's format were also
  left out. No detector was used to choose rows.
- The labels are the source's own, made by its authors' tools. We did not check them all, and some values in the clean rows
  may be unlabelled.

## Known limits

- The inserted text is written by an LLM, not by real insiders.
- Enron is one US company, mostly from 2000 to 2002. The CEAS emails are from 2008 and many come from mailing lists.
- Private details were searched for with rules and by reading flagged emails, so some may remain. Please report any you find.
- The external set is synthetic, and its balance of half sensitive rows is not realistic. Precision on it does not carry
  over to real email.

## Rebuild

Run in `build/`: `enron.py`, `ceas.py`, `scenarios.py`, `propose.py`, `render.py`, `hand_check.py`, `reading_aid.py`,
`apply_fixes.py` (after the sheet is filled) and `render.py` again, then
`external.py`, `manifest.py`. Downloads go to `raw/`, which is not in the repository.
