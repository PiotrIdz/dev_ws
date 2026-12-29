# Jak sprawdzić wyniki pracy o centrowaniu nieruchomego znacznika

Wydanie z 29 grudnia 2026 r. z porównaniem okresów decyzji. W archiwum rozpakuj katalog `Dane_do_recenzji` i otwórz w nim terminal. W repozytorium polecenia wykonuj w katalogu głównym projektu. Plik PDF znajduje się w `output/pdf/Praca_robocza.pdf`, tekst i notatki w `praca`. Instrukcja dotyczy przeliczania zapisanych pomiarów. Żadne z tych poleceń nie uruchamia Gazebo ani kamery.

## Jedna para pomiarów

Do tego kroku wystarcza Python 3 z biblioteką standardową.

```bash
python3 praca/dyskusja/przyklad.py
```

Porównaj wynik z tabelą 7 w podrozdziale 7.3. Najpierw program wypisze próbę 4, później próbę 1 z pierwszego bloku. Ostatnie trzy różnice powinny wynieść kolejno 1797 ms z obrazów, 1794 ms z osi przy 4 px i −1 ms z osi przy 7 px. Ostatnia wartość jest mniejsza co do modułu od odstępu próbek osi. Zmiana tolerancji dotyczy oceny tych samych ruchów. Rachunki są objaśnione na początku pliku `praca/Nauka.md`.

## Gdzie sprawdzić inne liczby

| Fragment pracy | Plik lub katalog | Co odczytać |
|---|---|---|
| Podrozdział 4.4 | `praca/jedna_os/kontrola.csv` | Wynik modelu przegubu dla pomiarów 02 i 04. Iloraz uchybu i prędkości ma jednostkę czasu. |
| Tabela 7 | `praca/faza/seria_01` | W pliku `decyzje_1.csv` od `ns` odejmij `obraz_ns`. Podziel przez milion, aby przeliczyć nanosekundy na milisekundy. Zapis detekcji jest w `obrazy_1.csv.gz`, zapis osi w `poza_1.csv.gz`. |
| Rysunek 11 | `praca/dyskusja/wejscia.csv` | Kolumny `pierwszy_ms` i `ostatni_ms`. Dla przykładu z podrozdziału 9.1 wybierz serię glowna, blok 2, próbę 3. Kąt wynosił 4,127 mrad. Na tym samym zdjęciu w `prog.csv` odchylenie przed przeliczeniem wynosiło 3,81 px. |
| Tabela 15 | `praca/dyskusja/sprawdzenie_oceny.py` | Dla każdej tolerancji weź zakres pierwszych liczb w wypisanych trójkach. Zachowaj podział na serie i odchylenia. Pusta lista oznacza brak pełnych par z potwierdzeniem. |
| Tabela 17 | `praca/dyskusja/roznice.csv` | Wybierz serię glowna. Pogrupuj `obraz_s` według `rad`, `faza_ms` i `wiek_ms`. Numery prób w tym samym bloku to `proba_ref` oraz `proba_starsza`. |
| Tabela 18 | `praca/wspolrzedne/seria_01/pary.csv` | Wybierz `B-A_0` i `B-A_200`. Pomnóż `gz_wejscie_s` przez 1000, aby otrzymać milisekundy. |
| Rysunek 15 i podrozdział 8.7 | `praca/okres/seria_01/pary.csv` | Od `czas_starsza_ms` odejmij `czas_ref_ms` i podziel przez 1000. Porównaj z okresem w sekundach. |
| Rysunek 16 i załącznik C | `praca/jedna_os/obraz` | Rysunek pochodzi z pierwszego podejścia w bloku 1. W `luki.csv` rozróżnij czas zdjęcia i czas odbioru. W `kontrola_rgb.csv` jest liczba sprawdzonych klatek dla każdego z 26 zapisów. |

W pięciu seriach centrowania zachowano współrzędne wykrytego znacznika. Pełne obrazy RGB w czterosekundowym oknie pochodzą z osobnej serii jednoosiowej. Ujęcia z `praca/stanowisko` do rys. 2 wykonano osobno i nie odtwarza się ich podczas analizy. Wszystkie pięć serii centrowania, zapisy dynamiki i pomiar jednoosiowy są dostępne w rewizji `2fe2e575ff76d5e5a1b08b8ba93beed74e4a3489` projektu PiotrIdz/dev_ws.

## Kontrola kopii przed obliczeniami

W katalogu z rozpakowanym plikiem SHA256SUMS wykonaj `sha256sum --quiet -c SHA256SUMS`. Brak komunikatów i kod wyjścia 0 oznaczają zgodność z dołączonym spisem. Plik `WERSJA.txt` podaje identyfikator drzewa Git. W repozytorium można go porównać z wynikiem `git rev-parse HEAD^{tree}`.

## Ponowne obliczenia

Polecenia poniżej można wykonać w Bash w rozpakowanej kopii archiwum, w katalogu z tą instrukcją. Testy i obliczenia sprawdzono w Ubuntu z ROS 2 Jazzy, Pythonem 3.12, OpenCV 4.6.0, NumPy 1.26.4 i Matplotlib 3.6.3. Skrypty odtwarzają tabele i wykresy w ich pierwotnych lokalizacjach, nadpisując pliki wynikowe w kopii. Nie uruchamiają symulatora. Dla prób centrowania zapisano współrzędne wykrytego znacznika. Dla nowej serii jednoosiowej zachowano dodatkowo obrazy RGB w czterosekundowym oknie.

```bash
set -e
source /opt/ros/jazzy/setup.bash
for module in opoznienia faza weryfikacja wspolrzedne dyskusja usb okres; do python3 -m unittest discover -s praca/$module; done
python3 praca/pilotaz/pomiar.py
for i in 02 04 05 06; do python3 praca/dynamika/analiza.py praca/dynamika/pomiar_$i; done
python3 praca/dynamika/porownanie.py
python3 praca/dynamika/obciazenie.py
python3 praca/opoznienia/analiza.py praca/opoznienia/seria_01
python3 praca/opoznienia/podsumowanie.py praca/opoznienia/seria_01
for sc in ocena kontrola wykres; do python3 praca/faza/$sc.py praca/faza/seria_01; done
python3 praca/faza/przypadek.py
python3 praca/teoria/geometria.py
python3 praca/weryfikacja/analiza_serii.py praca/weryfikacja/seria_02
python3 praca/weryfikacja/wykres.py praca/weryfikacja/seria_02
python3 praca/dyskusja/kontrola_czasu.py
python3 praca/wspolrzedne/porownanie.py praca/wspolrzedne/seria_01
python3 praca/wspolrzedne/wykres.py praca/wspolrzedne/seria_01
python3 praca/dyskusja/wejscia.py
python3 praca/dyskusja/sprawdzenie_oceny.py
python3 praca/schematy/rysunki.py
python3 praca/okres/ocena_okres.py
python3 praca/okres/wykres_okres.py
python3 -m unittest discover -s praca/jedna_os
python3 -m unittest discover -s praca/jedna_os/obraz
python3 praca/jedna_os/kontrola.py
python3 praca/jedna_os/obraz/podsumowanie.py
python3 praca/jedna_os/obraz/sprawdz.py
python3 praca/jedna_os/obraz/wykres.py
```

Ostatnia kontrola detekcji powinna wypisać `Razem 3100`. Może potrwać dłużej ze względu na rozpakowywanie obrazów RGB. W przypadku ponownej weryfikacji sum po obliczeniach różne wersje bibliotek rysujących mogą zmienić pliki wykresów. Należy wówczas porównać wartości z tabel i wersje bibliotek. Próby USB w zestawie testów korzystają z danych testowych i nie potwierdzają działania stanowiska fizycznego.

## Przygotowanie nowego archiwum z Git

Tylko w repozytorium wykonaj `python3 praca/archiwum.py ../Dane_do_recenzji.zip` z nową, wolną nazwą pliku. Domyślnie program czyta zatwierdzoną wersję HEAD. Aby wybrać konkretną rewizję, dodaj `--wersja` i jej identyfikator. Skrypt nie uwzględnia lokalnych zmian ani plików spoza wybranych ścieżek w Git. Archiwum zawiera materiały do przeliczenia wyników. Do uruchomienia symulacji potrzebne są osobne zależności środowiska ROS i Gazebo.
