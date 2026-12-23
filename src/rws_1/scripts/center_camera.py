#!/usr/bin/env python3
"""Center a stationary Gazebo marker in the camera image."""

import math

from camera_markers import COLORS, marker_center
from geometry_msgs.msg import Vector3
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import CameraInfo, Image, JointState


class CenterCamera(Node):
    """Use image error to adjust the platform yaw and camera pitch."""

    def __init__(self):
        super().__init__('center_camera')
        self.marker = self.declare_parameter('marker', 'near').value
        if self.marker not in COLORS:
            raise ValueError('marker must be near, middle or far')
        # Wariant porównawczy dotyczy kamery Gazebo z potwierdzoną konwencją pikseli.
        self.pixel_centers = self.declare_parameter('pixel_centers', False).value
        self.used_error = None
        self.image = None
        self.info = None
        self.joints = {}
        self.last_stamp = None
        self.centered = False
        self.command = self.create_publisher(Vector3, '/rws/aim/setpoint', 10)
        self.create_subscription(Image, '/rws/camera/image', self.on_image, qos_profile_sensor_data)
        self.create_subscription(
            CameraInfo, '/rws/camera/camera_info', self.on_info, qos_profile_sensor_data,
        )
        self.create_subscription(JointState, '/joint_states', self.on_joints, 10)
        self.create_timer(1.8, self.step)

    def on_image(self, message):
        self.image = message

    def on_info(self, message):
        self.info = message

    def on_joints(self, message):
        self.joints = dict(zip(message.name, message.position))

    def step(self):
        self.used_error = None
        names = ('turret_yaw_joint', 'gun_pitch_joint', 'sensor_pitch_joint')
        if self.image is None or self.info is None:
            return
        if not all(name in self.joints for name in names):
            return
        if self.image.encoding != 'rgb8' or self.image.header.stamp == self.last_stamp:
            return
        if (self.image.width, self.image.height, self.image.header.frame_id) != (
            self.info.width, self.info.height, self.info.header.frame_id,
        ):
            return
        self.last_stamp = self.image.header.stamp
        center = marker_center(self.image, self.marker)
        if center is None:
            self.centered = False
            return
        fx, fy = self.info.k[0], self.info.k[4]
        if min(fx, fy) <= 0:
            return
        if self.pixel_centers:
            du = center[0] + 0.5 - self.info.k[2]
            dv = center[1] + 0.5 - self.info.k[5]
        else:
            du = center[0] - self.image.width // 2
            dv = center[1] - self.image.height // 2
        self.used_error = (du, dv)
        error = math.hypot(du, dv)
        if error <= 4:
            if not self.centered:
                self.get_logger().info(f'{self.marker}: znacznik w środku, błąd {error:.1f} px')
            self.centered = True
            return

        self.centered = False
        yaw, gun, pitch = (self.joints[name] for name in names)
        yaw -= math.atan2(du, fx)
        pitch -= math.atan2(dv, fy)
        command = Vector3(x=yaw, y=gun, z=pitch)
        self.command.publish(command)
        self.get_logger().info(f'{self.marker}: błąd {error:.1f} px')
        return command


def main():
    """Run the camera controller."""
    rclpy.init()
    node = CenterCamera()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
