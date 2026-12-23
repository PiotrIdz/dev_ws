# Kontrola wyników do rozdziału 9

Analizę wykonałem po zakończeniu rejestracji. Nie zmieniałem pierwotnych kryteriów w rozdziałach 6, 7 i 8. Poniższe obliczenia są dodatkowym sprawdzeniem ich wpływu na interpretację.

## Odtworzenie

Z katalogu głównego repozytorium z zainstalowanymi bibliotekami NumPy i Matplotlib można uruchomić

```bash
python3 praca/dyskusja/kontrola_czasu.py
python3 praca/schematy/rysunki.py
```

Skrypt [kontrola_czasu.py](kontrola_czasu.py) czyta zapisane klatki w formacie CSV skompresowanym gzip, dzienniki decyzji i tabele prób. Najpierw odtwarza czas pierwotny dla każdej z 48 prób i porównuje z opublikowaną wartością. Następnie do każdej składowej odchylenia dodaje 0,5 px i powtarza obliczenie czasu. Dwa limity przerwy to 2/30 s i 100 ms. Promień pasma 4 px i czas potwierdzenia 1,8 s są stałe. Zachowano pierwotny ruch i czas każdej klatki.

- [Różnice w parach](roznice.csv) obejmują 24 porównania serii głównej i 6 weryfikacyjnej. W obrębie serii, bloku, odchylenia ze znakiem i fazy od wyniku przy starszym obrazie odejmuję wynik dla najnowszego obrazu. Kolumny proba_ref i proba_starsza wskazują numery źródłowych prób. Pierwsze cztery różnice dotyczą czasu w sekundach, ostatnia końcowego kąta w mrad. Kolumny os_gz_s i kat_koncowy_mrad korzystają z odczytu Gazebo przeliczonego w analizach źródłowych. Do tabeli 12 wybrałem wartość bezwzględną odchylenia 0,2 rad i minimum wieku 200 ms. Każda seria daje po sześć różnic. W tabeli podaję ich minimum i maksimum.
- [Próg drugiej decyzji](prog.csv) obejmuje wszystkie 48 prób. Skrypt porównuje pierwotną kwalifikację ze stanem zapisanym w dzienniku. Wartość 1 w ostatniej kolumnie oznacza, że po przeliczeniu tej samej klatki odległość znalazła się po drugiej stronie progu. W tej analizie nie zmieniałem sterownika. Jego dwie wersje sprawdziłem później w [osobnym doświadczeniu](../wspolrzedne/README.md). Nie rekonstruuję kolejnych ruchów na podstawie zmienionej decyzji.
- [Źródło schematów](../schematy/rysunki.py) generuje cztery pliki SVG. Rysunki geometrii, pętli i konwencji współrzędnych mają charakter poglądowy. Diagram czasowy czyta rzeczywiste czasy klatek, decyzji, stanu i cykli obsługi z pierwszej próby pierwszego bloku serii głównej. Przerywany prostokąt oznacza założony przedział realizacji rampy. Nie zapisano chwili przyjęcia tego polecenia przez kontroler trajektorii.

## Kontrola na przykładzie

W pierwszym bloku serii głównej dla 0,2 rad i fazy 15 ms próba 4 jest odniesieniem dla próby 1. Pierwotne czasy wynoszą odpowiednio 2,396 i 4,193 s. Ich różnica to 1,797 s. Po przeliczeniu współrzędnych uzyskuję 1,764 s różnicy, a z pomiaru osi 1,794 s. Każdy z tych wyników dotyczy tej samej pary trajektorii.

Surowe pliki i zasady obliczeń opisano w [serii głównej](../faza/README.md) oraz [serii weryfikacyjnej](../weryfikacja/README.md). Pełne klatki RGB nie były zapisywane podczas ruchu. Powtórzenie analizy rozpoczyna się od zarejestrowanych współrzędnych środka.
