# Kamera USB na jednej osi. Plan porównania z Gazebo

Wersja z 28 grudnia 2026 r. Plan przed pomiarami fizycznymi. [Dodatkowa seria z obrazem z Gazebo](obraz/README.md) ma osobne zestawienie. Wyniki z Gazebo były już znane w chwili wyboru miar. Poniższe obliczenia są dodatkową analizą archiwum. W pracy nie ma jeszcze wyników z fizycznej osi.

**Po ponownej ocenie** ograniczam stanowisko do pilotażu wizyjnego. Przed budową i serią właściwą obowiązuje [ocena metody i poprawiony plan](Ocena.md). Poniżej zostawiam pierwotny sposób obliczeń, żeby było wiadomo, skąd wzięły się liczby. Dla fizycznej osi nie uznaję już różnicy D(200 ms) względem rampy za główny wynik. Pełna seria z punktu 4 ma sens po uzyskaniu porównywalnych zapisów obrazu z obu stanowisk.

## 1. Co chcę sprawdzić

Jak duża część ruchu kamery przypada na ostatnie 200 i 300 ms obserwacji w pobliżu końca obrotu? Czy przy skróceniu czasu tego samego obrotu zmiana jest podobna w modelu i na stanowisku?

W poprzednich badaniach program czasem korzystał z obrazu wykonanego jeszcze podczas obrotu. Na końcu ruchu liczy się to, jak dużo zmieniło się położenie w czasie dzielącym dwa obrazy. Dla tej samej różnicy czasu oba obrazy mogą pochodzić z postoju albo jeden z nich może przedstawiać końcówkę ruchu.

Stanowisko ma tylko kamerę USB na bezpośrednio napędzanej osi azymutu. Środek nieruchomego koła obserwuję w poziomie. Ruch zadany jest z góry. Detekcja nie steruje silnikiem. Takie podejście pozwala porównać kilka odstępów czasu w dokładnie tym samym ruchu, bez powtarzania go dla każdego odstępu.

**Granica wniosku.** Próbą sprawdzam opis końca ruchu i zmianę wskazania między obrazami. Nie zweryfikuję czasu centrowania w pętli zamkniętej, odroczenia polecenia o 1,8 s ani dokładności dwóch osi. Nie jest to również pomiar latencji USB.

## 2. Dane odniesienia

W [pomiarze 02](../dynamika/pomiar_02/polecenia.csv) oraz [pomiarze 04](../dynamika/pomiar_04/polecenia.csv) wybieram wyłącznie dodatnie obroty azymutu od 0 do 0,1 rad. Daje to trzy powtórzenia na każdy czas trajektorii. Dane pochodzą z zapisu położenia przegubu, bez obrazu. W głównej serii centrowania z rozdziału 7 obie osie zmieniały położenie jednocześnie. Podane tam odchylenie 0,1 rad oznacza długość wektora odchyleń obu przegubów. Tych ruchów nie łączę z poniższymi próbami.

| Warunek | Obrót zadany | Czas zadany T | Średnia prędkość zadana |
|---|---:|---:|---:|
| A | 0,1 rad, ok. 5,73° | 1,50 s | 0,0667 rad/s |
| B | 0,1 rad, ok. 5,73° | 0,75 s | 0,1333 rad/s |

Warunkiem wspólnym jest zbliżona trajektoria zadana. W Gazebo zadane położenie zmienia się liniowo. Przed serią sprawdzę, czy taki przebieg jest osiągalny na stanowisku. Jeśli sterownik wymaga łagodnego rozruchu i hamowania o istotnym czasie, zapiszę rzeczywisty profil zadany i odtworzę go w osobnej symulacji przed porównaniem liczbowym. Jeśli to niemożliwe, ograniczę wniosek do opisowego porównania stanowisk. Nie będę zmieniał ustawień po obejrzeniu wyników w celu dopasowania wykresów.

## 3. Stanowisko i pilotaż

1. Zamocować na osi tylko kamerę. Ustawić obiektyw możliwie blisko osi obrotu, wypoziomować uchwyt, zapewnić luz przewodu w obie strony. Zaznaczyć pozycję początkową na części ruchomej i podstawie, aby móc zauważyć utratę pozycji. Sprawdzić swobodę ruchu przy odłączonym zasilaniu.
2. Ustawić [czarne koło na białym tle](../usb/kolo.html) na wysokości obiektywu. Zacząć z odległości około 1 m, dostosować średnicę do obrazu. Przy obu skrajnych położeniach całe koło ma pozostawać w kadrze. Najlepiej, by w połowie ruchu przechodziło blisko środka. Używać tej samej odległości i tego samego mocowania przez całą serię.
3. Ustalić jeden tryb wideo, o ile dostępny 1280 × 720 przy 30 lub 60 Hz. Wyłączyć stabilizację i automatyczne kadrowanie. Jeśli kamera na to pozwala, zablokować ostrość i ekspozycję. Sprawdzić brak rozmycia, migotania i fałszywych detekcji. Zapisać model kamery, ustawienia, odległość, średnicę koła, odsunięcie środka obiektywu od osi, rodzaj silnika, sterownik, podział kroku, liczbę impulsów i czas ich generowania.
4. Zmierzyć po 10 s postoju na początku i na końcu zakresu przy załączonym napędzie. Obliczyć medianę i rozstęp między 5. a 95. percentylem współrzędnej poziomej. Dla kolejnych par próbek oddzielonych o co najmniej 200 i 300 ms sprawdzić również 95. percentyl bezwzględnego przesunięcia na postoju. Te liczby pokazują skalę wahań obrazu, niepewność całego toru wymagałaby dodatkowych pomiarów.
5. Wykonać po jednym próbnym ruchu A i B i powrocie. Sprawdzić widoczność koła, osiągnięcie postoju i brak wyraźnego dryfu po powrocie. Porównać przesunięcie w pionie z poziomym. Jeżeli obserwowany ruch w pionie przekracza 5% ruchu w poziomie, poprawić wypoziomowanie przed rozpoczęciem serii. To robocza granica kontroli ustawienia. Zachować zapisy próbne oddzielnie.
6. Z liczby pełnych kroków na obrót i podziału kroku ustalić najbliższą osiągalną liczbę impulsów dla 0,1 rad. W obu wariantach użyć tej samej liczby. Zapisać nominalny kąt po zaokrągleniu. Samo zliczanie impulsów nie potwierdza wykonanego kąta. Bez enkodera podaję rozrzut położenia w pikselach.

## 4. Przebieg serii

Wykonać pięć bloków po dwa rejestrowane ruchy. Z góry ustalona kolejność wynosi AB, BA, BA, AB, AB. Oznacza to dziesięć ruchów ocenianych i dziesięć powrotów pomocniczych. Bez dodatkowych serii dla 200 i 300 ms. W każdym bloku obie próby zaczynają się po powrocie z tej samej strony. Przed pierwszą próbą wykonać taki sam ruch przygotowawczy i powrót.

1. Rejestrować klatki przez przynajmniej 1 s postoju przed komendą.
2. Oznaczyć chwilę wysłania komendy jako zero czasu na wspólnym zegarze monotonicznym komputera. Zachować również potwierdzenie i czas rozpoczęcia oraz końca generowania impulsów, jeśli są dostępne. Zegara mikrokontrolera nie odejmować bezpośrednio od zegara komputera.
3. Wykonać ruch A lub B. Zachować nieruchome położenie do co najmniej 3 s od komendy. Rejestrować czas odbioru każdej klatki, położenie środka w obu osiach, wynik detekcji i wycinek obrazu bez oznaczeń. Sprawdzić, czy na końcu rzeczywiście jest postój.
4. Wrócić do pozycji początkowej takim samym ruchem pomocniczym po każdej próbie. Po powrocie odczekać co najmniej 1 s. Zapisać różnicę położenia znacznika względem początku próby. Przed kolejnym ruchem nie poprawiać ręcznie ustawienia.
5. Zachować wszystkie podejścia. Błąd rejestracji, przerwanie komunikacji lub utratę detekcji udokumentować. Przy niekompletnym zapisie powtórzyć cały blok. Nie odrzucać ruchu dlatego, że wynik odbiega od symulacji. Jeśli któryś profil nie daje powtarzalnego ruchu, pokazać tę obserwację i ograniczyć wnioski.

Kryteria analizy dla zakresu od −0,5 do 2,4 s obejmują rosnący czas, komplet pomiarów, brak odstępu powyżej 2/30 s oraz widoczne przejścia przez 10%, 50% i 90% ruchu. Program sprawdza poprawność liczbową. Osobno trzeba obejrzeć obrazy i przebiegi. Duże wahania przy postoju, nietypowy powrót, drgania lub nieosiągnięcie końcowego postoju trzeba opisać. Przy powtarzających się brakach zatrzymać serię i ustalić ich przyczynę.

## 5. Jak porównać dwa różne pomiary

W Gazebo znam kąt azymutu q w radianach. Na stanowisku mam współrzędną poziomą x środka koła w pikselach. Nie przyjmuję ogniskowej z Gazebo dla rzeczywistej kamery. Dla obu sygnałów oddzielnie obliczam postęp ruchu

    u(t) = (x(t) − x₀) / (x₁ − x₀)

W symulacji w miejsce x podstawiam q. Początek x₀ to mediana w przedziale od −0,5 do −0,1 s, koniec x₁ w przedziale od 2,0 do 2,4 s. Prawe końce przedziałów pomijam. W archiwum zerem jest czas ostatniego stanu przed publikacją. Przy powtórzeniu znacznika czasu pozostawiam pierwszy odczyt. Na stanowisku zerem jest wysłanie komendy z komputera.

Wartości 0 i 1 odpowiadają dwóm położeniom ustalonym. Pozostawiam możliwe przekroczenia tego zakresu. Normalizacja usuwa znak ruchu i skalę, ale może ukryć błąd amplitudy. Dlatego w osobnej tabeli zachowuję x₀, x₁, zakres w pikselach i wynik powrotu. W pobliżu środka kadru i przy małym obrocie postęp w obrazie przybliża postęp kątowy. Perspektywa, dystorsja i przesunięcie obiektywu względem osi ograniczają to przybliżenie.

**Czas narastania.** Pierwsze przejścia przez 10%, 50% i 90% wyznaczam liniowo między próbkami. Różnica t₉₀ − t₁₀ opisuje czas ruchu bez stałego przesunięcia początku zapisu. Nie jest to czas osiągnięcia dokładności 4 px. W rozdziale 4 zastosowano pierwszą próbkę przekraczającą próg i amplitudę zadaną. Tutaj używam interpolacji i amplitudy zmierzonej, stąd niewielkie różnice liczbowe.

**Pierwotna próba porównawcza.** Dla czasu rampy T przyjmuję chwilę oceny t* = t₅₀ + T/2 + 0,200 s. W ruchu idealnie liniowym 200 ms wcześniej wypada koniec rampy, a 300 ms wcześniej pozostaje 100 ms ruchu. Chwilę t* wyznaczam po zebraniu danych. Nie jest to moment decyzji sterownika z rozdziału 7. Odniesienie do t₅₀ usuwa wpływ stałego przesunięcia całego przebiegu, lecz nie usuwa zmiennych opóźnień i nierównomiernego próbkowania.

    D(Δ) = 100 · |u(t*) − u(t* − Δ)|

D wyraża przesunięcie jako procent zakresu danego ruchu. Dla USB podaję również tę odległość w pikselach. Przy ruchu z nawrotem D jest zmianą położenia między dwiema chwilami, nie całkowitą przebytą drogą. Wartości interpoluję do zadanych chwil, więc jest to porównanie przebiegów po pomiarze. Rzeczywisty sterownik ma do dyspozycji wyłącznie odebrane klatki.

**Kontrola z idealną rampą.** Dla każdego ruchu tworzę idealny przebieg liniowy z tym samym t₅₀ i czasem T, ograniczony do przedziału od 0 do 1. Próbkuję go w chwilach danego zapisu i stosuję identyczną interpolację. W pierwotnym planie główną miarą było D(200 ms) pomniejszone o wartość dla tej rampy, w punktach procentowych. Pokazuje, o ile zmiana położenia różni się od oczekiwanej z samego kształtu wymuszenia i próbkowania. Różnica może być ujemna. Nie identyfikuje osobno napędu, kamery i toru transmisji.

Dla idealnego ruchu ciągłego D(200 ms) wynosi zero. D(300 ms) wynosi z definicji 6,67% dla A i 13,33% dla B. Dlatego podobnego wyniku dla 300 ms nie uznam za dowód zgodności dynamiki. Przesunięcie oceny o ±1/30 s służy do sprawdzenia wrażliwości obu miar na wybór chwili. To stały zakres porównawczy także dla kamer pracujących z inną częstotliwością, nie przedział ufności.

## 6. Wynik dodatkowego przeliczenia archiwum

Mediany z trzech ruchów azymutu dla każdego warunku. [Wszystkie sześć wyników](odniesienie.csv) zawiera też czas próbkowania, zakres ruchu i kontrolę wrażliwości.

| T | Czas 10–90% | D(200 ms) | D(300 ms) | D(200 ms) ponad rampę próbkowaną |
|---|---:|---:|---:|---:|
| 1,50 s | 1,200 s | 1,15% | 6,65% | 1,12 p.p. |
| 0,75 s | 0,604 s | 2,30% | 13,28% | 2,18 p.p. |

W pierwszej próbie A przesunięcie chwili oceny o ±33,3 ms zmieniło D(200 ms) z 1,17% do wartości od 0,57 do 2,36%. Różnica między stanowiskami porównywalna z takim rozrzutem wymaga ostrożności. Dla przykładowego zakresu 100 px wartość 1,15% odpowiada tylko 1,15 px. Jeżeli na postoju obserwuję przesunięcia podobnej wielkości, nie rozstrzygnę wiarygodnie, czy ruch kończy się tak samo jak w Gazebo.

Po odjęciu wyniku idealnej rampy kolejność median A i B zależy od chwili oceny. To ważne zastrzeżenie do porównania prędkości.

| Przesunięcie chwili oceny | A, różnica względem rampy [p.p.] | B, różnica względem rampy [p.p.] |
|---|---:|---:|
| −33,3 ms | 0,11 | 0,08 |
| 0 ms | 1,12 | 2,18 |
| +33,3 ms | 0,57 | 1,13 |

Przy wcześniejszej ocenie obie wartości są małe i kolejność się odwraca. Na tej podstawie nie można uznać większej różnicy dla B za cechę całego ruchu. Właśnie dlatego w próbach USB zachowam wszystkie trzy chwile oceny. Nie będę wybierać z nich najlepszego dopasowania.

## 7. Zestawienia pomocnicze z pierwotnego planu

- Wykres przebiegów względem t₅₀, z rozróżnieniem obu czasów ruchu, stanowisk oraz rampy idealnej. Pokazać również końcowe 300 ms w powiększeniu.
- Tabela wyników każdej próby. Dla każdego czasu i stanowiska osobno podać medianę oraz minimum i maksimum. W USB dodatkowo wykazać wahania na postoju, rozrzut zakresu i powrotu oraz wszystkie odrzucenia.
- W każdym z pięciu bloków USB od wyniku B odjąć wynik A dla różnicy względem rampy. W Gazebo czasy ruchu badano w osobnych sesjach, więc zestawić różnicę median. Nie tworzyć sztucznych par pomiędzy stanowiskami.
- Sprawdzić, czy kierunek różnicy jest zgodny, czy efekt przewyższa wahania postoju i czy wniosek zmienia się po przesunięciu chwili oceny. Gdy układy różnią się lub pomiar nie rozstrzyga sprawy, pokazać to wprost. Brak wyraźnej różnicy nie dowodzi równoważności. Powtórzeniem jest cały ruch.

Przydatność próby do pracy zależy od jakości zapisu i zgodności warunków, a nie od tego, czy wartości potwierdzą oczekiwanie. Nawet przy dobrym wyniku zakres wniosku pozostaje ograniczony do jednej osi w ruchu zadanym.

## 8. Stan przygotowania

Z katalogu głównego repozytorium można odtworzyć tabelę i uruchomić testy bez ROS oraz Gazebo.

```bash
python3 praca/jedna_os/porownanie.py
python3 -m unittest discover -s praca/jedna_os
```

Pierwsze polecenie odtwarza plik odniesienie.csv. Do analizy pojedynczego ruchu fizycznego przygotowano wejście CSV z nagłówkiem t_s,x_px. Czas jest w sekundach względem wysłania polecenia. Współrzędna jest w oryginalnych pikselach, z jednym wierszem na każdą klatkę. Przy braku detekcji pozostawić NaN. Nie usuwać wierszy. Plik powinien obejmować jeden ruch od postoju przed komendą do postoju po jej wykonaniu, bez ruchu powrotnego.

```bash
python3 praca/jedna_os/porownanie.py --usb proba_A1.csv --czas 1.5
```

Przykładowa nazwa oznacza przyszły zapis z kamery. Skrypt nie obsługuje silnika. [Dawny program ręczny](../usb/README.md) nie zapisuje chwili wysłania komendy i nie realizuje tego protokołu. Rejestrator i ustawienia sterownika pozostają do ustalenia po wyborze sprzętu. Przed pierwszą serią należy zapisać ich wersje i ewentualne zmiany planu.
