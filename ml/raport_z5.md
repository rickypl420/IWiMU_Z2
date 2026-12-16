## Z5 — dobór parametrów i ocena na walidacji krzyżowej

Walidacja: `StratifiedGroupKFold`, 5 foldów, tylko zbiór treningowy (787 przypadków). Metryka wyboru: macro-F1.

### Wyniki walidacji krzyżowej
```
max_depth  min_samples_leaf CV (średnia ± odch.) trening
        2                 1        0.350 ± 0.001   0.350
        2                 5        0.350 ± 0.001   0.350
        2                10        0.350 ± 0.001   0.350
        3                 1        0.519 ± 0.016   0.519
        3                 5        0.519 ± 0.016   0.519
        3                10        0.519 ± 0.016   0.519
        4                 1        0.597 ± 0.022   0.628
        4                 5        0.597 ± 0.022   0.628
        4                10        0.597 ± 0.022   0.628
        5                 1        0.929 ± 0.039   0.932
        5                 5        0.915 ± 0.022   0.921
        5                10        0.595 ± 0.024   0.674
        6                 1        0.947 ± 0.035   0.972
        6                 5        0.915 ± 0.022   0.927
        6                10        0.595 ± 0.024   0.674
        8                 1        0.964 ± 0.045   1.000
        8                 5        0.915 ± 0.022   0.927
        8                10        0.595 ± 0.024   0.674
     None                 1        0.964 ± 0.045   1.000
     None                 5        0.915 ± 0.022   0.927
     None                10        0.595 ± 0.024   0.674
```

Wybrane ustawienie: `{'drzewo__max_depth': 8, 'drzewo__min_samples_leaf': 1}`, macro-F1 (CV) = 0.964.

![Krzywa głębokości](ml/glebokosc.png)

### Raport klas (predykcje out-of-fold)
```
                    precision    recall  f1-score   support

           autobus      1.000     1.000     1.000       237
            pieszo      0.800     0.889     0.842         9
pieszo z parasolem      1.000     1.000     1.000        13
             rower      0.992     0.985     0.989       134
          samochod      1.000     1.000     1.000       394

          accuracy                          0.996       787
         macro avg      0.958     0.975     0.966       787
      weighted avg      0.996     0.996     0.996       787

```
macro-F1 = 0.966, balanced accuracy = 0.975.

Macierz pomyłek (wiersze: prawda, kolumny: predykcja):

```
                            autobus  pieszo  pieszo z parasolem  rower  samochod
prawda: autobus                 237       0                   0      0         0
prawda: pieszo                    0       8                   0      1         0
prawda: pieszo z parasolem        0       0                  13      0         0
prawda: rower                     0       2                   0    132         0
prawda: samochod                  0       0                   0      0       394
```

Najsłabsza klasa: **pieszo**, najczęściej mylona z **rower**.

### ROC
Klasa dodatnia: samochod, strategia OvR, support 394, zbiór: walidacja krzyżowa na treningu, AUC = 1.000.

![ROC](ml/roc.png)

### Uzasadnienie wyboru

- Metryka wyboru (macro-F1) ustalona przed strojeniem; GridSearchCV wybrał `{'drzewo__max_depth': 8, 'drzewo__min_samples_leaf': 1}` z wynikiem CV 0.964.
- Przy remisie wybieramy prostszy model (mniejsza głębokość / większy `min_samples_leaf`).
- Wykres głębokości: małe `max_depth` = niedouczenie (obie krzywe nisko); bez limitu przy `min_samples_leaf=1` = ryzyko przeuczenia (trening ↑, walidacja ↓).
- Klasa **pieszo** ma mało przykładów w treningu i myli się z **rower** — płytkie / ograniczone drzewo scala rzadkie liście z Z1.
- Najkosztowniejsza pomyłka w dziedzinie: **FN dla samochodu** (model nie proponuje samochodu przy mocnym deszczu / dużym bagażu) — stąd ROC dla klasy `samochod`.
