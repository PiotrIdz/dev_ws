#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/../../.."
source /opt/ros/jazzy/setup.bash
source install/local_setup.bash
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST GZ_IP=127.0.0.1 LIBGL_ALWAYS_SOFTWARE=1
export PYTHONPATH="$PWD/src/rws_1/scripts:$PYTHONPATH"
root=praca/jedna_os/obraz
folder=${1:?Podaj nowy katalog}
shift
[[ "$folder" =~ ^[a-zA-Z0-9_]+$ && $# -gt 0 ]] || exit 2
mkdir -p "$root/$folder"
stop_sim() {
    for signal in INT TERM KILL; do
        kill -"$signal" -- "-$pid" 2>/dev/null || break
        for (( j=0; j<20; j++ )); do
            kill -0 -- "-$pid" 2>/dev/null || break 2
            sleep .25
        done
    done
    wait "$pid" || true
}
for trial in "$@"; do
    [[ "$trial" =~ ^[0-5][AB]$ ]] || exit 2
    b=${trial:0:1}
    phases=(15 15 75 45 75 15)
    duration=1.5
    export ROS_DOMAIN_ID=$((102+2*b))
    if [[ "${trial:1}" == B ]]; then
        duration=0.75
        export ROS_DOMAIN_ID=$((103+2*b))
    fi
    out="$root/$folder/$trial"
    mkdir "$out"
    run=$(mktemp -d /tmp/mgr-azymut.XXXXXX)
    export ROS_HOME="$run/ros" GZ_HOMEDIR="$run/gz" GZ_PARTITION="mgr_azymut_$$_$trial"
    export MGR_TIMER_TRACE="$PWD/$out/timer.txt"
    mkdir "$ROS_HOME" "$GZ_HOMEDIR"
    echo "$trial $run/gazebo.log"
    setsid ros2 launch rws_1 launch_sim.launch.py gz_extra_args:=-s spawn_z:=0.0 \
        center_marker:=true camera_pilot:=true marker:=middle time_to_goal:="$duration" > "$run/gazebo.log" 2>&1 &
    pid=$!
    trap stop_sim EXIT
    start=$SECONDS
    until grep -q "Configured and activated rws_trajectory_controller" "$run/gazebo.log"; do
        if ! kill -0 "$pid" 2>/dev/null || (( SECONDS - start > 60 )); then
            tail -20 "$run/gazebo.log"
            exit 1
        fi
        sleep 0.3
    done
    python3 "$root/rejestracja.py" "$out" "${phases[b]}" --ros-args -p use_sim_time:=true
    stop_sim
    trap - EXIT
    grep -E 'exit code|Segmentation fault|Goal reached, success' "$run/gazebo.log" | sed -E 's/, cmd .*//;s/^.*Goal reached, success.*/ok/' > "$out/koniec.txt" || true
done
