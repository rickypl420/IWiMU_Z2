"""Weryfikacja bazy wiedzy (odpowiednik programu Cake z pakietu SPHINX) — do uzupełnienia na spotkaniu 3.
Uruchom: python se/weryfikacja.py wiedza/kawa_z_bledami.json
"""
import sys
from pathlib import Path

from silnik import OPERATORY, wczytaj_baze


def weryfikuj(baza):
    """Zwraca listę (poziom, komunikat); poziom to 'BŁĄD' albo 'UWAGA'."""
    raport = []
    atrybuty = baza["atrybuty"]
    reguly = baza["reguly"]

    # Test 1 (gotowy): powtórzone identyfikatory reguł
    ids = [r["id"] for r in reguly]
    for id_ in sorted({i for i in ids if ids.count(i) > 1}):
        raport.append(("BŁĄD", f"Powtórzony identyfikator reguły {id_}"))

    # Test 2 (gotowy): niezadeklarowane atrybuty i nieznane operatory w warunkach
    for r in reguly:
        for atr, op, wart in r["jesli"]:
            if atr not in atrybuty:
                raport.append(("BŁĄD", f"{r['id']}: niezadeklarowany atrybut '{atr}'"))
            if op not in OPERATORY:
                raport.append(("BŁĄD", f"{r['id']}: nieznany operator '{op}'"))

    # Test 3 (TODO 3): wartości spoza dziedziny. Dotyczy atrybutów z listą "wartosci"
    # (wejścia typu wybor oraz wnioski) i operatorów == oraz !=.
    for r in reguly:
        for atr, op, wart in r["jesli"]:
            if atr in atrybuty and "wartosci" in atrybuty[atr] and op in ("==", "!="):
                if wart not in atrybuty[atr]["wartosci"]:
                    raport.append(("BŁĄD", f"{r['id']}: wartość {wart!r} spoza dziedziny {atr!r}"))

    # Test 4 (TODO 4): nieużywane atrybuty wejściowe i nieużywane wartości atrybutów typu wybor.
    uzyte_atrybuty = {atr for r in reguly for atr, _, _ in r["jesli"]}
    uzyte_wartosci = {(atr, wart) for r in reguly for atr, _, wart in r["jesli"]}
    for nazwa, opis in atrybuty.items():
        if opis.get("typ") == "wniosek":
            continue
        if nazwa not in uzyte_atrybuty:
            raport.append(("UWAGA", f"Atrybut {nazwa!r} nie jest używany w żadnej regule"))
        elif opis.get("typ") == "wybor":
            for wart in opis.get("wartosci", []):
                if (nazwa, wart) not in uzyte_wartosci:
                    raport.append(("UWAGA", f"Wartość {wart!r} atrybutu {nazwa!r} nieużywana"))

    # Test 5 (TODO 5): warunek atr == wart na wniosku, którego żadna reguła nie ustala.
    wytwarzane = {tuple(r["to"]) for r in reguly}
    for r in reguly:
        for atr, op, wart in r["jesli"]:
            if op == "==" and atr in atrybuty and atrybuty[atr].get("typ") == "wniosek":
                if (atr, wart) not in wytwarzane:
                    raport.append(("BŁĄD", f"{r['id']}: warunek {atr} == {wart!r} nigdy niespełniony"))

    # Test 6 (TODO 6): pary reguł. Warunki jako zbiory krotek, żeby kolejność nie miała znaczenia.
    for i in range(len(reguly)):
        for j in range(i + 1, len(reguly)):
            ra, rb = reguly[i], reguly[j]
            wa = {tuple(w) for w in ra["jesli"]}
            wb = {tuple(w) for w in rb["jesli"]}
            ta, tb = tuple(ra["to"]), tuple(rb["to"])
            if wa == wb and ta == tb:
                raport.append(("UWAGA", f"{ra['id']} i {rb['id']} są identyczne (duplikat)"))
            elif wa == wb and ta[0] == tb[0]:
                raport.append(("BŁĄD", f"{ra['id']} i {rb['id']} są sprzeczne: te same warunki, "
                                       f"wniosek {ta[1]!r} i {tb[1]!r}"))
            elif ta == tb and wa < wb:
                raport.append(("UWAGA", f"{rb['id']} jest pochłaniana przez {ra['id']} (zbędna)"))
            elif ta == tb and wb < wa:
                raport.append(("UWAGA", f"{ra['id']} jest pochłaniana przez {rb['id']} (zbędna)"))

    # Test 7 (TODO 7): cel główny musi być wnioskiem co najmniej jednej reguły.
    if not any(r["to"][0] == baza["cel"] for r in reguly):
        raport.append(("BŁĄD", f"Cel {baza['cel']!r} nie jest wnioskiem żadnej reguły (cel nieosiągalny)"))

    return raport


if __name__ == "__main__":
    plik = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / "wiedza" / "kawa.json"
    wyniki = weryfikuj(wczytaj_baze(plik))
    if not wyniki:
        print("Baza wiedzy nie zawiera wykrytych problemów.")
    for poziom, komunikat in wyniki:
        print(f"[{poziom}] {komunikat}")
    print(f"\nZnaleziono: {len(wyniki)} (w kawa_z_bledami.json jest 10 problemów do wykrycia)")
