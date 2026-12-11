"""Nariše primera bogatih barvanj povezav za poročilo:
    slike/H0.pdf        bogato 6-barvanje grafa H0 (χ'_r(H0) = 6),
    slike/petersen.pdf  bogato 5-barvanje Petersenovega grafa (χ'_r = 5, v skladu z domnevo).
Risanje je enako kot v rocno_preverjanje_barvanja.ipynb (funkcija narisi),
le brez naslova in z barvami 1, ..., k (kot v definiciji v poročilu).
Bogate povezave so debele in polne, ostale tanke in črtkane.

Uporaba (iz korena repozitorija):
    ~/miniforge3/envs/sage/bin/python docs/porocilo/slike/narisi_primera.py
"""
import sys
from pathlib import Path

MAPA = Path(__file__).resolve().parent
sys.path.insert(0, str(MAPA.parents[2]))   # koren repozitorija, da deluje "from src. ..."

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sage.all import graphs
from src.rich import is_rich_coloring, is_rich, color
from src.sat import rich_chromatic_index_sat

PALETA = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b"]


def narisi(G, pos, ime, pricakovan_k):
    """Izračuna bogato barvanje z SAT, ga preveri in shrani sliko slike/<ime>.pdf (in .png)."""
    k, col = rich_chromatic_index_sat(G)
    assert k == pricakovan_k and is_rich_coloring(G, col)

    fig, ax = plt.subplots(figsize=(3.2, 3.2))
    for u, v in G.edges(labels=False, sort=True):
        c = color(col, u, v)
        bogata = is_rich(G, col, u, v)
        (x1, y1), (x2, y2) = pos[u], pos[v]
        ax.plot([x1, x2], [y1, y2], color=PALETA[c], zorder=1,
                linewidth=4 if bogata else 1.5, linestyle="-" if bogata else "--")
        ax.text((x1 + x2) / 2, (y1 + y2) / 2, str(c + 1), fontsize=11, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=PALETA[c]), zorder=3)
    for v in G:
        x, y = pos[v]
        ax.scatter([x], [y], s=300, color="white", edgecolors="black", linewidths=1.5, zorder=2)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(MAPA / f"{ime}.pdf")
    fig.savefig(MAPA / f"{ime}.png", dpi=150)
    print(f"Shranjeno: slike/{ime}.pdf ({k} barv)")


# H0: K4 narišemo kot trikotnik 0, 1, 2 z vozliščem 3 v sredini;
# vozlišče 4 (subdivizija povezave 01) je pod spodnjo stranico.
H0 = graphs.CompleteGraph(4)
H0.subdivide_edge(0, 1, 1)
narisi(H0, {0: (-1.2, 0), 1: (1.2, 0), 2: (0, 1.9), 3: (0, 0.7), 4: (0, -0.45)}, "H0", 6)

# Petersenov graf: vgrajena postavitev (zunanji peterokotnik, notranji pentagram).
P = graphs.PetersenGraph()
narisi(P, P.get_pos(), "petersen", 5)
