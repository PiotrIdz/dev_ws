# Symulacja gimbala

Model działa w ROS 2 Jazzy i Gazebo Sim. Gimbal ma wspólny azymut i osobne przeguby elewacji kamery oraz wyrzutni paintballowej.

## Uruchomienie

W katalogu `dev_ws`:

```bash
source /opt/ros/jazzy/setup.bash
colcon build
source install/local_setup.bash
ros2 launch rws_1 launch_sim.launch.py
```

Panel **Kamera gimbala** pokazuje obraz z krzyżem na środku. Krzyż jest nanoszony
na `/rws/camera/preview`. Klatki do pomiarów są dostępne na `/rws/camera/image`.
Aby zobaczyć w kadrze trzy znaczniki i dowolnie długo oglądać symulację, uruchom:

```bash
LIBGL_ALWAYS_SOFTWARE=1 ros2 launch rws_1 launch_sim.launch.py show_markers:=true
```

Aby uruchomić sam serwer Gazebo w sesji graficznej, dodaj `gz_extra_args:=-s`. Świat używa renderera OGRE.

## Sprawdzenie ruchu i kamery

W drugim terminalu z wczytanym środowiskiem ROS możesz zadać bezpośrednio
kąty przegubów. Wartości `x`, `y`, `z` to odpowiednio azymut, elewacja
wyrzutni i elewacja kamery, wszystkie w radianach.

```bash
ros2 topic pub --once /rws/aim/setpoint geometry_msgs/msg/Vector3 '{x: 0.35, y: 0.0, z: 0.15}'
ros2 topic pub --once /rws/aim/setpoint geometry_msgs/msg/Vector3 '{x: 0.0, y: 0.0, z: 0.0}'
```


W drugim terminalu z tym samym środowiskiem ROS:

```bash
ros2 control list_controllers
ros2 topic pub --once /target/point geometry_msgs/msg/PointStamped \
  '{header: {frame_id: base_link}, point: {x: 5.0, y: 1.5, z: 1.0}}'
ros2 topic echo --once /joint_states
ros2 topic echo --once /rws/camera/camera_info
ros2 topic hz /rws/camera/image
```

Po zakończeniu ruchu kąty powinny być bliskie 0,291 rad dla azymutu i 0,189 rad dla obu elewacji. Test podaje współrzędne ręcznie. Kamera publikuje obraz i parametry w ramce `camera_optical_frame`.

## Pomiar błędu rzutu kamery

```bash
ros2 launch rws_1 check_camera.launch.py output:=camera_projection.csv
```

Próba umieszcza podstawę w początku świata i dodaje trzy nieruchome kuliste
znaczniki w różnych odległościach. Ich położenia są zapisane w
`worlds/camera_markers.sdf`. Skrypt wykrywa znaczniki po kolorze, oblicza rzut
ich środków na podstawie `CameraInfo` i TF z czasu klatki, a następnie zapisuje
obie pary współrzędnych oraz odległość między nimi w pikselach. Po zapisie
symulacja się zamyka. Sam serwer można uruchomić przez `gz_extra_args:=-s`
w sesji graficznej.

## Automatyczne centrowanie znacznika

```bash
LIBGL_ALWAYS_SOFTWARE=1 ros2 launch rws_1 launch_sim.launch.py center_marker:=true marker:=near
```

Wybierz `near` (różowy, x = 3 m), `middle` (turkusowy, x = 5 m) albo
`far` (żółty, x = 8 m). Tryb reguluje wspólny azymut i elewację kamery.
Elewacja wyrzutni zachowuje bieżącą wartość. Terminal pokazuje błąd obrazu.
Po utracie znacznika sterownik czeka na jego powrót do kadru.

## Ręczna próba lotu kulki

Uruchom zwykłą symulację w oknie Gazebo. W drugim terminalu wpisz:

```bash
source /opt/ros/jazzy/setup.bash
gz service -s /rws/paintball/launch --reqtype gz.msgs.Empty \
  --reptype gz.msgs.Boolean --timeout 3000 --req ''
```

W widoku 3D niebieska linia pokazuje kierunek kamery, a żółta oś wyrzutni.
Obie zostają w położeniu z chwili startu. Pomarańczowy ślad składa się
z próbek położenia kulki w Gazebo. Czerwona kropka oznacza pierwszy kontakt.
Kolejna próba zastępuje ślad poprzedniej. Wszystkie zakończone próby są
dopisywane do `paintball_measurements.csv`. Aby wybrać plik dla danej serii, ustaw
`RWS_TRIAL_CSV` w terminalu uruchamiającym Gazebo, np.:

```bash
RWS_TRIAL_CSV="$PWD/seria-01.csv" LIBGL_ALWAYS_SOFTWARE=1 \
  ros2 launch rws_1 launch_sim.launch.py show_markers:=true
```

CSV zawiera kąty przegubów w chwili startu, czas lotu, nazwę obiektu
pierwszego kontaktu, współrzędne w układzie świata i liczbę próbek toru.
Wiersz `timeout` zawiera ostatnią pozycję kulki. Kolorowe znaczniki mają
kolizje. Linie na podłożu wyznaczają odległości od 2 do 10 m, co 2 m.
Model lotu uwzględnia grawitację.

## Zakres badań

Pytanie badawcze: jak odległość i boczne odsunięcie kamery od wspólnej osi
obrotu wpływają na różnicę między wycentrowaniem celu w obrazie a wynikiem
próby kontaktu w Gazebo?

1. Pomiar geometrii kamery. Dla nieruchomych znaczników porównuję rzut z TF
   i `CameraInfo` ze środkiem wykrytym w obrazie. Jednostką są piksele.
2. Pomiar lotu. Przy tych samych ustawieniach powtarzam ręczne próby i
   odczytuję pierwszy kontakt oraz czas lotu. Próbę z nieruchomym gimbalem
   wykorzystuję do sprawdzenia powtarzalności symulatora.
3. Badanie wpływu odległości. Aby zmieniać jeden czynnik naraz, trzeba
   przestawiać ten sam cel na jednej linii, przy stałej wysokości i tym samym
   promieniu. Obecny zestaw trzech znaczników służy do sprawdzania działania
   sceny i detekcji przy różnych położeniach.
4. Rozszerzenie po zebraniu pomiaru bazowego. Powtórzyć ustaloną serię po
   wprowadzeniu pojedynczego czynnika, np. opóźnienia obrazu lub wiatru.
   Ruchome cele można potraktować jako rozszerzenie pracy.

### Pomiar w płaszczyźnie celu

Przy uruchamianiu wybierz np. `show_markers:=true marker:=near`.
Parametr `marker` identyfikuje cel w CSV i wybiera cel kamery, jeśli
uruchomiono także `center_marker:=true`.

Płaszczyzna pomiarowa ma stałą współrzędną świata `X` równą współrzędnej
środka wybranego celu. Przy przejściu środka kulki przez tę płaszczyznę
skrypt interpoluje położenie między dwoma sąsiednimi krokami fizyki.
Kolumny `plane_dy_m` i `plane_dz_m` podają odchylenia ze znakiem, a
`plane_error_m` ich normę. Status `not_reached` oznacza zakończenie próby
przed pomiarem. Status `target_contact_before_plane` oznacza wcześniejszy
kontakt z powierzchnią wybranego celu. W obu przypadkach odchylenia są puste.

CSV zawiera też `camera_axis_error_rad`, czyli kąt między osią optyczną
a kierunkiem do środka celu, obliczony z położeń w Gazebo w chwili startu.
Błąd detekcji w pikselach nadal mierzy osobno `check_camera.launch.py`.

## Porównanie wskazań w obrazie

```bash
LIBGL_ALWAYS_SOFTWARE=1 ros2 launch rws_1 launch_sim.launch.py \
  show_markers:=true marker:=near overlay_mode:=gravity
```

`overlay_mode:=center` pokazuje stały krzyż w punkcie głównym kamery.
`geometry` dodaje kropkę w miejscu rzutu przecięcia osi wyrzutni z płaszczyzną
celu. `gravity` dodaje kropkę dla analitycznego toru z grawitacją przy tej
samej prędkości początkowej 12 m/s co w próbie Gazebo. Kropka znika poza
kadrem lub gdy w trybie `gravity` przewidywana wysokość w płaszczyźnie celu
wypada poniżej poziomu kontaktu z podłożem. Model podglądu korzysta z TF
z czasu klatki i macierzy `CameraInfo`. Płaszczyznę wyznacza współrzędna X
znacznika z SDF, użyta jako wartość referencyjna zamiast odczytu dalmierza.

W pracy porównuję błąd wskazań trzech wariantów przy tych samych kątach
gimbala, prędkości startowej, wysokości i rozmiarze jednego celu. Do właściwej
serii wybieram trzy położenia celu w zasięgu kulki. Wynikiem jest błąd wskazania
w pikselach względem rzutu zmierzonego przecięcia oraz informacja o przypadkach,
w których kulka nie dotarła do płaszczyzny. Położenia kropki nie są jeszcze
zapisywane automatycznie w CSV.
