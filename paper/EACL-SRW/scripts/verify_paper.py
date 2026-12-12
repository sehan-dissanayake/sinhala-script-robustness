"""Check that the numbers quoted in main.tex match data/numbers.json.

Each check names a phrase that must appear in main.tex and the value it quotes,
recomputed from numbers.json and rounded the same way. Fails loudly if a phrase
is missing or a value has moved.

Run from the repository root:  python paper/EACL-SRW/scripts/verify_paper.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = os.path.dirname(HERE)
N = json.load(open(os.path.join(PAPER, "data", "numbers.json")))
TEX = re.sub(r"\s+", " ", open(os.path.join(PAPER, "main.tex"), encoding="utf-8").read())

R, D, M, S = N["rank"], N["decomp"], N["mmlu"], N["sold"]
f1 = lambda x: f"{x:.1f}"  # noqa: E731
f2 = lambda x: f"{x:.2f}"  # noqa: E731
pct = lambda x: f"{x:.0f}\\%"  # noqa: E731

CHECKS = [
    # setup
    ("6{,}879 items", N["n_mmlu"] == 6879),
    ("2{,}145 have five options", N["five_opt"] == 2145),
    ("guessing scores 23.4\\%", f1(N["chance_mmlu"]) == "23.4"),
    ("40.6\\% offensive", f1(N["sold_off_rate"]) == "40.6"),
    ("59.4\\% accuracy", f1(N["sold_majority"]) == "59.4"),
    ("9{,}379 items and 18{,}758 prompts", N["n_items"] == 9379 and N["n_prompts"] == 18758),
    ("206{,}338 generations", N["n_generations"] == 206338),
    ("In 19 pairs", N["corpus"]["pairs_word_mismatch"] == 19),
    ("3{,}035 whitespace-separated words", N["corpus"]["words"] == 3035),
    ("43{,}152 bytes and 16{,}278 code points", N["corpus"]["bytes_u"] == 43152 and N["corpus"]["cp_u"] == 16278),
    ("18{,}731 bytes and 18{,}679 code points", N["corpus"]["bytes_r"] == 18731 and N["corpus"]["cp_r"] == 18679),
    ("Fourteen of the 31 tokenizers", N["n_full"] == 14),
    ("The other 17", N["n_nofull"] == 17),
    ("more than 0.16 points", f2(N["pilot"]["max_gap_change"]) == "0.16"),
    # reproduction
    ("median of 0.05\\% on the Sinhala script and 0.004\\%", f2(N["repro"]["med_u"]) == "0.05" and f"{N['repro']['med_r']:.3f}" == "0.004"),
    ("median ratio is 312.3", f1(N["repro"]["median_ratio_ours"]) == "312.3"),
    # perplexity and tokenizer
    ("$\\rho = 0.08$, $p = 0.68$", f2(R["all31"]["ppl_bpb_u"]["rho"]) == "0.08" and f2(R["all31"]["ppl_bpb_u"]["p"]) == "0.68"),
    ("Only one of the five", N["top5_overlap"] == 1),
    ("ranks 26th by perplexity and 2nd", N["ranks"]["Gemma-2-9B"] == {"ppl": 26, "bpb": 2}),
    ("$\\rho = -0.87$, $p < 10^{-9}$", f2(R["all31"]["fert_ppl_u"]["rho"]) == "-0.87" and R["all31"]["fert_ppl_u"]["p"] < 1e-9),
    ("($\\rho = 0.19$ and $-0.76$)", f2(R["full14"]["ppl_bpb_u"]["rho"]) == "0.19" and f2(R["full14"]["fert_ppl_u"]["rho"]) == "-0.76"),
    ("4.3 to 14.2 tokens", f1(R["all31"]["fert_u_range"][0]) == "4.3" and f1(R["all31"]["fert_u_range"][1]) == "14.2"),
    # decomposition
    ("8.39 bits on the 24 shared models", f2(D["shared24"]["mean_log2"]) == "8.39"),
    ("geometric mean ratio of 336", f"{D['shared24']['geo_mean_ratio']:.0f}" == "336"),
    ("explains 102\\% of the mean ratio on the 24 shared models, 99\\% on all 31, and 92\\%",
     pct(D["shared24"]["word"]["share"]) == "102\\%" and pct(D["all31"]["word"]["share"]) == "99\\%"
     and pct(D["full14"]["word"]["share"]) == "92\\%"),
    ("falls to 38--46\\%", pct(D["full14"]["byte"]["share"]) == "38\\%" and pct(D["shared24"]["byte"]["share"]) == "46\\%"),
    ("4.37 and 4.56 bits", f2(D["shared24"]["byte"]["median_tok"]) == "4.37" and f2(D["shared24"]["byte"]["median_con"]) == "4.56"),
    ("median total is 8.29 bits", f2(D["shared24"]["median_log2"]) == "8.29"),
    # per word
    ("needs 1.1 more bits per Romanized word, or 6\\%", f1(R["all31"]["gap_median"]) == "1.1" and f"{100*(R['all31']['ratio_median']-1):.0f}" == "6"),
    ("the median is 3.1 bits, or 15\\%", f1(R["full14"]["gap_median"]) == "3.1" and f"{100*(R['full14']['ratio_median']-1):.0f}" == "15"),
    ("Twelve of the 31 models need fewer bits", R["all31"]["n_rom_lower"] == 12),
    ("eight of these twelve", N["rom_lower_nofull"] == 8),
    ("four need fewer bits", R["full14"]["n_rom_lower"] == 4),
    ("about 2 to 9 times less likely", round(2 ** R["all31"]["gap_median"]) == 2 and round(2 ** R["full14"]["gap_median"]) == 9),
    ("16.3 to 34.1 bits per word", f1(R["all31"]["u_bpw_range"][0]) == "16.3" and f1(R["all31"]["u_bpw_range"][1]) == "34.1"),
    ("20.3 to 25.7", f1(R["all31"]["r_bpw_range"][0]) == "20.3" and f1(R["all31"]["r_bpw_range"][1]) == "25.7"),
    ("only 0.14 bits on Romanized text ($R^2 = 0.19$)", f2(N["carry_bpw"]["slope"]) == "0.14" and f2(N["carry_bpw"]["r2"]) == "0.19"),
    ("($\\rho = -0.88$ on all 31 and $-0.98$", f2(R["all31"]["ubpw_gap"]["rho"]) == "-0.88" and f2(R["full14"]["ubpw_gap"]["rho"]) == "-0.98"),
    # size
    ("($\\rho = 0.15$, $p = 0.42$)", f2(R["all31"]["params_ppl_u"]["rho"]) == "0.15" and f2(R["all31"]["params_ppl_u"]["p"]) == "0.42"),
    ("($\\rho = -0.55$, $p = 0.001$)", f2(R["all31"]["params_bpb_u"]["rho"]) == "-0.55" and f"{R['all31']['params_bpb_u']['p']:.3f}" == "0.001"),
    ("($\\rho = -0.42$, $p = 0.04$)", f2(R["shared24"]["params_bpb_u"]["rho"]) == "-0.42" and f2(R["shared24"]["params_bpb_u"]["p"]) == "0.04"),
    ("($\\rho = -0.44$, $p = 0.12$)", f2(R["full14"]["params_bpb_u"]["rho"]) == "-0.44" and f2(R["full14"]["params_bpb_u"]["p"]) == "0.12"),
    ("($\\rho = -0.28$, $p = 0.13$", f2(R["all31"]["params_bpb_r"]["rho"]) == "-0.28" and f2(R["all31"]["params_bpb_r"]["p"]) == "0.13"),
    # SinLlama
    ("from 16.4 to 8.9 bits per word", f1(N["sinllama"]["base_u_bpw"]) == "16.4" and f1(N["sinllama"]["ad_u_bpw"]) == "8.9"),
    ("from 3.25 to 74.56", f2(N["sinllama"]["base_ppl"]) == "3.25" and f2(N["sinllama"]["ad_ppl"]) == "74.56"),
    ("1.44 tokens instead of 9.68", f2(N["sinllama"]["ad_fert"]) == "1.44" and f2(N["sinllama"]["base_fert"]) == "9.68"),
    ("falls from 311 to 8.7", f"{N['sinllama']['base_ratio']:.0f}" == "311" and f1(N["sinllama"]["ad_ratio"]) == "8.7"),
    ("from 22.2 to 20.8 bits", f1(N["sinllama"]["base_r_bpw"]) == "22.2" and f1(N["sinllama"]["ad_r_bpw"]) == "20.8"),
    ("grows from 5.8 to 11.9 bits per word", f1(N["sinllama"]["base_gap"]) == "5.8" and f1(N["sinllama"]["ad_gap"]) == "11.9"
     and N["sinllama"]["ad_gap"] > N["sinllama"]["pool_max_gap"]),
    # downstream
    ("falls from 44.1\\% to 28.7\\%, a drop of 15.5 points", f1(M["Qwen3.5-9B"]["u"]) == "44.1" and f1(M["Qwen3.5-9B"]["r"]) == "28.7" and f1(M["Qwen3.5-9B"]["gap"]) == "15.5"),
    ("Qwen3.5-4B loses 10.6 points", f1(M["Qwen3.5-4B"]["gap"]) == "10.6"),
    ("Llama-3.1-8B-Instruct 5.4 and Qwen2-7B-Instruct 2.0", f1(M["Llama-3.1-8B-Instruct"]["gap"]) == "5.4" and f1(M["Qwen2-7B-Instruct"]["gap"]) == "2.0"),
    ("only 2.5 and 5.2 points above chance", f1(M["Hormoz-8B"]["head"]) == "2.5" and f1(M["Phi-4-14B"]["head"]) == "5.2"),
    ("the drop is 6.0 points (95\\% CI 5.4 to 6.5)", f1(N["pooled_mmlu"]["gap"]) == "6.0" and f1(N["pooled_mmlu"]["gap_lo"]) == "5.4" and f1(N["pooled_mmlu"]["gap_hi"]) == "6.5"),
    ("odds ratio of 0.70", f2(N["odds_ratio"]) == "0.70"),
    ("95.9\\% of the Sinhala-script items", f1(M["LaMini-GPT-1.5B"]["u_inv"]) == "95.9"),
    ("span 22.4 points", f1(N["mmlu_spread"]["u"]) == "22.4"),
    ("span 6.7 points", f1(N["mmlu_spread"]["r"]) == "6.7"),
    ("only 5.2 points above chance (Figure", f1(N["mmlu_spread"]["r_range"][1] - N["chance_mmlu"]) == "5.2"),
    ("slope is 0.22 (95\\% CI 0.11 to 0.54, $R^2 = 0.65$)", f2(N["flat_models"]["slope"]) == "0.22" and f2(N["flat_models"]["slope_boot_ci"]["lo"]) == "0.11"
     and f2(N["flat_models"]["slope_boot_ci"]["hi"]) == "0.54" and f2(N["flat_models"]["r2"]) == "0.65"),
    ("($p < 10^{-6}$)", N["flat_models"]["p_slope_eq_1"] < 1e-6),
    ("slopes from 0.17 to 0.26", f2(N["flat_models"]["loco"]["slope_min"]) == "0.17" and f2(N["flat_models"]["loco"]["slope_max"]) == "0.26"),
    ("slope is 0.45 (95\\% CI 0.36 to 0.63, $R^2 = 0.75$)", f2(N["flat_cells"]["slope"]) == "0.45" and f2(N["flat_cells"]["slope_boot_ci"]["lo"]) == "0.36"
     and f2(N["flat_cells"]["slope_boot_ci"]["hi"]) == "0.63" and f2(N["flat_cells"]["r2"]) == "0.75"),
    ("7.9 points on easy items, 6.2 on medium items and 4.3 on hard", {r["difficulty"]: f1(r["gap"]) for r in N["by_difficulty"]} == {"Easy": "7.9", "Medium": "6.2", "Hard": "4.3"}),
    ("Six models have a Sinhala-script MCC of at least 0.10", len(N["sold_real"]) == 6),
    ("by 1.6 to 11.3 points", f1(min(S[m]["u_acc"] - S[m]["r_acc"] for m in N["sold_real"])) == "1.6" and f1(max(S[m]["u_acc"] - S[m]["r_acc"] for m in N["sold_real"])) == "11.3"),
    ("Qwen3.5-9B keeps 24\\% of its MCC, Qwen2-7B-Instruct 29\\% and Llama-3.1-8B-Instruct 40\\%",
     [f"{S[m]['kept']:.0f}" for m in ("Qwen3.5-9B", "Qwen2-7B-Instruct", "Llama-3.1-8B-Instruct")] == ["24", "29", "40"]),
    ("The median model keeps 45\\%", f"{N['sold_median_kept']:.0f}" == "45"),
    ("Five of the six losses", N["sold_n_sig"] == 5),
    ("10.5\\% of the posts offensive in the Sinhala script and 23.4\\%", f1(S["Qwen2-7B-Instruct"]["u_off"]) == "10.5" and f1(S["Qwen2-7B-Instruct"]["r_off"]) == "23.4"),
    ("falls by only 5.1 points", f1(S["Qwen2-7B-Instruct"]["u_acc"] - S["Qwen2-7B-Instruct"]["r_acc"]) == "5.1"),
    ("median ratio of 0.48 on SinhalaMMLU", f2(N["token_ratio"]["sinhala_mmlu"]["median"]) == "0.48" and N["token_ratio"]["sinhala_mmlu"]["n_shorter"] == 11),
    ("5.1, 6.6 and 6.2 points", [f1(N["token_tercile"][k]["gap"]) for k in ("low", "mid", "high")] == ["5.1", "6.6", "6.2"]),
    ("37.3\\% of their answers", f1(N["answer_conc"]["u_top_mean"]) == "37.3" and f1(N["answer_conc"]["r_top_mean"]) == "39.8"),
    ("(Wilcoxon $p = 0.31$)", f2(N["answer_conc"]["wilcoxon_p"]) == "0.31"),
    ("At most 0.03\\%", f2(N["max_inv_comp"]) == "0.03"),
    ("3.2 to 3.7 more bits per word", f1(min(v["d_bpw"] for v in N["svh"].values())) == "3.2" and f1(max(v["d_bpw"] for v in N["svh"].values())) == "3.7"),
    # linkage
    ("($\\rho = -0.83$) and a larger MCC loss on SOLD ($\\rho = -0.78$)", f2(N["linkage"]["u_bpb~mmlu_gap"]["rho"]) == "-0.83" and f2(N["linkage"]["u_bpb~sold_d_mcc"]["rho"]) == "-0.78"),
    ("($\\rho = -0.72$)", f2(N["linkage"]["u_bpb~mmlu_unicode_acc"]["rho"]) == "-0.72"),
    ("($\\rho = 0.45$ and $-0.52$, both $p > 0.1$)", f2(N["linkage"]["d_bpw~mmlu_gap"]["rho"]) == "0.45" and f2(N["linkage"]["ppl_ratio~mmlu_gap"]["rho"]) == "-0.52"
     and min(N["linkage"]["d_bpw~mmlu_gap"]["p"], N["linkage"]["ppl_ratio~mmlu_gap"]["p"]) > 0.1),
    ("six of them not fully scored", 10 - N["linkage_n_full"] == 6),
    # first token check
    ("changes from 3.68 to 3.04 bits", f2(N["rescore"]["Pythia-410M"]["gap_orig"]) == "3.68" and f2(N["rescore"]["Pythia-410M"]["gap_full"]) == "3.04"),
    ("changes from $-9.01$ to $-7.53$ bits", f2(N["rescore"]["BLOOM-560M"]["gap_orig"]) == "-9.01" and f2(N["rescore"]["BLOOM-560M"]["gap_full"]) == "-7.53"),
    ("to within 0.02\\%", max(v[k] for v in N["rescore"].values() for k in ("repro_u", "repro_r")) < 0.02),
    ("about 15 to 26 bits per sentence", min(v[k] for v in N["rescore"].values() for k in ("first_u", "first_r")) > 14.5
     and max(v[k] for v in N["rescore"].values() for k in ("first_u", "first_r")) < 26),
    # transliteration
    ("0.182, 0.121 and 0.112", [f"{N['translit'][c + '|phonetic']['cer']:.3f}" for c in ("social_media", "swa_bhasha_words", "augmented_sentences_sample")] == ["0.182", "0.121", "0.112"]),
    ("(0.133 and 0.114)", [f"{N['translit'][c + '|web_tool_w']['cer']:.3f}" for c in ("swa_bhasha_words", "augmented_sentences_sample")] == ["0.133", "0.114"]),
    ("0.33\\% of the lexicon words", f2(100 - N["translit"]["swa_bhasha_words|web_tool_w"]["cov"]) == "0.33"),
    ("88.6\\% of our word tokens", f1(N["attest"]["parallel_ours"]["attested_vowel_collapsed_pct"]) == "88.6"),
    ("figure is 84.2\\%", f1(N["attest"]["parallel_human"]["attested_vowel_collapsed_pct"]) == "84.2"),
    ("it is 87.0\\%", f1(N["attest"]["sold"]["attested_vowel_collapsed_pct"]) == "87.0"),
    ("44.6\\% match exactly, and a further 27.6\\%", f1(N["aligned"]["mismatch_profile"]["exact_pct"]) == "44.6" and f1(N["aligned"]["mismatch_profile"]["vowel_convention_only_pct"]) == "27.6"),
    ("2{,}933 word pairs", N["aligned"]["n_word_pairs"] == 2933 and N["aligned"]["n_sentences_word_aligned"] == 485),
    ("15.7 accepted", f1(N["attest"]["lexicon_mean_spellings_per_word"]) == "15.7"),
]

bad = 0
for phrase, ok in CHECKS:
    if phrase not in TEX:
        print("MISSING PHRASE:", phrase)
        bad += 1
    elif not ok:
        print("VALUE MISMATCH:", phrase)
        bad += 1
print(f"{len(CHECKS) - bad} of {len(CHECKS)} checks passed")
sys.exit(1 if bad else 0)
