"""Generator danych (Z4): wejścia z domen z bazy wiedzy, etykiety z silnika wnioskowania w przód.

Mała domena (<= LIMIT_WYLICZENIA kombinacji) jest wyliczana w całości, bez losowania:
każda kombinacja wejść występuje dokładnie raz, więc nie ma duplikatów i każda klasa
ma tyle niezależnych przypadków, ile kombinacji ją daje. Większa domena jest losowana.

Uruchomienie z katalogu głównego repozytorium:  python ml/generator.py
Wyniki: ml/dane.csv, ml/luki.json, ml/metadane.json
"""
import csv
import itertools
import json
import sys
from pathlib import Path

import numpy as np

KORZEN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KORZEN / "se"))
from silnik import wczytaj_baze, wnioskuj_w_przod  # noqa: E402

PLIK_BAZY = KORZEN / "wiedza" / "moja_dziedzina.json"
SEED = 42
N_LOSOWAN = 800              # używane tylko, gdy domena jest większa niż limit
LIMIT_WYLICZENIA = 5000
ZRODLO_ETYKIET = "rule_engine"


def domena(atrybut):
    """Wszystkie dozwolone wartości wejścia (liczba całkowita z zakresu albo lista wartości)."""
    if atrybut["typ"] == "liczba":
        lo, hi = atrybut["zakres"]
        return list(range(lo, hi + 1))
    return list(atrybut["wartosci"])


def wejscia_z_bazy(baza):
    """Wejścia to atrybuty, które nie są wnioskami (wnioski pośrednie i cel nie trafiają do X)."""
    return [n for n, a in baza["atrybuty"].items() if a["typ"] != "wniosek"]


def generuj(baza, seed=SEED, n_losowan=N_LOSOWAN):
    wejscia = wejscia_z_bazy(baza)
    domeny = {n: domena(baza["atrybuty"][n]) for n in wejscia}
    rozmiar = int(np.prod([len(d) for d in domeny.values()]))

    if rozmiar <= LIMIT_WYLICZENIA:
        sposob = "pelne_wyliczenie"
        przypadki = [dict(zip(wejscia, v)) for v in itertools.product(*domeny.values())]
    else:
        sposob = "losowanie"
        rng = np.random.default_rng(seed)
        przypadki = []
        for _ in range(n_losowan):
            x = {}
            for n in wejscia:
                a = baza["atrybuty"][n]
                if a["typ"] == "liczba":
                    lo, hi = a["zakres"]
                    x[n] = int(rng.integers(lo, hi + 1))
                else:
                    x[n] = str(rng.choice(a["wartosci"]))
            przypadki.append(x)

    cel = baza["cel"]
    wiersze, luki = [], []
    for i, x in enumerate(przypadki, start=1):
        fakty, _slad = wnioskuj_w_przod(baza, x)
        if fakty.get(cel) is None:          # silnik nie rozstrzyga: luka w bazie wiedzy
            luki.append({"sample_id": i, **x})
            continue
        wiersze.append({"sample_id": i, **x, cel: fakty[cel], "label_source": ZRODLO_ETYKIET})
    return wejscia, domeny, rozmiar, sposob, wiersze, luki


def main():
    baza = wczytaj_baze(PLIK_BAZY)
    cel = baza["cel"]
    wejscia, domeny, rozmiar, sposob, wiersze, luki = generuj(baza)

    kolumny = ["sample_id", *wejscia, cel, "label_source"]
    with open(KORZEN / "ml" / "dane.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=kolumny, lineterminator="\n")
        w.writeheader()
        w.writerows(wiersze)

    unikalne = len({tuple(r[n] for n in wejscia) for r in wiersze})
    (KORZEN / "ml" / "luki.json").write_text(
        json.dumps({"liczba_luk": len(luki), "luki": luki}, ensure_ascii=False, indent=2),
        encoding="utf-8")

    metadane = {
        "baza_wiedzy": PLIK_BAZY.name,
        "liczba_regul": len(baza["reguly"]),
        "cel": cel,
        "label_source": ZRODLO_ETYKIET,
        "seed": SEED,
        "sposob_probkowania": sposob,
        "rozmiar_przestrzeni_wejsc": rozmiar,
        "domeny": {n: ([d[0], d[-1]] if baza["atrybuty"][n]["typ"] == "liczba" else d)
                   for n, d in domeny.items()},
        "liczba_wierszy": len(wiersze),
        "unikalne_wejscia": unikalne,
        "liczba_luk": len(luki),
        "szum_etykiet": "brak",
        "kolumny": kolumny,
        "kolumny_poza_X": ["sample_id", cel, "label_source", "odleglosc (wniosek pośredni silnika)"],
    }
    (KORZEN / "ml" / "metadane.json").write_text(
        json.dumps(metadane, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Sposób: {sposob} | przestrzeń wejść: {rozmiar} | wiersze: {len(wiersze)} | "
          f"unikalne wejścia: {unikalne} | luki: {len(luki)}")


if __name__ == "__main__":
    main()
