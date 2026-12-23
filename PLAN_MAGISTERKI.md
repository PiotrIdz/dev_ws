# Plan badań do pracy magisterskiej

[Seria główna i odtworzenie](praca/faza/README.md) · [Protokół serii](praca/faza/Protokol.md) · [Wyniki 36 prób](praca/faza/seria_01/proby.csv)

Por. [pilotaż i instrukcja odtworzenia](praca/opoznienia/README.md), [materiały do nauki](praca/Nauka.md), [bibliografia](praca/Literatura.md).

## Badania zamknięte

Dane, programy i protokoły odpowiadają [wersji 19431b1](https://github.com/PiotrIdz/dev_ws/tree/19431b1b73afa7f795916062ec45b65de7f11e48). Dalsze prace obejmują konsultację tytułu, kontrolę tekstu i przygotowanie dokumentów. [PDF do konsultacji](output/pdf/Praca_robocza.pdf) zawiera roboczą stronę tytułową. [Lista spraw przed złożeniem](praca/Do_zlozenia.md) rozdziela uwagi redakcyjne od formalności. Poniżej zachowuję także pierwotny plan badań.

[Tekst pracy](praca/Praca.md) zawiera dziesięć rozdziałów, w tym dyskusję i wnioski. [Ocena krytyczna](praca/Recenzja.md) obejmuje wszystkie rozdziały i wskazuje ograniczenia badań. [Weryfikacja](praca/weryfikacja/README.md) obejmuje 12 prób, a [kontrola dodatkowa](praca/dyskusja/README.md) dotyczy ponownej oceny 48 zapisanych przebiegów. W [porównaniu dwóch wersji sterownika](praca/wspolrzedne/README.md) wykonałem 12 kolejnych prób w zamkniętej pętli. Wyniki opisuję w podrozdziale 9.5. Nie zmieniano protokołów po wykonaniu pomiarów. Harmonogram na końcu pliku przedstawia początkowe założenia.

## Wybrany problem

Proponowany temat pracy „Wpływ wieku obrazu na czas i dokładność centrowania nieruchomego znacznika przez dwuosiowy gimbal w środowisku Gazebo”.

Kamera może dostarczyć obraz sprzed 200 ms zarówno po zatrzymaniu, jak i w trakcie obrotu. W pierwszym przypadku obraz może nadal poprawnie opisywać położenie znacznika. W drugim od chwili ekspozycji zmieniło się ustawienie kamery. Czy zmiana orientacji kamery między rejestracją obrazu a decyzją lepiej wyjaśnia potrzebę kolejnej korekty niż sam wiek obrazu? Czy różnica jest widoczna w czasie centrowania całej próby?

Badam jedną pętlę wizyjną i stały znacznik. Określam wiek jako różnicę między chwilą decyzji a czasem rejestracji użytej klatki w zegarze symulacji. Osobno zapisuję czas stanu przegubów użytego w tej decyzji. Sterownik łączy wybrany z bufora obraz z ostatnim dostępnym stanem, które mogą pochodzić z różnych chwil. Sprawdzam także różnicę tych dwóch znaczników czasu.

## Dlaczego Gazebo

Zmiana położenia kamery wpływa na kolejny obraz i dalsze decyzje. Zachowuję przesunięcie środka kamery względem osi obrotu, renderowanie, próbkowanie i komunikację ROS 2. Zapisany film pozwala ponownie ocenić detektor, ale po zmianie decyzji nie przedstawia już nowej trajektorii. Do kontroli obliczeń wystarczy prosty model geometryczny i zapis stanów. Nie wyciągam wniosków o fizycznym czasie transmisji, charakterystyce silnika ani dokładności rzeczywistej kamery.

Interfejs pozycyjny gz_ros2_control wyznacza zadaną prędkość z błędu pozycji. Dokumentacja opisuje wynikową odpowiedź jako dyskretny układ pierwszego rzędu. Jest to spójne z małą wrażliwością zapisanych kątów na obciążenie. Pomiary 02–06 służą do opisu stanowiska. Pilotaż szumu i kontrola projekcji pozostają testami toru pomiarowego. Z zakresu głównego wyłączam balistykę, pomiar odległości, ruchome obiekty, justowanie, dodatkowe czujniki i modelowanie napędów.

## Wstępny dobór warunków

Z katalogu dev_ws uruchamiam `python3 praca/dynamika/wiek_klatki.py`. Dla 12 ruchów w serii 02 przyjmuję umowną decyzję 1,8 s po czasie ostatniego stanu przed publikacją. Porównuję kąt przegubu w tej chwili z kątem sprzed zadanego czasu. Stosuję interpolację liniową i pierwszy odczyt na powtórzony czas. Przy szerokości 1280 px i poziomym polu widzenia 1,047 rad przesunięcie 4 px w pobliżu środka obrazu odpowiada w przybliżeniu 3,61 mrad w poziomie.

| Umowny wiek [ms] | Mediana zmiany kąta przegubu [mrad] | Liczba przekroczeń 3,61 mrad |
|---:|---:|---:|
| 50 | 0,093 | 0/12 |
| 100 | 0,362 | 0/12 |
| 200 | 3,385 | 5/12 |
| 300 | 12,903 | 12/12 |
| 400 | 22,872 | 12/12 |

To szacunek do wyboru warunków. Nie zmierzono tu błędu obrazu ani liczby nieudanych prób centrowania. W serii 02 nie było sprzężenia wizyjnego. Zmiana kąta jednego przegubu nie uwzględnia przesunięcia środka kamery. Wynik przy 300 ms jest w jednej próbie blisko progu. Nie jest to uniwersalna granica dopuszczalnego opóźnienia.

## Pierwotne założenia pilotażu i serii głównej

1. Ustalam jeden znacznik, położenie podstawy, oświetlenie, parametry kamery, czas trajektorii 1,5 s i odstęp decyzji 1,8 s. Ujednolicam spawn_z, gdyż test projekcji przyjmuje 0 m, a główny launch domyślnie 0,1 m. Sprawdzam położenie podstawy w świecie i punkt główny CameraInfo. Porównuję rzut środka znacznika z detekcją w kilku położeniach. Dotychczasowy test obejmuje jedną klatkę.
2. Przy nieruchomej kamerze sprawdzam, czy sam wybór starszego obrazu zmienia pomiar. W ruchu zapisuję czasy obrazu, stanu, decyzji i polecenia, wynik detekcji, położenie kamery i przyczynę braku korekty. Wybieram klatkę z bufora według czasu symulacji, bez zatrzymywania sterownika. Każdą próbę zaczynam po wypełnieniu bufora i ustaleniu pozycji. Pierwszą decyzję po ruchu analizuję oddzielnie od pierwszej decyzji całej próby.
3. Porównuję najnowszy dostępny obraz oraz wiek około 200 i 300 ms dla dwóch początkowych odchyleń kamery (wstępnie 0,1 i 0,2 rad w tym samym kierunku, z ruchem obu osi). Kontroluję faktyczny wiek i widoczność znacznika. W razie nakładania się warunków poprawiam protokół przed serią główną. Jeśli nie da się rozdzielić warunków lub potwierdzić czasu obrazu, wstrzymuję serię.
4. Główny wynik to czas od pierwszej decyzji do pierwszego wejścia środka znacznika w promień 4 px utrzymanego przez kolejny okres decyzji 1,8 s. Oceniam wszystkie bieżące klatki, niezależnie od obrazu wybranego przez sterownik. Brak detekcji lub luka większa od dwóch nominalnych okresów obrazu przerywa potwierdzanie. Po 12 s kończę obserwację i raportuję brak potwierdzenia osobno. Sprawdzam również późniejsze wyjścia poza pasmo.
5. Pomocniczo raportuję liczbę korekt i błąd kątowy w ostatniej sekundzie stałego okna obserwacji. Kąt liczę między faktyczną osią kamery a kierunkiem od jej środka do środka znacznika w świecie. Do oceny używam pozy z symulatora, niezależnie od detektora. Nie traktuję komunikatu sterownika o wycentrowaniu jako dowodu powodzenia.
6. Zaczynam od trzech bloków po sześć warunków w zmienionej kolejności, z restartem między blokami. To pilotaż. Przed serią główną zapisuję ostateczne warunki, liczbę bloków i kryteria wykluczenia awarii technicznych. Raportuję wszystkie warunki, także brak różnic i niepowodzenia. Jednostką powtórzenia jest próba, nie klatka. Identyczne powtórzenia deterministyczne nie uzasadniają wniosków statystycznych o sprzęcie.

Porównuję opisowo, czy przy zbliżonym wieku obrazu większa zmiana orientacji wiąże się z większą liczbą dodatkowych korekt. Gdy oba czynniki zmieniają się razem i brakuje porównywalnych prób, ograniczam wniosek do wpływu zadanego wariantu wieku na czas i powodzenie centrowania.

## Literatura i dokumentacja do metodyki

- [Hutchinson, Hager i Corke, A Tutorial on Visual Servo Control](https://www.cs.jhu.edu/~hager/Public/Publications/TutorialTRA96.pdf) omawiają sprzężenie wizyjne oraz opóźnienia toru obrazu.
- [Variable Time Delays in Visual Servoing and Task Execution Control](https://www.sciencedirect.com/science/article/pii/S1474667017339460) dotyczy zmiennych opóźnień w sterowaniu wizyjnym. Obiekt i sterownik w tej publikacji różnią się od naszego stanowiska.
- [Dokumentacja gz_ros2_control dla Jazzy](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html) opisuje sposób realizacji poleceń pozycji.

## Warunki ukończenia

- [x] Zachowana klatka, skrypt, wyniki i wykres pilotażu.
- [x] Odtworzyłem wykresy i tabele z zachowanych pomiarów. Dla prób w ruchu dostępne są współrzędne z detektora, bez pełnych sekwencji RGB.
- [x] Rozdzielam błąd detekcji w pikselach, błąd kątowy osi kamery i błąd położenia przegubów.
- [x] Raportuję nieudane próby i kryterium zakończenia. Nie traktuję kolejnych klatek jednej próby jako niezależnych powtórzeń.
- [x] Mam wersję do konsultacji ze źródłami, podpisanymi rysunkami, tabelami, streszczeniami i wnioskami ograniczonymi do badanego modelu.
- [ ] Po uwagach promotora i sprawdzeniu źródeł przygotuję wersję ostateczną.

### Układ pracy po wykonaniu badań

1. Cel i zakres pracy.
2. Przegląd literatury i podstawy teoretyczne.
3. Stanowisko symulacyjne.
4. Badania pilotażowe detekcji.
5. Dynamika pozycjonowania osi gimbala.
6. Pilotaż wpływu wieku obrazu.
7. Wpływ fazy rozpoczęcia próby.
8. Weryfikacja pomiaru położenia i czasu centrowania.
9. Dyskusja wyników.
10. Wnioski końcowe.

Każdy wykorzystany wzór, rysunek i cudzy pomysł opisuję ze wskazaniem źródła. Przy publikacjach zapisuję od razu autora, tytuł, rok, stronę i informację, do czego odnoszę się w pracy. Własne wyniki wiążę z identyfikatorem serii i plikiem z danymi.

## Pierwotny harmonogram ukończenia pracy do 31 grudnia 2026 r.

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
