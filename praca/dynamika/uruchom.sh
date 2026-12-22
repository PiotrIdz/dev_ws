#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/../.."
source /opt/ros/jazzy/setup.bash
source install/local_setup.bash
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=118
export GZ_PARTITION="mgr_dynamika_$$" GZ_IP=127.0.0.1 LIBGL_ALWAYS_SOFTWARE=1
run=$(mktemp -d /tmp/mgr-dynamika.XXXXXX)
export ROS_HOME="$run/ros" GZ_HOMEDIR="$run/gz"
mkdir -p "$ROS_HOME" "$GZ_HOMEDIR"
echo "Log symulacji w $run/gazebo.log"
output="praca/dynamika/${1:-seria}"
duration=${2:-1.5}
python3 -c 'import sys; sys.exit(0 if 0.3 <= float(sys.argv[1]) <= 1.5 else "Wymagany czas 0.3 do 1.5 s")' "$duration"
scale=${3:-1.0}
[[ "$scale" == 1.0 || "$scale" == 2.0 ]] || exit 2
mkdir "$output"
printf "%s\n" "$duration" > "$output/czas_s.txt"
setsid ros2 launch rws_1 launch_sim.launch.py gz_extra_args:=-s time_to_goal:="$duration" pod_scale:="$scale" > "$run/gazebo.log" 2>&1 &
pid=$!
trap 'kill -INT -- "-$pid" 2>/dev/null || true' EXIT
until grep -q "Configured and activated rws_trajectory_controller" "$run/gazebo.log"; do
    if ! kill -0 "$pid" 2>/dev/null || (( SECONDS > 45 )); then
        tail -15 "$run/gazebo.log"
        exit 1
    fi
    sleep 0.3
done
gz model -m rws_1 -l sensor_pod_link | sed 's/[[:space:]]*$//' > "$output/modul.txt"
grep -q sensor_pod_link "$output/modul.txt"
python3 praca/dynamika/rejestracja.py "$output"
