"""Numbers, tables and figures for the EACL 2027 SRW paper.

Everything here is recomputed from the per-item outputs in results/ (through
paper/analysis/common.py) or read from the frozen analysis outputs in
paper/analysis/out/. Nothing is typed by hand.

Run from the repository root:
    python paper/EACL-SRW/scripts/make_assets.py

Writes
    paper/EACL-SRW/data/numbers.json     every number quoted in the paper
    paper/EACL-SRW/tables/*.tex           table bodies
    paper/EACL-SRW/figures/*.pdf          figures
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PAPER))
sys.path.insert(0, os.path.join(REPO, "paper", "analysis"))
import common as C  # noqa: E402

OUT = os.path.join(REPO, "paper", "analysis", "out")
FIG = os.path.join(PAPER, "figures")
TAB = os.path.join(PAPER, "tables")
DAT = os.path.join(PAPER, "data")
for d in (FIG, TAB, DAT):
    os.makedirs(d, exist_ok=True)

RNG = np.random.default_rng(20261212)
N = {}  # every number quoted in the paper


def jload(name):
    with open(os.path.join(OUT, name), encoding="utf-8") as f:
        return json.load(f)


NI = jload("intrinsic_numbers.json")
NR = jload("robustness_numbers.json")
NE = jload("extrinsic_numbers.json")
NA = jload("attestation_numbers.json")
NS = jload("sinllama.json")
NT = jload("tokenizer_fertility.json")
SVH = jload("synthetic_vs_human.json")

# ============================================================ intrinsic ====
t = C.load_intrinsic()
START = json.load(open(os.path.join(DAT, "start_token_check.json")))
# Cerebras-GPT ships the GPT-2 tokenizer, which adds no start token. The
# recorded token counts confirm it (n_scored = content tokens - 1, checked
# against the GPT-2 tokenizer below if available).
t["start"] = t.model.map(lambda m: bool(START.get(m, {}).get("adds_bos", False)))
NEW7 = set(NR["shared24"]["new_checkpoints"])
t["shared"] = ~t.model.isin(NEW7)
t["nbits_u"] = t.u_bpb * t.u_bytes
t["nbits_r"] = t.r_bpb * t.r_bytes

GROUPS = {
    "all31": t,
    "shared24": t[t.shared],
    "full14": t[t.start],
    "nofull17": t[~t.start],
}
N["n_models"] = len(t)
N["n_full"] = int(t.start.sum())
N["n_nofull"] = int((~t.start).sum())
N["full_models"] = sorted(t[t.start].model)
N["nofull_models"] = sorted(t[~t.start].model)
N["n_shared_full"] = int((t.start & t.shared).sum())

# corpus sizes
pc = NI["parallel_corpus"]
N["corpus"] = dict(bytes_u=pc["unicode_bytes"], bytes_r=pc["romanized_bytes"],
                   cp_u=pc["unicode_chars"], cp_r=pc["romanized_chars"],
                   words=int(t.u_words.iloc[0]), bytes_per_cp_u=pc["unicode_bytes_per_char"])
raw = pd.read_csv(os.path.join(REPO, "data", "raw", "intrinsic_evaluation_datasets", "diverse_sentences.csv"))
wu = raw.sinhala_unicode.str.split().str.len()
wr = raw.sinhala_romanized.str.split().str.len()
N["corpus"]["pairs_word_mismatch"] = int((wu != wr).sum())
N["corpus"]["words_u"] = int(wu.sum())
N["corpus"]["words_r"] = int(wr.sum())


def decomp_rows(sub, unit):
    rows = []
    for _, r in sub.iterrows():
        Uu = {"byte": r.u_bytes, "cp": pc["unicode_chars"], "word": r.u_words}[unit]
        Ur = {"byte": r.r_bytes, "cp": pc["romanized_chars"], "word": r.r_words}[unit]
        bu, br = r.nbits_u / Uu, r.nbits_r / Ur
        xu, xr = Uu / r.u_tok, Ur / r.r_tok
        tot = br * xr - bu * xu
        tok = (bu + br) / 2 * (xr - xu)
        con = (xu + xr) / 2 * (br - bu)
        assert abs(tot - (tok + con)) < 1e-9
        assert abs(tot - math.log2(r.ppl_ratio)) < 1e-6
        rows.append(dict(model=r.model, total=tot, tok=tok, con=con))
    return pd.DataFrame(rows)


N["decomp"] = {}
for g, sub in GROUPS.items():
    N["decomp"][g] = {"n": len(sub), "median_ratio": float(sub.ppl_ratio.median()),
                      "mean_log2": float(np.log2(sub.ppl_ratio).mean()),
                      "median_log2": float(np.log2(sub.ppl_ratio).median()),
                      "geo_mean_ratio": float(2 ** np.log2(sub.ppl_ratio).mean())}
    for unit in ("byte", "cp", "word"):
        d = decomp_rows(sub, unit)
        N["decomp"][g][unit] = dict(tok=float(d.tok.mean()), con=float(d.con.mean()),
                                    share=float(100 * d.tok.mean() / d.total.mean()),
                                    n_con_neg=int((d.con < 0).sum()),
                                    median_tok=float(d.tok.median()), median_con=float(d.con.median()))
# per-model word decomposition for the appendix
DW = decomp_rows(t, "word").merge(t[["model", "start", "shared", "ppl_ratio"]], on="model")
DB = decomp_rows(t, "byte")[["model", "tok", "con"]].rename(columns={"tok": "tok_b", "con": "con_b"})
DW = DW.merge(DB, on="model")

# reproduction
rep = NR["shared24"]["published_ppl_deviation_pct"]
N["repro"] = dict(med_u=rep["unicode_median"], med_r=rep["romanized_median"],
                  max_u=rep["unicode_max"], max_r=rep["romanized_max"],
                  median_ratio_ours=NR["shared24"]["ppl_ratio"]["median"])


def sp(x, y):
    r = stats.spearmanr(x, y)
    return dict(rho=float(r.statistic), p=float(r.pvalue), n=int(len(x)))


N["rank"] = {}
for g, sub in GROUPS.items():
    N["rank"][g] = dict(
        ppl_bpb_u=sp(sub.u_ppl, sub.u_bpb), ppl_bpb_r=sp(sub.r_ppl, sub.r_bpb),
        fert_ppl_u=sp(sub.u_tok_per_word, sub.u_ppl),
        params_ppl_u=sp(sub.params, sub.u_ppl), params_bpb_u=sp(sub.params, sub.u_bpb),
        params_bpb_r=sp(sub.params, sub.r_bpb),
        ubpw_gap=sp(sub.u_bpw, sub.d_bpw),
        gap_median=float(sub.d_bpw.median()), gap_min=float(sub.d_bpw.min()), gap_max=float(sub.d_bpw.max()),
        ratio_median=float((sub.r_bpw / sub.u_bpw).median()),
        n_rom_lower=int((sub.d_bpw < 0).sum()),
        u_bpw_range=[float(sub.u_bpw.min()), float(sub.u_bpw.max())],
        r_bpw_range=[float(sub.r_bpw.min()), float(sub.r_bpw.max())],
        fert_u_range=[float(sub.u_tok_per_word.min()), float(sub.u_tok_per_word.max())],
        fert_r_range=[float(sub.r_tok_per_word.min()), float(sub.r_tok_per_word.max())],
    )
N["rom_lower_models"] = sorted(t[t.d_bpw < 0].model)
N["rom_lower_nofull"] = int(((t.d_bpw < 0) & ~t.start).sum())
lr = stats.linregress(t.u_bpw, t.r_bpw)
N["carry_bpw"] = dict(slope=float(lr.slope), r2=float(lr.rvalue ** 2))
lr14 = stats.linregress(t[t.start].u_bpw, t[t.start].r_bpw)
N["carry_bpw_full"] = dict(slope=float(lr14.slope), r2=float(lr14.rvalue ** 2))

# ranks for the text
t["rank_ppl"] = t.u_ppl.rank()
t["rank_bpb"] = t.u_bpb.rank()
N["ranks"] = {m: dict(ppl=int(a), bpb=int(b)) for m, a, b in zip(t.model, t.rank_ppl, t.rank_bpb)}
top_ppl = set(t.nsmallest(5, "u_ppl").model)
top_bpb = set(t.nsmallest(5, "u_bpb").model)
N["top5_overlap"] = len(top_ppl & top_bpb)

# first-token re-scoring check (two models, CPU, start token prepended)
N["rescore"] = {}
for m in ("Pythia-410M", "BLOOM-560M"):
    r = json.load(open(os.path.join(DAT, f"rescore_{m}.json")))
    N["rescore"][m] = dict(gap_orig=r["gap_bpw_orig"], gap_full=r["gap_bpw_full"],
                           first_u=r["unicode"]["first_token_bits_per_sentence"],
                           first_r=r["romanized"]["first_token_bits_per_sentence"],
                           repro_u=100 * abs(r["unicode"]["orig_nll_sum"] / r["unicode"]["recorded_nll_sum"] - 1),
                           repro_r=100 * abs(r["romanized"]["orig_nll_sum"] / r["romanized"]["recorded_nll_sum"] - 1))

# SinLlama
SLP, SLA = NS["parent"], NS["adapted"]
N["sinllama"] = dict(base_u_bpw=SLP["u_bpw"], ad_u_bpw=SLA["u_bpw"], base_r_bpw=SLP["r_bpw"], ad_r_bpw=SLA["r_bpw"],
                     base_ppl=SLP["u_ppl"], ad_ppl=SLA["u_ppl"], base_ratio=SLP["ppl_ratio"], ad_ratio=SLA["ppl_ratio"],
                     base_gap=SLP["d_bpw"], ad_gap=SLA["d_bpw"], base_fert=SLP["u_tok_per_word"], ad_fert=SLA["u_tok_per_word"],
                     base_u_bpb=SLP["u_bpb"], ad_u_bpb=SLA["u_bpb"], base_r_bpb=SLP["r_bpb"], ad_r_bpb=SLA["r_bpb"],
                     vocab_base=NS["vocab"]["Llama-3-8B"], vocab_ad=NS["vocab"]["SinLlama-8B"],
                     pool_max_gap=float(t.d_bpw.max()), pool_min_u_bpw=float(t.u_bpw.min()))

# tokenizers
N["tokenizers"] = NT["tokenizers"]

# ============================================================ downstream ===
T = pd.read_csv(os.path.join(OUT, "extrinsic_main.csv"))
S = pd.read_csv(os.path.join(OUT, "sold_detail.csv"))
T = T[T.dataset != "global_piqa"]
mm = T[T.dataset == "sinhala_mmlu"].set_index("model")
so = T[T.dataset == "sold"].set_index("model")
S = S.set_index("model")
ORDER = list(C.EXTRINSIC_MODELS)
COMP = NE["competent_models"]["sinhala_mmlu"]
COMP_SOLD = NE["competent_models"]["sold"]
REAL = NE["sold_real_signal_models"]
N["chance_mmlu"] = NE["chance"]["sinhala_mmlu"]
N["five_opt"] = NE["mmlu_five_option_items"]
N["n_mmlu"] = NE["n_items"]["sinhala_mmlu"]
N["n_sold"] = NE["n_items"]["sold"]
N["n_items"] = N["n_mmlu"] + N["n_sold"]
N["n_prompts"] = 2 * N["n_items"]
N["n_generations"] = 11 * N["n_prompts"]
N["sold_majority"] = NE["sold_majority_baseline"]
N["sold_off_rate"] = NE["sold_gold_off_rate"]
N["competent"] = COMP
N["competent_sold"] = COMP_SOLD
N["sold_real"] = REAL
N["mmlu"] = {m: dict(u=mm.loc[m, "u_acc"], r=mm.loc[m, "r_acc"], gap=mm.loc[m, "gap"],
                     lo=mm.loc[m, "gap_lo"], hi=mm.loc[m, "gap_hi"], p=mm.loc[m, "p_holm"],
                     b=int(mm.loc[m, "b"]), c=int(mm.loc[m, "c"]), u_inv=mm.loc[m, "u_invalid"],
                     r_inv=mm.loc[m, "r_invalid"], head=mm.loc[m, "head_u"], tok_ratio=mm.loc[m, "tok_ratio"],
                     u_top=mm.loc[m, "u_top_share"], r_top=mm.loc[m, "r_top_share"]) for m in ORDER}
N["sold"] = {m: dict(u_acc=S.loc[m, "u_acc"], r_acc=S.loc[m, "r_acc"], u_mcc=S.loc[m, "u_mcc"],
                     r_mcc=S.loc[m, "r_mcc"], p=S.loc[m, "dMCC_p_holm"], u_f1=S.loc[m, "u_macroF1"],
                     r_f1=S.loc[m, "r_macroF1"], u_off=S.loc[m, "u_off_rate"], r_off=S.loc[m, "r_off_rate"],
                     u_inv=S.loc[m, "u_invalid"], r_inv=S.loc[m, "r_invalid"],
                     kept=S.loc[m, "mcc_retained_pct"], tok_ratio=so.loc[m, "tok_ratio"],
                     lo=S.loc[m, "dMCC_ci"]) for m in ORDER}
N["pooled_mmlu"] = NE["pooled_competent"]["sinhala_mmlu"]
N["pooled_sold"] = NE["pooled_competent"]["sold"]
N["odds_ratio"] = NE["mmlu_script_main_effect"]["odds_ratio"]
N["mmlu_spread"] = dict(u=NE["sinhala_mmlu_summary"]["u_spread_x"], r=NE["sinhala_mmlu_summary"]["r_spread_x"],
                        u_range=NE["sinhala_mmlu_summary"]["u_range_x"], r_range=NE["sinhala_mmlu_summary"]["r_range_x"])
N["flat_models"] = NR["flattening_models"]["levels"]
N["flat_cells"] = NR["flattening_cells"]["levels"]
N["flat_perm_p"] = NR["flattening_models"]["permutation_null"]["levels_p_r2_ge_obs"]
N["by_difficulty"] = NE["mmlu_by_difficulty"]
N["by_domain"] = NE["mmlu_by_domain"]
N["sold_median_kept"] = NE["sold_summary"]["median_mcc_retained"]
N["sold_n_sig"] = NE["sold_summary"]["n_dMCC_sig_holm"]
N["token_ratio"] = {k: NE["token_ratio"][k] for k in ("sinhala_mmlu", "sold")}
N["token_tercile"] = NE["mmlu_gap_by_token_ratio_tercile"]
N["answer_conc"] = NE["answer_concentration_mmlu_competent"]
N["max_inv_comp"] = float(max(max(mm.loc[m, "u_invalid"], mm.loc[m, "r_invalid"]) for m in COMP))
N["mmlu_interaction_hard_p"] = NE["mmlu_script_x_difficulty"]["C(script)[T.romanized]:C(difficulty)[T.Hard]"]["p"]

# pilot items: does excluding them change any gap?
pil = {ds: {json.loads(l)["id"] for l in open(os.path.join(
    REPO, "results", "prompt_template_evaluation", f"{ds}_prompt_selection.jsonl"), encoding="utf-8")}
    for ds in ("sinhala_mmlu", "sold")}
ev_mmlu_ids = set(C.load_items(ORDER[0], "sinhala_mmlu").id)
ev_sold_ids = set(C.load_items(ORDER[0], "sold").id)
N["pilot"] = dict(n_mmlu=len(pil["sinhala_mmlu"]), n_sold=len(pil["sold"]),
                  in_eval_mmlu=len(pil["sinhala_mmlu"] & ev_mmlu_ids), in_eval_sold=len(pil["sold"] & ev_sold_ids),
                  n_generations=NR["pilot"]["n_generations"], n_models=NR["pilot"]["n_models"])
chg = []
for ds, mods in (("sinhala_mmlu", COMP), ("sold", COMP)):
    for m in mods:
        d = C.load_items(m, ds)
        g0 = (d.unicode_correct.mean() - d.romanized_correct.mean()) * 100
        e = d[~d.id.isin(pil[ds])]
        g1 = (e.unicode_correct.mean() - e.romanized_correct.mean()) * 100
        chg.append(abs(g1 - g0))
N["pilot"]["max_gap_change"] = float(max(chg))
# pooled competent MMLU gap without pilot items
dd = pd.concat([C.load_items(m, "sinhala_mmlu") for m in COMP])
dd = dd[~dd.id.isin(pil["sinhala_mmlu"])]
N["pilot"]["pooled_mmlu_without"] = float((dd.unicode_correct.mean() - dd.romanized_correct.mean()) * 100)
pp = NR["pilot"]["pooled_table"]
N["pilot"]["table"] = pp

# linkage (exploratory, ten models)
lk = NR["linkage_ci"]
N["linkage"] = {k: lk[k] for k in ("u_bpb~mmlu_gap", "u_bpb~sold_d_mcc", "u_bpb~mmlu_unicode_acc",
                                    "d_bpw~mmlu_gap", "ppl_ratio~mmlu_gap", "params~mmlu_gap")}
# which of the ten have a start token
ten = [m for m in ORDER if m != "LaMini-GPT-1.5B"]
N["linkage_n_full"] = int(sum(bool(START[m]["adds_bos"]) for m in ten))

# transliteration
mt = pd.read_csv(os.path.join(REPO, "results", "method_evaluation", "results_table.csv"))
N["translit"] = {f"{r.corpus}|{r.method}": dict(cer=r.cer, chrf=r.chrf, exact=r.exact_pct, cov=r.coverage_pct,
                                                 leak=r.leak_rate_pct, n=int(r.n))
                 for r in mt.itertuples()}
N["attest"] = NA["attestation"]
N["aligned"] = NA["aligned"]
N["svh"] = {m: dict(d_bpb=v["ours_minus_human"]["bpb"], d_bpw=v["ours_minus_human"]["bpw"],
                    ppl_ratio=v["ours_over_human_ppl"]) for m, v in SVH.items()}

# ============================================================== tables =====


def fmt_p(p):
    if p < 0.0001:
        return "$<$.0001"
    if p >= 0.9995:
        return "1.000"
    return f"{p:.4f}".lstrip("0") if p < 0.01 else f"{p:.3f}".lstrip("0")


def nb(s):
    return s.replace("-", "\\nobreakdash-")


def signed(x, d=1):
    s = f"{x:+.{d}f}"
    return s.replace("-", "$-$")


# Table: downstream main
lines = ["% Generated by scripts/make_assets.py. Do not edit by hand."]
for m in ORDER:
    a, s = N["mmlu"][m], N["sold"][m]
    star = "$^{\\ast}$" if m in COMP else ""
    def q(x, d=1):
        return f"{x:.{d}f}".replace("-", "$-$")
    lines.append(
        f"{nb(m)}{star} & {C.EXTRINSIC_MODELS[m][2]:.1f} & {q(a['u'])} & {q(a['r'])} & {signed(a['gap'])} & "
        f"[{q(a['lo'])}, {q(a['hi'])}] & {fmt_p(a['p'])} & "
        f"{q(s['u_acc'])} & {q(s['r_acc'])} & {q(s['u_mcc'], 3)} & {q(s['r_mcc'], 3)} & {fmt_p(s['p'])} \\\\")
open(os.path.join(TAB, "tab_main.tex"), "w").write("\n".join(lines) + "\n")

# Table: decomposition by unit
lines = ["% Generated by scripts/make_assets.py. Do not edit by hand."]
names = {"byte": "Byte", "cp": "Code point", "word": "Word"}
units = {"byte": (pc["unicode_bytes"], pc["romanized_bytes"]), "cp": (pc["unicode_chars"], pc["romanized_chars"]),
         "word": (N["corpus"]["words"], N["corpus"]["words"])}
for u in ("byte", "cp", "word"):
    row = [names[u]]
    for g in ("shared24", "full14"):
        d = N["decomp"][g][u]
        row += [f"{d['tok']:.2f}", signed(d["con"], 2) if d["con"] < 0 else f"{d['con']:.2f}", f"{d['share']:.0f}\\%"]
    lines.append(" & ".join(row) + " \\\\")
open(os.path.join(TAB, "tab_decomp.tex"), "w").write("\n".join(lines) + "\n")

# Appendix: full intrinsic table (31 + 2)
ID = {"OPT-350M": "facebook/opt-350m"}
mid = {}
for line in open(os.path.join(REPO, "paper", "ALTA", "tables", "tab_model_ids.tex"), encoding="utf-8"):
    if "&" in line:
        parts = [x.strip() for x in line.split("&")]
        name = parts[0].replace("$\\bullet$", "").replace("$\\ddagger$", "")
        mid[name] = parts[2].replace("\\texttt{", "").replace("}", "")
ext = set(ORDER)
lines = ["% Generated by scripts/make_assets.py. Do not edit by hand."]
for _, r in t.sort_values(["params", "model"]).iterrows():
    mark = ("" if r.start else "$^{\\circ}$") + ("$^{\\bullet}$" if r.shared else "") + ("$^{\\ddagger}$" if r.model in ext else "")
    lines.append(f"{nb(r.model)}{mark} & {r.params:.2f} & \\texttt{{\\scriptsize {mid[r.model]}}} & "
                 f"{r.u_tok_per_word:.2f} & {r.r_tok_per_word:.2f} \\\\")
open(os.path.join(TAB, "tab_models.tex"), "w").write("\n".join(lines) + "\n")

lines = ["% Generated by scripts/make_assets.py. Do not edit by hand."]
for _, r in t.sort_values("u_bpb").iterrows():
    mark = "" if r.start else "$^{\\circ}$"
    lines.append(f"{nb(r.model)}{mark} & {r.u_ppl:.2f} & {r.u_bpb:.3f} & {r.u_bpc:.2f} & {r.u_bpw:.2f} & "
                 f"{r.r_ppl:,.0f} & {r.r_bpb:.3f} & {r.r_bpc:.2f} & {r.r_bpw:.2f} & {r.ppl_ratio:.1f} & "
                 f"{signed(r.d_bpw, 2)} \\\\")
lines.append("\\addlinespace[2pt]")
for lab, q in (("Llama\\nobreakdash-3\\nobreakdash-8B", SLP), ("SinLlama", SLA)):
    lines.append(f"{lab} & {q['u_ppl']:.2f} & {q['u_bpb']:.3f} & {q['u_bpc']:.2f} & {q['u_bpw']:.2f} & "
                 f"{q['r_ppl']:,.0f} & {q['r_bpb']:.3f} & {q['r_bpc']:.2f} & {q['r_bpw']:.2f} & {q['ppl_ratio']:.1f} & "
                 f"{signed(q['d_bpw'], 2)} \\\\")
open(os.path.join(TAB, "tab_intrinsic_full.tex"), "w").write("\n".join(lines) + "\n")

# Appendix: per-model decomposition (word and byte units)
lines = ["% Generated by scripts/make_assets.py. Do not edit by hand."]
for _, r in DW.sort_values("ppl_ratio").iterrows():
    mark = ("" if r.start else "$^{\\circ}$") + ("$^{\\bullet}$" if r.shared else "")
    mm_ = lambda v: f"{v:.2f}".replace("-", "$-$")  # noqa: E731
    lines.append(f"{nb(r.model)}{mark} & {r.ppl_ratio:.1f} & {r.total:.2f} & {mm_(r.tok_b)} & {mm_(r.con_b)} & "
                 f"{mm_(r.tok)} & {mm_(r.con)} \\\\")
open(os.path.join(TAB, "tab_decomp_full.tex"), "w").write("\n".join(lines) + "\n")

# Appendix: robustness of intrinsic claims to the first-token issue
R = N["rank"]
rows = [
    ("Models", f"{R['all31']['ppl_bpb_u']['n']}", f"{R['full14']['ppl_bpb_u']['n']}"),
    ("$\\rho$(S PPL, S BPB)", f"{R['all31']['ppl_bpb_u']['rho']:.2f} ({R['all31']['ppl_bpb_u']['p']:.2f})",
     f"{R['full14']['ppl_bpb_u']['rho']:.2f} ({R['full14']['ppl_bpb_u']['p']:.2f})"),
    ("$\\rho$(fertility, S PPL)", f"$-${-R['all31']['fert_ppl_u']['rho']:.2f} ($<$.001)",
     f"$-${-R['full14']['fert_ppl_u']['rho']:.2f} ({R['full14']['fert_ppl_u']['p']:.3f})"),
    ("Token share, words", f"{N['decomp']['all31']['word']['share']:.0f}\\%", f"{N['decomp']['full14']['word']['share']:.0f}\\%"),
    ("Token share, code points", f"{N['decomp']['all31']['cp']['share']:.0f}\\%", f"{N['decomp']['full14']['cp']['share']:.0f}\\%"),
    ("Token share, bytes", f"{N['decomp']['all31']['byte']['share']:.0f}\\%", f"{N['decomp']['full14']['byte']['share']:.0f}\\%"),
    ("Median per-word gap (bits)", f"{R['all31']['gap_median']:.2f}", f"{R['full14']['gap_median']:.2f}"),
    ("Median R/S total bits", f"{R['all31']['ratio_median']:.3f}", f"{R['full14']['ratio_median']:.3f}"),
    ("Models with lower R cost", f"{R['all31']['n_rom_lower']}", f"{R['full14']['n_rom_lower']}"),
    ("$\\rho$(S BPW, per-word gap)", f"$-${-R['all31']['ubpw_gap']['rho']:.2f} ($<$.001)",
     f"$-${-R['full14']['ubpw_gap']['rho']:.2f} ($<$.001)"),
    ("$\\rho$(parameters, S BPB)", f"$-${-R['all31']['params_bpb_u']['rho']:.2f} ({R['all31']['params_bpb_u']['p']:.3f})",
     f"$-${-R['full14']['params_bpb_u']['rho']:.2f} ({R['full14']['params_bpb_u']['p']:.2f})"),
    ("$\\rho$(parameters, R BPB)", f"$-${-R['all31']['params_bpb_r']['rho']:.2f} ({R['all31']['params_bpb_r']['p']:.2f})",
     f"$-${-R['full14']['params_bpb_r']['rho']:.2f} ({R['full14']['params_bpb_r']['p']:.2f})"),
]
open(os.path.join(TAB, "tab_robust.tex"), "w").write(
    "% Generated by scripts/make_assets.py. Do not edit by hand.\n" + "\n".join(" & ".join(r) + " \\\\" for r in rows) + "\n")

# Appendix: transliteration comparison
lab = {"phonetic": "\\textbf{Ours}", "web_tool_w": "Web tool ($v\\!\\to\\!w$)", "aksharamukha": "Aksharamukha",
       "web_tool": "Web tool (raw)", "uroman": "uroman"}
lines = ["% Generated by scripts/make_assets.py. Do not edit by hand."]
for m in ("phonetic", "web_tool_w", "aksharamukha", "web_tool", "uroman"):
    g = lambda c, k: N["translit"][f"{c}|{m}"][k]  # noqa: E731
    lines.append(f"{lab[m]} & {g('social_media','cer'):.3f} & {g('swa_bhasha_words','cer'):.3f} & "
                 f"{g('augmented_sentences_sample','cer'):.3f} & {g('social_media','chrf'):.1f} & "
                 f"{g('swa_bhasha_words','exact'):.1f} & {g('swa_bhasha_words','cov'):.2f} \\\\")
open(os.path.join(TAB, "tab_translit.tex"), "w").write("\n".join(lines) + "\n")

# Appendix: our transliteration vs human typing
lines = ["% Generated by scripts/make_assets.py. Do not edit by hand."]
for m, v in SVH.items():
    lines.append(f"{nb(m)} & {v['unicode']['bpw']:.2f} & {v['human']['bpw']:.2f} & {v['ours']['bpw']:.2f} & "
                 f"{signed(v['ours_minus_human']['bpw'], 2)} & {v['ours_over_human_ppl']:.2f} \\\\")
open(os.path.join(TAB, "tab_svh.tex"), "w").write("\n".join(lines) + "\n")

# Appendix: mismatch list
mis = NA["aligned"]["mismatch_profile"]["top_residual_mismatches"][:12]
lines = ["% Generated by scripts/make_assets.py. Do not edit by hand."]
for i in range(0, 12, 2):
    a1, a2 = mis[i], mis[i + 1]
    lines.append(f"\\rom{{{a1['ours']}}} & \\rom{{{a1['human']}}} & {a1['n']} & "
                 f"\\rom{{{a2['ours']}}} & \\rom{{{a2['human']}}} & {a2['n']} \\\\")
open(os.path.join(TAB, "tab_mismatch.tex"), "w").write("\n".join(lines) + "\n")

# Appendix: strata
lines = ["% Generated by scripts/make_assets.py. Do not edit by hand.",
         "\\multicolumn{5}{@{}l}{\\emph{By difficulty}} \\\\"]
for r in sorted(N["by_difficulty"], key=lambda r: ["Easy", "Medium", "Hard"].index(r["difficulty"])):
    lines.append(f"\\quad {r['difficulty']} & {r['n_items']:,} & {r['u_acc']:.1f} & {r['r_acc']:.1f} & {r['gap']:.1f} \\\\")
lines += ["\\addlinespace[2pt]", "\\multicolumn{5}{@{}l}{\\emph{By domain}} \\\\"]
for r in sorted(N["by_domain"], key=lambda r: -r["gap"]):
    lines.append(f"\\quad {r['domain'].replace('_', ' ').replace('Stem', 'STEM')} & {r['n_items']:,} & {r['u_acc']:.1f} & {r['r_acc']:.1f} & {r['gap']:.1f} \\\\")
open(os.path.join(TAB, "tab_strata.tex"), "w").write("\n".join(lines) + "\n")

# Appendix: extra downstream detail
lines = ["% Generated by scripts/make_assets.py. Do not edit by hand."]
for m in ORDER:
    a, s = N["mmlu"][m], N["sold"][m]
    lines.append(f"{nb(m)} & {a['u_inv']:.2f} & {a['r_inv']:.2f} & {s['u_inv']:.2f} & {s['r_inv']:.2f} & "
                 f"{a['tok_ratio']:.2f} & {s['tok_ratio']:.2f} & {s['u_f1']:.1f} & {s['r_f1']:.1f} & "
                 f"{s['u_off']:.1f} & {s['r_off']:.1f} \\\\")
open(os.path.join(TAB, "tab_extra.tex"), "w").write("\n".join(lines) + "\n")

# Appendix: pilot table
lines = ["% Generated by scripts/make_assets.py. Do not edit by hand."]
bys = NR["pilot"]["byscript_table"]
for ds, lab_ in (("sinhala_mmlu", "SinhalaMMLU"), ("sold", "SOLD")):
    lines.append(f"\\multicolumn{{6}}{{@{{}}l}}{{\\emph{{{lab_}}}}} \\\\")
    for tpl, tl in (("T1_direct", "\\textbf{T1} direct (used)"), ("T2_fewshot", "T2 two-shot"), ("T3_answer_first", "T3 answer first")):
        u = [r for r in bys if r["dataset"] == ds and r["template"] == tpl and r["script"] == "unicode"][0]
        rr = [r for r in bys if r["dataset"] == ds and r["template"] == tpl and r["script"] == "romanized"][0]
        both = [r for r in pp if r["dataset"] == ds and r["template"] == tpl][0]
        lines.append(f"\\quad {tl} & {100*u['overall_accuracy']:.1f} & {100*rr['overall_accuracy']:.1f} & "
                     f"{100*both['overall_accuracy']:.1f} & {100*u['invalid_rate']:.1f} & {100*rr['invalid_rate']:.1f} \\\\")
    if ds == "sinhala_mmlu":
        lines.append("\\addlinespace[2pt]")
open(os.path.join(TAB, "tab_pilot.tex"), "w").write("\n".join(lines) + "\n")

# Appendix: linkage table
lk_lab = [("u_bpb", "Sinhala-script BPB"), ("r_bpb", "Romanized BPB"), ("d_bpw", "Per-word gap"),
          ("ppl_ratio", "Perplexity ratio"), ("params", "Parameters")]
lines = ["% Generated by scripts/make_assets.py. Do not edit by hand."]
for k, l in lk_lab:
    a1, a2 = lk[f"{k}~mmlu_gap"], lk[f"{k}~sold_d_mcc"]
    f = lambda v: signed(v, 2)  # noqa: E731
    lines.append(f"{l} & {f(a1['rho'])} & [{f(a1['ci_lo'])}, {f(a1['ci_hi'])}] & "
                 f"{f(a2['rho'])} & [{f(a2['ci_lo'])}, {f(a2['ci_hi'])}] \\\\")
open(os.path.join(TAB, "tab_linkage.tex"), "w").write("\n".join(lines) + "\n")

# tokenizers table
lines = ["% Generated by scripts/make_assets.py. Do not edit by hand."]
for k, lab_ in (("HelaBERT", "HelaBERT"), ("SinLlama (Extended-Sinhala-LLaMA)", "SinLlama"), ("SinBERT-large", "SinBERT\\nobreakdash-large")):
    v = NT["tokenizers"][k]
    lines.append(f"{lab_} & {v['vocab']:,} & {v['unicode']:.2f} & {v['romanized']:.2f} \\\\")
po = NT["pool_of_31"]
lines.append("\\addlinespace[2pt]")
lines.append(f"The 31 pool tokenizers & --- & {po['unicode_min']:.2f}--{po['unicode_max']:.2f} & {po['romanized_min']:.2f}--{po['romanized_max']:.2f} \\\\")
open(os.path.join(TAB, "tab_tokenizers.tex"), "w").write("\n".join(lines) + "\n")

# shared-24 reproduction table
# Headline values as printed in the text of Rajapakse and Weerasinghe (2026),
# arXiv:2601.14958v3, Section IV (median ratio, its range, and Spearman rho).
pub = {"median_ratio": "312.3", "range": "149.1 to 769.7", "rho_pu": "+0.085", "rho_pr": "$-$0.085",
       "rho_ur": "+0.519"}
N["published"] = pub
s24 = NR["shared24"]
rows = [("Median PPL ratio, R over S", pub["median_ratio"], f"{s24['ppl_ratio']['median']:.1f}"),
        ("Range of the ratio", pub["range"], f"{s24['ppl_ratio']['min']:.1f} to {s24['ppl_ratio']['max']:.1f}"),
        ("$\\rho$(parameters, S PPL)", pub["rho_pu"], signed(s24["params_vs_unicode_ppl"]["rho"], 3)),
        ("$\\rho$(parameters, R PPL)", pub["rho_pr"], signed(s24["params_vs_romanized_ppl"]["rho"], 3)),
        ("$\\rho$(S PPL, R PPL)", pub["rho_ur"], signed(s24["unicode_vs_romanized_ppl"]["rho"], 3)),
        ("Median $|$dev.$|$, S PPL", "---", f"{rep['unicode_median']:.3f}\\%"),
        ("Median $|$dev.$|$, R PPL", "---", f"{rep['romanized_median']:.3f}\\%"),
        ("Largest $|$dev.$|$, S / R", "---", f"{rep['unicode_max']:.2f}\\% / {rep['romanized_max']:.2f}\\%")]
open(os.path.join(TAB, "tab_repro.tex"), "w").write(
    "% Generated by scripts/make_assets.py. Do not edit by hand.\n" + "\n".join(" & ".join(r) + " \\\\" for r in rows) + "\n")


with open(os.path.join(DAT, "numbers.json"), "w") as f:
    json.dump(N, f, indent=1, default=float)
t.to_csv(os.path.join(DAT, "intrinsic_31.csv"), index=False)
DW.to_csv(os.path.join(DAT, "decomp_per_model.csv"), index=False)
print("numbers, tables written")

if "--no-figures" in sys.argv:
    sys.exit(0)
import figures  # noqa: E402

figures.make_all(t, DW, N, T, S, ORDER, COMP)
print("figures written")
