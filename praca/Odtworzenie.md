# Dane do pracy o centrowaniu nieruchomego znacznika

Pierwotne dane pomiarowe, programy rejestrujące i model pochodzą z rewizji 19431b1b73afa7f795916062ec45b65de7f11e48 projektu PiotrIdz/dev_ws. Później dołączono aktualny opis kolumn czasu, opis prób pomocniczych oraz skrypt praca/dyskusja/wejscia.py z testami i wynikami. Katalog służy do odtworzenia obliczeń z zapisanych danych. Nie jest pełną kopią środowiska ROS.

Do wersji z 28 grudnia dołączono też wyniki i kod z katalogu praca/jedna_os. Model z podrozdziału 4.4 sprawdzono na danych archiwalnych z pomiarów 02 i 04. Oddzielny pomiar do podrozdziału 9.6 zarejestrowano po zamknięciu serii centrowania. W praca/jedna_os/obraz znajdują się instrukcja, dane, opis przerw w odbiorze i skrypty odtwarzające wyniki. Rysunek 14 pochodzi z pierwszego podejścia w bloku 1. Skrypty sprawdzające bezstratnie skompresowane obrazy potrzebują czasu na rozpakowanie i powtórzenie detekcji.

Najprościej zacząć od tabeli 12. W praca/dyskusja/roznice.csv należy wybrać wiersze glowna, kolumnę obraz_s i pogrupować wartości według rad, faza_ms i wiek_ms. Kolumny proba_ref i proba_starsza wskazują numery prób w danym bloku. Dla tabeli 13 w praca/wspolrzedne/seria_01/pary.csv należy wybrać wiersze B-A_0 oraz B-A_200. Kolumnę gz_wejscie_s trzeba pomnożyć przez 1000, aby otrzymać milisekundy.

Na rysunku 10 porównano pierwsze i ostatnie wejście w pasmo kątowe. W praca/dyskusja/wejscia.csv odpowiadają im kolumny pierwszy_ms i ostatni_ms. Dla przykładu z podrozdziału 9.1 należy odszukać serię glowna, blok 2, próbę 3. W pliku wejscia.csv kąt wynosi 4,127 mrad, a w pliku prog.csv odległość przed przeliczeniem wynosi 3,81 px.

Ujęcia do rysunku 2 są w katalogu praca/stanowisko. Przygotowano je osobno do opisu stanowiska. Nie pochodzą z serii pomiarowych i nie są odtwarzane podczas przeliczania danych.

## Ponowne obliczenia

Polecenia poniżej można wykonać w Bash w rozpakowanej kopii archiwum, w katalogu z tą instrukcją. Testy i obliczenia sprawdzono w Ubuntu z ROS 2 Jazzy, Pythonem 3, OpenCV, NumPy i Matplotlib. Skrypty odtwarzają tabele i wykresy w ich pierwotnych lokalizacjach, nadpisując pliki wynikowe w kopii. Nie uruchamiają symulatora. Dla prób centrowania zapisano współrzędne wykrytego znacznika. Dla nowej serii jednoosiowej zachowano dodatkowo obrazy RGB w czterosekundowym oknie.

```bash
source /opt/ros/jazzy/setup.bash
for module in opoznienia faza weryfikacja wspolrzedne dyskusja; do python3 -m unittest discover -s praca/$module; done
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
python3 praca/schematy/rysunki.py
python3 -m unittest discover -s praca/jedna_os
python3 -m unittest discover -s praca/jedna_os/obraz
python3 praca/jedna_os/kontrola.py
python3 praca/jedna_os/obraz/podsumowanie.py
python3 praca/jedna_os/obraz/sprawdz.py
python3 praca/jedna_os/obraz/wykres.py
```
