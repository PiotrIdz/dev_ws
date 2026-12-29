#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/../.."
source /opt/ros/jazzy/setup.bash
source install/local_setup.bash
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export GZ_IP=127.0.0.1 LIBGL_ALWAYS_SOFTWARE=1
export PYTHONPATH="$PWD/src/rws_1/scripts:$PYTHONPATH"
mode=${MGR_PHASE:-0}
folder=opoznienia
if [[ "$mode" == 1 ]]; then folder=faza; fi
if [[ "${MGR_VERIFY:-0}" == 1 ]]; then mode=1; folder=weryfikacja; fi
if [[ "${MGR_COMPARE:-0}" == 1 ]]; then mode=1; folder=wspolrzedne; fi
if [[ "${MGR_PERIOD:-0}" == 1 ]]; then mode=1; folder=okres; fi
out="praca/$folder/${1:?Podaj nowy katalog serii}"
first=${2:-1}
[[ "$first" =~ ^[123]$ ]] || exit 2
last=${3:-3}
[[ "$last" =~ ^[123]$ ]] && ((last >= first)) || exit 2
if (( first == 1 )); then mkdir "$out"; else test -d "$out"; fi
stop_block() {
    for signal in INT TERM KILL; do
        kill -"$signal" -- "-$pid" 2>/dev/null || break
        for (( j=0; j<20; j++ )); do
            kill -0 -- "-$pid" 2>/dev/null || break 2
            sleep .25
        done
    done
    wait "$pid" || true
}
for (( block=first; block<=last; block++ )); do
    export ROS_DOMAIN_ID=$((90+block))
    if [[ "$mode" == 1 ]]; then
        export ROS_DOMAIN_ID=$((94+block))
        export MGR_TIMER_TRACE="$PWD/$out/timer_$block.txt" MGR_CAMERA_POSE="$PWD/$out/poza_$block.csv"
        test ! -e "$MGR_CAMERA_POSE" && test ! -e "$MGR_TIMER_TRACE" || exit 2
    fi
    run=$(mktemp -d /tmp/mgr-obraz.XXXXXX)
    export ROS_HOME="$run/ros" GZ_HOMEDIR="$run/gz" GZ_PARTITION="mgr_obraz_$$_$block"
    mkdir "$ROS_HOME" "$GZ_HOMEDIR"
    echo "Blok $block, log w $run/gazebo.log"
    setsid ros2 launch rws_1 launch_sim.launch.py gz_extra_args:=-s spawn_z:=0.0 \
        center_marker:=true camera_pilot:=true marker:=middle > "$run/gazebo.log" 2>&1 &
    pid=$!
    trap stop_block EXIT
    start=$SECONDS
    until grep -q "Configured and activated rws_trajectory_controller" "$run/gazebo.log"; do
        if ! kill -0 "$pid" 2>/dev/null || (( SECONDS - start > 60 )); then
            tail -20 "$run/gazebo.log"
            exit 1
        fi
        sleep 0.3
    done
    python3 praca/opoznienia/pomiar.py "$out" "$block" --ros-args -p use_sim_time:=true -p marker:=middle
    stop_block
    trap - EXIT
done
