# Klasyfikacja - drzewo decyzyjne i SVM

**Autorzy:** Natan Brzozowski, Patryk Szachniewicz

Program uczy dwa klasyfikatory - drzewo decyzyjne i SVM - na dwóch zbiorach danych,
wypisuje metryki jakości, porównuje różne funkcje jądra SVM i klasyfikuje
przykładowe dane wejściowe.

## Zbiory danych

1. **Nasiona pszenicy (Wheat Seeds)** - 210 ziaren, 7 pomiarów każdego ziarna
   (pole, obwód, zwartość, długość, szerokość, współczynnik asymetrii, długość rowka).
   Klasa: odmiana pszenicy - Kama, Rosa albo Canadian (po 70 ziaren).
   - dane: https://raw.githubusercontent.com/jbrownlee/Datasets/master/wheat-seeds.csv
   - opis: https://archive.ics.uci.edu/dataset/236/seeds
2. **Niewydolność serca (Heart Failure Clinical Records)** - 299 pacjentów, 12 danych
   każdego pacjenta (m.in. wiek, anemia, cukrzyca, frakcja wyrzutowa, kreatynina,
   sód, palenie, liczba dni obserwacji). Klasa: czy pacjent przeżył okres obserwacji
   (203 przeżyło, 96 zmarło).
   - dane: https://archive.ics.uci.edu/ml/machine-learning-databases/00519/heart_failure_clinical_records_dataset.csv
   - opis: https://archive.ics.uci.edu/dataset/519/heart+failure+clinical+records

Program pobiera oba pliki bezpośrednio z tych linków.

## Uruchomienie

1. Zainstaluj Python 3.10 lub nowszy.
2. Pobierz repozytorium i przejdź do katalogu programu:
   ```
   git clone https://github.com/s30576-pj/NAI.git
   cd NAI/klasyfikacja
   ```
3. Utwórz środowisko wirtualne (venv) i zainstaluj w nim biblioteki. Linux nie pozwala
   instalować bibliotek przez `pip` poza venv (błąd `externally-managed-environment`):
   ```
   python3 -m venv ~/venv-nai
   ~/venv-nai/bin/pip install pandas scikit-learn matplotlib
   ```
   (Windows: wystarczy `pip install pandas scikit-learn matplotlib`)
4. Uruchom program (potrzebny jest internet, bo dane są pobierane z linków):
   ```
   ~/venv-nai/bin/python klasyfikacja.py
   ```
   (Windows: `python klasyfikacja.py`)

## Działanie

Dla każdego zbioru program:

1. Zapisuje wykres dwóch wybranych cech do pliku PNG (kolor punktu = klasa).
2. Dzieli dane: 70% do nauki, 30% do sprawdzenia (zawsze ten sam podział, `random_state=42`).
3. Skaluje cechy (`StandardScaler`), żeby każda miała podobny zakres liczb. Bez tego SVM
   patrzy głównie na cechy z dużymi liczbami, np. płytki krwi (~250 000) zamiast wieku (~60).
4. Uczy **drzewo decyzyjne** (maksymalna głębokość 4, tak jak wyszło najlepiej w artykule
   Saud i in. o drzewach dla cukrzycy) i **SVM** z jądrem rbf.
5. Wypisuje metryki jakości obu klasyfikatorów:
   - **accuracy** - jaki procent przykładów testowych sklasyfikowano poprawnie,
   - **precision** - ile z przykładów przypisanych do klasy naprawdę do niej należy,
   - **recall** - ile przykładów z danej klasy klasyfikator znalazł,
   - **F1** - średnia precision i recall (harmoniczna),
   - **macierz pomyłek** - wiersz to prawdziwa klasa, kolumna to klasa przewidziana.
6. Porównuje 8 wariantów SVM z różnymi funkcjami jądra i parametrami.
7. Klasyfikuje przykładowe dane wejściowe drzewem i SVM.

## Wizualizacja danych

Nasiona pszenicy - pole ziarna i współczynnik asymetrii. Odmiany są dobrze rozdzielone,
dlatego klasyfikatory radzą sobie tu bardzo dobrze.

![Wykres - nasiona pszenicy](wykres_pszenica.png)

Niewydolność serca - frakcja wyrzutowa i kreatynina. Klasy mocno się mieszają, dlatego
wyniki są tu słabsze.

![Wykres - niewydolność serca](wykres_serce.png)

## Wyniki (accuracy na danych testowych)

| Zbiór | Drzewo decyzyjne | SVM (rbf) |
|---|---|---|
| Nasiona pszenicy | 88,9% | 92,1% |
| Niewydolność serca | 68,9% | 76,7% |

Pełne metryki (precision, recall, F1, macierz pomyłek) program wypisuje przy uruchomieniu.

## Przykładowe dane wejściowe

Wywołanie klasyfikatorów dla przykładowych danych (funkcja `zbadaj_zbior` w `klasyfikacja.py`):

```python
przyklad_tabela = pd.DataFrame([przyklad], columns=x.columns)
przyklad_skalowany = skaler.transform(przyklad_tabela)
print("Drzewo decyzyjne:", nazwy_klas[drzewo.predict(przyklad_skalowany)[0]])
print("SVM:", nazwy_klas[svm.predict(przyklad_skalowany)[0]])
```

| Dane wejściowe | Drzewo decyzyjne | SVM |
|---|---|---|
| ziarno: pole 18,5, obwód 16,2, zwartość 0,885, długość 6,2, szerokość 3,7, asymetria 3,5, długość rowka 6,0 | Rosa | Rosa |
| pacjent: 65 lat, bez anemii, CPK 250, cukrzyca, frakcja wyrzutowa 25%, nadciśnienie, płytki 250 000, kreatynina 2,0, sód 132, mężczyzna, niepalący, 30 dni obserwacji | zmarł | zmarł |

## Funkcje jądra SVM - podsumowanie

Parametry: **C** - jak mocno karzemy błędy na danych uczących, **gamma** - jak daleko
sięga wpływ jednego punktu, **degree** - stopień wielomianu.

| Jądro i parametry | Nasiona pszenicy | Niewydolność serca |
|---|---|---|
| linear, C=1 | 90,5% | 76,7% |
| linear, C=100 | 95,2% | 77,8% |
| poly, degree=2 | 68,3% | 60,0% |
| poly, degree=5 | 77,8% | 64,4% |
| rbf, C=1 | 92,1% | 76,7% |
| rbf, C=100 | 95,2% | 74,4% |
| rbf, gamma=10 | 84,1% | 58,9% |
| sigmoid, C=1 | 90,5% | 74,4% |

Wnioski:

- **linear** (granica to prosta / płaszczyzna) działa dobrze na obu zbiorach. Większe C
  dało trochę lepszy wynik na danych testowych.
- **poly** wypadło najsłabiej. Przy domyślnym `coef0=0` wielomian stopnia 2 traci znak
  wartości (np. (-2)² = 2²), a po skalowaniu połowa wartości jest ujemna. Stopień 5 jest
  lepszy, ale dalej słabszy od pozostałych jąder.
- **rbf** (domyślne jądro) daje dobre wyniki. Większe C pomogło przy pszenicy, a przy sercu
  lekko zaszkodziło - model za bardzo dopasował się do danych uczących.
- **rbf z gamma=10** to przykład przeuczenia: na danych uczących ma 100% na obu zbiorach,
  a na testowych wynik spada. Przy sercu uznał każdego pacjenta testowego za "przeżył"
  (58,9% to dokładnie odsetek takich pacjentów w danych testowych).
- **sigmoid** dał wyniki podobne do linear, ale nieco gorsze.
- Nie ma jednego najlepszego jądra - wybór jądra i parametrów zależy od danych. Na prostych,
  dobrze rozdzielonych danych (pszenica) prawie każde jądro działa dobrze, a na trudnych
  (serce) złe parametry szybko psują wynik.

## Przykładowe uruchomienie

![Przykładowe uruchomienie](uruchomienie.png)
