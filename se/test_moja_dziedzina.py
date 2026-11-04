"""Testy bazy „Wybór środka dojazdu na uczelnię”. Uruchom: python se/test_moja_dziedzina.py"""
from itertools import product
from pathlib import Path

from silnik import wczytaj_baze, wnioskuj_w_przod, wnioskuj_wstecz

baza = wczytaj_baze(Path(__file__).parent.parent / "wiedza" / "moja_dziedzina.json")
CEL = baza["cel"]

# (rodzaj, dane wejściowe, oczekiwana decyzja)
PRZYPADKI = [
    ("typowy", {"odleglosc_km": 8, "deszcz": "mocny", "bagaz": "duzy", "czas": "malo"}, "samochod"),
    ("typowy", {"odleglosc_km": 1.5, "deszcz": "sredni", "bagaz": "maly", "czas": "duzo"}, "pieszo z parasolem"),
    # wartość dokładnie na progu: 3 km to jeszcze „blisko” (P1: <= 3), a nie „daleko”
    ("granica", {"odleglosc_km": 3, "deszcz": "brak", "bagaz": "brak", "czas": "duzo"}, "pieszo"),
    # wartość spoza deklaracji ("srednio") — żadna reguła nie pasuje
    ("brak wyniku", {"odleglosc_km": 2, "deszcz": "brak", "bagaz": "maly", "czas": "srednio"}, None),
    # R1 (samochód) i reguła domyślna R26 (autobus) pasują jednocześnie; wygrywa R1, bo stoi wyżej
    ("konflikt", {"odleglosc_km": 10, "deszcz": "mocny", "bagaz": "brak", "czas": "malo"}, "samochod"),
]


def wstecz(wejscie):
    zadane = []

    def zapytaj(atrybut, powod):
        zadane.append(atrybut)
        return wejscie[atrybut]

    return wnioskuj_wstecz(baza, CEL, {}, zapytaj, []), zadane


ok = 0
for nr, (rodzaj, wejscie, oczekiwane) in enumerate(PRZYPADKI, start=1):
    fakty, slad = wnioskuj_w_przod(baza, wejscie)
    w_przod = fakty.get(CEL)
    w_tyl, zadane = wstecz(wejscie)
    dobrze = w_przod == oczekiwane and w_tyl == oczekiwane and len(zadane) == len(set(zadane))
    ok += dobrze
    print(f"[{'OK ' if dobrze else 'BŁĄD'}] T{nr} {rodzaj:<11} {wejscie} -> w przód: {w_przod}, "
          f"wstecz: {w_tyl}, pytań: {len(zadane)}, ślad: {' -> '.join(slad)}")

# Dodatkowo: pełne pokrycie 2 x 4 x 3 x 2 = 48 kombinacji względem drzewa z Z1 zapisanego niezależnie od JSON
def drzewo_z1(km, deszcz, bagaz, czas):
    daleko = km > 3
    if deszcz == "mocny":
        return "samochod"
    if bagaz == "duzy":
        return "samochod"
    if deszcz == "sredni":
        return "autobus" if daleko else "pieszo z parasolem"
    if deszcz == "lekki":
        if daleko:
            return "autobus" if czas == "malo" else "rower"
        return "rower"
    if daleko:
        return "autobus" if czas == "malo" else "rower"
    if bagaz == "brak":
        return "pieszo"
    return "rower" if czas == "malo" else "pieszo"


zle = 0
for km, deszcz, bagaz, czas in product([2, 5], ["mocny", "sredni", "lekki", "brak"], ["duzy", "maly", "brak"], ["malo", "duzo"]):
    wejscie = {"odleglosc_km": km, "deszcz": deszcz, "bagaz": bagaz, "czas": czas}
    wzor = drzewo_z1(km, deszcz, bagaz, czas)
    a = wnioskuj_w_przod(baza, wejscie)[0].get(CEL)
    b, _ = wstecz(wejscie)
    if not (a == b == wzor):
        zle += 1
        print(f"[BŁĄD] {wejscie}: wzorzec {wzor}, w przód {a}, wstecz {b}")
print(f"\nPełne pokrycie (48 kombinacji): niezgodnych {zle}")
print(f"Zaliczone przypadki: {ok}/{len(PRZYPADKI)}")
