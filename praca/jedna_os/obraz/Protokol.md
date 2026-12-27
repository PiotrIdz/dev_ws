# Obrót w azymucie z zapisem obrazu w Gazebo

Plan ustalony przed nową serią. Rozwinięcie [punktów 1–5 oceny](../Ocena.md). Wcześniejsze wyniki z zapisu przegubów i prób dwuosiowych są znane.

## Co sprawdzam

O ile zmieni się pozioma współrzędna nieruchomej turkusowej kuli, gdy w chwili 1,80 s od wydania komendy zastąpię ostatnią odebraną klatkę ostatnią dostępną 200 albo 300 ms wcześniej? Osobno sprawdzam, co w tych samych warunkach pokaże szybszy obrót, po którym kamera dłużej stoi. Brak sprzężenia obrazu z napędem. Jednostką obserwacji jest jeden obrót, oba odstępy pochodzą z tego samego zapisu.

## Warunki i kolejność

Gazebo Sim, model z rozdziału 3, 1280 × 720, nominalnie 30 Hz. Najpierw ustawienie elewacji kamery na 0,139 rad i azymutu na −0,090 rad. Po ustaleniu pozycji tylko azymut zmienia się o +0,100 rad do +0,010 rad. Stała elewacja drugiego przegubu 0 rad. Warunek A trwa 1,50 s, B 0,75 s. Każdy ruch to osobne uruchomienie. Powrót do położenia początkowego i postój służą kontroli, nie są powtórzeniami. Po min. 3 s od komendy przygotowawczej rejestruję co najmniej 10 s postoju na początku, następnie ruch i 10 s postoju od trzeciej sekundy po komendzie. Współrzędne liczę dotychczasowym detektorem. Zachowuję pełne klatki w oknie od −1 do +3 s, znaczniki czasu, detekcje i stan osi. Poza tym oknem wystarczą współrzędne i czasy.

Najpierw próba A przy fazie 15 ms. Jeżeli przy 1,80 s oba przesunięcia są nie większe niż 95. percentyl na postoju lub wszystkie porównywane zdjęcia pochodzą z postoju, kończę na pilotażu. W przeciwnym razie wykonuję próbę kontrolną B i pięć bloków AB, BA, BA, AB, AB. Próby wstępne pozostają osobno. Faza wysłania względem cyklu obsługi żądań w pilotażu wynosi 15 ms, a w kolejnych blokach 15, 75, 45, 75 i 15 ms. To kontrolowane zróżnicowanie oczekiwania na początek rampy. Zapisuję rzeczywistą fazę. Każdy blok ma tę samą fazę dla obu ruchów. Nie szacuję rozkładu faz w pracy urządzenia.

## Ocena

Zerem jest odczyt zegara ROS tuż przed publikacją. Za odbiór przyjmuję wejście do funkcji obsługi obrazu w tym samym czasie symulacji. Osobno zachowuję znacznik zdjęcia z nagłówka. Czas odbioru obciąża m.in. kolejka callbacków i aktualizacja zegara. Używam ostatniego wiersza o czasie odbioru nie późniejszym niż ustalony termin, bez interpolacji i zastępowania nieudanej detekcji. Sprawdzam także przesunięcie terminu o ±33 333 333 ns. Podaję faktyczne odstępy odbioru i zdjęć. Dzielę bezwzględną zmianę poziomej współrzędnej przez bezwzględną różnicę median z postojów [−10,0) i [3,13) s. Na każdym postoju przesuwam termin oceny po klatkach od 300 ms po początku okna i liczę 95. percentyl dla każdego odstępu oddzielnie. Porównuję z większą z dwóch wartości. To kontrola tła, nie test istotności.

Wymagam widocznego znacznika, prawidłowej kolejności czasu, potwierdzonego położenia początkowego i końcowego z tolerancją 0,0005 rad, niezmiennej elewacji w tych granicach i objęcia wszystkich okien. W przedziale od −0,5 do +2,4 s kontroluję luki między zdjęciami i odbiorami powyżej 2/30 s. Zgłaszam je także poza tym przedziałem. Braki techniczne dokumentuję, przy niepełnym zapisie powtarzam blok. Nie odrzucam wyników ze względu na wielkość przesunięcia. Pokazuję każdą próbę, medianę i zakres w obrębie wariantu. Nie traktuję klatek jako niezależnych powtórzeń. Nie badam czasu centrowania ani zwłoki USB.
