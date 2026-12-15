# How the earlier reviews were addressed

The paper was written again from scratch. Global PIQA and the mixed-script
condition were dropped. Every number was recomputed from `results/`.

## Second round (author feedback)

- The first-token issue is now framed as a protocol choice with a robustness
  check (the "start-token subset"), stated once in Section 4.1. It is removed
  from the figures, from Table 1 and from most of the text. It still appears in
  the Limitations, the evaluation advice in Section 6, and Appendix C.
- Shares above 100% are explained where they first appear (Section 4.4, Table 1
  and Figure 2 captions). The abstract and conclusion say "more than 90%".
- "Code point" is replaced by "Unicode character", defined in Section 4.1.
- Singlish footnote added to separate it from Colloquial Singapore English.
- Sections 2, 3, 4 and 5 now open with a short paragraph before the first
  subsection.
- Figures 2 and 4 use subcaption, and the text refers to panels by label.
- Paragraphs ending in a single word were reworded. All subsection headings fit
  on one line.
- Ethics statement removed. The SOLD note moved to Appendix L.

## New problem found while re-checking: the first token

The intrinsic notebooks follow the protocol of Rajapakse and Weerasinghe, which
scores tokens 2 to n of each sentence. For the 14 tokenizers that add a start
token, every real token is scored. For the other 17, the first real token is
never scored (checked against the recorded token counts, `data/start_token_check.json`).
Re-scoring two small models on a CPU shows that this moves the per-word gap by
about one bit per word. The paper says this openly (Section 4.1, Appendix C,
Limitations) and reports every main intrinsic result for all 31 models and for
the 14 fully scored models (Table 1, Table 4).

## ALTA 2026, Reviewer V5VG

| Comment | Change |
|---|---|
| The factors 21 and 24 do not multiply to 312 | The split now uses means of log2 ratios, which add up exactly. Appendix E explains why the medians did not. |
| The byte-based split cannot separate tokenizer effects from real loss | The split is given in bytes, code points and words (Table 1, Figure 2c). Only words have the same count in both scripts. The paper calls the second term the "per-unit term", not "real loss", and says it still depends on the tokenizer (Appendix E). |
| Higher intrinsic loss on our transliteration does not bound downstream performance on human text | The upper-bound claim is gone. The paper says our text is harder to predict, that the downstream effect on human-typed text is unknown, and that the gaps apply to transliterated input (Section 5.4, Limitations). |
| Restrict conclusions to the tested conditions | The conclusion says "on our transliterated items" and "under our conditions". Size results are called associations. |
| Trim the appendix, shorten Section 5.6, fix typos | The old Section 5.6 is now a few sentences in the Discussion, with its table in Appendix K. The appendix holds only tables and checks that support the main text. |

## ALTA 2026, Reviewer mVMx

| Comment | Change |
|---|---|
| Is bits per code point better than bits per byte? | Section 4.1 explains that within one script the unit does not change rankings, and across scripts only words have equal counts. Code points are reported (Table 1, Appendix F). |
| Make clear what analysis Section 3.1 does | New Section 3.1 and Figure 1 show the paired design on one item. |
| What are the four romanization methods? | Named in Section 3.2 with their error rates. Appendix I has the full comparison. |
| "Twelve of the 31 checkpoints are cheaper", what is predictable? | Section 4.5 says "need fewer bits per word for the Romanized text", and that eight of the twelve are not fully scored. |
| "The standard published metric falsely makes..." | Rewritten in Section 4.7 with both numbers. |
| Why add-1 character n-grams? | Removed. |
| "headroom ... cannot be tested as it stands" | Removed. One sentence explains why Romanized accuracy, not the drop, is fitted. |
| "leave one out range" | Now "Refitting with one model left out at a time gives slopes from 0.17 to 0.26, so no single model drives the result." |
| "difficulty cells", what and why? | "16 non-empty groups of domain and difficulty", used because ten models is a small sample. |
| "A deployment monitored on accuracy alone..." | Replaced by a plain comparison of accuracy and MCC (Section 5.3). |
| "Splitting items into terciles", why? | Section 5.4 states the reason before the result. |
| "Thin pretraining coverage" | Removed. Exposure is a limitation. |
| "output degeneration" | Now "Answer collapse" with a one-sentence explanation. |
| "A cheap intrinsic measurement partly substitutes..." | Rewritten as part of "The two parts agree" in the Discussion, marked as indicative. |
| Text feels AI-smoothed | Full rewrite in plain English. Short sentences, no em dashes, no semicolons in the prose, no dramatic claims. |

## ACLing 2026, Reviewers 1 and 2

| Comment | Change |
|---|---|
| "Tokenizer-independent" is inaccurate | The paper says "tokenizer-normalized" and states that the numerator still depends on the tokenizer (Section 4.1, Appendix E). |
| 31 models in some places, 32 in others | 31 models in the pool, plus SinLlama and Llama-3-8B scored separately, so 33 in total. Stated in Section 3.3, Section 4.7 and every caption. |
| 312-fold ratio is a median while the split uses means | Section 4.4 separates the two. The mean log2 ratio is 8.39 bits (geometric mean 336) on the 24 shared models, and the 102% share is reported for exactly those 24. |
| Shares above 100% may confuse | Section 4.4 explains that a share above 100% means a negative per-unit term. |
| Pilot data not described, overlap with test items | The 40 pilot items came from the test sets (0.4%). Without them no gap changes by more than 0.16 points (Section 3.4, Appendix J). |
| "Three human-written datasets" though one is machine-augmented | Now "two human-written sets" and "300,000 machine-augmented sentences, used only as a cross-check". The 755,000 figure is no longer called human-written. |
| Conclusion makes broad claims about model size | Size results are called associations across models, with the confounds named (Section 4.6, Limitations). |

## Other corrections

- The ACLing paper called Aksharamukha the next-best transliterator. After the v to w rewrite, the web romanizer ties ours on social media and is second on the other two sets. The paper now says so.
- The parallel corpus is not perfectly parallel. 19 of 500 pairs differ in word count, while the totals are equal. This is stated in Section 3.2.
- The original paper does not say who typed the Romanized side of the parallel corpus. The paper no longer claims that native speakers typed it.
