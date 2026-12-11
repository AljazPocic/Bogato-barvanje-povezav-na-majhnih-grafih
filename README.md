# Bogato-barvanje-povezav-na-majhnih-grafih
Projektna naloga pri predmetu Finančni praktikum v povezavi z Operacijskimi raziskavami, študijsko leto 2026/27.

Avtorji: Ana Barba, Larisa Klement in Aljaž Počič.

# 1. Opis projekta

V projektu obravnavamo problem bogatega barvanja povezav grafov (ang. rich edge-coloring). Zanima nas, koliko barv potrebujemo, da povezave grafa pobarvamo tako, da je barvanje pravilno in da je vsako neizolirano vozlišče krajišče vsaj ene bogate povezave.

Bogati kromatični indeks grafa G je najmanjše število barv, s katerimi lahko izvedemo tako barvanje.

Osrednji cilj projekta je računalniško preveriti naslednjo domnevo Deng, Zhou in Zhu:

  - Vsak povezan subkubičen graf G, ki ni izomorfen grafu H_0, ima bogati kromatični indeks največ 5.

Graf H_0 dobimo iz polnega grafa K_4 tako, da eno povezavo razdelimo z novim vozliščem. Zanj velja, da je bogati kromatični indeks enak 6.

# 2. Cilji projekta

Projekt je razdeljen na tri naloge:

- <ins>Implementacija algoritmov </ins>: problem bogatega barvanja povezav smo rešili z dvema pristopoma: ILP in SAT. Primerjali smo tudi njuno časovno zahtevnost.

- <ins>Preverjanje na družinah grafov </ins>: domnevo smo preverili na različnih družinah subkubičnih grafov, med drugim na prizmah, Möbiusovih lestvah, posplošenih Petersenovih grafih, ravninskih grafih, fulerenih in snarkih.

- <ins>Preverjanje vseh majhnih grafov </ins>: s programom geng smo generirali povezane subkubične grafe do reda 15 in za vsakega izračunali bogati kromatični indeks.
