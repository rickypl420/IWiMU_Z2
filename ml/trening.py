"""Trening (Z4): podział bez przecieku, Pipeline (one-hot + drzewo CART), reguły drzewa.

Uruchomienie z katalogu głównego repozytorium:  python ml/trening.py
Wejście:  ml/dane.csv (z ml/generator.py)
Wyniki:   ml/podzial.json, ml/drzewo.txt, ml/drzewo.png, ml/wyniki_treningu.txt

Zbiór testowy jest tylko wyznaczony (identyfikatory w podzial.json). Nie jest używany
do uczenia, doboru parametrów ani oceny: otwieramy go dopiero w Z6.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree

ML = Path(__file__).resolve().parent
SEED = 42
N_FOLDOW = 5                 # jeden fold = test, czyli ok. 20% danych
MAX_DEPTH = 4
LICZBY = ["odleglosc_km"]                  # progi liczbowe drzewo znajduje samo
SYMB = ["deszcz", "bagaz", "czas"]         # kategorie: one-hot
X_KOLUMNY = LICZBY + SYMB                  # wyłącznie dane dostępne przy decyzji
ETYKIETA = "decyzja"                       # y; sample_id i label_source nie trafiają do X


def wczytaj():
    d = pd.read_csv(ML / "dane.csv")
    assert not set(d.columns) & {"odleglosc"}, "wniosek pośredni nie może być cechą (przeciek)"
    return d


def podziel(d):
    """Podział warstwowy i grupowany; zapisany raz w podzial.json, potem tylko wczytywany."""
    plik = ML / "podzial.json"
    grupy = d[X_KOLUMNY].astype(str).agg("|".join, axis=1)   # identyczne wejścia = jedna grupa
    if plik.exists():
        test_ids = set(json.loads(plik.read_text(encoding="utf-8"))["test_sample_id"])
        maska_test = d["sample_id"].isin(test_ids).to_numpy()
    else:
        sgkf = StratifiedGroupKFold(n_splits=N_FOLDOW, shuffle=True, random_state=SEED)
        _, idx_test = next(sgkf.split(d[X_KOLUMNY], d[ETYKIETA], grupy))
        maska_test = np.zeros(len(d), dtype=bool)
        maska_test[idx_test] = True
        plik.write_text(json.dumps({
            "metoda": f"StratifiedGroupKFold(n_splits={N_FOLDOW}, shuffle=True, "
                      f"random_state={SEED}); pierwszy fold = test",
            "random_state": SEED,
            "grupa": "identyczna kombinacja wejść: " + ", ".join(X_KOLUMNY),
            "liczba_trening": int((~maska_test).sum()),
            "liczba_test": int(maska_test.sum()),
            "test_sample_id": [int(i) for i in d.loc[maska_test, "sample_id"]],
        }, ensure_ascii=False, indent=2), encoding="utf-8")
    # kontrole: ta sama grupa nie może być po obu stronach, a każda klasa ma być w obu częściach
    assert not set(grupy[maska_test]) & set(grupy[~maska_test]), "przeciek grup między treningiem a testem"
    assert set(d.loc[maska_test, ETYKIETA]) == set(d.loc[~maska_test, ETYKIETA]) == set(d[ETYKIETA])
    return maska_test


def zbuduj_model():
    kod = ColumnTransformer(
        [("sym", OneHotEncoder(handle_unknown="ignore"), SYMB)],
        remainder="passthrough",              # liczby bez zmian
        verbose_feature_names_out=False)      # nazwy kolumn bez prefiksów
    return Pipeline([("kod", kod),
                     ("drzewo", DecisionTreeClassifier(max_depth=MAX_DEPTH, random_state=SEED))])


def main():
    d = wczytaj()
    maska_test = podziel(d)
    X_train, y_train = d.loc[~maska_test, X_KOLUMNY], d.loc[~maska_test, ETYKIETA]
    # X_test / y_test celowo nie powstają: test pozostaje zamknięty do Z6.

    model = zbuduj_model()
    model.fit(X_train, y_train)               # tylko trening!
    kod, drzewo = model[0], model[-1]
    cechy = list(kod.get_feature_names_out())

    tekst = export_text(drzewo, feature_names=cechy)
    (ML / "drzewo.txt").write_text(tekst, encoding="utf-8")

    fig, ax = plt.subplots(figsize=(11, 6), dpi=200)
    plot_tree(drzewo, feature_names=cechy, class_names=list(drzewo.classes_),
              filled=True, rounded=True, fontsize=9, ax=ax)
    fig.savefig(ML / "drzewo.png", bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)

    # --- raport z TRENINGU (zgodność na danych, na których drzewo się uczyło) ---
    t = drzewo.tree_
    pred = model.predict(X_train)
    zgodne = pred == y_train.to_numpy()
    wiersze = [
        f"Trening: {len(X_train)} przypadków | test (nieużywany): {int(maska_test.sum())}",
        f"Pipeline: OneHotEncoder({SYMB}) + liczby bez zmian -> "
        f"DecisionTreeClassifier(criterion='gini', max_depth={MAX_DEPTH}, random_state={SEED})",
        f"Głębokość: {drzewo.get_depth()} | liście: {drzewo.get_n_leaves()} | "
        f"korzeń: {cechy[t.feature[0]]} <= {t.threshold[0]:.2f}",
    ]
    l, p = t.children_left[0], t.children_right[0]
    n = t.weighted_n_node_samples
    spadek = t.impurity[0] - (n[l] * t.impurity[l] + n[p] * t.impurity[p]) / n[0]
    wiersze.append(f"Korzeń: Gini {t.impurity[0]:.3f} -> lewa {t.impurity[l]:.3f} (n={int(n[l])}), "
                   f"prawa {t.impurity[p]:.3f} (n={int(n[p])}); spadek nieczystości {spadek:.3f}")
    wiersze.append(f"Zgodność z etykietami silnika na TRENINGU: {zgodne.mean():.3f}")

    wiersze.append("\nZgodność na treningu wg klas (klasa: przypadki, zgodne, przewidywane jako ta klasa):")
    for k in drzewo.classes_:
        m = (y_train == k).to_numpy()
        wiersze.append(f"  {k:20s} {int(m.sum()):4d} {int(zgodne[m].sum()):4d} {int((pred == k).sum()):4d}")

    wiersze.append("\nLiście (id: klasa, przypadki treningowe, zgodne z klasą liścia):")
    liscie = drzewo.apply(kod.transform(X_train))
    for lisc in sorted(set(liscie)):
        m = liscie == lisc
        klasa = drzewo.classes_[np.argmax(t.value[lisc][0])]
        wiersze.append(f"  liść {lisc}: {klasa:20s} {int(m.sum()):4d} {int((y_train.to_numpy()[m] == klasa).sum()):4d}")

    wiersze.append("\nWażność cech (suma spadku Gini):")
    for nazwa, w in sorted(zip(cechy, drzewo.feature_importances_), key=lambda z: -z[1]):
        if w > 0:
            wiersze.append(f"  {nazwa:16s} {w:.3f}")

    raport = "\n".join(wiersze)
    (ML / "wyniki_treningu.txt").write_text(raport + "\n", encoding="utf-8")
    print(tekst)
    print(raport)


if __name__ == "__main__":
    main()
