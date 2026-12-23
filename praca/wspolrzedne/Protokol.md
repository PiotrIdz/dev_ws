# Wpływ konwencji współrzędnych na centrowanie w zamkniętej pętli

Plan uzupełniający po analizie wcześniejszych 48 prób. Wybieram warunek, w którym przeliczenie zapisanych drugich decyzji zmieniało stronę progu we wszystkich trzech powtórzeniach. To celowo wybrany przypadek graniczny. Dane wcześniejsze nie wchodzą do nowych par.

## Pytanie

Czy po ujednoliceniu współrzędnych od pierwszej decyzji zmieni się zachowanie przy drugiej decyzji, czas centrowania i końcowy kąt osi? Czy w obu wersjach pozostanie różnica czasu między zdjęciem wybranym z minimalnym wiekiem 200 ms i najnowszym dostępnym obrazem?

## Plan przed rejestracją

Trzy oddzielne uruchomienia Gazebo. W każdym cztery osobne ruchy od tego samego ustawienia początkowego. Wariant A zachowuje obliczenia pierwotne. Wariant B dodaje do obu indeksów środka obszaru po 0,5 px i odejmuje współrzędne punktu głównego z CameraInfo. Przeliczenie obejmuje ocenę progu i wyznaczenie obu poprawek od pierwszej decyzji. W obu wersjach zapisane du i dv są surowymi odchyleniami wobec (640, 360) px. Dodatkowo rejestruję odchylenia użyte w decyzji oraz wersję.

W każdej wersji porównuję najnowszy dostępny obraz i minimalny wiek 200 ms. Kolejność czterech kombinacji losuję w bloku ziarnem 1600 plus numer bloku. Odchylenie +0,2 rad w dotychczasowym kierunku, faza 75 ms, znacznik middle, kamera 1280 × 720, podstawa na wysokości 0 m. Czas trajektorii 1,5 s, siedem decyzji co 1,8 s, próg 4 px i obserwacja 12 s. Odtwarzam pozycję początkową i czekam na ustalenie przed każdą próbą.

## Ocena

Główna miara to czas wejścia do pasma kątowego arctan(4/1108,7654) z odczytu kierunku kamery w Gazebo, potwierdzony przez 1,8 s. Wybieram wspólne odniesienie niezależne od indeksowania obrazu. Drugą miarą jest mediana błędu kątowego w ostatniej sekundzie. Sprawdzam także czasy z całego zapisu detekcji dla obu wersji w jednakowej konwencji B, z limitem przerwy 2/30 s i kontrolnie 100 ms. Brak detekcji przerywa potwierdzanie. Brak wejścia pozostaje bez wyniku czasu.

W każdym bloku obliczam B minus A przy tym samym wariancie wieku oraz starszy minus najnowszy w obrębie wersji. Podaję wyniki par, medianę i zakres. Dla każdej drugiej decyzji porównuję ocenę sterownika z dwiema klatkami sąsiadującymi według czasu, ocenionymi wspólnie w konwencji B. Odroczenie oznacza brak korekty przy obu pomiarach kontrolnych powyżej progu. Rozbieżne strony progu, brak detekcji lub luka większa od 2/30 s oznaczają brak rozstrzygnięcia. Sprawdzam również liczbę publikacji, fazę, rzeczywiste czasy klatek i stanów oraz zgodność poleceń z wersją programu.

Odchyłkę od fazy większą niż 10 ms oznaczam, zachowując próbę. Awarię startu lub niekompletną rejestrację dokumentuję i powtarzam cały uszkodzony blok. Nie odrzucam prób ze względu na rezultat. Trzy bloki służą do porównania opisowego. Nie zakładam identycznego rzeczywistego wieku zdjęć w parze ani możliwości oszacowania częstości zjawiska w innych konfiguracjach.
