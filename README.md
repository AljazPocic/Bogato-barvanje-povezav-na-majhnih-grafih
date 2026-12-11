# Bogato-barvanje-povezav-na-majhnih-grafih
Projektna naloga pri predmetu Finančni praktikum v povezavi z Operacijskimi raziskavami, študijsko leto 2026/27.

Avtorji: Ana Barba, Larisa Klement in Aljaž Počič.

## Opis projekta

V projektu obravnavamo problem bogatega barvanja povezav grafov (ang. *rich edge-coloring*). Zanima nas, koliko barv potrebujemo, da povezave grafa pobarvamo tako, da je barvanje pravilno in da je vsako neizolirano vozlišče krajišče vsaj ene bogate povezave.

Bogati kromatični indeks grafa $G$ je najmanjše število barv, s katerimi lahko izvedemo tako barvanje.

Osrednji cilj projekta je računalniško preveriti naslednjo domnevo Deng, Zhou in Zhu:

> Vsak povezan subkubičen graf $G$, ki ni izomorfen grafu $H_0$, ima bogati kromatični indeks največ $5$.

Graf $H_0$ dobimo iz polnega grafa $K_4$ tako, da eno povezavo razdelimo z novim vozliščem. Zanj velja, da je njegov bogati kromatični indeks enak $\chi'_r(H_0) = 6$.

## Cilji projekta

Projekt je razdeljen na tri naloge:
- **Implementacija algoritmov:** Problem bogatega barvanja povezav smo rešili z dvema pristopoma: ILP in SAT. Primerjali smo tudi njuno časovno zahtevnost.
- **Preverjanje na družinah grafov:** Domnevo smo preverili na različnih družinah subkubičnih grafov; na prizmah, Möbiusovih lestvah, posplošenih Petersenovih grafih, ravninskih grafih, fulerenih in snarkih.
- **Preverjanje vseh majhnih grafov:** S programom `geng` smo generirali povezane subkubične grafe do reda \(15\) in za vsakega izračunali bogati kromatični indeks.

## Struktura repozitorija

- Mapa `docs` vsebuje kratek opis in končno poročilo projektne naloge.
- Mapa `rezultati` vsebuje vse pridobljene rezultate testiranj, shranjene v datotekah CSV, ter grafe in druge prikaze rezultatov.
- Mapa `src` vsebuje glavne funkcije:
  - `rich.py` – definicije in preverjanje pravilnosti bogatega barvanja povezav,
  - `ilp.py` – implementacija metode celoštevilskega linearnega programiranja (ILP),
  - `sat.py` – implementacija SAT-metode,
  - `funkcije.py` – skupne pomožne funkcije za izvajanje algoritmov in shranjevanje rezultatov,
  - `subkubicni.py` – funkcije za generiranje različnih družin subkubičnih grafov.
- `naloga_2.py` – izvajanje testiranj na izbranih družinah subkubičnih grafov.
- `naloga_3.py` – generiranje in testiranje vseh povezanih subkubičnih grafov majhnega reda.
- `primerjava_casov.py` – merjenje in primerjava časov izvajanja metod ILP in SAT.
- `preveri_rezultate.py` – preverjanje shranjenih rezultatov testiranj.
- Mapa `podatki` vsebuje vhodne podatke za snarke.
- Mapa `tests` vsebuje teste za preverjanje pravilnosti implementiranih funkcij.

## Uporabljena orodja

Pri izdelavi projekta smo uporabili:
- Python
- SageMath
- GLPK za reševanje ILP-problemov
- PicoSAT za reševanje SAT-problemov
- nauty(`geng`)
- `buckygen` za generiranje fulerenov
