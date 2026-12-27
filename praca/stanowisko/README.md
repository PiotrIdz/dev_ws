# Ujęcia do rysunku 2

Trzy obrazy RGB powstały 27 grudnia 2026 r. w oddzielnej sesji Gazebo Sim 8.10.0, z rendererem OGRE. Wszystkie mają ten sam czas symulacji 1,878 s. Pliki zawierają oryginalne piksele z wiadomości gz.msgs.Image zapisane bezstratnie jako PNG. W PDF zmieniono jedynie skalę wyświetlania. Współrzędne wyliczone z tych ujęć nie wchodzą do tabel pomiarowych.

W kopii świata empty.world umieszczono model z robot.urdf.xacro po konwersji do SDF oraz camera_markers.sdf. Podstawa i przeguby są w położeniu zerowym. Na potrzeby ilustracji model jest statyczny, bez wtyczek sterowania i rejestracji. Dwie dodatkowe kamery obserwują scenę z zewnątrz. Współrzędne podano w metrach, poziome pole widzenia w radianach. Przechylenie obu kamer wynosi zero.

| Plik | Położenie | Punkt obserwowany | Pole widzenia | Wymiary w px |
|---|---|---|---|---|
| [widok.png](widok.png) | (−2,4, −5,7, 3,8) | (2,85, 0, 0,65) | 1,10 | 1920 × 920 |
| [model.png](model.png) | (1,8, −2,25, 1,36) | (0,43, 0, 0,42) | 0,655 | 1400 × 850 |
| [image.png](image.png) | Środek kamery w modelu | Wzdłuż osi x podstawy | 1,047 | 1280 × 720 |

W obu sesjach ilustracyjnych proces serwera zakończył się błędem 139 po odebraniu kompletnych klatek. W drugim zapisie odczytano zgodę serwera na zatrzymanie przed błędem. W powtórzeniu obrazy z kamery modelu i ze zbliżenia były identyczne. W widoku ogólnym różnił się jeden piksel. Przyczyny błędu zamykania nie ustalono. Serii centrowania nie powtarzano.
