"""Klasyfikacja za pomocą sieci neuronowych (PyTorch).

Problem: sieć neuronowa uczy się na przykładach, a potem przypisuje nowy
obiekt do jednej z klas. Program robi cztery zadania:
    1. Nasiona pszenicy (Wheat Seeds, zbiór z poprzednich ćwiczeń) - z 7 pomiarów
       ziarna rozpoznajemy jedną z 3 odmian: Kama, Rosa, Canadian.
       Wynik sieci porównujemy z drzewem decyzyjnym i SVM z poprzednich ćwiczeń.
       Dane: https://raw.githubusercontent.com/jbrownlee/Datasets/master/wheat-seeds.csv
    2. Zwierzęta (CIFAR10) - kolorowe obrazki 32x32, 10 klas
       (6 zwierząt: ptak, kot, jeleń, pies, żaba, koń oraz 4 pojazdy).
       Dane: https://www.cs.toronto.edu/~kriz/cifar.html
    3. Ubrania (Fashion-MNIST) - szare obrazki 28x28, 10 rodzajów ubrań i butów.
       Tu dodatkowo: macierz pomyłek (wypisana i zapisana jako rysunek
       macierz_pomylek.png) i porównanie dwóch rozmiarów sieci.
       Dane: https://github.com/zalandoresearch/fashion-mnist
    4. Zaskocz mnie: stare japońskie znaki pisane ręcznie (Kuzushiji-MNIST) -
       szare obrazki 28x28, 10 znaków pisma hiragana. Takie pismo jest dziś
       trudne do przeczytania nawet dla Japończyków, a sieć może pomóc
       w odczytywaniu starych książek.
       Dane: https://github.com/rois-codh/kmnist

Zbiory 2-4 program sam pobiera z internetu do folderu "dane".

Autorzy: Natan Brzozowski, Patryk Szachniewicz

Przygotowanie środowiska:
    1. Zainstaluj Python 3.11 lub nowszy: https://www.python.org/downloads/
    2. Pobierz repozytorium: git clone https://github.com/s30576-pj/NAI.git
    3. Przejdź do katalogu: cd NAI/sieci-neuronowe
    4. Utwórz środowisko wirtualne (venv) i zainstaluj w nim biblioteki
       (Linux nie pozwala instalować bibliotek przez pip poza venv):
           python3 -m venv ~/venv-nai
           ~/venv-nai/bin/pip install torch torchvision pandas scikit-learn matplotlib
       Windows: wystarczy pip install torch torchvision pandas scikit-learn matplotlib
    5. Uruchom: ~/venv-nai/bin/python sieci_neuronowe.py   (Windows: python sieci_neuronowe.py)
    6. Program pobiera dane z internetu, więc potrzebne jest połączenie.

Referencje:
    - C. Gershenson, "Artificial Neural Networks for Beginners", 2003,
      https://arxiv.org/abs/cs/0308031
    - "Artificial Neural Networks tutorial",
      https://www.researchgate.net/publication/261392616_Artificial_Neural_Networks_tutorial
    - https://docs.pytorch.org/tutorials/beginner/basics/intro.html
"""

import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from torchvision import datasets
from torchvision.transforms import ToTensor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay
import matplotlib.pyplot as plt

LINK_PSZENICA = "https://raw.githubusercontent.com/jbrownlee/Datasets/master/wheat-seeds.csv"

# Plik z pszenicą nie ma nagłówka, więc sami nadajemy nazwy kolumn.
KOLUMNY_PSZENICA = ["pole", "obwod", "zwartosc", "dlugosc", "szerokosc",
                    "asymetria", "dlugosc_rowka", "odmiana"]

FOLDER_DANYCH = "dane"


def stworz_siec(wejscia, neurony, wyjscia):
    """Tworzy prostą sieć neuronową z jedną warstwą ukrytą.

    Flatten zamienia obrazek na jeden długi wiersz liczb.
    Linear to warstwa neuronów, ReLU to funkcja aktywacji (ujemne liczby zamienia na 0).

    Parameters:
    wejscia (int): ile liczb wchodzi do sieci (np. 28*28 pikseli)
    neurony (int): ile neuronów ma warstwa ukryta
    wyjscia (int): ile jest klas

    Returns:
    nn.Sequential: nowa, jeszcze nienauczona sieć
    """
    siec = nn.Sequential(
        nn.Flatten(),
        nn.Linear(wejscia, neurony),
        nn.ReLU(),
        nn.Linear(neurony, wyjscia),
    )
    return siec


def ucz_siec(siec, dane_uczace, epoki):
    """Uczy sieć na danych uczących i wypisuje błąd po każdej epoce.

    Epoka = sieć raz zobaczyła wszystkie dane uczące.
    Błąd (loss) powinien maleć z każdą epoką - wtedy sieć się uczy.

    Parameters:
    siec (nn.Sequential): sieć do nauczenia
    dane_uczace (DataLoader): dane uczące podzielone na paczki
    epoki (int): ile razy przejść przez wszystkie dane

    Returns:
    None
    """
    funkcja_bledu = nn.CrossEntropyLoss()
    optymalizator = torch.optim.Adam(siec.parameters(), lr=0.001)

    for epoka in range(epoki):
        suma_bledow = 0
        for x, y in dane_uczace:
            wynik = siec(x)                    # sieć zgaduje klasy
            blad = funkcja_bledu(wynik, y)     # jak bardzo się pomyliła
            optymalizator.zero_grad()
            blad.backward()                    # liczymy, jak poprawić wagi
            optymalizator.step()               # poprawiamy wagi
            suma_bledow = suma_bledow + blad.item()
        print("Epoka", epoka + 1, "- błąd:", round(suma_bledow / len(dane_uczace), 4))


def sprawdz_siec(siec, dane_testowe):
    """Sprawdza nauczoną sieć na danych testowych.

    Parameters:
    siec (nn.Sequential): nauczona sieć
    dane_testowe (DataLoader): dane testowe podzielone na paczki

    Returns:
    tuple: (lista prawdziwych klas, lista klas przewidzianych przez sieć)
    """
    prawdziwe = []
    przewidziane = []
    with torch.no_grad():                      # przy sprawdzaniu niczego nie uczymy
        for x, y in dane_testowe:
            wynik = siec(x)
            klasy = wynik.argmax(1)            # klasa z największym wynikiem
            prawdziwe = prawdziwe + y.tolist()
            przewidziane = przewidziane + klasy.tolist()
    return prawdziwe, przewidziane


def policz_skutecznosc(prawdziwe, przewidziane):
    """Liczy, jaki procent przykładów sklasyfikowano poprawnie (accuracy).

    Parameters:
    prawdziwe (list): prawdziwe klasy
    przewidziane (list): klasy przewidziane przez model

    Returns:
    float: skuteczność w procentach
    """
    poprawne = 0
    for i in range(len(prawdziwe)):
        if prawdziwe[i] == przewidziane[i]:
            poprawne = poprawne + 1
    return round(poprawne / len(prawdziwe) * 100, 1)


def wczytaj_obrazki(zbior):
    """Pobiera zbiór obrazków z torchvision i dzieli go na paczki po 64.

    Parameters:
    zbior: klasa zbioru z torchvision, np. datasets.CIFAR10

    Returns:
    tuple: (dane uczące, dane testowe, lista nazw klas)
    """
    uczace = zbior(root=FOLDER_DANYCH, train=True, download=True, transform=ToTensor())
    testowe = zbior(root=FOLDER_DANYCH, train=False, download=True, transform=ToTensor())
    dane_uczace = DataLoader(uczace, batch_size=64, shuffle=True)
    dane_testowe = DataLoader(testowe, batch_size=64)
    return dane_uczace, dane_testowe, uczace.classes


def punkt_1_pszenica():
    """Uczy sieć na nasionach pszenicy i porównuje ją z drzewem decyzyjnym i SVM.

    Podział danych i ustawienia drzewa i SVM są takie same jak na poprzednich ćwiczeniach.

    Returns:
    None
    """
    print("========== 1. Nasiona pszenicy ==========")
    dane = pd.read_csv(LINK_PSZENICA, names=KOLUMNY_PSZENICA)
    x = dane.drop(columns="odmiana")
    y = dane["odmiana"] - 1                    # odmiany 1, 2, 3 zamieniamy na 0, 1, 2

    # 70% danych do nauki, 30% do sprawdzenia, za każdym razem ten sam podział.
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.3, random_state=42)
    skaler = StandardScaler()
    x_train = skaler.fit_transform(x_train)
    x_test = skaler.transform(x_test)

    # Sieć potrzebuje danych w postaci tensorów.
    uczace = TensorDataset(torch.tensor(x_train, dtype=torch.float32),
                           torch.tensor(y_train.values))
    testowe = TensorDataset(torch.tensor(x_test, dtype=torch.float32),
                            torch.tensor(y_test.values))
    dane_uczace = DataLoader(uczace, batch_size=8, shuffle=True)
    dane_testowe = DataLoader(testowe, batch_size=8)

    siec = stworz_siec(7, 16, 3)
    ucz_siec(siec, dane_uczace, 20)
    prawdziwe, przewidziane = sprawdz_siec(siec, dane_testowe)
    wynik_sieci = policz_skutecznosc(prawdziwe, przewidziane)

    drzewo = DecisionTreeClassifier(max_depth=4, random_state=42)
    drzewo.fit(x_train, y_train)
    wynik_drzewa = policz_skutecznosc(list(y_test), list(drzewo.predict(x_test)))

    svm = SVC(kernel="rbf")
    svm.fit(x_train, y_train)
    wynik_svm = policz_skutecznosc(list(y_test), list(svm.predict(x_test)))

    print("Porównanie skuteczności (accuracy):")
    print("Sieć neuronowa:", wynik_sieci, "%")
    print("Drzewo decyzyjne:", wynik_drzewa, "%")
    print("SVM:", wynik_svm, "%")
    print()


def punkt_2_zwierzeta():
    """Uczy sieć rozpoznawać zwierzęta na zbiorze CIFAR10.

    Returns:
    None
    """
    print("========== 2. Zwierzęta (CIFAR10) ==========")
    dane_uczace, dane_testowe, klasy = wczytaj_obrazki(datasets.CIFAR10)
    siec = stworz_siec(3 * 32 * 32, 128, 10)   # 3 kolory * 32 * 32 piksele
    ucz_siec(siec, dane_uczace, 5)
    prawdziwe, przewidziane = sprawdz_siec(siec, dane_testowe)
    print("Skuteczność:", policz_skutecznosc(prawdziwe, przewidziane), "%")
    print()


def punkt_3_ubrania():
    """Uczy dwie sieci (małą i dużą) rozpoznawać ubrania na zbiorze Fashion-MNIST.

    Dla dużej sieci wypisuje macierz pomyłek i zapisuje ją jako rysunek macierz_pomylek.png.

    Returns:
    None
    """
    print("========== 3. Ubrania (Fashion-MNIST) ==========")
    dane_uczace, dane_testowe, klasy = wczytaj_obrazki(datasets.FashionMNIST)

    print("--- Mała sieć (8 neuronów w warstwie ukrytej) ---")
    mala_siec = stworz_siec(28 * 28, 8, 10)
    ucz_siec(mala_siec, dane_uczace, 5)
    prawdziwe, przewidziane = sprawdz_siec(mala_siec, dane_testowe)
    wynik_malej = policz_skutecznosc(prawdziwe, przewidziane)

    print("--- Duża sieć (256 neuronów w warstwie ukrytej) ---")
    duza_siec = stworz_siec(28 * 28, 256, 10)
    ucz_siec(duza_siec, dane_uczace, 5)
    prawdziwe, przewidziane = sprawdz_siec(duza_siec, dane_testowe)
    wynik_duzej = policz_skutecznosc(prawdziwe, przewidziane)

    print("Porównanie skuteczności (accuracy):")
    print("Mała sieć:", wynik_malej, "%")
    print("Duża sieć:", wynik_duzej, "%")

    # Macierz pomyłek: wiersz = prawdziwa klasa, kolumna = klasa przewidziana przez sieć.
    print("Macierz pomyłek dużej sieci:")
    for i in range(len(klasy)):
        print(i, "=", klasy[i])
    print(confusion_matrix(prawdziwe, przewidziane))

    # Ta sama macierz pomyłek jako rysunek zapisany do pliku PNG.
    ConfusionMatrixDisplay.from_predictions(prawdziwe, przewidziane, display_labels=klasy,
                                            xticks_rotation="vertical")
    plt.tight_layout()
    plt.savefig("macierz_pomylek.png")
    print("Zapisano rysunek: macierz_pomylek.png")
    print()


def punkt_4_znaki_japonskie():
    """Uczy sieć rozpoznawać stare japońskie znaki na zbiorze Kuzushiji-MNIST.

    Returns:
    None
    """
    print("========== 4. Stare japońskie znaki (Kuzushiji-MNIST) ==========")
    dane_uczace, dane_testowe, klasy = wczytaj_obrazki(datasets.KMNIST)
    siec = stworz_siec(28 * 28, 128, 10)
    ucz_siec(siec, dane_uczace, 5)
    prawdziwe, przewidziane = sprawdz_siec(siec, dane_testowe)
    print("Skuteczność:", policz_skutecznosc(prawdziwe, przewidziane), "%")
    print()


def main():
    """Uruchamia po kolei wszystkie cztery zadania.

    Returns:
    None
    """
    torch.manual_seed(42)   # przy każdym uruchomieniu takie same wyniki
    torch.set_num_threads(1)   # małe sieci uczą się szybciej na jednym wątku procesora
    punkt_1_pszenica()
    punkt_2_zwierzeta()
    punkt_3_ubrania()
    punkt_4_znaki_japonskie()


if __name__ == "__main__":
    main()
