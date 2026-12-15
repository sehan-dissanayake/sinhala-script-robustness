"""Figures for the EACL 2027 SRW paper. Called from make_assets.py.

Multi-panel figures are written as one PDF per panel, so that the paper can
place them with subcaption and refer to each panel by label. Every panel of a
figure has the same height and the same top and bottom margins, so the axes
line up when the panels sit side by side. PDFs are included at their natural
size, so the fonts in the figures keep the size set here.
"""
from __future__ import annotations

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(os.path.dirname(HERE), "figures")
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

COL = 3.03   # ACL column width in inches
FULL = 6.30  # ACL text width in inches
SIN = "#0B62A4"     # Sinhala script
ROM = "#D1495B"     # Romanized
TOKC = "#7A7A7A"    # token-count term
CONC = "#2A9D8F"    # per-unit term
INK = "#222222"
GRID = "#E6E6E6"
MINUS = "\u2212"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8.8,
    "axes.labelsize": 8.8,
    "axes.titlesize": 8.8,
    "xtick.labelsize": 8.0,
    "ytick.labelsize": 8.0,
    "legend.fontsize": 7.6,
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
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def _save(fig, name):
    fig.savefig(os.path.join(FIG, f"{name}.pdf"))
    fig.savefig(os.path.join(FIG, f"{name}.png"), dpi=220)
    plt.close(fig)


def _grid(ax, axis="both"):
    ax.grid(True, axis=axis, color=GRID, lw=0.5, zorder=0)
    ax.set_axisbelow(True)


def _m(x, d=2):
    return f"{x:.{d}f}".replace("-", MINUS)


# --------------------------------------------------------------- figure 2 --
P2_H = 2.25                                   # panel height (in)
P2_W = 2.05                                   # panel width (in)
P2_MARGIN = dict(top=0.885, bottom=0.245)      # shared, so the axes line up


def fig_intrinsic(t, N):
    # (a) perplexity against tokens per Sinhala word
    fig, ax = plt.subplots(figsize=(P2_W, P2_H))
    fig.subplots_adjust(left=0.235, right=0.97, **P2_MARGIN)
    _grid(ax)
    ax.scatter(t.u_tok_per_word, t.u_ppl, s=16, color=SIN, edgecolor="white", lw=0.4, zorder=3)
    ax.set_yscale("log")
    ax.set_yticks([3, 5, 10, 20])
    ax.set_yticklabels(["3", "5", "10", "20"])
    ax.minorticks_off()
    ax.set_xlim(3.4, 15.2)
    ax.set_ylim(2.2, 33)
    ax.set_xlabel("Tokens per Sinhala-script word")
    ax.set_ylabel("Sinhala-script perplexity")
    ax.set_title(f"Spearman $\\rho = {_m(N['rank']['all31']['fert_ppl_u']['rho'])}$", pad=3)
    ax.annotate("Qwen3.5 and\nGemma tokenizers", xy=(4.75, 21.5), xytext=(7.0, 23.0), fontsize=6.9,
                color="#555555", ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color="#999999", lw=0.5))
    _save(fig, "fig2a")

    # (b) rank by perplexity against rank by bits per byte
    fig, ax = plt.subplots(figsize=(P2_W, P2_H))
    fig.subplots_adjust(left=0.235, right=0.97, **P2_MARGIN)
    _grid(ax)
    ax.plot([0, 32], [0, 32], ls=(0, (3, 2)), color="#AAAAAA", lw=0.7, zorder=1)
    ax.scatter(t.rank_bpb, t.rank_ppl, s=16, color=SIN, edgecolor="white", lw=0.4, zorder=3)
    for m, (x, y, ha) in {"Gemma-2-9B": (3.2, 20.5, "left"), "OPT-2.7B": (31.0, 2.6, "right")}.items():
        rr = t[t.model == m].iloc[0]
        ax.annotate(m, xy=(rr.rank_bpb, rr.rank_ppl), xytext=(x, y), fontsize=6.9, ha=ha, va="center",
                    color="#333333", arrowprops=dict(arrowstyle="-", color="#999999", lw=0.5, shrinkB=2.5))
    ax.set_xlim(0, 32)
    ax.set_ylim(0, 32)
    ax.set_xticks([1, 8, 16, 24, 31])
    ax.set_yticks([1, 8, 16, 24, 31])
    ax.set_xlabel("Rank by bits per byte")
    ax.set_ylabel("Rank by perplexity")
    ax.set_title(f"Spearman $\\rho = {_m(N['rank']['all31']['ppl_bpb_u']['rho'])}$", pad=3)
    _save(fig, "fig2b")

    # (c) split of the mean log2 ratio, the 24 models of the original benchmark
    fig, ax = plt.subplots(figsize=(P2_W, P2_H))
    fig.subplots_adjust(left=0.215, right=0.99, **P2_MARGIN)
    _grid(ax, "y")
    g = N["decomp"]["shared24"]
    units = [("byte", "Byte"), ("cp", "Character"), ("word", "Word")]
    x = np.arange(3)
    w = 0.36
    tok = [g[u]["tok"] for u, _ in units]
    con = [g[u]["con"] for u, _ in units]
    ax.bar(x - w / 2, tok, w, color=TOKC, zorder=3, label="token-count term")
    ax.bar(x + w / 2, con, w, color=CONC, zorder=3, label="per-unit term")
    ax.axhline(0, color="#444444", lw=0.6, zorder=4)
    tot = g["mean_log2"]
    ax.axhline(tot, color=INK, lw=0.8, ls=(0, (4, 2)), zorder=2)
    ax.text(-0.6, tot + 0.2, f"total {tot:.2f} bits", ha="left", va="bottom", fontsize=6.6)
    for i in range(3):
        for dx, v in ((-w / 2 - 0.03, tok[i]), (w / 2 + 0.03, con[i])):
            ax.text(x[i] + dx, v + (0.15 if v >= 0 else -0.15), _m(v), ha="center",
                    va="bottom" if v >= 0 else "top", fontsize=6.4, zorder=5)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{l}\n({g[u]['share']:.0f}%)" for u, l in units], fontsize=7.2)
    ax.set_xlim(-0.64, 2.64)
    ax.set_ylim(-2.2, 13.2)
    ax.set_yticks([-2, 0, 2, 4, 6, 8, 10, 12])
    ax.set_yticklabels([_m(v, 0) for v in [-2, 0, 2, 4, 6, 8, 10, 12]])
    ax.set_ylabel("Mean $\\log_2$ PPL ratio (bits)")
    ax.legend(loc="upper center", frameon=False, ncol=2, handlelength=0.9, handletextpad=0.3,
              columnspacing=0.6, borderaxespad=0.0, fontsize=6.7, bbox_to_anchor=(0.5, 1.01))
    ax.set_title("The 24 original models", pad=3)
    _save(fig, "fig2c")


# --------------------------------------------------------------- figure 3 --
def fig_per_word(t, N):
    d = t.sort_values("u_bpw", ascending=False).reset_index(drop=True)
    sl = N["sinllama"]
    extra = pd.DataFrame([dict(model="Llama-3-8B", u_bpw=sl["base_u_bpw"], r_bpw=sl["base_r_bpw"]),
                          dict(model="SinLlama", u_bpw=sl["ad_u_bpw"], r_bpw=sl["ad_r_bpw"])])
    n = len(d)
    fig, ax = plt.subplots(figsize=(COL, 5.2))
    fig.subplots_adjust(left=0.43, right=0.985, top=0.955, bottom=0.075)
    _grid(ax, "x")
    ys = np.arange(n)[::-1] + 3.2
    ye = np.array([1.0, 0.0])

    def draw(rows, yy):
        for (_, r), y in zip(rows.iterrows(), yy):
            ax.plot([r.u_bpw, r.r_bpw], [y, y], color="#BBBBBB", lw=1.1, zorder=2, solid_capstyle="round")
            ax.scatter(r.u_bpw, y, s=15, color=SIN, zorder=3, edgecolor="white", lw=0.3)
            ax.scatter(r.r_bpw, y, s=15, color=ROM, zorder=3, edgecolor="white", lw=0.3, marker="D")

    draw(d, ys)
    draw(extra, ye)
    ax.set_yticks(list(ys) + list(ye))
    ax.set_yticklabels(list(d.model) + list(extra.model), fontsize=7.4)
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
    _save(fig, "fig_per_word")


# --------------------------------------------------------------- figure 4 --
P4_H = 2.4
P4_MARGIN = dict(top=0.97, bottom=0.175)


def fig_downstream(N, ORDER, COMP):
    order = list(ORDER)          # by size, as in Table 2
    y = np.arange(len(order))[::-1]
    ylim = (-0.95, len(order) - 0.1)
    chance = N["chance_mmlu"]

    def dumbbell(ax, vals, m, yy):
        a = 1.0 if m in COMP else 0.45
        ax.plot(vals, [yy, yy], color="#BBBBBB", lw=1.2, zorder=2, alpha=a)
        ax.scatter(vals[0], yy, s=16, color=SIN, zorder=3, alpha=a, edgecolor="white", lw=0.3)
        ax.scatter(vals[1], yy, s=15, color=ROM, zorder=3, alpha=a, edgecolor="white", lw=0.3, marker="D")

    # (a) SinhalaMMLU accuracy, with model names
    fig, ax = plt.subplots(figsize=(2.55, P4_H))
    fig.subplots_adjust(left=0.47, right=0.97, **P4_MARGIN)
    _grid(ax, "x")
    for m, yy in zip(order, y):
        if m == "LaMini-GPT-1.5B":
            ax.text(chance + 0.6, yy, "not shown (unreadable)", fontsize=6.4, va="center", ha="left",
                    color="#777777")
        else:
            dumbbell(ax, [N["mmlu"][m]["u"], N["mmlu"][m]["r"]], m, yy)
    ax.axvline(chance, color="#555555", lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax.text(chance + 0.4, -0.62, "chance", fontsize=6.6, ha="left", va="center", color="#555555")
    ax.set_xlim(20.5, 46)
    ax.set_yticks(y)
    ax.set_yticklabels([m + ("$^{\\ast}$" if m in COMP else "") for m in order], fontsize=7.0)
    ax.set_ylim(*ylim)
    ax.tick_params(axis="y", length=0, pad=2)
    ax.set_xlabel("Accuracy (%)")
    _save(fig, "fig4a")

    # (b) SOLD MCC, same rows
    fig, ax = plt.subplots(figsize=(1.55, P4_H))
    fig.subplots_adjust(left=0.05, right=0.96, **P4_MARGIN)
    _grid(ax, "x")
    for m, yy in zip(order, y):
        dumbbell(ax, [N["sold"][m]["u_mcc"], N["sold"][m]["r_mcc"]], m, yy)
    ax.axvline(0, color="#555555", lw=0.6, zorder=1)
    ax.set_xlim(-0.07, 0.31)
    ax.set_xticks([0, 0.1, 0.2, 0.3])
    ax.set_xticklabels(["0", ".1", ".2", ".3"])
    ax.set_yticks(y)
    ax.set_yticklabels([])
    ax.set_ylim(*ylim)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("MCC")
    h = [Line2D([0], [0], marker="o", color="w", markerfacecolor=SIN, markersize=4.5, label="Sinhala script"),
         Line2D([0], [0], marker="D", color="w", markerfacecolor=ROM, markersize=4, label="Romanized")]
    ax.legend(handles=h, loc="upper right", frameon=True, framealpha=1, edgecolor="#DDDDDD", fontsize=6.6,
              handletextpad=0.2, borderaxespad=0.2)
    _save(fig, "fig4b")

    # (c) Romanized against Sinhala-script accuracy, models and item groups
    fig, ax = plt.subplots(figsize=(2.08, P4_H))
    fig.subplots_adjust(left=0.2, right=0.97, **P4_MARGIN)
    _grid(ax)
    pts = [(N["mmlu"][m]["u"], N["mmlu"][m]["r"], m in COMP) for m in order if m != "LaMini-GPT-1.5B"]
    cells = pd.read_csv(os.path.join(REPO, "paper", "analysis", "out", "mmlu_strata.csv"))
    ax.plot([18, 47], [18, 47], color="#AAAAAA", lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax.axhline(chance, color="#CCCCCC", lw=0.6, zorder=1)
    ax.axvline(chance, color="#CCCCCC", lw=0.6, zorder=1)
    xm = np.array([p[0] for p in pts]); ym = np.array([p[1] for p in pts])
    comp = np.array([p[2] for p in pts])
    fm, fc = N["flat_models"], N["flat_cells"]
    xx = np.linspace(20.5, 45.5, 10)
    ax.plot(xx, fm["intercept"] + fm["slope"] * xx, color=INK, lw=0.9, zorder=2)
    xc = np.linspace(cells.u.min() - 1, cells.u.max() + 1, 10)
    ax.plot(xc, fc["intercept"] + fc["slope"] * xc, color=CONC, lw=0.9, zorder=2)
    ax.scatter(cells.u, cells.r, s=11, marker="s", color=CONC, alpha=0.85, edgecolor="white", lw=0.3, zorder=3,
               label=f"16 item groups (slope {fc['slope']:.2f})")
    ax.scatter(xm[comp], ym[comp], s=18, color=INK, edgecolor="white", lw=0.3, zorder=4,
               label=f"10 models (slope {fm['slope']:.2f})")
    ax.scatter(xm[~comp], ym[~comp], s=16, facecolor="white", edgecolor=INK, lw=0.8, zorder=4)
    ax.set_xlim(20, 46)
    ax.set_ylim(20, 46)
    ax.set_xticks([20, 25, 30, 35, 40, 45])
    ax.set_xlabel("Sinhala-script accuracy (%)")
    ax.set_ylabel("Romanized accuracy (%)", labelpad=1)
    ax.legend(loc="upper left", frameon=False, fontsize=6.5, handletextpad=0.2, borderaxespad=0.2)
    _save(fig, "fig4c")


def make_all(t, DW, N, T, S, ORDER, COMP):
    for f in os.listdir(FIG):
        os.remove(os.path.join(FIG, f))
    fig_intrinsic(t, N)
    fig_per_word(t, N)
    fig_downstream(N, ORDER, COMP)
