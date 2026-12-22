# Literatura do pracy

[Plik BibTeX do importu w Zotero](bibliografia.bib) zawiera publikacje i dokumentację techniczną. Poniżej zapisuję, do czego służy każda pozycja. Własne wyniki liczbowe pochodzą z danych eksperymentalnych. Nie przypisuję ich autorom publikacji.

## Od czego zacząć

1. **F. Chaumette, S. Hutchinson (2006)**, [Visual Servo Control. I. Basic Approaches](https://doi.org/10.1109/MRA.2006.250573), s. 82–90. [Tekst udostępniony przez autora](https://faculty.cc.gatech.edu/~seth/ResPages/pdfs/ChaHut06.pdf). Na s. 82 odszukaj definicję błędu cech obrazu i porównaj ją z naszymi kolumnami du, dv. Do rozdziału o sprzężeniu wizyjnym. W projekcie używamy uproszczonej korekty kątowej, nie odtwarzamy całego regulatora z artykułu.
2. **S. Hutchinson, G. D. Hager, P. I. Corke (1996)**, [A Tutorial on Visual Servo Control](https://doi.org/10.1109/70.538972), s. 651–670. [Kopia na stronie Johns Hopkins](https://www.cs.jhu.edu/~hager/Public/Publications/TutorialTRA96.pdf). Odszukaj omówienie opóźnień i różnych okresów próbkowania pod koniec artykułu. Do opisu drogi od wykonania zdjęcia do polecenia ruchu.
3. **J. Bengtsson, M. Haage, R. Johansson (2002)**, [Variable Time Delays in Visual Servoing and Task Execution Control](https://doi.org/10.1016/S1474-6670(17)33946-0), s. 229–234. Na podstawie abstraktu można uzasadnić rozróżnienie opóźnienia nominalnego i zmiennego. Autorzy badają inne stanowisko z poruszającym się obiektem. Przed opisaniem ich metody lub wyników trzeba przeczytać pełny artykuł. Nie przenosimy stamtąd wartości czasów do naszego pilotażu.

## Dokumentacja stanowiska

- [T. Foote, Clock and Time](https://design.ros2.org/articles/clock_and_time.html), części ROS Time i Default Time Source. Wyjaśnia działanie zegara symulacji i ograniczenia dystrybucji czasu.
- [Image.msg](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Image.msg), komentarz przy nagłówku. Znacznik powinien opisywać akwizycję. Nie gwarantuje synchronizacji wszystkich strumieni.
- [CameraInfo.msg](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/CameraInfo.msg), opis macierzy K oraz układu optycznego. Do geometrii obrazu i interpretacji ogniskowej w pikselach.
- [gz_ros2_control](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html), sekcja Position Command Interface. Do interpretacji eksperymentu ze zmianą masy i ograniczeń modelu. Lokalna wersja pakietu podczas pilotażu to 1.2.17.

## Zasada uzupełniania

Przy kolejnych doświadczeniach dopisuję źródło, identyfikator DOI lub adres dokumentacji, zakres lektury i tezę, którą można poprzeć. Numer strony konkretnego twierdzenia wpisuję po sprawdzeniu pełnego tekstu. Publikacje naukowe służą do dyskusji metod, dokumentacja do opisu implementacji. Przed oddaniem pracy trzeba ujednolicić styl cytowań w całym tekście.

## Geometria i plan serii głównej

4. **T. Foote i M. Purvis**, [REP 103, Standard Units of Measure and Coordinate Conventions](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst). W Coordinate Frame Conventions porównaj osie korpusu oraz ramki z przyrostkiem optical. Ułatwia sprawdzenie znaków współrzędnych. Ta konwencja nie określa parametrów kalibracji naszej kamery.
5. **Gazebo Sim 8**, [funkcja worldPose](https://gazebosim.org/api/sim/8/namespacegz_1_1sim.html) oraz [Create System Plugins](https://gazebosim.org/api/sim/8/createsystemplugins.html). Wyszukaj worldPose i ISystemPostUpdate. Uzasadniają sposób pobrania stanu encji sensora po kroku symulacji. Stan encji i chwila renderowania klatki są różnymi obserwacjami.
6. **NIST/SEMATECH**, [e-Handbook of Statistical Methods, 5.3.3.2. Randomized block designs](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm). Przeczytaj opis blokowania i losowania kolejności. U nas blokiem jest jedno uruchomienie Gazebo, a w każdym bloku pojawiają się wszystkie kombinacje czynników. To zastosowanie zasady planowania doświadczeń. Liczba trzech uruchomień jest decyzją projektową, nie rekomendacją NIST.
