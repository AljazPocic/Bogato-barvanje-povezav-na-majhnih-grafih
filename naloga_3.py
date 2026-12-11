from src.funkcije import CSV_POT7, CSV_POT7_POVZETEK, CSV_POT7_IZJEME, zapis_csv, je_H0

import csv
from sage.all import graphs


#####################################################################
# 3. NALOGA – VSI POVEZANI SUBKUBIČNI GRAFI MAJHNEGA REDA

def testiraj_vse_subkubicne(n_od, n_do):
    """
    Testira vse povezane subkubične grafe od reda n_od do n_do.

    Za vsak graf:
      - izračuna bogati kromatični indeks s SAT,
      - shrani rezultat,
      - zabeleži grafe z indeksom >= 6.

    Za vsak red:
      - določi največji bogati kromatični indeks,
      - prešteje grafe z indeksom 5,
      - prešteje grafe z indeksom >= 6.
    """

    # Ustvarimo CSV datoteke in zapišemo glave.
    glava_povzetek = [
        "n",
        "st_grafov",
        "max_kr_indeks",
        "st_grafov_kr5",
        "st_grafov_kr6_ali_vec",
        "st_napak"
    ]

    # Sem shranimo samo grafe, ki potrebujejo vsaj 6 barv
    glava_izjeme = [
        "n",
        "graph6",  # zapis grafa v formatu graph6, recimo D]w označuje H_0
        "je_H0",
        "kr_indeks"
    ]


    # Preveri ali datoteki že obstajata
    for pot, glava in [
        (CSV_POT7_POVZETEK, glava_povzetek),
        (CSV_POT7_IZJEME, glava_izjeme)
    ]:
        if not pot.exists():
            with pot.open("w", newline="", encoding="utf-8") as f:
                csv.writer(f, delimiter=";").writerow(glava)

    # Testiranje posameznih redov.
    for n in range(n_od, n_do + 1):

        st_grafov = 0
        st_kr5 = 0
        st_kr6 = 0
        st_napak = 0
        max_kr_indeks = 0


        # Generiramo vse povezane subkubične grafe reda n.
        generator = graphs.nauty_geng(f"{n} -c -D3")

        for i, G in enumerate(generator, start=1):

            st_grafov += 1
            g6 = G.graph6_string() #ustvarimo zapis grafa G z graph6

            # Preverimo graf z obstoječo SAT implementacijo.
            rezultat = zapis_csv(
                G,
                druzina="vsi_povezani_subkubicni",
                parametri=f"n={n},graf={i},graph6={g6}",
                metoda="SAT",
                pot_csv=CSV_POT7
            )

            # Če je prišlo do napake, je ne štejemo kot veljaven rezultat.
            if rezultat["status"] != "OK":
                st_napak += 1
                continue

            k = rezultat["kr_indeks"]

            # Največji do sedaj dobljeni indeks.
            max_kr_indeks = max(max_kr_indeks, k)

            # Štejemo grafe, ki potrebujejo natanko 5 barv.
            if k == 5:
                st_kr5 += 1

            # Zabeležimo vse grafe, ki potrebujejo vsaj 6 barv (shranimo izjeme).
            if k >= 6:
                st_kr6 += 1

                with CSV_POT7_IZJEME.open(
                    "a", newline="", encoding="utf-8"
                ) as f:
                    writer = csv.writer(f, delimiter=";")
                    writer.writerow([
                        n,
                        g6,
                        "DA" if je_H0(G) else "NE",
                        k
                    ])

            # Občasni izpis napredka.
            if i % 100 == 0:
                print(
                    f"n={n}: obdelanih {i} grafov; "
                    f"največji indeks={max_kr_indeks}",
                    flush=True
                )

        # Shranimo povzetek za trenutni red n.
        with CSV_POT7_POVZETEK.open(
            "a", newline="", encoding="utf-8"
        ) as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow([
                n,
                st_grafov,
                max_kr_indeks,
                st_kr5,
                st_kr6,
                st_napak
            ])


