"""Primerjava časa izvajanja ILP (GLPK) in SAT (picosat) za izračun χ'_r(G).

Časi v rezultati*.csv so bili izmerjeni na različnih računalnikih (Mac M1, Windows),
zato jih med seboj ne moremo pošteno primerjati. Tu za vsako od štirih družin (prizme, Möbiusove lestve,
posplošeni Petersenovi grafi, ravninski kubični grafi)
vzamemo 8 grafov naraščajoče velikosti in na ENEM računalniku izračunamo χ'_r
z obema metodama.

ILP ima časovno omejitev LIMIT sekund. Ko ILP v neki družini prvič ne konča,
ga za večje grafe te družine ne poganjamo več (bili bi še počasnejši);
v CSV je tak primer označen s TIMEOUT oziroma PRESKOCENO.

Izhod:
    rezultati/primerjava_casov.csv   tabela (en graf + ena metoda = ena vrstica)
    rezultati/primerjava_casov.pdf   slika (in .png): čas v odvisnosti od števila vozlišč

Uporaba (iz korena repozitorija, s Pythonom iz Sage okolja):
    ~/miniforge3/envs/sage/bin/python primerjava_casov.py         # merjenje + slika
    ~/miniforge3/envs/sage/bin/python primerjava_casov.py graf    # samo slika iz CSV
Med merjenjem naj bo računalnik priključen na napajanje in čim manj obremenjen.
"""

import csv
import sys
from time import perf_counter

from sage.all import graphs

from src.funkcije import KOREN_PROJEKTA
from src.ilp import rich_chromatic_index_ilp
from src.sat import rich_chromatic_index_sat
from src.subkubicni import prizma, mobiusova_lestev, posplosen_petersonov, ravninski_kubicni

LIMIT = 60   # časovna omejitev za ILP v sekundah
CSV_POT = KOREN_PROJEKTA / "rezultati" / "primerjava_casov.csv"
SLIKA = KOREN_PROJEKTA / "rezultati" / "primerjava_casov"


def prvi(generator):
    """Vrne prvi graf iz generatorja (pri družinah z veliko grafi danega reda)."""
    return next(iter(generator))


# 8 grafov na družino, od majhnih do približno največjih, ki smo jih testirali pri nalogi 2.
def druzine():
    return {
        "prizma": [prizma(n) for n in (5, 50, 100, 250, 500, 1000, 1500, 1700)],
        "mobiusova_lestev": [mobiusova_lestev(n) for n in (5, 50, 100, 250, 500, 1000, 1500, 1700)],
        "posplosen_petersen": [posplosen_petersonov(n, 2) for n in (5, 10, 25, 50, 100, 150, 250, 300)],
        "ravninski_kubicni": [prvi(ravninski_kubicni(n)) for n in (4, 6, 8, 10, 12, 16, 20, 22)],
    }


def meri(G, metoda):
    """Vrne (χ'_r, čas v sekundah, status) za graf G in izbrano metodo."""
    zacetek = perf_counter()
    try:
        if metoda == "ILP":
            k = rich_chromatic_index_ilp(G, timelimit=LIMIT)[0]
        else:
            k = rich_chromatic_index_sat(G)[0]
        status = "OK"
    except TimeoutError:
        k, status = "", "TIMEOUT"
    return k, round(perf_counter() - zacetek, 6), status


def merjenje():
    # "ogrevanje": prvi klic vsebuje tudi nalaganje knjižnic, zato ga ne merimo
    meri(graphs.CompleteGraph(4), "ILP")
    meri(graphs.CompleteGraph(4), "SAT")

    with open(CSV_POT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["druzina", "st_vozlisc", "st_povezav", "metoda", "kr_indeks", "cas_s", "status"])
        for druzina, grafi in druzine().items():
            ilp_konca = True
            for G in grafi:
                for metoda in ("ILP", "SAT"):
                    if metoda == "ILP" and not ilp_konca:
                        k, cas, status = "", "", "PRESKOCENO"
                    else:
                        k, cas, status = meri(G, metoda)
                    if status == "TIMEOUT":
                        ilp_konca = False
                    w.writerow([druzina, G.order(), G.size(), metoda, k, cas, status])
                    f.flush()
                    print(f"{druzina:20} {G.order():5} vozlišč  {metoda}: {cas} s  {status}", flush=True)


def narisi():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator

    with open(CSV_POT, encoding="utf-8") as f:
        vrstice = list(csv.DictReader(f, delimiter=";"))

    NASLOV = {"prizma": "Prizme", "mobiusova_lestev": "Möbiusove lestve",
              "posplosen_petersen": "Posplošeni Petersenovi grafi P(n, 2)",
              "ravninski_kubicni": "Ravninski kubični grafi"}
    BARVA = {"ILP": "#257de0", "SAT": "#f47230"}
    ZNAK = {"ILP": "o", "SAT": "s"}
    imena = list(dict.fromkeys(r["druzina"] for r in vrstice))   # vrstni red kot v CSV
    fig, osi = plt.subplots(2, 2, figsize=(10, 7))

    for ax, druzina in zip(osi.flat, imena):
        for metoda in ("ILP", "SAT"):
            R = [r for r in vrstice if r["druzina"] == druzina and r["metoda"] == metoda]
            ok = [r for r in R if r["status"] == "OK"]
            ax.plot([int(r["st_vozlisc"]) for r in ok], [float(r["cas_s"]) for r in ok],
                    "-", marker=ZNAK[metoda], ms=5, lw=2, color=BARVA[metoda], label=metoda)
            # prekinjen ILP narišemo kot × na višini časovne omejitve
            for r in R:
                if r["status"] == "TIMEOUT":
                    ax.plot(int(r["st_vozlisc"]), LIMIT, "x", ms=10, mew=2, color=BARVA[metoda],
                            label=f"ILP > {LIMIT} s")
        ax.set(yscale="log", title=NASLOV[druzina], xlabel="število vozlišč", ylabel="čas [s]")
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))   # število vozlišč je celo število
        ax.grid(alpha=.3, lw=.5)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(fontsize=8, frameon=False)

    fig.tight_layout()
    for koncnica in ("pdf", "png"):
        fig.savefig(f"{SLIKA}.{koncnica}", dpi=200)
    print(f"Slika shranjena v {SLIKA}.pdf", flush=True)


if __name__ == "__main__":
    print("----- START -----", flush=True)
    if "graf" not in sys.argv:
        merjenje()
    narisi()
    print("----- END -----", flush=True)
