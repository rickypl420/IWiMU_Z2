# System ekspertowy: wybór środka dojazdu na uczelnię (Z3)

Inżynieria wiedzy i maszynowe uczenie · Informatyka, II rok · 2026/27
Autor: Jakub Lipski · 104506 · gr. 5

System regułowy z bazą wiedzy w JSON (`wiedza/moja_dziedzina.json`, 28 reguł), silnikiem
wnioskowania w przód i wstecz, modułem wyjaśnień, weryfikatorem bazy i interfejsem Streamlit.

## Struktura

| Plik | Zawartość |
|---|---|
| `se/silnik.py` | wnioskowanie w przód i wstecz; `opisz_regule`, `wyjasnij_jak` („jak?”), `coto` („co to?”), obsługa `?` w konsoli („dlaczego?”) |
| `se/weryfikacja.py` | weryfikator bazy: testy 1–7 (TODO 3–7 uzupełnione) |
| `app.py` | interfejs Streamlit zbudowany z pliku JSON, z panelem weryfikacji i wyjaśnieniami |
| `wiedza/moja_dziedzina.json` | własna baza wiedzy |
| `wiedza/kawa.json`, `wiedza/kawa_z_bledami.json` | bazy kontrolne do weryfikatora |
| `se/test_silnik.py`, `se/test_moja_dziedzina.py` | testy z Z2 (nadal przechodzą) |

## Uruchomienie

```
python se/silnik.py                                    # konsola: w przód i wstecz, "?" = dlaczego pytam
python se/weryfikacja.py wiedza/kawa_z_bledami.json    # 10 problemów
python se/weryfikacja.py wiedza/kawa.json              # 0 problemów
python se/weryfikacja.py wiedza/moja_dziedzina.json    # 0 błędów, 6 uwag (opisane niżej)
python -m streamlit run app.py                         # aplikacja na http://localhost:8501
```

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

## Użycie narzędzi AI

Claude (Anthropic): uzupełnienie TODO 3–7 weryfikatora i TODO 1–4 w `app.py`, dopisanie modułu
wyjaśnień, README i szkic sprawozdania. Cursor: weryfikacja uruchomieniem kodu (10/10, 0/0, testy)
oraz uzupełnienie skrótu commita w sprawozdaniu.
