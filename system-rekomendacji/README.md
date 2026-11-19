# System rekomendacji filmów i seriali

**Autorzy:** Natan Brzozowski, Patryk Szachniewicz

Program na podstawie ankiety z ocenami filmów i seriali proponuje wybranemu
użytkownikowi 5 tytułów, których nie oglądał, a które powinny mu się spodobać
(rekomendacje), oraz 5 tytułów, których lepiej, żeby nie oglądał (antyrekomendacje).

## Uruchomienie

1. Zainstaluj Python 3.8 lub nowszy. Program nie wymaga dodatkowych bibliotek.
2. Pobierz repozytorium i przejdź do katalogu programu:
   ```
   git clone https://github.com/s30576-pj/NAI.git
   cd NAI/system-rekomendacji
   ```
3. Uruchom program:
   ```
   python system_rekomendacji.py
   ```
   (Linux/macOS: `python3 system_rekomendacji.py`)
4. Wpisz numer użytkownika z listy, a potem numer metryki
   (1 = korelacja Pearsona, 2 = MSE). Program wypisuje rekomendacje
   i antyrekomendacje, po czym kończy działanie (wcześniej można przerwać skrótem Ctrl+C).

## Dane

Plik `data.csv` to ankieta wyeksportowana z arkusza: 14 osób oceniło w skali 1-10
filmy i seriale, które oglądały. Każdy wiersz z ocenami ma układ: pusta kolumna,
imię i nazwisko, a dalej pary tytuł, ocena. Pozostałe wiersze (treść zadania) są pomijane.

Ten sam tytuł bywał wpisany na różne sposoby, np. `Forest Gump` / `Forrest Gump`,
`Rick & Morty` / `Rick i Morty`, `Her` / `Ona`, `skazani na shawshank` / `Skazani na Shawshank`.
Słownik `ALIASES` w programie zamienia takie warianty na jedną nazwę, żeby oceny
tego samego filmu były porównywane ze sobą. Po ujednoliceniu w ankiecie jest 277 tytułów.

## Działanie

Program używa filtrowania kolaboratywnego opartego na użytkownikach:

1. **Podobieństwo użytkowników** - dla każdej pary (wybrany użytkownik, inna osoba)
   program porównuje oceny filmów, które obejrzeli oboje.
2. **Przewidywana ocena** - dla każdego filmu, którego wybrany użytkownik nie
   oglądał, liczona jest średnia ocen innych osób ważona ich podobieństwem.
   Osoby z podobieństwem 0 albo ujemnym są pomijane.

   **Przykład:** osoba A (podobieństwo 0,8) dała filmowi 9, a osoba B (podobieństwo 0,2) dała 4.
   Przewidywana ocena = (0,8 * 9 + 0,2 * 4) / (0,8 + 0,2) = **8,0**.
3. **Rekomendacje** to 5 filmów z najwyższą przewidywaną oceną, a **antyrekomendacje**
   to 5 filmów z najniższą. Przy równej ocenie wyżej jest film oceniony przez więcej
   podobnych osób, bo taka ocena jest pewniejsza.

## Porównanie metryk

| | Korelacja Pearsona | Błąd średniokwadratowy (MSE) |
|---|---|---|
| Wzór | współczynnik korelacji ocen | 1 / (1 + średnia kwadratów różnic ocen) |
| Zakres | -1 - 1 | 0 - 1 |
| Co mierzy | czy oceny rosną i maleją razem | czy oceny są takie same |

Dla tego samego użytkownika metryki dają inne wyniki (zrzuty ekranu poniżej).
MSE wysoko ocenia osoby z bardzo małą liczbą wspólnych filmów.
Pearson potrzebuje co najmniej dwóch wspólnych filmów, lepiej oddaje podobny gust
i nie zależy od tego, czy ktoś ocenia ogólnie surowiej od drugiej osoby.

Źródła: demo z zajęć (`pearson_score`), wykład NAI 03 (metryki odległości),
[Math.NET - Distance Metrics](https://numerics.mathdotnet.com/Distance.html).

## Przykładowe uruchomienie

**1. Paweł Czapiewski, korelacja Pearsona**

![Paweł Czapiewski, Pearson](screenshots/czapiewski_pearson.png)

**2. Paweł Czapiewski, błąd średniokwadratowy (MSE)**

![Paweł Czapiewski, MSE](screenshots/czapiewski_mse.png)

**3. Patryk Szachniewicz, korelacja Pearsona**

![Patryk Szachniewicz, Pearson](screenshots/szachniewicz_pearson.png)
