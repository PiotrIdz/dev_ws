"""Rejestracja odpowiedzi symulowanego gimbala na zadane pozycje."""
import csv
from pathlib import Path
import sys
import time

from control_msgs.msg import JointTrajectoryControllerState
from geometry_msgs.msg import Vector3
import rclpy
from rclpy.qos import qos_profile_sensor_data


def main():
    directory = Path(sys.argv[1])
    directory.mkdir(parents=True, exist_ok=True)
    rclpy.init()
    node = rclpy.create_node('pomiar_dynamiki')
    publisher = node.create_publisher(Vector3, '/rws/aim/setpoint', 10)
    joints = ['turret_yaw_joint', 'sensor_pitch_joint', 'gun_pitch_joint']
    states = []
    commands = []

    def record(msg):
        indices = [msg.joint_names.index(name) for name in joints]
        stamp = msg.header.stamp.sec * 10**9 + msg.header.stamp.nanosec
        values = [stamp]
        for index in indices:
            values.extend((msg.reference.positions[index], msg.feedback.positions[index],
                           msg.feedback.velocities[index]))
        states.append(values)

    node.create_subscription(JointTrajectoryControllerState,
                             '/rws_trajectory_controller/controller_state',
                             record, qos_profile_sensor_data)

    def wait_for(condition):
        deadline = time.monotonic() + 35
        while not condition():
            if time.monotonic() > deadline:
                raise TimeoutError('Brak postępu symulacji lub połączenia z kontrolerem')
            rclpy.spin_once(node, timeout_sec=0.1)

    def move(axis, angle, repeat):
        stamp = states[-1][0]
        yaw = angle if axis == 'yaw' else 0.0
        pitch = angle if axis == 'pitch' else 0.0
        publisher.publish(Vector3(x=yaw, y=0.0, z=pitch))
        commands.append([stamp, axis, angle, repeat])
        wait_for(lambda: states[-1][0] >= stamp + 2500000000)
        print(axis, angle, repeat, states[-1][2], states[-1][5], flush=True)

    try:
        wait_for(lambda: len(states) >= 2 and publisher.get_subscription_count() > 0)
        start = states[-1][0]
        wait_for(lambda: states[-1][0] >= start + 2200000000)
        for repeat in range(1, 4):
            for axis in ['yaw', 'pitch']:
                for angle in [0.1, 0.2]:
                    move(axis, angle, repeat)
                    move(axis, 0.0, repeat)
    finally:
        for name, header, rows in [
            ('stany', ['sim_ns'] + [f'{axis}_{field}' for axis in ('yaw', 'pitch', 'launcher')
                                    for field in ('ref_rad', 'pos_rad', 'vel_rad_s')], states),
            ('polecenia', ['last_state_ns', 'axis', 'angle_rad', 'repeat'], commands),
        ]:
            with (directory / f'{name}.csv').open('x', newline='') as stream:
                writer = csv.writer(stream)
                writer.writerow(header)
                writer.writerows(rows)
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
