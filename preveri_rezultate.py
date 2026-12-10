"""
preveri_rezultate.py — preveri, ali je v vseh CSV datotekah z rezultati
stolpec "barvanje_5" enak "DA".

barvanje_5 = DA pomeni, da ima graf bogato barvanje povezav z največ 5 barvami
(kr_indeks <= 5), kar je ravno trditev Domneve 2 za ta graf.

Vse vrstice, kjer barvanje_5 NI "DA" (npr. "NE" ali "NAPAKA"), izpišemo na zaslon
in jih shranimo v datoteko rezultati/ne_DA.csv (skupaj z imenom datoteke in
številko vrstice, da jih zlahka najdemo).
Pričakovano: edini taki primeri so grafi H0 (je_H0 = DA, kr_indeks = 6).

Uporaba (iz korena projekta, Sage ni potreben):
    python3 preveri_rezultate.py
"""

import csv
from pathlib import Path

# mapa z rezultati (relativno na to skripto)
MAPA = Path(__file__).resolve().parent / "rezultati"

# datoteke, ki jih preverjamo ("rezultati.csv" namerno ni vključena)
DATOTEKE = [
    "rezultati1.csv",      # prizme
    "rezultati2.csv",      # Möbiusove lestve
    "rezultati3.csv",      # posplošeni Petersenovi grafi
    "rezultati4_k.csv",    # ravninski kubični grafi
    "rezultati4_s.csv",    # ravninski subkubični grafi
    "rezultati5.csv",      # fulereni
    "rezultati6.csv",      # snarki
    "rezultati_nal3.csv",  # vsi povezani subkubični grafi (3. naloga)
]

# datoteka, kamor zapišemo primere, ki niso DA
IZHOD = MAPA / "ne_DA.csv"


ne_da = []  # seznam vrstic, kjer barvanje_5 ni "DA"

for ime in DATOTEKE:
    st_vrstic = 0
    st_ne_da = 0

    with open(MAPA / ime, newline="", encoding="utf-8-sig") as f:
        bralnik = csv.DictReader(f, delimiter=";")
        for vrstica in bralnik:
            # prazne vrstice preskočimo
            if not vrstica["druzina"]:
                continue
            st_vrstic += 1

            if vrstica["barvanje_5"] != "DA":
                st_ne_da += 1
                # zapomnimo si, iz katere datoteke in vrstice je primer
                ne_da.append({"datoteka": ime, "vrstica": bralnik.line_num, **vrstica})

    print(f"{ime:20} vrstic: {st_vrstic:7}   ni DA: {st_ne_da}", flush=True)


# izpis primerov, ki niso DA
print()
if not ne_da:
    print("Vse vrstice imajo barvanje_5 = DA.")
else:
    print(f"Primeri, kjer barvanje_5 ni DA ({len(ne_da)}):")
    for r in ne_da:
        print(f'  {r["datoteka"]}, vrstica {r["vrstica"]}: {r["druzina"]} {r["parametri"]}, '
              f'metoda={r["metoda"]}, barvanje_5={r["barvanje_5"]}, '
              f'kr_indeks={r["kr_indeks"]}, je_H0={r["je_H0"]}')

# shranimo v CSV (samo glava, če takih primerov ni)
with open(IZHOD, "w", newline="", encoding="utf-8") as f:
    stolpci = ["datoteka", "vrstica", "druzina", "parametri", "metoda",
               "barvanje_5", "kr_indeks", "je_H0", "status", "napaka"]
    pisalec = csv.DictWriter(f, fieldnames=stolpci, delimiter=";", extrasaction="ignore")
    pisalec.writeheader()
    pisalec.writerows(ne_da)

print(f"\nZapisano v {IZHOD.name}")
