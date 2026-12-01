# System ekspertowy: wybór środka dojazdu na uczelnię (Z3, Z4)

Inżynieria wiedzy i maszynowe uczenie · Informatyka, II rok · 2026/27
Autor: Jakub Lipski · 104506 · gr. 5

System regułowy z bazą wiedzy w JSON (`wiedza/moja_dziedzina.json`, 28 reguł), silnikiem
wnioskowania w przód i wstecz, modułem wyjaśnień, weryfikatorem bazy i interfejsem Streamlit.
W Z4 silnik generuje dane (`ml/`), z których uczy się drzewo decyzyjne (scikit-learn).

## Struktura

| Plik | Zawartość |
|---|---|
| `se/silnik.py` | wnioskowanie w przód i wstecz; `opisz_regule`, `wyjasnij_jak` („jak?”), `coto` („co to?”), obsługa `?` w konsoli („dlaczego?”) |
| `se/weryfikacja.py` | weryfikator bazy: testy 1–7 (TODO 3–7 uzupełnione) |
| `app.py` | interfejs Streamlit zbudowany z pliku JSON, z panelem weryfikacji i wyjaśnieniami |
| `wiedza/moja_dziedzina.json` | własna baza wiedzy |
| `wiedza/kawa.json`, `wiedza/kawa_z_bledami.json` | bazy kontrolne do weryfikatora |
| `se/test_silnik.py`, `se/test_moja_dziedzina.py` | testy z Z2 (nadal przechodzą) |
| `ml/generator.py` | **Z4:** generator danych: wejścia z domen bazy, etykiety z silnika w przód |
| `ml/trening.py` | **Z4:** podział warstwowy i grupowany, Pipeline (one-hot + drzewo), `export_text`, rysunek |
| `ml/dane.csv`, `ml/luki.json`, `ml/metadane.json` | **Z4:** dane, raport luk, metadane generowania |
| `ml/podzial.json` | **Z4:** identyfikatory zbioru testowego (zamknięty do Z6) |
| `ml/drzewo.txt`, `ml/drzewo.png`, `ml/wyniki_treningu.txt` | **Z4:** reguły drzewa, rysunek, wyniki na zbiorze treningowym |
| `requirements.txt` | zależności (scikit-learn, pandas, numpy, matplotlib, streamlit) |

## Uruchomienie

```
python se/silnik.py                                    # konsola: w przód i wstecz, "?" = dlaczego pytam
python se/weryfikacja.py wiedza/kawa_z_bledami.json    # 10 problemów
python se/weryfikacja.py wiedza/kawa.json              # 0 problemów
python se/weryfikacja.py wiedza/moja_dziedzina.json    # 0 błędów, 6 uwag (opisane niżej)
python -m streamlit run app.py                         # aplikacja na http://localhost:8501
python ml/generator.py                                 # Z4: ml/dane.csv, ml/luki.json, ml/metadane.json
python ml/trening.py                                   # Z4: podział, drzewo, ml/drzewo.txt i ml/drzewo.png
```

Instalacja zależności: `pip install -r requirements.txt`.

## Wyniki weryfikacji

| Baza | Oczekiwane | Wynik |
|---|---|---|
| `kawa_z_bledami.json` | 10 problemów | 10 (6 × BŁĄD, 4 × UWAGA) |
| `kawa.json` | 0 problemów | 0 |
| `moja_dziedzina.json` | 0 błędów | 0 błędów, 6 uwag |

## Uwagi w własnej bazie i ich uzasadnienie

Weryfikator zgłasza sześć uwag tego samego rodzaju: **R3, R4, R6, R8, R11 i R13 są pochłaniane
przez R26**. Wszystkie wnioskują `decyzja = autobus`, a ich warunki są nadzbiorem warunku
`odleglosc == daleko` z reguły R26.

Uwagi pozostawiono świadomie:

1. **R26 jest regułą domyślną** (Z2, rozdz. 5), dodaną na końcu bazy, żeby pokazać strategię
   „pierwsza pasująca reguła wygrywa”. Nie wynika z drzewa z Z1.
2. **R3, R4, R6, R8, R11, R13 to liście drzewa z Z1**. Każda ma własną metaforę i opis „co to?”,
   dlatego wyjaśnienie „jak?” mówi, *dlaczego* autobus (np. „chroni przed deszczem”),
   a nie tylko „reguła domyślna”.
3. **Decyzje się nie zmieniają.** Sprawdzono uruchomieniem silnika na kopii bazy bez tych
   sześciu reguł: dla wszystkich 48 kombinacji danych decyzja jest identyczna. Zmieniłoby się
   tylko 8 śladów wyjaśnień (R26 z ogólną metaforą zamiast reguł szczegółowych).

Usunięcie ich skróciłoby bazę o 6 reguł, ale pogorszyłoby wyjaśnienia, dlatego zostają.

## Ograniczenia

- Weryfikator **nie wykrywa** nakładających się przedziałów liczbowych (np. `> 3` i `> 5`),
  niepokrytych kombinacji wejść ani cykli w grafie wniosków.
- Pochłanianie jest sprawdzane tylko przy takim samym wniosku. Reguła ogólna stojąca *przed*
  szczegółową z innym wnioskiem (zasłanianie) nie jest zgłaszana; tu zasłaniania nie ma, bo R26
  stoi na końcu bazy.
- 0 błędów w raporcie nie oznacza, że baza jest trafna. To **weryfikacja**, nie **walidacja**:
  wiedza pochodzi z wywiadu ze studentami (Z1), a wzorzec w testach jest zapisem tego samego drzewa.
- Aplikacja pozwala wybrać tylko wartości z deklaracji (suwak, przyciski), więc brak wyniku
  w interfejsie pojawia się dopiero po usunięciu reguły z bazy. Wtedy aplikacja pokazuje
  komunikat o braku reguły, a nie zgaduje.
- Wnioskowanie wstecz w konsoli odpowiada na `?` regułą, która potrzebuje danej. Przy pierwszym
  pytaniu o odległość jest to P1 (pierwsza reguła ustalająca wniosek `odleglosc`).

## Z4: dane i pierwsze drzewo decyzyjne

### Dane (`ml/generator.py`)

Wejścia: `odleglosc_km` (0–40), `deszcz` (4 wartości), `bagaz` (3), `czas` (2). Etykieta `decyzja` pochodzi z silnika
wnioskowania w przód (`label_source = rule_engine`). Przestrzeń wejść ma 41 · 4 · 3 · 2 = **984** kombinacje, więc
generator wylicza ją w całości zamiast losować: 984 wiersze, 984 unikalne wejścia, **0 luk** (`ml/luki.json`).
Do X nie trafiają: `sample_id`, `label_source`, etykieta i wniosek pośredni silnika `odleglosc` (blisko/daleko),
bo powstaje z `odleglosc_km` regułami P1–P2 i byłby przeciekiem.

| Klasa | Przypadki (= unikalne wejścia) | Trening | Test |
|---|---|---|---|
| samochod | 492 | 394 | 98 |
| autobus | 296 | 237 | 59 |
| rower | 168 | 134 | 34 |
| pieszo z parasolem | 16 | 13 | 3 |
| pieszo | 12 | 9 | 3 |
| **Razem** | **984** | **787** | **197** |

### Podział (`ml/podzial.json`)

`StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`, pierwszy fold = test (20%). Grupa = identyczna
kombinacja wejść (tu każda grupa ma jeden wiersz, ale kod pilnuje, żeby te same wejścia nie trafiły do obu części,
gdyby generator losował z powtórzeniami). Test nie jest używany do Z6: `trening.py` zapisuje tylko jego identyfikatory.

### Drzewo (`ml/trening.py`)

`Pipeline`: `OneHotEncoder` dla `deszcz`, `bagaz`, `czas` (liczba przechodzi bez zmian) + `DecisionTreeClassifier(criterion="gini",
max_depth=4, random_state=42)`; `fit` tylko na treningu (787). Wynik: głębokość 4, 6 liści, korzeń `bagaz_duzy <= 0.5`.
Zgodność z etykietami silnika **na zbiorze treningowym**: 97,2% (765/787). To nie jest ocena uogólnienia (ją da test w Z6).

### Trzy porównania drzewo–reguły

| Nr | Fragment drzewa | Reguły eksperta | Zgodność |
|---|---|---|---|
| 1 | `bagaz_duzy > 0.50` → samochod | R2, R5, R10, R16, R19, R22 (+ R1, R15 przy mocnym deszczu) | pełna: 265/265 |
| 2 | `bagaz_duzy <= 0.50`, `deszcz_mocny <= 0.50`, `czas_duzo <= 0.50`, `odleglosc_km > 3.50` → autobus | R3, R4, R6, R8, R11, R13 (= R26) i P2 (`odleglosc_km > 3`) | pełna: 180/180 |
| 3 | `czas_duzo > 0.50`, `deszcz_sredni > 0.50` → autobus | R3, R4 (autobus) oraz R17, R18 (pieszo z parasolem) | częściowa: 57/63 |

1. Drzewo zebrało reguły „duży bagaż → samochód” w jedno pytanie i zrobiło z niego korzeń: wyodrębnia jedną trzecią
   danych bez błędu. Reguły eksperta zaczynają od odległości (P1–P2), drzewo od bagażu.
2. Próg 3,5 km to P1/P2 (`<= 3` i `> 3`) na liczbach całkowitych (scikit-learn bierze środek między sąsiednimi wartościami).
   Sześć reguł autobusowych, które w Z3 weryfikator zgłosił jako pochłaniane przez R26, drzewo scala w jeden liść.
3. Przy `max_depth=4` liść nie ma miejsca na pytanie o odległość, więc 6 przypadków „blisko + średni deszcz”
   (pieszo z parasolem, R17–R18) trafia do autobusu. Podobnie liść „rower” (132 przypadki) zawiera 6 przypadków
   „pieszo” (R24–R25). Drzewo **nie ma liścia** dla klas pieszo i pieszo z parasolem: 0 z 22 przypadków zgodnych.

### Ograniczenia

- Etykiety pochodzą z silnika, więc zgodność mierzy **odtwarzanie reguł**, a nie ich trafność. Reguły to wiedza z wywiadu (Z1);
  walidacja względem prawdziwych wyborów dojazdu wymagałaby osobnych danych.
- 97,2% zgodności na treningu ukrywa 0% dla dwóch rzadkich klas (22 przypadki). Przy ocenie (Z5–Z6) potrzebne są
  metryki per klasa i macierz pomyłek, nie sama trafność.
- Rozkład klas wynika z równomiernego pokrycia przestrzeni wejść (90% przypadków to odległość > 3 km), a nie z rzeczywistej
  częstości dojazdów. Klasy pieszo i pieszo z parasolem mają w teście po 3 przypadki, więc ich ocena będzie bardzo niepewna.
- `max_depth=4` przyjęto z przykładu z zajęć i nie dobierano go. Sprawdzenie na samym treningu: głębokość 7 (14 liści) daje
  100% zgodności. Dobór głębokości walidacją krzyżową na treningu to temat spotkania 5.
- Szumu etykiet (opcja z zadania) nie dodano: etykiety są czystą decyzją silnika.

## Użycie narzędzi AI

Claude (Anthropic): uzupełnienie TODO 3–7 weryfikatora i TODO 1–4 w `app.py`, dopisanie modułu
wyjaśnień, README i szkic sprawozdania. Cursor: weryfikacja uruchomieniem kodu (10/10, 0/0, testy)
oraz uzupełnienie skrótu commita w sprawozdaniu.

Z4: Claude (Anthropic) napisał `ml/generator.py` i `ml/trening.py`, uruchomił je i przygotował README oraz szkic sprawozdania;
liczby w tabelach pochodzą z uruchomienia kodu (`ml/wyniki_treningu.txt`), a testy z Z2/Z3 nadal przechodzą.
