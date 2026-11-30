"""Klasyfikacja danych za pomocą drzewa decyzyjnego i SVM.

Problem: na podstawie pomiarów program przypisuje obiekt do jednej z klas.
Używamy dwóch zbiorów danych:
    1. Nasiona pszenicy (Wheat Seeds) - z 7 pomiarów ziarna (pole, obwód,
       długość, szerokość itd.) rozpoznajemy jedną z 3 odmian pszenicy:
       1 = Kama, 2 = Rosa, 3 = Canadian.
       Dane: https://raw.githubusercontent.com/jbrownlee/Datasets/master/wheat-seeds.csv
       Opis: https://archive.ics.uci.edu/dataset/236/seeds
    2. Niewydolność serca (Heart Failure Clinical Records) - z 12 danych
       pacjenta (wiek, wyniki krwi, cukrzyca, palenie itd.) przewidujemy,
       czy pacjent przeżył okres obserwacji: 0 = przeżył, 1 = zmarł.
       Dane: https://archive.ics.uci.edu/ml/machine-learning-databases/00519/heart_failure_clinical_records_dataset.csv
       Opis: https://archive.ics.uci.edu/dataset/519/heart+failure+clinical+records

Dla każdego zbioru program:
    - zapisuje przykładowy wykres danych do pliku PNG,
    - uczy drzewo decyzyjne i SVM, a potem wypisuje metryki jakości,
    - porównuje różne funkcje jądra (kernel) SVM z różnymi parametrami,
    - klasyfikuje przykładowe dane wejściowe.

Autorzy: Natan Brzozowski, Patryk Szachniewicz

Przygotowanie środowiska:
    1. Zainstaluj Python 3.10 lub nowszy: https://www.python.org/downloads/
    2. Pobierz repozytorium: git clone https://github.com/s30576-pj/NAI.git
    3. Przejdź do katalogu: cd NAI/klasyfikacja
    4. Utwórz środowisko wirtualne (venv) i zainstaluj w nim biblioteki
       (Linux nie pozwala instalować bibliotek przez pip poza venv):
           python3 -m venv ~/venv-nai
           ~/venv-nai/bin/pip install pandas scikit-learn matplotlib
       Windows: wystarczy pip install pandas scikit-learn matplotlib
    5. Uruchom: ~/venv-nai/bin/python klasyfikacja.py   (Windows: python klasyfikacja.py)
    6. Program pobiera dane z internetu, więc potrzebne jest połączenie.

Referencje:
    - A. S. Saud, S. Shakya, B. Neupane, "Analysis of Depth of Entropy and GINI
      Index Based Decision Trees for Predicting Diabetes", Indian Journal of
      Computer Science, 2021 (stąd głębokość drzewa 4)
    - https://scikit-learn.org/stable/modules/tree.html
    - https://scikit-learn.org/stable/modules/svm.html
"""

import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

LINK_PSZENICA = "https://raw.githubusercontent.com/jbrownlee/Datasets/master/wheat-seeds.csv"
LINK_SERCE = "https://archive.ics.uci.edu/ml/machine-learning-databases/00519/heart_failure_clinical_records_dataset.csv"

# Plik z pszenicą nie ma nagłówka, więc sami nadajemy nazwy kolumn.
KOLUMNY_PSZENICA = ["pole", "obwod", "zwartosc", "dlugosc", "szerokosc",
                    "asymetria", "dlugosc_rowka", "odmiana"]

NAZWY_ODMIAN = {1: "Kama", 2: "Rosa", 3: "Canadian"}
NAZWY_SERCE = {0: "przeżył", 1: "zmarł"}

# Przykładowe dane wejściowe (wymyślone, nie ma ich w zbiorach).
# Ziarno: pole, obwód, zwartość, długość, szerokość, asymetria, długość rowka
PRZYKLAD_PSZENICA = [18.5, 16.2, 0.885, 6.2, 3.7, 3.5, 6.0]
# Pacjent: wiek, anemia, CPK, cukrzyca, frakcja wyrzutowa, nadciśnienie, płytki krwi,
# kreatynina, sód, płeć, palenie, dni obserwacji
PRZYKLAD_SERCE = [65, 0, 250, 1, 25, 1, 250000, 2.0, 132, 1, 0, 30]


def pokaz_wykres(dane, kolumna_klasy, cecha_x, cecha_y, nazwy_klas, plik):
    """Rysuje wykres punktowy dwóch cech i zapisuje go do pliku PNG.

    Każda klasa ma swój kolor, więc widać, czy klasy da się od siebie oddzielić.

    Parameters:
    dane (DataFrame): cały zbiór danych
    kolumna_klasy (str): nazwa kolumny z klasą
    cecha_x (str): cecha na osi X
    cecha_y (str): cecha na osi Y
    nazwy_klas (dict): numer klasy -> nazwa klasy
    plik (str): nazwa pliku PNG, do którego zapisujemy wykres

    Returns:
    None
    """
    plt.figure()
    for klasa in nazwy_klas:
        punkty = dane[dane[kolumna_klasy] == klasa]
        plt.scatter(punkty[cecha_x], punkty[cecha_y], label=nazwy_klas[klasa])
    plt.xlabel(cecha_x)
    plt.ylabel(cecha_y)
    plt.legend()
    plt.savefig(plik)
    plt.close()
    print("Zapisano wykres:", plik)


def ocen_model(nazwa, model, x_test, y_test, nazwy_klas):
    """Wypisuje metryki jakości nauczonego klasyfikatora na danych testowych.

    Accuracy - jaki procent przykładów sklasyfikowano poprawnie.
    Precision, recall, F1 - te same miary osobno dla każdej klasy.
    Macierz pomyłek - wiersz to prawdziwa klasa, kolumna to klasa przewidziana.

    Parameters:
    nazwa (str): nazwa klasyfikatora do wypisania
    model: nauczony klasyfikator (drzewo albo SVM)
    x_test (array): cechy danych testowych
    y_test (Series): prawdziwe klasy danych testowych
    nazwy_klas (dict): numer klasy -> nazwa klasy

    Returns:
    None
    """
    przewidziane = model.predict(x_test)
    print("---", nazwa, "---")
    print("Accuracy:", round(accuracy_score(y_test, przewidziane) * 100, 1), "%")
    print(classification_report(y_test, przewidziane,
                                target_names=list(nazwy_klas.values())))
    print("Macierz pomyłek:")
    print(confusion_matrix(y_test, przewidziane))
    print()


def porownaj_jadra(x_train, x_test, y_train, y_test):
    """Uczy SVM z różnymi funkcjami jądra i parametrami, wypisuje accuracy każdego.

    C - jak mocno karzemy błędy na danych uczących (duże C = mniej błędów,
    ale łatwiej o przeuczenie). gamma - jak daleko sięga wpływ jednego punktu
    (duża gamma = bardzo "pofalowana" granica). degree - stopień wielomianu.

    Parameters:
    x_train (array): cechy danych uczących
    x_test (array): cechy danych testowych
    y_train (Series): klasy danych uczących
    y_test (Series): klasy danych testowych

    Returns:
    None
    """
    # (opis, model) - opis wypisujemy, żeby było widać, które jądro i parametry
    modele = [
        ("linear, C=1", SVC(kernel="linear", C=1)),
        ("linear, C=100", SVC(kernel="linear", C=100)),
        ("poly, degree=2", SVC(kernel="poly", degree=2)),
        ("poly, degree=5", SVC(kernel="poly", degree=5)),
        ("rbf, C=1", SVC(kernel="rbf", C=1)),
        ("rbf, C=100", SVC(kernel="rbf", C=100)),
        ("rbf, gamma=10", SVC(kernel="rbf", gamma=10)),
        ("sigmoid, C=1", SVC(kernel="sigmoid", C=1)),
    ]
    print("--- Porównanie funkcji jądra SVM ---")
    for opis, model in modele:
        model.fit(x_train, y_train)
        wynik = accuracy_score(y_test, model.predict(x_test))
        print(opis, "-> accuracy:", round(wynik * 100, 1), "%")
    print()


def zbadaj_zbior(tytul, dane, kolumna_klasy, nazwy_klas, przyklad):
    """Uczy drzewo decyzyjne i SVM na jednym zbiorze i wypisuje wyniki.

    Parameters:
    tytul (str): nazwa zbioru do wypisania
    dane (DataFrame): cały zbiór danych
    kolumna_klasy (str): nazwa kolumny z klasą
    nazwy_klas (dict): numer klasy -> nazwa klasy
    przyklad (list): przykładowe dane wejściowe do sklasyfikowania

    Returns:
    None
    """
    print("==========", tytul, "==========")
    x = dane.drop(columns=kolumna_klasy)   # cechy
    y = dane[kolumna_klasy]                # klasa

    # 70% danych do nauki, 30% do sprawdzenia. random_state - za każdym razem ten sam podział.
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.3, random_state=42)

    # Skalowanie: każda cecha ma średnią 0 i odchylenie 1. Bez tego SVM
    # patrzyłby głównie na cechy z dużymi liczbami (np. płytki krwi ~250000).
    skaler = StandardScaler()
    x_train = skaler.fit_transform(x_train)
    x_test = skaler.transform(x_test)

    drzewo = DecisionTreeClassifier(max_depth=4, random_state=42)
    drzewo.fit(x_train, y_train)
    ocen_model("Drzewo decyzyjne", drzewo, x_test, y_test, nazwy_klas)

    svm = SVC(kernel="rbf")
    svm.fit(x_train, y_train)
    ocen_model("SVM (jądro rbf)", svm, x_test, y_test, nazwy_klas)

    porownaj_jadra(x_train, x_test, y_train, y_test)

    # Klasyfikacja przykładowych danych wejściowych (też trzeba je przeskalować).
    przyklad_tabela = pd.DataFrame([przyklad], columns=x.columns)
    przyklad_skalowany = skaler.transform(przyklad_tabela)
    print("--- Przykładowe dane wejściowe ---")
    print(przyklad)
    print("Drzewo decyzyjne:", nazwy_klas[drzewo.predict(przyklad_skalowany)[0]])
    print("SVM:", nazwy_klas[svm.predict(przyklad_skalowany)[0]])
    print()


def main():
    """Wczytuje oba zbiory danych, zapisuje wykresy i uruchamia klasyfikację.

    Returns:
    None
    """
    pszenica = pd.read_csv(LINK_PSZENICA, names=KOLUMNY_PSZENICA)
    serce = pd.read_csv(LINK_SERCE)

    pokaz_wykres(pszenica, "odmiana", "pole", "asymetria", NAZWY_ODMIAN, "wykres_pszenica.png")
    pokaz_wykres(serce, "DEATH_EVENT", "ejection_fraction", "serum_creatinine",
                 NAZWY_SERCE, "wykres_serce.png")
    print()

    zbadaj_zbior("Nasiona pszenicy", pszenica, "odmiana", NAZWY_ODMIAN, PRZYKLAD_PSZENICA)
    zbadaj_zbior("Niewydolność serca", serce, "DEATH_EVENT", NAZWY_SERCE, PRZYKLAD_SERCE)


if __name__ == "__main__":
    main()
