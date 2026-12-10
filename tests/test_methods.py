"""Testi pravilnosti za ILP in SAT metodo (naloga 1).
Zagon iz korena repozitorija v conda okolju sage:
    python tests/test_methods.py
Testi:
  1) znane vrednosti χ'_r (K1, K2, P3, K4, H0, Petersen, nepovezan graf),
  2) K4 nima bogatega 4-barvanja,
  3) is_rich_coloring na ročnih (tudi napačnih) barvanjih,
  4) groba sila vs. ILP vs. SAT na vseh povezanih subkubičnih grafih do n = 7
     (z n_max = 8 traja ~40 s, vse se ujema)."""

import os
import sys
import time
# da deluje "from src. ...", dodamo koren repozitorija v sys.path.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sage.all import Graph, graphs
from src.ilp import rich_coloring_ilp, rich_chromatic_index_ilp
from src.sat import rich_coloring_sat, rich_chromatic_index_sat
from src.rich import is_rich_coloring, lower_bound


def rich_coloring_brute(G, k):
    """Neodvisna metoda grobe sile (samo za zelo majhne grafe!).
    Pregleda VSA pravilna barvanja povezav z barvami 0, ..., k-1 (povezave
    barva po vrsti in sproti zavrže le očitno nepravilna delna barvanja) in za
    vsako popolno barvanje pokliče is_rich_coloring. Namenoma NE uporablja
    lomljenja simetrij ne spodnje meje, da je čim bolj neodvisna od ILP/SAT.
    Vrne prvo najdeno bogato barvanje ali None."""
    E = G.edges(labels=False, sort=True)
    col = {}

    def sestopaj(i):
        if i == len(E):
            return dict(col) if is_rich_coloring(G, col) else None
        u, v = E[i]
        # barve, ki so že uporabljene na povezavah s krajiščem u ali v
        zasedene = {c for f, c in col.items() if u in f or v in f}
        for c in range(k):
            if c not in zasedene:
                col[E[i]] = c
                rezultat = sestopaj(i + 1)
                if rezultat is not None:
                    return rezultat
                del col[E[i]]
        return None

    return sestopaj(0)


def chi_r_brute(G):
    """χ'_r(G) z grobo silo: k = 0, 1, 2, ... dokler barvanje ne obstaja."""
    k = 0
    while rich_coloring_brute(G, k) is None:
        k += 1
    return k


def test_known_values():
    H0 = graphs.CompleteGraph(4)
    H0.subdivide_edge(0, 1, 1)
    known = [
        ("K1", Graph(1), 0),
        ("K2", graphs.CompleteGraph(2), 1),
        ("P3", graphs.PathGraph(3), 2),
        ("K4", graphs.CompleteGraph(4), 5),
        ("H0", H0, 6),
        ("Petersen", graphs.PetersenGraph(), 5),
        ("K2 + K2 + K1", Graph({0: [1], 2: [3], 4: []}), 1),  # nepovezan z izoliranim vozliščem
    ]
    for name, G, expected in known:
        k_ilp = rich_chromatic_index_ilp(G)[0]
        k_sat = rich_chromatic_index_sat(G)[0]
        assert k_ilp == expected, f"{name}: ILP {k_ilp}, pričakovano {expected}"
        assert k_sat == expected, f"{name}: SAT {k_sat}, pričakovano {expected}"
        print(f"  {name}: χ'_r = {expected}  OK")


def test_K4_no_4_coloring():
    K4 = graphs.CompleteGraph(4)
    assert rich_coloring_ilp(K4, 4) is None
    assert rich_coloring_sat(K4, 4) is None
    print("  K4 s 4 barvami: ILP in SAT vrneta None  OK")


def test_is_rich_coloring():
    """Testira sam preverjevalnik is_rich_coloring na ročno sestavljenih barvanjih,
    pri katerih odgovor poznamo na pamet. Brez tega testa bi vsa preverjanja
    temeljila na funkciji, za katero ne vemo, ali je pravilna."""
    P3 = graphs.PathGraph(3)            # povezave (0,1), (1,2)
    P4 = graphs.PathGraph(4)            # povezave (0,1), (1,2), (2,3)
    C4 = graphs.CycleGraph(4)           # povezave (0,1), (1,2), (2,3), (0,3)

    primeri = [
        # (opis, graf, barvanje, pričakovan odgovor)
        ("P3, barvi 0,1", P3, {(0, 1): 0, (1, 2): 1}, True),
        ("P3, nepravilno (0,0)", P3, {(0, 1): 0, (1, 2): 0}, False),
        ("P3, manjka povezava", P3, {(0, 1): 0}, False),
        ("P3, ključ obrnjen (1,0)", P3, {(1, 0): 0, (2, 1): 1}, True),
        # P4 z barvami 0,1,0: srednja povezava (1,2) ni bogata (sosednji imata
        # obe barvo 0), toda (0,1) ima le eno sosednjo povezavo, zato je bogata
        # in pokrije vozlišči 0 in 1; enako (2,3) pokrije 2 in 3.
        ("P4, 0-1-0 (robni povezavi bogati)", P4, {(0, 1): 0, (1, 2): 1, (2, 3): 0}, True),
        # C4 z barvami 0,1,0,1: vsaka povezava ima sosednji povezavi iste barve
        # -> nobena ni bogata -> ni bogato barvanje (čeprav je pravilno).
        ("C4, 0-1-0-1 (pravilno, ni bogato)", C4,
         {(0, 1): 0, (1, 2): 1, (2, 3): 0, (0, 3): 1}, False),
        # C4 z barvami 0,1,2,3: vse povezave so bogate.
        ("C4, 0-1-2-3", C4, {(0, 1): 0, (1, 2): 1, (2, 3): 2, (0, 3): 3}, True),
        # C4 z barvami 0,1,0,2: (1,2) ima sosednji (0,1),(2,3) obe barve 0 -> ni bogata,
        # (0,1) ima sosednji (1,2)=1,(0,3)=2 -> bogata (pokrije 0,1),
        # (2,3) ima sosednji (1,2)=1,(0,3)=2 -> bogata (pokrije 2,3) -> bogato.
        ("C4, 0-1-0-2", C4, {(0, 1): 0, (1, 2): 1, (2, 3): 0, (0, 3): 2}, True),
    ]
    for opis, G, col, pricakovano in primeri:
        assert is_rich_coloring(G, col) == pricakovano, f"is_rich_coloring napačen: {opis}"
        print(f"  {opis}: {pricakovano}  OK")


def test_brute_force_vsi_majhni(n_max=7):
    """Primerja ILP, SAT in neodvisno metodo grobe sile (chi_r_brute) na VSEH
    povezanih subkubičnih grafih z n = 1, ..., n_max vozlišči (geng -c -D3 n).
    Groba sila ne uporablja lower_bound in ne lomljenja simetrij, zato preveri
    tudi minimalnost: da s χ'_r - 1 barvami bogato barvanje res ne obstaja."""
    for n in range(1, n_max + 1):
        stevec = 0
        for G in graphs.nauty_geng(f"-c -D3 {n}"):
            k_b = chi_r_brute(G)
            k_i = rich_chromatic_index_ilp(G)[0]
            k_s = rich_chromatic_index_sat(G)[0]
            assert k_b == k_i == k_s, \
                f"{G.graph6_string()}: groba sila {k_b}, ILP {k_i}, SAT {k_s}"
            assert lower_bound(G) <= k_b, f"{G.graph6_string()}: lower_bound je prevelik"
            stevec += 1
        print(f"  n = {n}: {stevec} grafov, vse tri metode se ujemajo  OK")


if __name__ == "__main__":
    start = time.time()
    print("Preverjevalnik is_rich_coloring:")
    test_is_rich_coloring()
    print("Znane vrednosti:")
    test_known_values()
    print("K4 brez 4-barvanja:")
    test_K4_no_4_coloring()
    print("Groba sila vs. ILP vs. SAT na vseh majhnih grafih:")
    test_brute_force_vsi_majhni()
    print(f"\nVSI TESTI USPEŠNI ({time.time() - start:.1f} s)")
