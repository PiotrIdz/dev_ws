#!/usr/bin/env python3
"""Compare the projected and measured centers of stationary Gazebo markers."""

import csv
import math
from pathlib import Path
import sys
import time
import xml.etree.ElementTree as ET

from camera_markers import marker_center
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import CameraInfo, Image
from tf2_ros import Buffer, TransformException, TransformListener


class CameraProjection(Node):
    """Measure marker centers in a frame with matching calibration and TF."""

    def __init__(self, model):
        super().__init__('check_camera_projection')
        self.markers = {
            visual.attrib['name']: np.array([float(v) for v in visual.findtext('pose').split()[:3]])
            for visual in ET.parse(model).findall('./model/link/visual')
        }
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.images = {}
        self.calibrations = {}
        self.result = None
        self.create_subscription(
            Image, '/rws/camera/image', self.on_image, qos_profile_sensor_data,
        )
        self.create_subscription(
            CameraInfo, '/rws/camera/camera_info', self.on_info, qos_profile_sensor_data,
        )
        self.create_timer(0.1, self.measure)

    def on_image(self, message):
        self.store(self.images, message)

    def on_info(self, message):
        self.store(self.calibrations, message)

    @staticmethod
    def store(messages, message):
        stamp = Time.from_msg(message.header.stamp).nanoseconds
        messages[stamp] = message
        if len(messages) > 15:
            del messages[next(iter(messages))]

    def measure(self):
        for stamp in sorted(self.images.keys() & self.calibrations.keys(), reverse=True):
            image = self.images[stamp]
            info = self.calibrations[stamp]
            frame = image.header.frame_id
            if frame != info.header.frame_id or (image.width, image.height) != (info.width, info.height):
                continue
            try:
                transform = self.buffer.lookup_transform(
                    frame, 'base_link', Time.from_msg(image.header.stamp),
                ).transform
            except TransformException:
                continue

            if image.encoding != 'rgb8':
                raise ValueError(f'Oczekiwano rgb8, otrzymano {image.encoding}')
            measured = {name: marker_center(image, name) for name in self.markers}
            if any(center is None for center in measured.values()):
                continue

            matrix = np.asarray(info.k).reshape(3, 3)
            q = np.array([transform.rotation.x, transform.rotation.y, transform.rotation.z])
            offset = transform.translation
            expected = []
            for name, point in self.markers.items():
                cross = 2 * np.cross(q, point)
                optical = point + transform.rotation.w * cross + np.cross(q, cross)
                optical += [offset.x, offset.y, offset.z]
                if optical[2] <= 0:
                    return
                projection = matrix @ optical
                expected.append((projection[0] / projection[2], projection[1] / projection[2], name))

            self.result = [
                (name, *self.markers[name], u, v, x, y, math.hypot(x - u, y - v))
                for u, v, name in expected
                for x, y in [measured[name]]
            ]
            return


def main():
    args = rclpy.utilities.remove_ros_args(args=sys.argv)
    model, output = args[1:]
    rclpy.init()
    node = CameraProjection(model)
    try:
        deadline = time.monotonic() + 30
        while rclpy.ok() and node.result is None and time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.2)
        if node.result is None:
            raise SystemExit('Brak klatki ze wszystkimi znacznikami, kalibracją i TF.')
        with Path(output).open('w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([
                'marker', 'x_m', 'y_m', 'z_m', 'predicted_u_px', 'predicted_v_px',
                'measured_u_px', 'measured_v_px', 'error_px',
            ])
            writer.writerows(node.result)
        for name, *_, error in node.result:
            node.get_logger().info(f'{name}: {error:.2f} px')
        node.get_logger().info(f'Wynik zapisany w {Path(output).resolve()}')
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
