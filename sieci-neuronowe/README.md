# Sieci neuronowe do klasyfikacji

**Autorzy:** Natan Brzozowski, Patryk Szachniewicz

**Framework:** PyTorch

Program uczy proste sieci neuronowe rozpoznawać klasy w czterech zbiorach danych
i wypisuje, jak dobrze sobie radzą (accuracy - procent poprawnie rozpoznanych przykładów testowych).

## Zbiory danych (dane do uczenia)

| Punkt | Zbiór | Co rozpoznajemy | Link |
|---|---|---|---|
| 1 | Nasiona pszenicy (Wheat Seeds) | 3 odmiany pszenicy z 7 pomiarów ziarna | https://raw.githubusercontent.com/jbrownlee/Datasets/master/wheat-seeds.csv |
| 2 | CIFAR10 | 10 klas kolorowych obrazków 32x32 (6 zwierząt i 4 pojazdy) | https://www.cs.toronto.edu/~kriz/cifar.html |
| 3 | Fashion-MNIST | 10 rodzajów ubrań i butów, szare obrazki 28x28 | https://github.com/zalandoresearch/fashion-mnist |
| 4 | Kuzushiji-MNIST | 10 starych japońskich znaków pisma hiragana, szare obrazki 28x28 | https://github.com/rois-codh/kmnist |

Program sam pobiera wszystkie dane. Zbiory 2-4 pobiera przez bibliotekę torchvision i zapisuje w folderze `dane`
(pobieranie CIFAR10 może trochę potrwać, plik ma 170 MB).

**Punkt 4 (Zaskocz mnie):** stare japońskie pismo kuzushiji jest dziś trudne do przeczytania
nawet dla Japończyków, a w bibliotekach leżą tysiące takich książek. Sieć, która rozpoznaje
te znaki, może pomóc w ich odczytywaniu.

## Uruchomienie

1. Zainstaluj Python 3.11 lub nowszy.
2. Pobierz repozytorium i przejdź do katalogu programu:
   ```
   git clone https://github.com/s30576-pj/NAI.git
   cd NAI/sieci-neuronowe
   ```
3. Utwórz środowisko wirtualne (venv) i zainstaluj w nim biblioteki:
   ```
   python3 -m venv ~/venv-nai
   ~/venv-nai/bin/pip install torch torchvision pandas scikit-learn matplotlib
   ```
   (Windows: wystarczy `pip install torch torchvision pandas scikit-learn matplotlib`)
4. Uruchom program (potrzebny jest internet, bo dane są pobierane z linków):
   ```
   ~/venv-nai/bin/python sieci_neuronowe.py
   ```
   (Windows: `python sieci_neuronowe.py`)

## Działanie

Każda sieć ma taką samą budowę: warstwa wejściowa, jedna warstwa ukryta z funkcją
aktywacji ReLU i warstwa wyjściowa (jeden neuron na każdą klasę). Sieć uczy się przez
kilka epok (epoka = sieć raz zobaczyła wszystkie dane uczące). Po każdej epoce program
wypisuje błąd (loss) - jeśli maleje, sieć się uczy. Na końcu sieć jest sprawdzana na danych
testowych, których nie widziała podczas nauki.

1. **Pszenica** - ten sam podział danych (70% nauka, 30% test) i te same ustawienia drzewa
   decyzyjnego i SVM co na poprzednich ćwiczeniach. Program uczy sieć (16 neuronów, 20 epok)
   i wypisuje wyniki sieci, drzewa i SVM obok siebie.
2. **CIFAR10** - sieć ze 128 neuronami, 5 epok.
3. **Fashion-MNIST** - dwie sieci: mała (8 neuronów) i duża (256 neuronów), po 5 epok.
   Dla dużej sieci program wypisuje macierz pomyłek i zapisuje ją jako rysunek `macierz_pomylek.png`.
4. **Kuzushiji-MNIST** - sieć ze 128 neuronami, 5 epok.

Program ustawia `torch.manual_seed(42)`, więc przy każdym uruchomieniu na tym samym komputerze wyniki są takie same.

## Wyniki

### 1. Porównanie sieci neuronowej z drzewem decyzyjnym i SVM (pszenica)

| Model | Accuracy |
|---|---|
| Sieć neuronowa | 90.5 % |
| Drzewo decyzyjne | 88.9 % |
| SVM | 92.1 % |

Na tak małym zbiorze (210 ziaren) sieć wypada pomiędzy drzewem a SVM. Wszystkie trzy
podejścia dają podobny wynik, około 90 %.

### 2. Zwierzęta (CIFAR10)

Accuracy: **44.6 %**. To dużo więcej niż zgadywanie na ślepo (10 %), ale sporo mniej niż
w pozostałych zbiorach. Kolorowe zdjęcia z CIFAR10 są dużo trudniejsze niż szare obrazki
ubrań, a nasza sieć jest bardzo prosta (traktuje obrazek jak długi wiersz liczb).

### 3. Dwa rozmiary sieci (Fashion-MNIST)

| Sieć | Neurony w warstwie ukrytej | Accuracy |
|---|---|---|
| Mała | 8 | 83.2 % |
| Duża | 256 | 86.7 % |

Większa sieć rozpoznaje ubrania lepiej, bo ma więcej neuronów, więc może nauczyć się
więcej szczegółów. Już mała sieć z 8 neuronami radzi sobie jednak całkiem dobrze.

### Macierz pomyłek dużej sieci (Fashion-MNIST)

![Macierz pomyłek](macierz_pomylek.png)

Wiersz = prawdziwa klasa, kolumna = klasa przewidziana przez sieć.
0 = T-shirt/top, 1 = Trouser, 2 = Pullover, 3 = Dress, 4 = Coat, 5 = Sandal,
6 = Shirt, 7 = Sneaker, 8 = Bag, 9 = Ankle boot.

```
[[821   0  12  45   0   1 109   0  12   0]
 [  4 953   3  34   2   0   2   0   2   0]
 [ 10   0 864  25  53   0  47   0   1   0]
 [ 17   2   7 940   6   0  24   0   4   0]
 [  0   0 197  87 651   0  63   0   2   0]
 [  0   0   0   1   0 917   0  51   1  30]
 [120   1 126  49  57   0 631   0  16   0]
 [  0   0   0   0   0   6   0 946   0  48]
 [  3   0   3  11   1   1   3   4 974   0]
 [  0   0   0   0   0   2   1  25   0 972]]
```

Najwięcej pomyłek jest między podobnymi ubraniami: koszula (Shirt) jest mylona z koszulką
(T-shirt/top) i swetrem (Pullover), a płaszcz (Coat) ze swetrem. Najłatwiej sieci rozpoznać
torebki (Bag), botki (Ankle boot) i spodnie (Trouser).

### 4. Stare japońskie znaki (Kuzushiji-MNIST)

Accuracy: **88.2 %**.

## Zrzut ekranu

![Uruchomienie programu](uruchomienie.png)

## Referencje

- C. Gershenson, "Artificial Neural Networks for Beginners", 2003, https://arxiv.org/abs/cs/0308031
- "Artificial Neural Networks tutorial", https://www.researchgate.net/publication/261392616_Artificial_Neural_Networks_tutorial
- PyTorch - podstawy: https://docs.pytorch.org/tutorials/beginner/basics/intro.html
