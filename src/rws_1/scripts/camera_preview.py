#!/usr/bin/env python3
"""Add an image-center crosshair to the Gazebo preview stream."""

import xml.etree.ElementTree as ET

import cv2
import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import CameraInfo, Image
from tf2_ros import Buffer, TransformException, TransformListener


class CameraPreview(Node):
    """Publish a copy of each camera frame with a center reference."""

    def __init__(self):
        super().__init__('camera_preview')
        self.mode = self.declare_parameter('overlay_mode', 'center').value
        self.info = None
        self.pending_image = None
        self.target_x = None
        self.spawn_z = self.declare_parameter('spawn_z', 0.1).value
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        if self.mode != 'center':
            model = self.declare_parameter('marker_model', '').value
            marker = self.declare_parameter('marker', 'near').value
            visual = ET.parse(model).find(f"./model/link/visual[@name='{marker}']")
            self.target_x = float(visual.findtext('pose').split()[0])
        self.create_subscription(
            CameraInfo, '/rws/camera/camera_info', self.on_info, qos_profile_sensor_data,
        )
        self.preview = self.create_publisher(Image, '/rws/camera/preview', 1)
        self.create_subscription(
            Image, '/rws/camera/image', self.draw_crosshair, qos_profile_sensor_data,
        )

    def on_info(self, message):
        self.info = message

    def prediction_pixel(self, image):
        """Project the reference trajectory at the target's world X plane."""
        stamp = Time.from_msg(image.header.stamp)
        try:
            muzzle = self.buffer.lookup_transform('world', 'muzzle_link', stamp).transform
            camera = self.buffer.lookup_transform(image.header.frame_id, 'world', stamp).transform
        except TransformException:
            return None

        forward = self.rotate(muzzle.rotation, np.array([1., 0., 0.]))
        origin = np.array([muzzle.translation.x, muzzle.translation.y, muzzle.translation.z])
        # The physics plugin spawns the ball 2 cm ahead at 12 m/s.
        origin += 0.02 * forward
        if forward[0] <= 1e-6 or self.target_x <= origin[0]:
            return None
        distance = (self.target_x - origin[0]) / forward[0]
        point = origin + distance * forward
        if self.mode == 'gravity':
            point[2] -= 0.5 * 9.8 * (distance / 12.0) ** 2
            if point[2] + self.spawn_z <= 0.0087:
                return None
        optical = self.rotate(camera.rotation, point)
        optical += [camera.translation.x, camera.translation.y, camera.translation.z]
        if optical[2] <= 0:
            return None
        projected = np.asarray(self.info.k).reshape(3, 3) @ optical
        return tuple(round(v / projected[2]) for v in projected[:2])

    @staticmethod
    def rotate(rotation, vector):
        q = np.array([rotation.x, rotation.y, rotation.z])
        cross = 2 * np.cross(q, vector)
        return vector + rotation.w * cross + np.cross(q, cross)

    def draw_crosshair(self, image):
        """Draw a white cross with a dark outline for visibility."""
        if image.encoding != 'rgb8' or self.preview.get_subscription_count() == 0:
            return

        if self.target_x is not None:
            # Joint states for the latest camera stamp can still be in transit.
            previous, self.pending_image = self.pending_image, image
            if previous is None:
                return
            image = previous

        rows = np.frombuffer(image.data, dtype=np.uint8).reshape(image.height, image.step)
        rgb = rows[:, :image.width * 3].reshape(image.height, image.width, 3).copy()
        calibrated = self.info is not None and (
            self.info.header.frame_id, self.info.width, self.info.height
        ) == (image.header.frame_id, image.width, image.height)
        center = (image.width // 2, image.height // 2)
        if calibrated:
            center = (round(self.info.k[2]), round(self.info.k[5]))
        size = max(12, min(image.width, image.height) // 22)
        cv2.drawMarker(rgb, center, (0, 0, 0), cv2.MARKER_CROSS, size, 5, cv2.LINE_AA)
        cv2.drawMarker(rgb, center, (255, 255, 255), cv2.MARKER_CROSS, size, 2, cv2.LINE_AA)

        if calibrated and self.target_x is not None:
            pixel = self.prediction_pixel(image)
            if pixel and 0 <= pixel[0] < image.width and 0 <= pixel[1] < image.height:
                cv2.circle(rgb, pixel, 12, (0, 0, 0), -1, cv2.LINE_AA)
                cv2.circle(rgb, pixel, 8, (0, 220, 255), -1, cv2.LINE_AA)

        preview = Image(
            header=image.header, height=image.height, width=image.width,
            encoding=image.encoding, is_bigendian=image.is_bigendian,
            step=image.width * 3, data=rgb.tobytes(),
        )
        self.preview.publish(preview)


def main():
    """Run the preview node."""
    rclpy.init()
    node = CameraPreview()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
