# Czy dodatkowy czas centrowania zawsze odpowiada jednemu okresowi decyzji?

[Plan sprzed pomiarów](Protokol.md) · [Próby](seria_01/proby.csv) · [Dziewięć par](seria_01/pary.csv) · [Podsumowanie](seria_01/zestawienie.csv) · [Wykres](seria_01/okresy.png)

## Co należy porównać

W każdym bloku dla danego okresu są dwa nowe ruchy. Z wyniku przy wyborze zdjęcia mającego co najmniej 200 ms odejmujemy wynik dla najnowszego dostępnego zdjęcia. Jeżeli różnica jest dodatnia, przy starszym zdjęciu centrowanie trwało dłużej. Nie porównujemy całych grup z poprzednią serią. Powtórzenie przy 1,8 s ma własną próbę odniesienia w każdym z trzech uruchomień.

Wykres pokazuje po lewej oba czasy w każdej parze. Po prawej są różnice i przerywana linia odniesienia. Gdyby dodatkowy czas zawsze wynosił jeden okres decyzji, wszystkie punkty po prawej wypadłyby na tej linii. Zwróć uwagę, że wraz ze zmianą okresu może się zmienić również czas dla najnowszego obrazu.

## Wynik

| Okres | Blok 1 | Blok 2 | Blok 3 | Mediana różnicy z osi | Mediana zmiany błędu końcowego |
|---|---:|---:|---:|---:|---:|
| 1,7 s | 756 ms | 2385 ms | 2340 ms | 2340 ms | +0,822 mrad |
| 1,8 s | 2160 ms | 1800 ms | 1796 ms | 1800 ms | −0,077 mrad |
| 1,9 s | 180 ms | 69 ms | 125 ms | 125 ms | +0,863 mrad |

![Czasy i różnice w parach](seria_01/okresy.png)

Przy 1,7 s wszystkie trzy próby ze starszym obrazem wymagały trzech poleceń, zgodnie z przewidywaniem. Mniejsza różnica w pierwszym bloku wynika głównie z późnego wejścia w próbie odniesienia. Nawet przy wyborze najnowszego zdjęcia program odłożył tam korektę. Przy 1,8 s w dwóch blokach nastąpiło przewidywane odroczenie przy starszym obrazie. W pierwszym bloku potrzebne było trzecie polecenie. Przy 1,9 s wszystkie trzy pary spełniły oba przewidywania. Drugie polecenie nastąpiło bez odroczenia i różnica czasu była mniejsza niż przy 1,8 s w tym samym bloku. Końcowy błąd w każdej z tych par był jednak większy przy starszej klatce.

Sprawdzono 126 decyzji i 6487 wyników detekcji w oknach 12 s. W 18 próbach odtworzono ciągły zapis osi co 5 ms, a czas potwierdzonego wejścia pokrywał się z ostatnim wejściem. Siódma decyzja we wszystkich przypadkach pozostawiała położenie bez zmian. Największe odchylenie terminu wynosiło 10 ms. Zmierzona faza wynosiła od 14 do 21 ms. Podczas zamykania każdego serwera po zapisie Gazebo zakończyło się kodem 139, a proces obsługi przegubów kodem 1. Błędy zamykania pozostają do wyjaśnienia. Do analizy wykorzystano wszystkie trzy bloki.

## Jak odtworzyć obliczenia

W katalogu głównym repozytorium lub rozpakowanej kopii danych wystarczy Python 3 z NumPy i Matplotlib. Skrypty odtwarzają trzy tabele i wykres. Korzystają również z funkcji w katalogach faza, opoznienia i dyskusja. Testy obejmują między innymi brak potwierdzenia, znak różnicy i niejednoznaczną ocenę z sąsiednich klatek.

```bash
python3 -m unittest discover -s praca/okres
python3 praca/okres/ocena_okres.py
python3 praca/okres/wykres_okres.py
```

W plikach decyzje_N.csv zmienna okres_ms określa planowany odstęp. Zmierzony odstęp to różnica kolejnych wartości ns w obrębie próby podzielona przez milion. Znacznik obraz_ns oznacza czas wykonania zdjęcia. Kolumny du i dv są składowymi odchylenia w pikselach w wersji A. Pliki obrazy i stany zawierają odpowiednio detekcje oraz położenia przegubów, plik poza zawiera położenie i kierunek kamery co 5 ms, a timer czasy kontroli żądań ruchu. Znaczniki czasu pochodzą z zegara symulacji. Nie przechowywano pełnej sekwencji RGB.

W tabeli proby.csv kolumny pierwszy_ms, os_ms i ostatni_ms oznaczają pierwsze wejście osi, początek pierwszego pobytu trwającego co najmniej 1800 ms oraz ostatnie wejście bez wyjścia przed końcem obserwacji. Granica to arctan(4/1108,7654) rad. Kolumna obraz_ms korzysta z detekcji na kolejnych zdjęciach. Kolumna os2_mrad podaje kąt w ostatniej próbce nie późniejszej niż druga decyzja. W kolumnie odroczenie wartość 1 oznacza odroczenie, 0 jego brak, −1 brak rozstrzygnięcia. Wartość nan oznacza brak wyniku. Kolumny poza_faza i poza_terminem oznaczają odchylenie powyżej 10 ms odpowiednio od fazy 15 ms i od dowolnego z siedmiu terminów. Odchylka_max_ms dotyczy całej próby.

## Powtórzenie samej symulacji

W zbudowanym środowisku jak dla [serii głównej](../faza/README.md), z wolnymi domenami ROS 95 do 97, uruchom w katalogu dev_ws. Użyj nowej nazwy katalogu. Zmienna MGR_PERIOD włącza ten tryb wyłącznie w rejestratorze. W zwykłym uruchomieniu programu nie zmienia się częstotliwość sterowania.

```bash
MGR_PERIOD=1 bash praca/opoznienia/uruchom.sh seria_02
python3 praca/okres/ocena_okres.py praca/okres/seria_02
python3 praca/okres/wykres_okres.py praca/okres/seria_02
```

Powtórne uruchomienie może zmienić dostępność obrazów i uzyskane czasy. Liczba prób wynosi trzy na warunek. Wybór okresów i kierunku startu był celowy. Wyniki nie wyznaczają najlepszego okresu pracy urządzenia.
