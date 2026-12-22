# Weryfikacja po serii głównej

Plan zapisałem po analizie 36 wcześniejszych prób, przed rejestracją nowych. W poprzedniej serii mediana różnicy między detekcją a rzutem punktu w ostatniej sekundzie wyniosła około −0,51 i −0,55 px. Stąd hipoteza, że główną część różnicy wyjaśnia przypisanie środkom pikseli współrzędnych całkowitych w detektorze i połówkowych w rzucie na prostokąt obrazu.

## Plan

Trzy osobne uruchomienia Gazebo. W każdym cztery kombinacje dwóch kierunków odchylenia i dwóch sposobów wyboru zdjęcia. Wartość a wynosi +0,2 rad dla dotychczasowego kierunku oraz −0,2 rad dla przeciwnego. Pozycja początkowa w radianach wynosi (0,010 − a/√2, 0,139 − a/√2). Znak oznacza stronę startu. Porównuję najnowszy dostępny obraz z minimalnym wiekiem 200 ms. Faza nominalna 15 ms, kolejność losowana w każdym bloku z ziarnem 1200 plus numer bloku. Pozostawiam tę samą kamerę, znacznik, detektor, próg 4 px, okres 1,8 s, trajektorię 1,5 s i okno 12 s. Wybieram fazę 15 ms, bo w serii głównej przy obu fazach i odchyleniu 0,2 rad zaobserwowałem odroczenie drugiej korekty. Ten eksperyment sprawdza przeniesienie wyniku na przeciwną stronę startu.

## Porównania

1. Jak w serii głównej, liczę czas wejścia do pasma potwierdzonego przez 1,8 s, z limitem przerwy 2/30 s oraz kontrolnie 100 ms. Brak potwierdzenia pozostawiam bez wyniku czasu. Dla każdej strony podaję trzy sparowane różnice czasu (200 ms względem najnowszego obrazu), ich medianę, stan drugiej decyzji względem dwóch sąsiednich klatek i końcowy kąt z Gazebo. Sprawdzam, czy po obu stronach w każdym bloku powtórzy się odroczenie. Zachowuję wyniki przeciwne i niejednoznaczne, braki detekcji i oznaczenia odchyłki fazy ponad 10 ms. Przerwaną technicznie rejestrację powtarzam w całości dla danego bloku.
2. Dla 300 ms przed pierwszą decyzją i ostatniej sekundy porównuję mediany współrzędnych detekcji i projekcji idealnej sylwetki z przegubów. Podaję różnice ze znakiem i długości przed oraz po dodaniu do detekcji stałego wektora (0,5, 0,5) px. Bez dopasowania do nowych danych. Sprawdzam, czy mediana długości maleje w każdym z czterech zestawień strony i okna. Sprawdzam dodatkowo wpływ zmiany współrzędnych na stronę progu przy drugiej decyzji. Obliczenie wykonuję wyłącznie na zapisach, bez zmiany sterownika.
3. Dodatkowo sprawdzam w symulacji obraz symetrycznego obiektu dokładnie na osi kamery, przy znanym punkcie głównym. Porównuję wynik detektora ze środkiem zakresu indeksów i połową wymiarów obrazu. Jeżeli różnica znika przy zmianie konwencji, będzie to kontrola wyjaśnienia niezależna od kinematyki gimbala. Sprawdzam też maskę o znanych indeksach bez renderowania.

Jednostką porównania jest próba w bloku. Wielokrotna obserwacja tego samego obrazu nie zwiększa liczby niezależnych powtórzeń. Nie szacuję dokładności fizycznej kamery ani skutków pracy innego regulatora.
