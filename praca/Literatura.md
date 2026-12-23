# Literatura do pracy

[Plik BibTeX do importu w Zotero](bibliografia.bib) zawiera publikacje i dokumentację techniczną. Poniżej zapisuję, do czego służy każda pozycja. Własne wyniki liczbowe pochodzą z danych eksperymentalnych. Nie przypisuję ich autorom publikacji.

## Od czego zacząć

1. **F. Chaumette, S. Hutchinson (2006)**, [Visual Servo Control. I. Basic Approaches](https://doi.org/10.1109/MRA.2006.250573), s. 82–90. [Tekst udostępniony przez autora](https://faculty.cc.gatech.edu/~seth/ResPages/pdfs/ChaHut06.pdf). Na s. 82 odszukaj definicję błędu cech obrazu i porównaj ją z naszymi kolumnami du, dv. Do rozdziału o sprzężeniu wizyjnym. W projekcie używamy uproszczonej korekty kątowej, nie odtwarzamy całego regulatora z artykułu.
2. **S. Hutchinson, G. D. Hager, P. I. Corke (1996)**, [A Tutorial on Visual Servo Control](https://doi.org/10.1109/70.538972), s. 651–670. [Kopia na stronie Johns Hopkins](https://www.cs.jhu.edu/~hager/Public/Publications/TutorialTRA96.pdf). Odszukaj omówienie opóźnień i różnych okresów próbkowania pod koniec artykułu. Do opisu drogi od wykonania zdjęcia do polecenia ruchu.
3. **J. Bengtsson, M. Haage, R. Johansson (2002)**, [Variable Time Delays in Visual Servoing and Task Execution Control](https://doi.org/10.1016/S1474-6670(17)33946-0), s. 229–234. Na podstawie [streszczenia w repozytorium Uniwersytetu w Lund](https://portal.research.lu.se/en/publications/variable-time-delays-in-visual-servoing-and-task-execution-contro-2/) można uzasadnić rozróżnienie opóźnienia nominalnego i zmiennego. Autorzy badają inne stanowisko z poruszającym się obiektem. Opis próbkowania w rozdziale 2 pracy magisterskiej opieram na osobno cytowanej rozprawie Haagego. Nie zakładam identycznej treści obu publikacji. Nie przenosimy stamtąd wartości czasów do naszego pilotażu.

## Jak czytać rozdział 2

Przy każdym artykule zapisuję, z jakiej części korzystałem. Tam, gdzie podstawą jest streszczenie, ograniczam się do przedmiotu pracy i ogólnej zasady metody. Własne wzory dla gimbala i liczby z pomiarów można sprawdzić bez dostępu do wydawnictw.

### Ustawienie kamery i środek znacznika

**Z. Zhang (2000)**. [A Flexible New Technique for Camera Calibration](https://doi.org/10.1109/34.888718). [Streszczenie na stronie autora](https://www.microsoft.com/en-us/research/publication/a-flexible-new-technique-for-camera-calibration/). Na [pierwszej stronie artykułu, s. 1330](https://citeseerx.ist.psu.edu/document?doi=9e85da0f84e5aaf2f6ecbe4bae66ebeb75057fcb&repid=rep1&type=pdf#page=1) autor opisuje obserwację płaskiego wzorca pod różnymi kątami i uwzględnienie dystorsji radialnej. Dodatkowo sprawdziłem [raport MSR-TR-98-71](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/tr98-71.pdf), wprowadzenie i część 3.3. Raport i wersja czasopismowa mają odrębną paginację. W podrozdziale 2.2 wykorzystuję opis wzorca płaskiego oglądanego pod różnymi kątami. Zastanów się, które parametry należałoby wyznaczyć po zamontowaniu prawdziwej kamery. W Gazebo gotową macierz K dostajemy wraz z opisem obrazu.

**J. Davis i X. Chen (2003)**. [Calibrating Pan-Tilt Cameras in Wide-Area Surveillance Networks](https://doi.org/10.1109/ICCV.2003.1238329). [Artykuł w materiałach konferencji](https://lear.inrialpes.fr/people/triggs/events/iccv03/cdrom/iccv03/0144_davis.pdf). We wstępie i na rysunku 1 porównaj model obrotu wokół środka rzutów z modelem o dowolnych osiach. Narysuj z góry naszą podstawę i zaznacz przesunięcie poprzeczne 0,40 m. W równaniu na C w podrozdziale 2.4 sprawdź, który wektor zmienia się przy samej elewacji.

**O. Tahri i F. Chaumette (2005)**. [Point-Based and Region-Based Image Moments for Visual Servoing of Planar Objects](https://doi.org/10.1109/TRO.2005.853500). Ze streszczenia wykorzystuję podział według sposobu wyznaczania momentów. W podrozdziale 2.5 potrzebne są tylko powierzchnia i dwa momenty pierwszego rzędu. Przygotuj na kartce prostokąt z pikseli i dopisz jeden piksel przy prawym brzegu. Porównaj ponownie obliczoną średnią ze wzorem na zmianę środka.

**T. Luhmann (2014)**. [Eccentricity in Images of Circular and Spherical Targets and its Impact to 3D Object Reconstruction](https://isprs-archives.copernicus.org/articles/XL-5/363/2014/). W [tekście artykułu](https://isprs-archives.copernicus.org/articles/XL-5/363/2014/isprsarchives-XL-5-363-2014.pdf) sprawdziłem część 2.2 i rys. 6 na s. 365. Stożek styczny do kuli wyjaśnia, dlaczego na osi znika odległość środka elipsy od rzutu środka obiektu. W podrozdziale 2.5 wychodzę od styczności promienia do kuli i samodzielnie przeliczam różnicę w pikselach. Przy odtwarzaniu obliczeń istotny jest warunek widoczności całej sylwetki. Fragment kuli zasłonięty innym obiektem zmieni środek maski.

### Ruch gimbala, czas i decyzja

**P. I. Corke i M. C. Good (1996)**. [Dynamic Effects in Visual Closed-Loop Systems](https://doi.org/10.1109/70.538973). We wstępie i opisie wariantów sterowania osiami zwróć uwagę na wielkość zadaną w pętli wewnętrznej. W podrozdziale 2.7 porównuję dwa proste modele odpowiedzi na rampę. Ich parametry służą do interpretacji przebiegów. Nie są parametrami manipulatora autorów.

**R. D. Yates i współautorzy (2021)**. [Age of Information: An Introduction and Survey](https://doi.org/10.1109/JSAC.2021.3065072). [Tekst artykułu](https://spinlab.wpi.edu/pubs/Yates_JSAC_2021.pdf). Zacznij od definicji wieku informacji we wprowadzeniu. Jeżeli w chwili 1,80 s w buforze są zdjęcia z 1,59 i 1,77 s, wiek najświeższej informacji wynosi 30 ms. Przy wymaganym minimum 200 ms program wybierze zdjęcie w wieku 210 ms. Oba wyniki dotyczą tego samego bufora.

**D. Casini i współautorzy (2019)**. [Response-Time Analysis of ROS 2 Processing Chains Under Reservation-Based Scheduling](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ECRTS.2019.6). W [tekście, s. 6:2 i 6:4](https://drops.dagstuhl.de/storage/00lipics/lipics-vol133-ecrts2019/LIPIcs.ECRTS.2019.6/LIPIcs.ECRTS.2019.6.pdf) sprawdziłem wersję Crystal Clemmys i założenie o przydziale czasu wątkom wykonawczym. W pracy mierzę odstępy czasu symulacji w Jazzy. Z największego odstępu zarejestrowanego w próbach nie wynika gwarancja dotrzymania terminu na innym komputerze.

**M. Günzel i współautorzy (2023)**. [On the Equivalence of Maximum Reaction Time and Maximum Data Age for Cause-Effect Chains](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ECRTS.2023.10). Na [s. 10:2](https://drops.dagstuhl.de/storage/00lipics/lipics-vol262-ecrts2023/LIPIcs.ECRTS.2023.10/LIPIcs.ECRTS.2023.10.pdf) autorzy zastrzegają, że rozpatrują równoważność po pierwszym pełnym przejściu danych przez łańcuch. Przed porównaniem dwóch miar czasu zaznacz ich początek i koniec. W naszej pracy chwila wykonania zdjęcia, decyzja i potwierdzenie centrowania to trzy odrębne zdarzenia.

**C. Liu, C. Ye, H. Shi i W. Lin (2024)**. [Discrete-Time Visual Servoing Control with Adaptive Image Feature Prediction Based on Manipulator Dynamics](https://www.mdpi.com/1424-8220/24/14/4626). Wykorzystałem streszczenie i wnioski z części 5. Przy lekturze porównaj informacje dostępne przed wyznaczeniem prognozy z tymi, które odczytujemy po zakończeniu próby w podrozdziale 7.4. Niski błąd dopasowania do zmierzonego już obrotu kamery nie mówi, jak trafnie przewidzielibyśmy ten obrót.

## Sprawdzenie rachunku z podrozdziałów 2.5 i 7.4

Z katalogu głównego repozytorium uruchom w Pythonie 3 z NumPy i Matplotlib

```bash
python3 praca/teoria/geometria.py
```

[Skrypt](teoria/geometria.py) najpierw czyta [test projekcji](../camera_projection.csv). W tym pliku zachował się rzut wyznaczony z transformacji TF w chwili obrazu. Do oszacowania samego mnożnika we wzorze na przesunięcie przyjmuję nominalną głębokość 4,86 m. Potem dla każdej z 36 prób odtwarzam wartość kolumny projekcja_px z [zestawienia serii](faza/seria_01/proby.csv) i powtarzam rachunek dla środka elipsy. Porównanie dotyczy median współrzędnych z ostatniej sekundy. To dodatkowe obliczenie po zakończeniu doświadczenia. Protokół i kryterium centrowania pozostały bez zmian.

## Dokumentacja stanowiska

- [T. Foote, Clock and Time](https://design.ros2.org/articles/clock_and_time.html), części ROS Time i Default Time Source. Wyjaśnia działanie zegara symulacji i ograniczenia dystrybucji czasu.
- [Image.msg](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Image.msg), komentarz przy nagłówku. Znacznik powinien opisywać akwizycję. Nie gwarantuje synchronizacji wszystkich strumieni.
- [CameraInfo.msg](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/CameraInfo.msg), opis macierzy K oraz układu optycznego. Do geometrii obrazu i interpretacji ogniskowej w pikselach.
- [gz_ros2_control](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html), sekcja Position Command Interface. Do interpretacji eksperymentu ze zmianą masy i ograniczeń modelu. Lokalna wersja pakietu podczas pilotażu to 1.2.17.

## Zasada uzupełniania

Dla każdego źródła odnotowuję identyfikator DOI lub adres dokumentacji, zakres lektury i tezę, którą można poprzeć. Numer strony konkretnego twierdzenia wpisuję po sprawdzeniu pełnego tekstu. Publikacje naukowe służą do dyskusji metod, dokumentacja do opisu implementacji. Przed oddaniem pracy trzeba ujednolicić styl cytowań w całym tekście.

## Geometria i plan serii głównej

1. **T. Foote i M. Purvis**, [REP 103, Standard Units of Measure and Coordinate Conventions](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst). W Coordinate Frame Conventions porównaj osie korpusu oraz ramki z przyrostkiem optical. Ułatwia sprawdzenie znaków współrzędnych. Ta konwencja nie określa parametrów kalibracji naszej kamery.
2. **Gazebo Sim 8**, [funkcja worldPose](https://gazebosim.org/api/sim/8/namespacegz_1_1sim.html) oraz [Create System Plugins](https://gazebosim.org/api/sim/8/createsystemplugins.html). Wyszukaj worldPose i ISystemPostUpdate. Uzasadniają sposób pobrania stanu encji sensora po kroku symulacji. Stan encji i chwila renderowania klatki są różnymi obserwacjami.
3. **NIST/SEMATECH**, [e-Handbook of Statistical Methods, 5.3.3.2. Randomized block designs](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm). Przeczytaj opis blokowania i losowania kolejności. U nas blokiem jest jedno uruchomienie Gazebo, a w każdym bloku pojawiają się wszystkie kombinacje czynników. To zastosowanie zasady planowania doświadczeń. Liczba trzech uruchomień jest decyzją projektową, nie rekomendacją NIST.

## Współrzędne środka piksela

- [OpenCV, connectedcomponents.cpp](https://github.com/opencv/opencv/blob/4.x/modules/imgproc/src/connectedcomponents.cpp). W strukturze CCStatsOp wyszukaj fragmenty z integral.x, integral.y oraz centroid. Widać, że funkcja sumuje numery kolumn i wierszy i dzieli je przez liczbę pikseli obszaru. Do sprawdzenia lokalnej wersji 4.6.0 służy test masek w [test_weryfikacja.py](weryfikacja/test_weryfikacja.py).
- [Khronos Group, specyfikacja GLSL](https://github.com/KhronosGroup/GLSL/blob/main/chapters/variables.adoc). Odszukaj opis gl_FragCoord i pixel_center_integer. Wynika z niego, skąd bierze się pół piksela w domyślnych współrzędnych okna. Kierunek pionowej osi obrazu trzeba rozpatrywać osobno. Sam opis standardu nie przesądza, jakie przekształcenia wykonano do chwili przekazania obrazu do ROS. Dlatego w [kontroli osi](weryfikacja/kontrola_osi.py) porównuję położenie symetrycznej figury z rzeczywistym komunikatem CameraInfo.


## Lektura po zakończeniu pomiarów

**D. Henriksson i T. Olsson (2004).** [Artykuł w repozytorium Lund](https://lucris.lub.lu.se/ws/portalfiles/portal/4604636/625604.pdf), [DOI](https://doi.org/10.1109/RTTAS.2004.1317282). W części poświęconej czasowi obliczeń odszukaj wielkość T_tot. Autorzy uwzględniają liczbę kamer i punktów detekcji krawędzi. W moim pomiarze liczba kamer i sposób segmentacji są stałe. Zadanie minimum 200 ms nie oznacza, że detekcja trwała 200 ms. To uzasadnia nazwanie zmiennej w tytule pracy wiekiem obrazu.

**M. Haage (2010).** [Rozprawa doktorska, rozdział 2](https://fileadmin.cs.lth.se/cs/Personal/Mathias_Haage/phdthesis_mathias_C5.pdf), szczególnie części 2.1 i 2.2. Porównaj przeliczenie obserwacji na rytm próbkowania regulatora z interpolacją w podrozdziale 7.4. W analizie zapisanych danych znam pozycję z klatki po decyzji. Sterownik w chwili decyzji nie ma do dyspozycji takiej informacji. Rozprawa zawiera omówienie pracy Bengtssona i współautorów z 2002 r. Obu źródeł nie traktuję jako niezależnych potwierdzeń tego samego wyniku.

**M. M. Khan i współautorzy (2026).** [Artykuł w Journal of Robotics](https://onlinelibrary.wiley.com/doi/full/10.1155/joro/9230273), część 3.3, tabela 6 i opis rysunku 14. Oddzielnie omówiono czasy przetwarzania oraz czas regulacji w paśmie 5%. W podrozdziale 2.3 pokazuję konsekwencję przyjęcia tolerancji względnej na przykładzie własnych odchyleń. Nie porównuję bezpośrednio czasu chwytania z czasem centrowania ani nie sumuję średnich czasów etapów z tabeli 6.

### Granice weryfikacji

Przy pozycjach Bengtssona i współautorów oraz Tahriego i Chaumette’a zakres potwierdzony dla artykułu ogranicza się do informacji bibliograficznych i streszczenia. Dla Zhanga sprawdzono stronę 1330 wydania czasopismowego i osobno raport techniczny. Przed złożeniem warto odszukać wydania czasopismowe i samodzielnie zaznaczyć wykorzystane fragmenty. W szczególności nie należy przypisywać artykułowi numerów stron z innego wydania. Lista zawiera 15 prac naukowych i 10 źródeł technicznych oraz metodycznych.
