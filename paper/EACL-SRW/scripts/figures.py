"""Figures for the EACL 2027 SRW paper. Called from make_assets.py."""
from __future__ import annotations

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from scipy import stats  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(os.path.dirname(HERE), "figures")
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

COL = 3.03   # ACL column width in inches (7.7 cm)
FULL = 6.30  # ACL text width in inches (16 cm)
SIN = "#0B62A4"     # Sinhala script
ROM = "#D1495B"     # Romanized
TOKC = "#7A7A7A"    # token-count term
CONC = "#2A9D8F"    # per-unit (content) term
INK = "#222222"
GRID = "#E6E6E6"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8.2,
    "axes.labelsize": 8.2,
    "axes.titlesize": 8.4,
    "xtick.labelsize": 7.6,
    "ytick.labelsize": 7.6,
    "legend.fontsize": 7.4,
    "axes.edgecolor": "#444444",
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "xtick.major.size": 2.5,
    "ytick.major.size": 2.5,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.labelcolor": INK,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "savefig.dpi": 300,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def _save(fig, name, tight=True):
    kw = dict(bbox_inches="tight", pad_inches=0.02) if tight else {}
    fig.savefig(os.path.join(FIG, f"{name}.pdf"), **kw)
    fig.savefig(os.path.join(FIG, f"{name}.png"), dpi=220, **kw)
    plt.close(fig)


def _panel(ax, letter, x=-0.02, y=1.04):
    ax.text(x, y, f"({letter})", transform=ax.transAxes, fontsize=8, fontweight="bold",
            va="bottom", ha="right", color=INK)


def _grid(ax, axis="both"):
    ax.grid(True, axis=axis, color=GRID, lw=0.5, zorder=0)
    ax.set_axisbelow(True)


# ------------------------------------------------------------------ fig 2 --
def fig_intrinsic(t, N):
    fig, axes = plt.subplots(1, 3, figsize=(FULL, 2.45),
                             gridspec_kw=dict(width_ratios=[1, 1, 1.05], wspace=0.42))
    fig.subplots_adjust(left=0.07, right=0.995, top=0.90, bottom=0.28)
    full = t.start.to_numpy()

    # (a) perplexity against tokens per Sinhala word
    ax = axes[0]
    _grid(ax)
    ax.scatter(t.u_tok_per_word[full], t.u_ppl[full], s=16, color=SIN, edgecolor="white", lw=0.4, zorder=3)
    ax.scatter(t.u_tok_per_word[~full], t.u_ppl[~full], s=15, facecolor="white", edgecolor=SIN, lw=0.9, zorder=3)
    ax.set_yscale("log")
    ax.set_yticks([3, 5, 10, 20])
    ax.set_yticklabels(["3", "5", "10", "20"])
    ax.minorticks_off()
    ax.set_xlim(3.4, 15.2)
    ax.set_ylim(2.2, 33)
    ax.set_xlabel("Tokens per Sinhala-script word")
    ax.set_ylabel("Sinhala-script perplexity")
    r = N["rank"]["all31"]["fert_ppl_u"]["rho"]
    ax.set_title(f"Spearman $\\rho = {r:.2f}$".replace("-", "\u2212"), fontsize=8.2, pad=3)
    ax.annotate("Qwen3.5 and Gemma\ntokenizers", xy=(4.75, 21.5), xytext=(9.0, 24.5), fontsize=7.0,
                color="#555555", ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color="#999999", lw=0.5))
    _panel(ax, "a")

    # (b) rank by perplexity against rank by bits per byte
    ax = axes[1]
    _grid(ax)
    ax.plot([0, 32], [0, 32], ls=(0, (3, 2)), color="#AAAAAA", lw=0.7, zorder=1)
    ax.scatter(t.rank_bpb[full], t.rank_ppl[full], s=16, color=SIN, edgecolor="white", lw=0.4, zorder=3)
    ax.scatter(t.rank_bpb[~full], t.rank_ppl[~full], s=15, facecolor="white", edgecolor=SIN, lw=0.9, zorder=3)
    lab = {"Gemma-2-9B": (3.2, 20.5, "left"), "OPT-2.7B": (30.8, 2.6, "right")}
    for m, (x, y, ha) in lab.items():
        rr = t[t.model == m].iloc[0]
        ax.annotate(m, xy=(rr.rank_bpb, rr.rank_ppl), xytext=(x, y), fontsize=7.0, ha=ha, va="center",
                    color="#333333", arrowprops=dict(arrowstyle="-", color="#999999", lw=0.5, shrinkB=2.5))
    ax.set_xlim(0, 32)
    ax.set_ylim(0, 32)
    ax.set_xticks([1, 8, 16, 24, 31])
    ax.set_yticks([1, 8, 16, 24, 31])
    ax.set_xlabel("Rank by Sinhala-script bits per byte")
    ax.set_ylabel("Rank by Sinhala-script perplexity")
    r = N["rank"]["all31"]["ppl_bpb_u"]["rho"]
    ax.set_title(f"Spearman $\\rho = {r:.2f}$", fontsize=8.2, pad=3)
    _panel(ax, "b")

    # (c) decomposition of the mean log2 ratio, 24 models of the original benchmark
    ax = axes[2]
    _grid(ax, "y")
    g = N["decomp"]["shared24"]
    units = [("byte", "Byte"), ("cp", "Code point"), ("word", "Word")]
    x = np.arange(3)
    w = 0.33
    tok = [g[u]["tok"] for u, _ in units]
    con = [g[u]["con"] for u, _ in units]
    ax.bar(x - w / 2, tok, w, color=TOKC, zorder=3, label="token-count term")
    ax.bar(x + w / 2, con, w, color=CONC, zorder=3, label="per-unit term")
    ax.axhline(0, color="#444444", lw=0.6, zorder=4)
    tot = g["mean_log2"]
    ax.axhline(tot, color=INK, lw=0.8, ls=(0, (4, 2)), zorder=2)
    ax.text(-0.58, tot + 0.2, f"total {tot:.2f} bits", ha="left", va="bottom", fontsize=7.0)
    for i in range(3):
        for dx, v in ((-w / 2, tok[i]), (w / 2, con[i])):
            ax.text(x[i] + dx, v + (0.15 if v >= 0 else -0.15), f"{v:.2f}".replace("-", "\u2212"),
                    ha="center", va="bottom" if v >= 0 else "top", fontsize=6.3, zorder=5,
                    bbox=dict(boxstyle="square,pad=0.05", fc="white", ec="none") if abs(v - tot) < 0.9 else None)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{l}\n({g[u]['share']:.0f}%)" for u, l in units])
    ax.set_xlim(-0.62, 2.62)
    ax.set_ylim(-2.2, 13.2)
    ax.set_yticks([-2, 0, 2, 4, 6, 8, 10, 12])
    ax.set_ylabel("Mean $\\log_2$ of the PPL ratio (bits)")
    ax.legend(loc="upper center", frameon=False, ncol=2, handlelength=0.9, handletextpad=0.3,
              columnspacing=0.8, borderaxespad=0.0, fontsize=6.9, bbox_to_anchor=(0.5, 1.01))
    ax.set_title("The 24 original models", fontsize=8.2, pad=3)
    _panel(ax, "c")
    h = [Line2D([0], [0], marker="o", ls="", markerfacecolor=SIN, markeredgecolor="white", markersize=4.6,
                label="every token scored (start token added)"),
         Line2D([0], [0], marker="o", ls="", markerfacecolor="white", markeredgecolor=SIN, markeredgewidth=0.9,
                markersize=4.2, label="first token not scored (no start token)")]
    fig.legend(handles=h, loc="lower center", ncol=2, frameon=False, fontsize=7.4,
               bbox_to_anchor=(0.36, -0.01), handletextpad=0.2, columnspacing=1.4)
    _save(fig, "fig_intrinsic", tight=False)


# ------------------------------------------------------------------ fig 3 --
def fig_per_word(t, N):
    d = t.sort_values("u_bpw", ascending=False).reset_index(drop=True)
    sl = N["sinllama"]
    extra = pd.DataFrame([
        dict(model="Llama-3-8B", u_bpw=sl["base_u_bpw"], r_bpw=sl["base_r_bpw"], start=True),
        dict(model="SinLlama", u_bpw=sl["ad_u_bpw"], r_bpw=sl["ad_r_bpw"], start=True)])
    n = len(d)
    fig, ax = plt.subplots(figsize=(COL, 5.2))
    fig.subplots_adjust(left=0.43, right=0.985, top=0.955, bottom=0.075)
    _grid(ax, "x")
    ys = np.arange(n)[::-1] + 3.2
    ye = np.array([1.0, 0.0])

    def draw(rows, yy):
        for (_, r), y in zip(rows.iterrows(), yy):
            c = "#BBBBBB"
            ax.plot([r.u_bpw, r.r_bpw], [y, y], color=c, lw=1.1, zorder=2, solid_capstyle="round")
            ax.scatter(r.u_bpw, y, s=15, color=SIN, zorder=3, edgecolor="white", lw=0.3)
            ax.scatter(r.r_bpw, y, s=15, color=ROM, zorder=3, edgecolor="white", lw=0.3, marker="D")

    draw(d, ys)
    draw(extra, ye)
    labels = [m + ("" if s else "$^{\\circ}$") for m, s in zip(d.model, d.start)]
    ax.set_yticks(list(ys) + list(ye))
    ax.set_yticklabels(labels + list(extra.model), fontsize=7.4)
    ax.axhline(2.1, color="#888888", lw=0.5, ls=(0, (2, 2)))
    ax.text(36.2, 0.5, "SinLlama and\nits base model", fontsize=6.6, va="center", ha="right", color="#555555")
    ax.annotate("", xy=(sl["ad_u_bpw"], 0.0), xytext=(sl["base_u_bpw"], 1.0),
                arrowprops=dict(arrowstyle="-|>", color=SIN, lw=0.7, mutation_scale=6, shrinkA=3, shrinkB=3))
    ax.set_xlim(7.5, 36.5)
    ax.set_ylim(-0.7, n + 3.8)
    ax.set_xlabel("Bits per word (lower is better)")
    h = [Line2D([0], [0], marker="o", color="w", markerfacecolor=SIN, markersize=4.5, label="Sinhala script"),
         Line2D([0], [0], marker="D", color="w", markerfacecolor=ROM, markersize=4, label="Romanized")]
    fig.legend(handles=h, loc="upper center", bbox_to_anchor=(0.62, 1.0), ncol=2, frameon=False,
               handletextpad=0.2, columnspacing=1.0, fontsize=7.4)
    ax.tick_params(axis="y", length=0, pad=2)
    _save(fig, "fig_per_word", tight=False)


# ------------------------------------------------------------------ fig 4 --
def fig_downstream(N, ORDER, COMP):
    order = list(ORDER)  # by size, as in the table
    fig = plt.figure(figsize=(FULL, 2.45))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 0.8, 1.05], wspace=0.2, left=0.185, right=0.995,
                          top=0.90, bottom=0.165)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1], sharey=ax1)
    ax3 = fig.add_subplot(gs[0, 2])
    y = np.arange(len(order))[::-1]
    chance = N["chance_mmlu"]
    for ax in (ax1, ax2):
        _grid(ax, "x")
    for m, yy in zip(order, y):
        a = N["mmlu"][m]
        s = N["sold"][m]
        alpha = 1.0 if m in COMP else 0.45
        if m != "LaMini-GPT-1.5B":
            ax1.plot([a["u"], a["r"]], [yy, yy], color="#BBBBBB", lw=1.2, zorder=2, alpha=alpha)
            ax1.scatter(a["u"], yy, s=16, color=SIN, zorder=3, alpha=alpha, edgecolor="white", lw=0.3)
            ax1.scatter(a["r"], yy, s=15, color=ROM, zorder=3, alpha=alpha, edgecolor="white", lw=0.3, marker="D")
        else:
            ax1.text(chance + 0.5, yy, "unreadable output (95.9% of\nSinhala-script items), not shown",
                     fontsize=6.5, va="center", ha="left", color="#777777")
        ax2.plot([s["u_mcc"], s["r_mcc"]], [yy, yy], color="#BBBBBB", lw=1.2, zorder=2, alpha=alpha)
        ax2.scatter(s["u_mcc"], yy, s=16, color=SIN, zorder=3, alpha=alpha, edgecolor="white", lw=0.3)
        ax2.scatter(s["r_mcc"], yy, s=15, color=ROM, zorder=3, alpha=alpha, edgecolor="white", lw=0.3, marker="D")
    ax1.axvline(chance, color="#555555", lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax1.text(chance + 0.3, -0.62, "chance", fontsize=6, ha="left", va="center", color="#555555")
    ax1.set_xlim(20.5, 46)
    ax1.set_yticks(y)
    ax1.set_yticklabels([m + ("$^{\\ast}$" if m in COMP else "") for m in order], fontsize=7.0)
    ax1.set_ylim(-0.95, len(order) - 0.1)
    ax1.tick_params(axis="y", length=0, pad=2)
    ax1.set_xlabel("SinhalaMMLU accuracy (%)")
    ax2.axvline(0, color="#555555", lw=0.6, zorder=1)
    ax2.set_xlim(-0.07, 0.31)
    ax2.set_xticks([0, 0.1, 0.2, 0.3])
    ax2.set_xticklabels(["0", ".1", ".2", ".3"])
    ax2.set_xlabel("SOLD MCC")
    plt.setp(ax2.get_yticklabels(), visible=False)
    ax2.tick_params(axis="y", length=0)
    _panel(ax1, "a", x=-0.01)
    _panel(ax2, "b", x=-0.01)
    h = [Line2D([0], [0], marker="o", color="w", markerfacecolor=SIN, markersize=4.5, label="Sinhala script"),
         Line2D([0], [0], marker="D", color="w", markerfacecolor=ROM, markersize=4, label="Romanized")]
    ax2.legend(handles=h, loc="upper right", frameon=True, framealpha=1, edgecolor="#DDDDDD", fontsize=6.9,
               handletextpad=0.2, borderaxespad=0.2)

    # (c) Romanized against Sinhala-script accuracy, models and item groups
    ax = ax3
    _grid(ax)
    pts = [(N["mmlu"][m]["u"], N["mmlu"][m]["r"], m in COMP) for m in order if m != "LaMini-GPT-1.5B"]
    cells = pd.read_csv(os.path.join(REPO, "paper", "analysis", "out", "mmlu_strata.csv"))
    lo, hi = 18, 47
    ax.plot([lo, hi], [lo, hi], color="#AAAAAA", lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax.axhline(chance, color="#CCCCCC", lw=0.6, zorder=1)
    ax.axvline(chance, color="#CCCCCC", lw=0.6, zorder=1)
    xm = np.array([p[0] for p in pts]); ym = np.array([p[1] for p in pts])
    fm = N["flat_models"]; fc = N["flat_cells"]
    xx = np.linspace(20.5, 45.5, 10)
    ax.plot(xx, fm["intercept"] + fm["slope"] * xx, color=INK, lw=0.9, zorder=2)
    xc = np.linspace(cells.u.min() - 1, cells.u.max() + 1, 10)
    ax.plot(xc, fc["intercept"] + fc["slope"] * xc, color=CONC, lw=0.9, zorder=2)
    ax.scatter(cells.u, cells.r, s=11, marker="s", color=CONC, alpha=0.85, edgecolor="white", lw=0.3, zorder=3,
               label=f"16 item groups (slope {fc['slope']:.2f})")
    comp = np.array([p[2] for p in pts])
    ax.scatter(xm[comp], ym[comp], s=18, color=INK, edgecolor="white", lw=0.3, zorder=4,
               label=f"10 models (slope {fm['slope']:.2f}),\nfilled if competent")
    ax.scatter(xm[~comp], ym[~comp], s=16, facecolor="white", edgecolor=INK, lw=0.8, zorder=4)
    ax.set_xlim(lo + 2, hi - 1)
    ax.set_ylim(lo + 2, hi - 1)
    ax.set_xlabel("Sinhala-script accuracy (%)")
    ax.set_ylabel("Romanized accuracy (%)", labelpad=1)
    ax.legend(loc="upper left", frameon=False, fontsize=6.9, handletextpad=0.2, borderaxespad=0.2)
    ax.set_xticks([20, 25, 30, 35, 40, 45])
    _panel(ax, "c", x=-0.12)
    _save(fig, "fig_downstream", tight=False)


def make_all(t, DW, N, T, S, ORDER, COMP):
    fig_intrinsic(t, N)
    fig_per_word(t, N)
    fig_downstream(N, ORDER, COMP)
