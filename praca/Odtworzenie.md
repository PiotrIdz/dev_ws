# Dane do pracy o centrowaniu nieruchomego znacznika

Dane, programy i model pochodzą z rewizji 19431b1b73afa7f795916062ec45b65de7f11e48 projektu PiotrIdz/dev_ws. Dołączono aktualny opis kolumn czasu w praca/wspolrzedne/README.md. Katalog służy do odtworzenia obliczeń z zapisanych danych. Nie jest pełną kopią środowiska ROS.

Najprościej zacząć od tabeli 14. W praca/dyskusja/roznice.csv należy wybrać wiersze glowna, kolumnę obraz_s i pogrupować wartości według rad, faza_ms i wiek_ms. Kolumny proba_ref i proba_starsza wskazują numery prób w danym bloku. Dla tabeli 15 w praca/wspolrzedne/seria_01/pary.csv należy wybrać wiersze B-A_0 oraz B-A_200. Kolumnę gz_wejscie_s trzeba pomnożyć przez 1000, aby otrzymać milisekundy.

## Ponowne obliczenia

Polecenia poniżej można wykonać w Bash w rozpakowanej kopii archiwum, w katalogu z tą instrukcją. Testy i obliczenia sprawdzono w Ubuntu z ROS 2 Jazzy, Pythonem 3, OpenCV, NumPy i Matplotlib. Skrypty odtwarzają tabele i wykresy w ich pierwotnych lokalizacjach, nadpisując pliki wynikowe w kopii. Nie uruchamiają symulatora. Dla prób ruchowych zapisano współrzędne wykrytego znacznika, bez pełnego strumienia obrazów RGB.

```bash
source /opt/ros/jazzy/setup.bash
for module in opoznienia faza weryfikacja wspolrzedne; do python3 -m unittest discover -s praca/$module; done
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
python3 praca/schematy/rysunki.py
```
