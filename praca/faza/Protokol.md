# Seria główna. Protokół przed pomiarem

Pytanie główne dotyczy powtarzalności wpływu wieku obrazu po zmianie fazy początku próby. Przez fazę rozumiem czas od ostatniego wywołania sterownika przegubów do pierwszej decyzji wizyjnej. Okres sterownika wynosi nominalnie 100 ms. Przy fazie 15 ms do następnego wywołania pozostaje około 85 ms, przy 75 ms około 25 ms. Różnica może zmienić etap ruchu widoczny na wybranym obrazie. Rejestruję też położenie początku względem klatek kamery, ale nie steruję niezależnie jej zegarem.

## Projekt

Trzy oddzielne uruchomienia Gazebo. W każdym pełne skrzyżowanie dwóch odchyleń 0,1 i 0,2 rad, trzech minimalnych wieków 0, 200 i 300 ms oraz dwóch faz 15 i 75 ms. Razem 36 prób bez włączania danych pilotażowych. Kolejność losowana osobno w blokach przy ustalonych ziarnach 801, 802, 803. Stały znacznik turkusowy, wysokość podstawy 0 m, te same pozycje początkowe, detektor, próg i sterownik co w pilotażu. Po ustaleniu pozycji bufor obejmuje co najmniej 300 ms. Przed pierwszą decyzją sprawdzam wstecz 300 ms zarejestrowanych klatek jako kontrolę nieruchomej kamery.

## Kryteria

- Główna miara to początek pierwszego odcinka o błędzie do 4 px trwającego co najmniej 1,8 s. Okno 12 s, przerwa ponad 2/30 s lub brak detekcji zeruje licznik. Bez potwierdzenia wynik pozostaje nieokreślony, raportuję liczbę takich prób. Dodatkowo przeliczam z limitem przerwy 100 ms.
- W każdym bloku i każdej fazie porównuję czas z najnowszym obrazem z czasami dla 200 i 300 ms. Podaję różnice sparowane, ich mediany i rozstęp. Sprawdzam, czy w każdym bloku dla 0,2 rad i 200 ms występuje odroczenie korekty, a dla 0,1 rad i 300 ms dodatkowy ruch. Przeciwne wyniki pozostają w analizie. Nie testuję statystycznie stabilności ani równoważności.
- Kontrole dodatkowe obejmują rzeczywisty wiek obrazu i stanu, odstęp od ostatniego cyklu kontrolera, liczbę poleceń, drugą decyzję względem klatek sąsiednich, kąt z pozy kamery w Gazebo oraz jego różnicę względem obliczeń z przegubów. Sprawdzam ostatnią sekundę oraz przebieg w ruchu. Odchylenie fazy powyżej 10 ms oznaczam, nie zmieniam etykiety warunku. Osobno sprawdzam wolną od luk oś czasu pozy w symulatorze.
- Kryteria techniczne obejmują komplet 7 decyzji, zgodny stan początkowy, dostępność zegara, kalibracji, obrazu oraz pozy kamery. Awarię startu lub przerwanie rejestracji dokumentuję i powtarzam niekompletny blok. Nie powtarzam prób na podstawie wartości błędu ani długości centrowania. Losowanie kolejności nie zapewnia niezależności klatek. Trzy powtórzenia to badanie opisowe konkretnego modelu.
