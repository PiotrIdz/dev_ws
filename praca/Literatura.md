# Literatura do pracy

[Plik BibTeX do importu w Zotero](bibliografia.bib) zawiera publikacje i dokumentację techniczną. Poniżej zapisuję, do czego służy każda pozycja. Własne wyniki liczbowe pochodzą z danych eksperymentalnych. Nie przypisuję ich autorom publikacji.

## Od czego zacząć

1. **F. Chaumette, S. Hutchinson (2006)**, [Visual Servo Control. I. Basic Approaches](https://doi.org/10.1109/MRA.2006.250573), s. 82–90. [Tekst udostępniony przez autora](https://faculty.cc.gatech.edu/~seth/ResPages/pdfs/ChaHut06.pdf). Na s. 82 odszukaj definicję błędu cech obrazu i porównaj ją z naszymi kolumnami du, dv. Do rozdziału o sprzężeniu wizyjnym. W projekcie używamy uproszczonej korekty kątowej, nie odtwarzamy całego regulatora z artykułu.
2. **S. Hutchinson, G. D. Hager, P. I. Corke (1996)**, [A Tutorial on Visual Servo Control](https://doi.org/10.1109/70.538972), s. 651–670. [Kopia na stronie Johns Hopkins](https://www.cs.jhu.edu/~hager/Public/Publications/TutorialTRA96.pdf). Na s. 655, w części III, autorzy rozróżniają obliczanie wartości zadanych dla sterownika przegubów i bezpośrednie sterowanie napędami. Pierwszy wariant odpowiada podziałowi zadań w naszym programie. Rys. 2 przedstawia oddzielne zagadnienie sposobu zamocowania kamery.

## Jak czytać rozdział 2

Podaję części publikacji, które można zestawić z konkretnymi fragmentami rozdziału. Własne wzory dla gimbala i liczby z pomiarów można sprawdzić bez dostępu do wydawnictw.

### Ustawienie kamery i środek znacznika

**Z. Zhang (2000)**. [A Flexible New Technique for Camera Calibration](https://doi.org/10.1109/34.888718). [Streszczenie na stronie autora](https://www.microsoft.com/en-us/research/publication/a-flexible-new-technique-for-camera-calibration/). Na [pierwszej stronie artykułu, s. 1330](https://cecas.clemson.edu/~stb/ece847/internal/classic_vision_papers/zhang_calibration_pami2000.pdf#page=1) autor opisuje obserwację płaskiego wzorca pod różnymi kątami i uwzględnienie dystorsji radialnej. Dodatkowo sprawdziłem [raport MSR-TR-98-71](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/tr98-71.pdf), wprowadzenie i część 3.3. Raport i wersja czasopismowa mają odrębną paginację. W podrozdziale 2.2 wykorzystuję opis wzorca płaskiego oglądanego pod różnymi kątami. Zastanów się, które parametry należałoby wyznaczyć po zamontowaniu prawdziwej kamery. W Gazebo gotową macierz K dostajemy wraz z opisem obrazu.

**J. Davis i X. Chen (2003)**. [Calibrating Pan-Tilt Cameras in Wide-Area Surveillance Networks](https://doi.org/10.1109/ICCV.2003.1238329). [Artykuł w materiałach konferencji](https://lear.inrialpes.fr/people/triggs/events/iccv03/cdrom/iccv03/0144_davis.pdf). Porównaj rysunki 1 i 2 na s. 145. Pierwszy przedstawia obrót wokół środka rzutów, drugi dopuszcza dowolne położenie osi. Narysuj z góry naszą podstawę i zaznacz przesunięcie poprzeczne 0,40 m. W równaniu na C w podrozdziale 2.5 sprawdź, który wektor zmienia się przy samej elewacji.

**T. Luhmann (2014)**. [Eccentricity in Images of Circular and Spherical Targets and its Impact to 3D Object Reconstruction](https://isprs-archives.copernicus.org/articles/XL-5/363/2014/). W [tekście artykułu](https://isprs-archives.copernicus.org/articles/XL-5/363/2014/isprsarchives-XL-5-363-2014.pdf) sprawdziłem część 2.2 i rys. 6 na s. 365. Stożek styczny do kuli wyjaśnia, dlaczego na osi znika odległość środka elipsy od rzutu środka obiektu. W podrozdziale 2.6 wychodzę od styczności promienia do kuli i samodzielnie przeliczam różnicę w pikselach. Przy odtwarzaniu obliczeń istotny jest warunek widoczności całej sylwetki. Fragment kuli zasłonięty innym obiektem zmieni środek maski.

### Ruch gimbala, czas i decyzja

**P. I. Corke i M. C. Good (1996)**. [Dynamic Effects in Visual Closed-Loop Systems](https://doi.org/10.1109/70.538973). W [tekście udostępnionym przez M. Gooda](https://www.researchgate.net/publication/3298677_Dynamic_effects_in_visual_closed-loop_systems), we wstępie i opisie wariantów sterowania osiami zwróć uwagę na wielkość zadaną w pętli wewnętrznej. W podrozdziale 2.8 porównuję dwa proste modele odpowiedzi na rampę. Ich parametry służą do interpretacji przebiegów. Nie są parametrami manipulatora autorów.

**R. D. Yates i współautorzy (2021)**. [Age of Information: An Introduction and Survey](https://doi.org/10.1109/JSAC.2021.3065072). [Tekst artykułu](https://spinlab.wpi.edu/pubs/Yates_JSAC_2021.pdf). Zacznij od definicji wieku informacji we wprowadzeniu. Jeżeli w chwili 1,80 s w buforze są zdjęcia z 1,59 i 1,77 s, wiek najświeższej informacji wynosi 30 ms. Przy wymaganym minimum 200 ms program wybierze zdjęcie w wieku 210 ms. Oba wyniki dotyczą tego samego bufora.

**D. Casini i współautorzy (2019)**. [Response-Time Analysis of ROS 2 Processing Chains Under Reservation-Based Scheduling](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ECRTS.2019.6). W [tekście, s. 6:2 i 6:4](https://drops.dagstuhl.de/storage/00lipics/lipics-vol133-ecrts2019/LIPIcs.ECRTS.2019.6/LIPIcs.ECRTS.2019.6.pdf) sprawdziłem wersję Crystal Clemmys i założenie o przydziale czasu wątkom wykonawczym. W pracy mierzę odstępy czasu symulacji w Jazzy. Z największego odstępu zarejestrowanego w próbach nie wynika gwarancja dotrzymania terminu na innym komputerze.

**C. Liu, C. Ye, H. Shi i W. Lin (2024)**. [Discrete-Time Visual Servoing Control with Adaptive Image Feature Prediction Based on Manipulator Dynamics](https://www.mdpi.com/1424-8220/24/14/4626). Sprawdziłem również opis metody i porównanie przebiegów przy rysunkach 7 i 8. Przy lekturze porównaj informacje dostępne przed wyznaczeniem prognozy z tymi, które odczytujemy po zakończeniu próby w [obliczeniu pomocniczym](Proby_pomocnicze.md). Niski błąd dopasowania do zmierzonego już obrotu kamery nie mówi, jak trafnie przewidzielibyśmy ten obrót.

## Sprawdzenie rachunku z podrozdziałów 2.6 i 7.7

Z katalogu głównego repozytorium uruchom w Pythonie 3 z NumPy i Matplotlib

```bash
python3 praca/teoria/geometria.py
```

[Skrypt](teoria/geometria.py) najpierw czyta [test projekcji](../camera_projection.csv). W tym pliku zachował się rzut wyznaczony z transformacji TF w chwili obrazu. Do oszacowania samego mnożnika we wzorze na przesunięcie przyjmuję nominalną głębokość 4,86 m. Potem dla każdej z 36 prób odtwarzam wartość kolumny projekcja_px z [zestawienia serii](faza/seria_01/proby.csv) i powtarzam rachunek dla środka elipsy. Porównanie dotyczy median współrzędnych z ostatniej sekundy. To dodatkowe obliczenie po zakończeniu doświadczenia. Protokół i kryterium centrowania pozostały bez zmian.

## Dokumentacja stanowiska

- [T. Foote, Clock and Time](https://design.ros2.org/articles/clock_and_time.html), części ROS Time i Default Time Source. Wyjaśnia działanie zegara symulacji i ograniczenia dystrybucji czasu.
- [Image.msg](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Image.msg), komentarz przy nagłówku. Znacznik powinien opisywać akwizycję. Nie gwarantuje synchronizacji wszystkich strumieni.
- [CameraInfo.msg](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/CameraInfo.msg), opis macierzy K oraz układu optycznego. Do geometrii obrazu i interpretacji ogniskowej w pikselach.
- [gz_ros2_control](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html), sekcja Position Command Interface. Do interpretacji równania prędkości zadanej w podrozdziale 2.8. Wzór podany w dokumentacji dotyczy interfejsu pozycyjnego. Nie określa momentu napędowego. Lokalna wersja pakietu podczas pilotażu to 1.2.17.

## Zasada uzupełniania

Dla każdego źródła odnotowuję identyfikator DOI lub adres dokumentacji, zakres lektury i tezę, którą można poprzeć. Numer strony konkretnego twierdzenia wpisuję po sprawdzeniu pełnego tekstu. Publikacje naukowe służą do dyskusji metod, dokumentacja do opisu implementacji. Odwołania do publikacji podają nazwisko i rok, a do dokumentacji nazwę specyfikacji, interfejsu lub programu.

## Geometria i plan serii głównej

1. **T. Foote i M. Purvis**, [REP 103, Standard Units of Measure and Coordinate Conventions](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst). W Coordinate Frame Conventions porównaj osie korpusu oraz ramki z przyrostkiem optical. Ułatwia sprawdzenie znaków współrzędnych. Ta konwencja nie określa parametrów kalibracji naszej kamery.
2. **Gazebo Sim 8**, [funkcja worldPose](https://gazebosim.org/api/sim/8/namespacegz_1_1sim.html) oraz [Create System Plugins](https://gazebosim.org/api/sim/8/createsystemplugins.html). Wyszukaj worldPose i ISystemPostUpdate. Uzasadniają sposób pobrania stanu encji sensora po kroku symulacji. Stan encji i chwila renderowania klatki są różnymi obserwacjami.
3. **NIST/SEMATECH**, [e-Handbook of Statistical Methods, 5.3.3.2. Randomized block designs](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm). Zobacz opis losowania kolejności wewnątrz bloków. U nas blokiem jest jedno uruchomienie Gazebo, a w każdym bloku pojawiają się wszystkie kombinacje czynników. To zastosowanie zasady planowania doświadczeń. Liczba trzech uruchomień jest decyzją projektową, nie rekomendacją NIST.

## Współrzędne środka piksela

- [OpenCV, connectedcomponents.cpp](https://github.com/opencv/opencv/blob/4.6.0/modules/imgproc/src/connectedcomponents.cpp#L140-L156). W wersji 4.6.0 w wierszach 140–156 widać sumowanie indeksów i obliczanie współrzędnych środka. Do sprawdzenia lokalnej wersji 4.6.0 służy test masek w [test_weryfikacja.py](weryfikacja/test_weryfikacja.py).
- [Khronos Group, specyfikacja GLSL](https://github.com/KhronosGroup/GLSL/blob/main/chapters/variables.adoc). Odszukaj opis gl_FragCoord i pixel_center_integer. Wynika z niego, skąd bierze się pół piksela w domyślnych współrzędnych okna. Kierunek pionowej osi obrazu trzeba rozpatrywać osobno. Sam opis standardu nie przesądza, jakie przekształcenia wykonano do chwili przekazania obrazu do ROS. Dlatego w [kontroli osi](weryfikacja/kontrola_osi.py) porównuję położenie symetrycznej figury z rzeczywistym komunikatem CameraInfo.

## Lektura po zakończeniu pomiarów

**D. Henriksson i T. Olsson (2004).** [Artykuł w repozytorium Lund](https://lucris.lub.lu.se/ws/portalfiles/portal/4604636/625604.pdf), [DOI](https://doi.org/10.1109/RTTAS.2004.1317282). We wzorze (7) odszukaj wielkość T_tot. Autorzy uwzględniają liczbę kamer i punktów detekcji krawędzi. W moim pomiarze liczba kamer i sposób segmentacji są stałe. Zadanie minimum 200 ms nie oznacza, że detekcja trwała 200 ms. To uzasadnia nazwanie zmiennej w tytule pracy wiekiem obrazu.

**M. Haage (2010).** [Rozprawa doktorska, rozdział 2](https://fileadmin.cs.lth.se/cs/Personal/Mathias_Haage/phdthesis_mathias_C5.pdf), część 2.2, s. 17, równanie (2.1). [Opis rozprawy w katalogu uczelni](https://www.lunduniversity.lu.se/publication/f8260536-2278-4c13-a2fb-067de37e6508). Porównaj przeliczenie obserwacji na rytm próbkowania regulatora z interpolacją w [obliczeniu pomocniczym](Proby_pomocnicze.md). W analizie zapisanych danych znam pozycję z klatki po decyzji. Sterownik w chwili decyzji nie ma do dyspozycji takiej informacji. Rozprawa zawiera omówienie pracy Bengtssona i współautorów z 2002 r. Obu źródeł nie traktuję jako niezależnych potwierdzeń tego samego wyniku.

**M. M. Khan i współautorzy (2026).** [Artykuł w Journal of Robotics](https://onlinelibrary.wiley.com/doi/full/10.1155/joro/9230273), część 3.3, tabela 6 i opis rysunku 14. Oddzielnie omówiono czasy przetwarzania oraz czas regulacji w paśmie 5%. W podrozdziale 2.3 pokazuję konsekwencję przyjęcia tolerancji względnej na przykładzie własnych odchyleń. Nie porównuję bezpośrednio czasu chwytania z czasem centrowania ani nie sumuję średnich czasów etapów z tabeli 6.

### Czas zdjęcia, czas decyzji i czas wykonania ruchu

**L. E. Weiss (1984).** [Raport CMU-RI-TR-84-16](https://www.cs.cmu.edu/~lew/PUBLICATION%20PDFs/TECH%20REPORTS/CMU-RI-TR-84-16.pdf#page=53), części 2.4.2.1 i 2.4.2.2. Zwróć uwagę na warunek aktualizacji zadania. Czy program czeka, aż poprzedni ruch się skończy? W naszych próbach termin wynika z zegara. To, że w większości przypadków decyzja przypadała po zakończeniu rampy, wynika z dobranych czasów. Program nie żądał potwierdzenia postoju.

**B. Kadmiry i P. Bergsten (2004).** [Artykuł autorów, część II](https://www.ida.liu.se/divisions/aiics/publications/ISIC-2004-Robust-Fuzzy-Gain.pdf#page=2). Porównaj ich sygnał wejściowy z tym, co wysyła nasz program. Autorzy rozpatrują prędkości kątowe i niepewność czasu próbkowania. W naszej pracy zmieniamy regułę odczytu zdjęcia przy stałym planie decyzji. Nie wykazujemy stabilności układu przy zmiennym okresie.

**C. Drioli i G. L. Foresti (2015).** [Opis metody i streszczenie wydawcy](https://www.sciencedirect.com/science/article/pii/S0923596515001289). Na kartce zaznacz chwile rejestracji, odebrania, wyświetlenia i wykorzystania obrazu. Do decyzji programu w Gazebo nie potrzeba wyświetlacza. Różnicy między czasem decyzji i czasem zdjęcia nie można podpisać jako opóźnienie toru wyświetlania ani USB.

**J. Bengtsson, M. Haage i R. Johansson (2002).** [Streszczenie wydawcy](https://www.sciencedirect.com/science/article/pii/S1474667017339460), [dane w Lund](https://portal.research.lu.se/en/publications/variable-time-delays-in-visual-servoing-and-task-execution-contro-2/). Autorzy oceniali przewidywanie położenia przy nieregularnych aktualizacjach. Na naszym stanowisku późniejsza klatka kontrolna służy wyłącznie do odtworzenia zdarzeń. Zastanów się, których informacji z analizy po pomiarze sterownik nie mógł mieć w chwili decyzji.

### Zakres bibliografii

Stan na 29 grudnia 2026 r. W pracy i pliku BibTeX znajduje się 16 publikacji, w tym raport i rozprawa, oraz 10 pozycji dokumentacyjnych i metodycznych. Dla wcześniejszych pozycji zachowano notatki z kontroli z 27 grudnia. Dla Weissa oraz Kadmiry’ego i Bergstena sprawdzono wskazane fragmenty tekstu. W przypadku artykułów Drioliego i Forestiego oraz Bengtssona i współautorów porównanie ograniczono do informacji dostępnych w streszczeniach i opisach wydawcy. Nie przeprowadzono ponownej lektury wszystkich publikacji od początku do końca.

### Lektura dodatkowa poza bibliografią pracy

**O. Tahri i F. Chaumette (2005)**. [Point-Based and Region-Based Image Moments for Visual Servoing of Planar Objects](https://doi.org/10.1109/TRO.2005.853500). Zakres obejmuje momenty punktów i obszarów. Wyprowadzenie w podrozdziale 2.6 wykorzystuje jedynie definicję środka obszaru.

**M. Günzel i współautorzy (2023)**. [On the Equivalence of Maximum Reaction Time and Maximum Data Age for Cause-Effect Chains](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ECRTS.2023.10). Na [s. 10:2](https://drops.dagstuhl.de/storage/00lipics/lipics-vol262-ecrts2023/LIPIcs.ECRTS.2023.10/LIPIcs.ECRTS.2023.10.pdf) autorzy zastrzegają, że rozpatrują równoważność po pierwszym pełnym przejściu danych przez łańcuch. Przed porównaniem dwóch miar czasu zaznacz ich początek i koniec. W naszej pracy chwila wykonania zdjęcia, decyzja i potwierdzenie centrowania to trzy odrębne zdarzenia.
