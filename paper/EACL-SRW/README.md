# EACL 2027 Student Research Workshop paper

**Re-measuring the Gap Between Native-Script and Romanized Sinhala in Small Language Models**

Long paper (research paper track), anonymous review version, official ACL
style files (`acl.sty`, `acl_natbib.bst`, unmodified).

## Build

Upload this whole folder to Overleaf and set the compiler to **pdfLaTeX**, or
run locally:

```bash
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

The main content (Sections 1 to 7) ends on page 8. Limitations, the ethics
statement, references and appendices follow and do not count towards the limit.

Sinhala text is set as small vector PDFs in `sinhala/`, because pdfLaTeX cannot
shape Sinhala. They were made once with XeLaTeX and Noto Serif Sinhala by
`sinhala/make_glyphs.py`.

## Where the numbers come from

No number is typed by hand.

| File | What it does |
|---|---|
| `scripts/make_assets.py` | Reads the per-item outputs in `results/` and the frozen analysis in `paper/analysis/out/`, writes `data/numbers.json`, every table body in `tables/` and every figure in `figures/` |
| `scripts/figures.py` | The plotted figures, one PDF per panel for Figures 2 and 4 (Figure 1 is TikZ in `main.tex`) |
| `scripts/verify_paper.py` | Checks 91 numbers quoted in `main.tex` against `data/numbers.json` |
| `scripts/check_start_token.py` | Loads the 31 tokenizers and checks which ones add a start token, against the recorded token counts. Writes `data/start_token_check.json` |
| `scripts/rescore_with_start_token.py` | CPU re-scoring of a model with a start token prepended. Writes `data/rescore_<model>.json` (run for Pythia-410M and BLOOM-560M) |

```bash
python paper/EACL-SRW/scripts/make_assets.py
python paper/EACL-SRW/scripts/verify_paper.py
```

## How the reviews were addressed

See `REVIEW_RESPONSES.md`.
