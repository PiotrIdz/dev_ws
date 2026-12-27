# Próby pomocnicze i kontrola geometrii

Poniższe wyniki zachowuję jako dokumentację stanowiska. Nie wchodzą do porównań czasu centrowania. W pierwszej próbie zmieniałem piksele na jednym zdjęciu. W drugiej sprawdzałem pozycjonowanie bez sprzężenia wizyjnego. Ostatnie obliczenie dotyczy przesunięcia znacznika po znanym obrocie kamery.

## Zmiana wskazania detektora po zakłóceniu jednego zdjęcia

### Przygotowanie obrazów

Do sprawdzenia, o ile może się przesunąć środek obszaru po dodaniu zakłóceń, wybrałem jedną klatkę z trzema znacznikami. Dzięki temu w każdym porównaniu krawędzie znaczników wypadały w tych samych miejscach względem siatki pikseli.

![Klatka odniesienia z symulatora](pilotaz/klatka.png)

Klatka odniesienia z trzema znacznikami. Źródło własne, Gazebo Sim.

Jedną kopię obrazu pozostawiłem bez rozmycia, drugą rozmyłem filtrem Gaussa o odchyleniu standardowym 3 px. Do każdej składowej RGB dodałem szum gaussowski o średniej zero i odchyleniu standardowym równym 0, 15, 30, 45 lub 60 poziomów skali ośmiobitowej. Wyniki zaokrągliłem i ograniczyłem do przedziału od 0 do 255. Podane odchylenia dotyczą szumu przed tym ograniczeniem. Zakres dobrałem do sprawdzenia detektora przy coraz silniejszych zakłóceniach, bez kalibracji względem konkretnej matrycy.

Dla czterech niezerowych poziomów szumu użyłem po 20 realizacji. W obu wariantach rozmycia powtarzałem te same ziarna generatora od 0 do 19. Po doliczeniu dwóch obrazów bez szumu otrzymałem 162 wersje jednej klatki. Na każdej wyznaczyłem położenie trzech znaczników, co dało 486 wyników detekcji.

Za punkt odniesienia przyjąłem środek wyznaczony przez ten sam detektor na obrazie bez zakłóceń. Dla każdego znacznika obliczyłem pierwiastek ze średniej kwadratów odległości od punktu odniesienia.

$$
D_{\mathrm{RMS}}=\sqrt{\frac{1}{N}\sum_{i=1}^{N}[(u_i-u_{\mathrm{ref}})^2+(v_i-v_{\mathrm{ref}})^2]}.
$$

Współrzędne $(u_{\mathrm{ref}},v_{\mathrm{ref}})$ oznaczają wynik detekcji na niezakłóconym obrazie, a $(u_i,v_i)$ wynik dla i-tej realizacji zakłócenia. Liczba $N$ oznacza liczbę obrazów z wynikiem detekcji w danym wariancie. Miara opisuje zmianę wskazania względem obrazu wejściowego. Stały błąd detektora obecny również na obrazie odniesienia może pozostać niewidoczny.

### Przesunięcie środka obszaru

Detektor zwrócił współrzędne we wszystkich 486 przypadkach. W tabeli zestawiłem skrajne poziomy szumu. Trzy ostatnie kolumny zawierają wartości RMS przesunięcia w pikselach.

Przesunięcie środka obszaru względem detekcji na klatce odniesienia [px]. Źródło własne.

| Rozmycie [px] | Odchylenie szumu | Różowy | Turkusowy | Żółty |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0,000 | 0,000 | 0,000 |
| 0 | 60 | 0,144 | 0,176 | 0,165 |
| 3 | 0 | 0,080 | 0,084 | 0,119 |
| 3 | 60 | 0,221 | 0,292 | 0,306 |

![Przesunięcie środka dla pięciu poziomów szumu](pilotaz/wykres.png)

Przesunięcie środka znacznika względem detekcji na obrazie odniesienia. Źródło własne.

Przy rozmyciu 3 px i odchyleniu standardowym szumu 60 największe przesunięcie średniokwadratowe uzyskałem dla żółtego znacznika (0,306 px). Dla turkusowego, którego użyłem w dalszych badaniach, wyniosło ono 0,292 px. W próbach centrowania nie dodawałem tych zakłóceń. Wartość 0,292 px nie jest oszacowaniem niepewności pomiaru dla poruszającej się kamery.

Porównanie dotyczy jednego ujęcia. Widoczne na nim znaczniki różnią się jednocześnie barwą, średnicą w obrazie i położeniem w kadrze. Wpływu każdej z tych cech z osobna nie da się ustalić na podstawie tej próby.

## Odpowiedź przegubów po zmianie obciążenia

W kolejnym doświadczeniu sprawdziłem, czy po dociążeniu modułu optycznego wzrośnie uchyb nadążania. Jako punkt odniesienia przyjąłem pomiar 04 z rampą 0,75 s (A1). W pomiarze 05 zwiększyłem masę korpusu z 10 do 20 kg i podwoiłem wszystkie trzy główne momenty bezwładności względem jego środka masy (B). W pomiarze 06 przywróciłem pierwotne parametry (A2). Dzięki temu różnicę po dociążeniu mogłem porównać z różnicą między dwoma uruchomieniami tego samego modelu. W każdej serii wykonałem po trzy powtórzenia dla każdej osi i amplitudy.

Kamera i dalmierz ważyły łącznie 0,5 kg. Po scaleniu części połączonych na stałe Gazebo podawało masę zespołu 20,5 kg w B i 10,5 kg w A2. Dla A1 zachował się opis modelu bez osobnego odczytu masy. Z twierdzenia Steinera wyznaczyłem moment bezwładności zespołu względem osi elewacji. Po dociążeniu wzrósł on z 0,09238 do 0,17368 kg·m², czyli o około 88%. Środek masy korpusu leży na osi elewacji, dlatego zwiększenie jego masy nie zmieniło momentu siły ciężkości względem tej osi.

Błąd nadążania przed zmianą obciążenia, po zmianie i po przywróceniu modelu. Źródło własne.

| Oś i kąt | RMS A1 [mrad] | RMS B [mrad] | RMS A2 [mrad] | B względem średniej A1 i A2 [mrad] |
|---|---:|---:|---:|---:|
| Azymut 0,1 rad | 5,721 | 5,726 | 5,727 | +0,002 |
| Azymut 0,2 rad | 11,450 | 11,458 | 11,457 | +0,004 |
| Elewacja 0,1 rad | 5,717 | 5,717 | 5,719 | −0,001 |
| Elewacja 0,2 rad | 11,439 | 11,435 | 11,455 | −0,012 |

![Rozrzut błędu nadążania dla dwóch mas korpusu](dynamika/obciazenie.png)

Punkty przedstawiają kolejne powtórzenia, poziome kreski oznaczają średnie. Zakresy pionowe zawężono, aby uwidocznić rozrzut. Źródło własne.

Największą różnicę między B a średnią z A1 i A2 otrzymałem dla obrotu w elewacji o 0,2 rad. Po dociążeniu RMS był mniejszy o 0,012 mrad. Tymczasem między dwoma pomiarami bez dociążenia różnica wyniosła 0,017 mrad. Wartości obliczyłem przed zaokrągleniem średnich w tabeli. Również w pozostałych trzech warunkach zmiana po dociążeniu była mniejsza niż różnica między A1 i A2. Dla czasu narastania i czasu regulacji różnice między B a średnią z A1 i A2 nie przekroczyły 2,2 ms.

Sprawdziłem również pierwsze 100 ms po zakończeniu rampy. Dla elewacji o 0,2 rad średni błąd bezwzględny w B był mniejszy o 0,238 mrad od średniej z A1 i A2, gdy za koniec rampy przyjąłem pierwszą próbkę osiągającą poziom docelowy z tolerancją 0,000001 rad. Po wyznaczeniu tej chwili z prostej dopasowanej do środkowej części referencji (20–80% amplitudy) różnica zmalała do 0,005 mrad. Wynik w krótkim oknie zależy więc od synchronizacji. Nie ma podstaw, aby przypisać tę poprawę dociążeniu.

W zarejestrowanych położeniach nie znalazłem wyraźnego wpływu dociążenia. Do wykonania tego samego ruchu cięższy moduł mógł wymagać większego momentu napędowego, którego nie mierzyłem. Ponieważ w jednej serii zmieniłem równocześnie masę i momenty bezwładności, nie mogę też ocenić wpływu każdego z tych parametrów z osobna.

## Zależność przesunięcia od zarejestrowanego obrotu

Po obejrzeniu części danych sprawdziłem, jak dokładnie można opisać przesunięcie znacznika między rejestracją obrazu a drugą decyzją. Obliczałem odległość między dwoma położeniami znacznika w obrazie. Różnica ich odległości od środka kadru pominęłaby na przykład przejście na przeciwną stronę środka przy tej samej odległości. Położenie w chwili decyzji interpolowałem z sąsiednich klatek odległych od siebie najwyżej o 33 ms.

Metodą najmniejszych kwadratów dopasowałem dwie proste z wyrazem wolnym. W pierwszym przypadku zmienną objaśniającą był wiek zdjęcia, w drugim kąt obrotu osi kamery od chwili wykonania zdjęcia do decyzji. Do dopasowania używałem 24 prób z dwóch bloków, a do sprawdzenia pozostałych 12. Każdy blok raz służył do sprawdzenia. Średni błąd bezwzględny wynosił od 3,10 do 3,46 px dla wieku zdjęcia i od 0,041 do 0,046 px dla obrotu osi.

![Zależność przesunięcia środka od wieku zdjęcia i obrotu kamery](faza/seria_01/przesuniecie.png)

Po jednym punkcie z drugiej decyzji każdej próby. Niektóre punkty nakładają się. Źródło własne.

Obrót wykorzystany w obliczeniach znałem dopiero w chwili decyzji. Mniejszy błąd drugiego dopasowania potwierdza związek między ruchem kamery a przesunięciem nieruchomego znacznika w kadrze. Nie sprawdzałem w ten sposób, czy da się przewidzieć ten ruch w chwili wykonania zdjęcia.

Dane i skrypty znajdują się w katalogach [pilotaz](pilotaz/pomiar.py), [dynamika](dynamika/obciazenie.py) i [faza](faza/kontrola.py). Oznaczenia A1, B i A2 w próbie z obciążeniem odnoszą się do parametrów mechanicznych. Porównanie wersji programu w rozdziale 9 pracy przeprowadziłem przy stałej masie.
