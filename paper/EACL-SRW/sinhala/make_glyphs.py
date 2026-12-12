"""Render the Sinhala snippets used in the paper as small vector PDFs.

pdfLaTeX cannot shape Sinhala, so each snippet is set once with XeLaTeX and
Noto Serif Sinhala (SIL Open Font License) and then included as a graphic.
Every PDF gets the same strut (1.00em above the baseline, 0.45em below), so
all snippets share one scale and one baseline when included in the paper.

Run from this folder:  python make_glyphs.py /path/to/NotoSerifSinhala-Regular.ttf
"""
import os
import subprocess
import sys

FONT = sys.argv[1]
WORDS = {
    "si-kohomada": "කොහොමද",
    "si-ka": "ක",
    "si-kaa": "කා",
    "si-khal": "ක්",
    "si-tha": "ත",
    "si-wa": "ව",
    "si-sinhala": "සිංහල",
    "si-pra": "ප්\u200dර",
    "si-exq": "ලෝකයේ විශාලතම මහාද්වීපය කුමක්ද?",
}
TEMPLATE = r"""\documentclass[border={0pt 0pt 0.5pt 0pt}]{standalone}
\usepackage{fontspec}
\setmainfont{%s}[Path=%s/, Script=Sinhala]
\begin{document}
\fontsize{10pt}{12pt}\selectfont\rule[-0.45em]{0pt}{1.45em}%s
\end{document}
"""
fdir, fname = os.path.split(os.path.abspath(FONT))
for name, text in WORDS.items():
    with open(f"{name}.tex", "w", encoding="utf-8") as f:
        f.write(TEMPLATE % (fname, fdir, text))
    subprocess.run(["xelatex", "-interaction=nonstopmode", f"{name}.tex"], check=True,
                   stdout=subprocess.DEVNULL)
    for ext in (".aux", ".log", ".tex"):
        os.remove(name + ext)
    print("wrote", name + ".pdf")
