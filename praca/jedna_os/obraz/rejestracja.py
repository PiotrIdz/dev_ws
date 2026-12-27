"""Rejestracja jednego obrotu z obrazem. Bez sterowania na podstawie obrazu."""
from collections import deque
import csv
import lzma
import os
from pathlib import Path
import sys
import time

import cv2
import numpy as np
import rclpy
from control_msgs.msg import JointTrajectoryControllerState
from geometry_msgs.msg import Vector3
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from camera_markers import marker_center


def stamp(msg):
    return msg.header.stamp.sec*10**9 + msg.header.stamp.nanosec


def record(out, phase):
    node = rclpy.create_node('pomiar_azymutu')
    command = node.create_publisher(Vector3, '/rws/aim/setpoint', 10)
    now = lambda: node.get_clock().now().nanoseconds
    trace = Path(os.environ['MGR_TIMER_TRACE'])
    states, frames, saved = [], [], []
    recent = deque(maxlen=50)
    start = None

    def state(msg):
        y, p, g = [msg.joint_names.index(s) for s in
                   ('turret_yaw_joint', 'sensor_pitch_joint', 'gun_pitch_joint')]
        q = msg.feedback.positions
        states.append((stamp(msg), msg.reference.positions[y], q[y], q[p], q[g]))

    def image(msg):
        received = now()
        if (msg.encoding, msg.width, msg.height, msg.step) != ('rgb8', 1280, 720, 3840):
            raise ValueError('Niezgodny format obrazu')
        xy = marker_center(msg, 'middle')
        frames.append((stamp(msg), received, *(xy if xy is not None else (np.nan, np.nan))))
        if start is None:
            recent.append((len(frames)-1, received, msg))
        elif received <= start+3_000_000_000:
            saved.append((len(frames)-1, msg))

    def wait(condition):
        deadline = time.monotonic()+120
        while not condition():
            if time.monotonic() > deadline:
                raise TimeoutError('Brak postępu pomiaru')
            rclpy.spin_once(node, timeout_sec=.1)

    node.create_subscription(Image, '/rws/camera/image', image, qos_profile_sensor_data)
    node.create_subscription(JointTrajectoryControllerState,
                             '/rws_trajectory_controller/controller_state', state,
                             qos_profile_sensor_data)
    try:
        wait(lambda: len(frames) >= 10 and states and now() > 0
             and command.get_subscription_count() and trace.exists())
        command.publish(Vector3(x=-.090, z=.139))
        ready = now()+13_200_000_000
        wait(lambda: now() >= ready)
        tick = int(trace.read_text().splitlines()[-1])
        if abs(now()-tick) > 150_000_000:
            raise ValueError('Nieaktualny czas obsługi')
        wait(lambda: now() >= tick+200_000_000+phase*1_000_000)
        start = now()
        command.publish(Vector3(x=.010, z=.139))
        saved.extend((i, msg) for i, t, msg in recent if t >= start-10**9)
        wait(lambda: frames[-1][1] > start+13_100_000_000)
        command.publish(Vector3(x=-.090, z=.139))
        wait(lambda: now() > start+16_200_000_000)
        if abs(states[-1][2]+.090) > .0005:
            raise ValueError('Nieosiągnięty powrót')
    finally:
        node.destroy_node()
        (out/'komenda.txt').write_text(f'{start}\n')
        for fname, cols, rows in [('stany', 'ns ref yaw pitch fixed', states),
                                  ('obrazy', 'zdjecie_ns odbior_ns x y', frames)]:
            with (out/(fname+'.csv')).open('x') as f:
                writer = csv.writer(f, lineterminator='\n')
                writer.writerow(cols.split())
                writer.writerows(rows)
        # Każda klatka jest zakodowana różnicowo względem poprzedniej, bez strat.
        # Kompresja poza pętlą pomiarową. Porządek według numeru wiersza od zera.
        with lzma.open(out/'rgb.xz', 'xb', preset=1) as f:
            prev = np.zeros(1280*720*3, np.uint8)
            for i, msg in sorted(saved):
                curr = np.frombuffer(msg.data, np.uint8)
                f.write(i.to_bytes(4, 'little'))
                f.write(np.bitwise_xor(curr, prev))
                prev = curr
        print(out, 'Klatki', len(frames), 'w archiwum RGB', len(saved), flush=True)


if __name__ == '__main__':
    cv2.setNumThreads(1)
    rclpy.init()
    try:
        record(Path(sys.argv[1]), int(sys.argv[2]))
    finally:
        rclpy.try_shutdown()
