# Plan ukończenia pracy do 31 grudnia 2026 r.

Celem jest pełna wersja tekstu do przeczytania i poprawienia. Zakładam około 40 godzin pracy. Dni 24–26 grudnia przeznaczam na krótkie zadania redakcyjne.

| Dzień | Godziny | Wynik dnia |
|---|---:|---|
| 22 XII | 3 | Pilotaż detekcji na zapisanym obrazie, wykres i pierwsza część tekstu |
| 23 XII | 6 | Odpowiedź obu osi zmierzona 22 XII. Pozostaje rejestracja czasu klatki i decyzji w pętli wizyjnej |
| 24 XII | 2 | Opis modelu kamery i definicje miar |
| 25 XII | 1 | Sprawdzenie odwołań do literatury i notatek |
| 26 XII | 3 | Opis stanowiska, schemat przepływu danych i rozdział o metodzie pomiaru |
| 27 XII | 6 | Weryfikacja czasu pomiaru, próba odniesienia i zamknięcie listy warunków |
| 28 XII | 6 | Seria główna, kontrola danych i wykresy |
| 29 XII | 5 | Wyniki, interpretacja i ograniczenia |
| 30 XII | 5 | Pełny tekst, wnioski, streszczenia, bibliografia |
| 31 XII | 3 | Odtworzenie wykresów, sprawdzenie liczb, podpisów i spójności tekstu |

## Zakres zamknięty na grudzień

Badam czas centrowania i końcowy błąd kątowy dla nieruchomego znacznika. Porównuję dwa początkowe odchylenia osi kamery i trzy poziomy opóźnienia dobrane po sprawdzeniu rzeczywistego wieku pomiaru. Zaczynam od trzech powtórzeń każdego warunku i sprawdzam powtarzalność. Oddzielnie zapisuję odpowiedź na bezpośrednią komendę położenia. Pilotaż szumu wykorzystuję do uzasadnienia wyboru zakresu. Odkładam ruchome obiekty, dodatkowe napędy, rozbudowę fizyki i badania sprzętowe.

Jeśli 27 grudnia nie uda się wiarygodnie zmienić wieku klatki w chwili decyzji, ograniczam badanie do wpływu początkowego odchylenia i fazy rozpoczęcia próby względem okresu korekty. Wtedy odpowiednio zmieniam pytanie badawcze przed serią.

## Warunki ukończenia

- [x] Zachowana klatka, skrypt, wyniki i wykres pilotażu.
- [ ] Dla każdej próby znam konfigurację i czas rozpoczęcia. Potrafię odtworzyć wykres z surowych danych.
- [ ] Rozdzielam błąd detekcji w pikselach, błąd kątowy osi kamery i błąd położenia przegubów.
- [ ] Raportuję nieudane próby i kryterium zakończenia. Nie traktuję kolejnych klatek jednej próby jako niezależnych powtórzeń.
- [ ] Mam kompletny tekst, źródła, podpisane rysunki, tabele, streszczenia i wnioski ograniczone do badanego modelu.

### Układ pracy

1. Wprowadzenie, cel i pytanie badawcze.
2. Sterowanie wizyjne, model kamery i dotychczasowe badania.
3. Stanowisko w ROS 2 i Gazebo oraz własna implementacja.
4. Metodyka, weryfikacja pomiarów i pilotaż.
5. Wyniki, interpretacja i ograniczenia modelu.
6. Wnioski i dalsze badania.

Każdy wykorzystany wzór, rysunek i cudzy pomysł opisuję ze wskazaniem źródła. Przy publikacjach zapisuję od razu autora, tytuł, rok, stronę i informację, do czego odnoszę się w pracy. Własne wyniki wiążę z identyfikatorem serii i plikiem z danymi.

