# Jak zrozumieć doświadczenie z opóźnieniem obrazu

Na początek otwórz [wykres](opoznienia/seria_01/przebiegi.png), [decyzje w bloku 1](opoznienia/seria_01/decyzje_1.csv) oraz [zestawienie prób](opoznienia/seria_01/wyniki.csv). Wybierz drugą próbę pierwszego bloku. W tabeli decyzji odpowiada mu siedem wierszy o numerze próby 2.

## 1. Co mierzy kamera

Dla obrazu 1280 × 720 punkt główny z CameraInfo wynosi (640, 360) px. Detektor wyznacza środek turkusowego obszaru. Różnice względem punktu głównego zapisujemy jako du i dv. Odległość od środka obrazu to długość wektora tych różnic.

$$
e = \sqrt{du^2 + dv^2}
$$

W drugiej decyzji próby 2 składowe wyniosły 1,971 i 2,573 px. Po podstawieniu otrzymasz 3,24 px. Program przyjmuje wynik do 4 px za wystarczający. Próg dotyczy promienia koła. Gdy obie składowe wynoszą 3 px, wynik to 4,24 px i próg jest przekroczony.

## 2. Jak stara jest informacja

W tej samej decyzji czas zegara symulacji wynosił 21,385 s. Sterownik użył obrazu z chwili 21,154 s oraz odczytu przegubów z 21,380 s. Odejmij czasy.

| Wielkość | Obliczenie | Wynik |
|---|---|---:|
| Wiek obrazu | 21,385 − 21,154 | 231 ms |
| Wiek stanu przegubów | 21,385 − 21,380 | 5 ms |
| Różnica czasu pomiarów | 21,380 − 21,154 | 226 ms |

W pliku źródłowym wszystkie czasy są w nanosekundach. Aby otrzymać milisekundy, różnicę dzielimy przez milion. Wiek 231 ms obejmuje wybór starszego obrazu. Nie jest to pomiar przepustowości sieci ani czasu działania OpenCV.

## 3. Dlaczego nieruchomy znacznik zmienia pozycję

Kiedy obraca się kamera, obraz nieruchomego znacznika przesuwa się na matrycy. W chwili wykonania wybranego zdjęcia błąd wynosił 3,24 px. Na ostatniej zarejestrowanej klatce o czasie nie późniejszym niż decyzja wynosił już 5,67 px. Przy kolejnej decyzji, około 1,8 s później, program zlecił korektę. Sprawdź kolumnę wynik w trzecim wierszu próby 2.

Teraz odszukaj próbę 3. Tam starszy obraz wskazywał 8,69 px, podczas gdy klatka kontrolna wskazywała 2,28 px. Ten sam mechanizm może więc zarówno odroczyć potrzebną korektę, jak i spowodować dodatkowy ruch. Przekroczenie progu w pojedynczej klatce nie rozstrzyga jeszcze, czy układ się ustalił.

## 4. Jak czytać czas centrowania

W pierwszej próbie kamera weszła do pasma po 1,532 s. Można to potwierdzić dopiero po odczekaniu co najmniej 1,8 s i sprawdzeniu kolejnych klatek. W tabeli podajemy czas początku takiego odcinka. Przerwa w obserwacji może wydłużyć pomiar nawet przy nieruchomej kamerze. Porównaj kolumny wejscie_s i wejscie_100ms_s.

Dla tej samej próby błąd na końcu może być mniejszy niż w innej próbie, choć proces trwał dłużej. Dlatego osobno oceniamy czas, liczbę poleceń i dokładność końcową. Użycie samego błędu końcowego ukryłoby dodatkowe ruchy.

## 5. Pytania kontrolne przed rozmową z promotorem

- **Czy 30 Hz oznacza 30 korekt na sekundę?** Kamera generuje około 30 obrazów na sekundę, a decyzje zapadają co 1,8 s. W jednym okresie sterownik otrzymuje nominalnie około 54 obrazów.
- **Czy opóźnienie zawsze pogarsza wynik?** Przy nieruchomej kamerze i nieruchomym znaczniku kolejne obrazy mogą być prawie identyczne. Znaczenie ma to, jak zmieniła się scena między pomiarem a decyzją.
- **Czy 300 ms to granica stabilności?** Nie. Przetestowaliśmy trzy warianty jednego sterownika. Nie wyznaczaliśmy granicy stabilności.
- **Czy zebraliśmy tysiące niezależnych doświadczeń?** Nie. Kolejne obrazy przedstawiają ten sam ruch. Porównujemy próby w trzech oddzielnych uruchomieniach.
- **Czy znamy rzeczywisty błąd fizycznego urządzenia?** Wynik dotyczy modelu. Położenie przegubów i geometria pozwalają sprawdzić wynik bez detektora, ale nie zastępują pomiaru sprzętowego.

Dalsza lektura jest opisana w [notatkach bibliograficznych](Literatura.md). [Instrukcja odtworzenia](opoznienia/README.md) wyjaśnia znaczenie wszystkich kolumn.
