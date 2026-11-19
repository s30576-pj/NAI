"""System rekomendacji filmów i seriali.

Problem: na podstawie ankiety, w której kilkanaście osób oceniło obejrzane filmy
i seriale w skali 1-10, program proponuje wybranemu użytkownikowi 5 tytułów,
których nie oglądał, a które powinny mu się spodobać (rekomendacje), oraz
5 tytułów, których lepiej, żeby nie oglądał (antyrekomendacje).
Wykorzystuje filtrowanie kolaboratywne: szuka użytkowników o podobnym guście
(korelacja Pearsona albo błąd średniokwadratowy MSE) i przewiduje ocenę filmu jako
średnią ich ocen ważoną podobieństwem.

Autorzy: Natan Brzozowski, Patryk Szachniewicz

Przygotowanie środowiska:
    1. Zainstaluj Python 3.8 lub nowszy: https://www.python.org/downloads/
    2. Program nie wymaga dodatkowych bibliotek.
    3. Pobierz repozytorium: git clone https://github.com/s30576-pj/NAI.git
    4. Przejdź do katalogu: cd NAI/system-rekomendacji
    5. Uruchom: python system_rekomendacji.py   (Linux/macOS: python3 system_rekomendacji.py)
    6. Wpisz numer użytkownika z listy, a potem numer metryki
       (1 = korelacja Pearsona, 2 = MSE). Program wypisuje rekomendacje
       i antyrekomendacje, po czym kończy działanie (wcześniej można przerwać skrótem Ctrl+C).

Referencje:
    - demo z zajęć (pearson_score)
    - wykład NAI 03, metryki odległości (MSE, Pearson)
    - https://numerics.mathdotnet.com/Distance.html
"""

import csv
import math

DATA_PATH = "data.csv"

# Ten sam film wpisany na różne sposoby (literówki, wielkość liter, tytuł
# angielski zamiast polskiego). Klucz: tytuł małymi literami, wartość: nazwa,
# pod którą film występuje w programie.
ALIASES = {
    # wielkość liter
    "50 twarzy greya": "50 twarzy Greya",
    "dzień świra": "Dzień świra",
    "ghost in the shell": "Ghost in the Shell",
    "kompania braci": "Kompania braci",
    "other mommy": "Other Mommy",
    "peaky blinders": "Peaky Blinders",
    "podziemny krąg": "Podziemny krąg",
    "pulp fiction": "Pulp Fiction",
    "resident evil": "Resident Evil",
    "ród smoka": "Ród smoka",
    "skazani na shawshank": "Skazani na Shawshank",
    "zielona mila": "Zielona mila",
    # literówki i skróty
    "assasins creed": "Assassin's Creed",
    "diuna 2": "Diuna: Część druga",
    "diuna część druga": "Diuna: Część druga",
    "dwunastu gniewnych": "Dwunastu gniewnych ludzi",
    "everything, evryehere, all at once": "Wszystko wszędzie naraz",
    "f1": "F1: Film",
    "forest gump": "Forrest Gump",
    "grand budapest": "Grand Budapest Hotel",
    "hail mary": "Projekt Hail Mary",
    "interstelar": "Interstellar",
    "jeżdziec bez głowy": "Jeździec bez głowy",
    "johny wick": "John Wick",
    "kampania braci": "Kompania braci",
    "list do m.": "Listy do M.",
    "list do m. 2": "Listy do M. 2",
    "niebieskoki samuraj": "Niebieskooki samuraj",
    "rycerz 7 królestw": "Rycerz Siedmiu Królestw",
    "rycerz siedmiu królestw": "Rycerz Siedmiu Królestw",
    "shang-chi i legenda dziesięciu pierścieni”": "Shang-Chi i legenda dziesięciu pierścieni",
    "snieżka": "Śnieżka",
    "warcraft": "Warcraft: Początek",
    "władca pierścieni powrót króla": "Władca Pierścieni: Powrót króla",
    "władca pierścieni: powrót króla": "Władca Pierścieni: Powrót króla",
    # tytuły angielskie -> polskie
    "a minecraft movie": "Minecraft: Film",
    "better call saul": "Zadzwoń do Saula",
    "fight club": "Podziemny krąg",
    "her": "Ona",
    "home alone": "Kevin sam w domu",
    "hunt for the red october": "Polowanie na Czerwony Październik",
    "idiocracy": "Idiokracja",
    "inception": "Incepcja",
    "la casa de papel": "Dom z papieru",
    "lotr: return of the king": "Władca Pierścieni: Powrót króla",
    "martian": "Marsjanin",
    "project hail mary": "Projekt Hail Mary",
    "rick & morty": "Rick i Morty",
    "rick and morty": "Rick i Morty",
    "south park": "Miasteczko South Park",
    "spider-man: brand new day": "Spider-Man: Całkiem nowy dzień",
    "star wars zemsta sithów": "Gwiezdne wojny: Zemsta Sithów",
    "star wars: return of the sith": "Gwiezdne wojny: Zemsta Sithów",
    "the odyssey": "Odyseja",
}


def normalize_title(title):
    """Ujednolica tytuł filmu, żeby ten sam film miał zawsze tę samą nazwę.

    Usuwa spacje z początku i końca, a jeśli tytuł jest w słowniku ALIASES,
    zamienia go na nazwę z tego słownika.

    Parameters:
    title (str): tytuł wpisany w ankiecie

    Returns:
    str: ujednolicony tytuł
    """
    title = title.strip()
    return ALIASES.get(title.lower(), title)


def load_ratings(path):
    """Wczytuje oceny filmów z pliku CSV wyeksportowanego z arkusza ankiety.

    Uwzględnia tylko wiersze w układzie: pusta kolumna, imię i nazwisko,
    a dalej pary tytuł, ocena (1-10). Pozostałe wiersze (opis zadania,
    nagłówki) są pomijane, tak samo jak puste komórki na końcu wiersza.
    Tytuły są ujednolicane funkcją normalize_title. Jeśli ktoś ocenił ten sam
    film dwa razy, liczy się ostatnia ocena.

    Parameters:
    path (str): ścieżka do pliku CSV

    Returns:
    dict: {użytkownik: {tytuł: ocena}}
    """
    ratings = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.reader(f):
            if not row[0] and row[1] and row[2]:
                user_ratings = {}
                for title, score in zip(row[2::2], row[3::2]):
                    if title and score:
                        user_ratings[normalize_title(title)] = int(score)
                ratings[row[1]] = user_ratings
    return ratings


def mse_score(dataset, user1, user2):
    """Podobieństwo dwóch użytkowników na podstawie błędu średniokwadratowego (MSE).

    MSE to średnia kwadratów różnic ocen filmów, które obejrzeli obaj
    użytkownicy. Zamienia go na podobieństwo: 1 / (1 + MSE). Dzięki średniej
    (a nie sumie, jak w odległości euklidesowej) osoby z dużą liczbą wspólnych
    filmów nie są karane za to, że różnic jest więcej.

    Parameters:
    dataset (dict): oceny wszystkich użytkowników {użytkownik: {tytuł: ocena}}
    user1 (str): pierwszy użytkownik
    user2 (str): drugi użytkownik

    Returns:
    float: od 0 (brak podobieństwa albo brak wspólnych filmów) do 1 (identyczne oceny)
    """
    common_movies = [movie for movie in dataset[user1] if movie in dataset[user2]]
    if len(common_movies) == 0:
        return 0

    squared_diff = [(dataset[user1][movie] - dataset[user2][movie]) ** 2 for movie in common_movies]
    mse = sum(squared_diff) / len(common_movies)
    return 1 / (1 + mse)


def pearson_score(dataset, user1, user2):
    """Podobieństwo dwóch użytkowników na podstawie korelacji Pearsona.

    Sprawdza, czy oceny wspólnych filmów rosną i maleją razem. W odróżnieniu od
    MSE nie zależy od tego, czy ktoś ocenia ogólnie wyżej albo niżej od drugiej osoby.

    Parameters:
    dataset (dict): oceny wszystkich użytkowników {użytkownik: {tytuł: ocena}}
    user1 (str): pierwszy użytkownik
    user2 (str): drugi użytkownik

    Returns:
    float: od -1 (przeciwny gust) przez 0 (brak zależności) do 1 (ten sam gust)
    """
    common_movies = [movie for movie in dataset[user1] if movie in dataset[user2]]
    num_ratings = len(common_movies)
    if num_ratings == 0:
        return 0

    user1_sum = sum(dataset[user1][movie] for movie in common_movies)
    user2_sum = sum(dataset[user2][movie] for movie in common_movies)

    user1_squared_sum = sum(dataset[user1][movie] ** 2 for movie in common_movies)
    user2_squared_sum = sum(dataset[user2][movie] ** 2 for movie in common_movies)

    sum_of_products = sum(dataset[user1][movie] * dataset[user2][movie] for movie in common_movies)

    Sxy = sum_of_products - (user1_sum * user2_sum / num_ratings)
    Sxx = user1_squared_sum - user1_sum ** 2 / num_ratings
    Syy = user2_squared_sum - user2_sum ** 2 / num_ratings

    if Sxx * Syy == 0:
        return 0

    return Sxy / math.sqrt(Sxx * Syy)


def similar_users(dataset, user, score_function):
    """Liczy podobieństwo wybranego użytkownika do wszystkich pozostałych.

    Parameters:
    dataset (dict): oceny wszystkich użytkowników {użytkownik: {tytuł: ocena}}
    user (str): użytkownik, dla którego szukamy podobnych
    score_function (function): mse_score albo pearson_score

    Returns:
    list: pary (użytkownik, podobieństwo) od najbardziej podobnego
    """
    scores = [(other, score_function(dataset, user, other)) for other in dataset if other != user]
    return sorted(scores, key=lambda pair: pair[1], reverse=True)


def predict_ratings(dataset, user, score_function):
    """Przewiduje oceny filmów, których użytkownik jeszcze nie oglądał.

    Przewidywana ocena filmu to średnia ocen innych użytkowników ważona ich
    podobieństwem do wybranego użytkownika. Użytkownicy z podobieństwem 0
    albo ujemnym są pomijani.

    Parameters:
    dataset (dict): oceny wszystkich użytkowników {użytkownik: {tytuł: ocena}}
    user (str): użytkownik, dla którego liczymy rekomendacje
    score_function (function): mse_score albo pearson_score

    Returns:
    list: trójki (tytuł, przewidywana ocena, liczba podobnych osób, które ten
    film oceniły). Im więcej osób, tym pewniejsza przewidywana ocena.
    """
    weighted_sums = {}    # suma (ocena * podobieństwo) dla każdego filmu
    similarity_sums = {}  # suma podobieństw użytkowników, którzy ocenili film
    rated_by = {}         # ilu podobnych użytkowników oceniło film

    for other, similarity in similar_users(dataset, user, score_function):
        if similarity <= 0:
            continue
        for movie, rating in dataset[other].items():
            if movie in dataset[user]:
                continue
            weighted_sums[movie] = weighted_sums.get(movie, 0) + rating * similarity
            similarity_sums[movie] = similarity_sums.get(movie, 0) + similarity
            rated_by[movie] = rated_by.get(movie, 0) + 1

    return [(movie, weighted_sums[movie] / similarity_sums[movie], rated_by[movie])
            for movie in weighted_sums]


def ask_number(prompt, low, high):
    """Pyta o liczbę z zakresu, aż użytkownik poda poprawną.

    Parameters:
    prompt (str): treść pytania
    low (int): najmniejsza dozwolona liczba
    high (int): największa dozwolona liczba

    Returns:
    int: liczba wybrana przez użytkownika
    """
    while True:
        answer = input(f"{prompt} ({low}-{high}): ").strip()
        if answer.isdecimal() and low <= int(answer) <= high:
            return int(answer)
        print(f"Wpisz liczbę od {low} do {high}.")


def print_movies(movies):
    """Wypisuje ponumerowaną listę tytułów filmów.

    Parameters:
    movies (list): trójki (tytuł, przewidywana ocena, liczba osób, które go oceniły)
    """
    for number, (movie, _, _) in enumerate(movies, start=1):
        print(f"  {number}. {movie}")


def main():
    """Pyta o użytkownika i metrykę, liczy rekomendacje i wypisuje wynik."""
    dataset = load_ratings(DATA_PATH)
    users = list(dataset)

    print("Użytkownicy z ankiety:")
    for number, user in enumerate(users, start=1):
        print(f"  {number}. {user} (ocenione tytuły: {len(dataset[user])})")
    user = users[ask_number("Dla kogo rekomendacje?", 1, len(users)) - 1]

    print("\nMetryki podobieństwa:")
    print("  1. korelacja Pearsona")
    print("  2. błąd średniokwadratowy (MSE)")
    if ask_number("Która metryka?", 1, 2) == 1:
        metric_name = "korelacja Pearsona"
        score_function = pearson_score
    else:
        metric_name = "błąd średniokwadratowy (MSE)"
        score_function = mse_score

    print(f"\nUżytkownik: {user}, metryka: {metric_name}")

    print("\nNajbardziej podobni użytkownicy:")
    for other, similarity in similar_users(dataset, user, score_function)[:3]:
        print(f"  {other} ({similarity:.2f})")

    predictions = predict_ratings(dataset, user, score_function)

    # Przy równej przewidywanej ocenie wyżej jest film oceniony przez więcej
    # podobnych użytkowników
    best = sorted(predictions, key=lambda m: (m[1], m[2]), reverse=True)
    worst = sorted(predictions, key=lambda m: (m[1], -m[2]))

    print("\nRekomendacje - warto obejrzeć:")
    print_movies(best[:5])

    print("\nAntyrekomendacje - lepiej nie oglądać:")
    print_movies(worst[:5])


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nKoniec programu.")
