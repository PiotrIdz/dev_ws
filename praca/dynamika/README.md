# Odpowiedź osi gimbala na zmianę położenia

Z katalogu dev_ws po zbudowaniu pakietów wykonuję kolejno

```bash
bash praca/dynamika/uruchom.sh kolejna_seria
python3 praca/dynamika/analiza.py praca/dynamika/kolejna_seria
```

Dla kolejnej serii wybieram nową nazwę katalogu. Rejestrator uruchamia serwer Gazebo w sesji graficznej z programowym renderowaniem, w lokalnej domenie ROS 118. W czasie pomiaru w tej domenie działa tylko jedna symulacja. Po zakończeniu rejestracji skrypt zatrzymuje uruchomiony serwer. Do ponownego przeliczenia istniejących danych wystarczy drugie polecenie ze wskazaniem katalogu pomiar_02.

Plik stany.csv zawiera czas z nagłówka komunikatu controller_state w nanosekundach, pozycję referencyjną, pozycję odczytaną z symulatora oraz prędkość każdego przegubu. Kolumna pitch dotyczy modułu kamery. Plik polecenia.csv zawiera czas ostatniego stanu dostępnego przed publikacją, nazwę osi, pozycję docelową i numer powtórzenia. Czas ten jest przybliżeniem chwili wysłania polecenia. Nie służy do pomiaru opóźnienia sieci.

Plik miary.csv obejmuje ruchy od zera do dodatniego kąta. Wszystkie powroty są w surowym zapisie. Wykres przedstawia pierwsze powtórzenie każdego warunku. Zielone pasmo odpowiada tolerancji 2% amplitudy. Czasy są liczone od pierwszej zmiany referencji przekraczającej 0,000001 rad. Brak trwałego wejścia w pasmo daje wartość NaN. Ruchy o czasie 1,5 s są zadawane przez kontroler trajektorii. Zmiana pozycji docelowej jest skokowa, a referencja przegubu zmienia się stopniowo.
