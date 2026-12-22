import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PointStamped, Vector3

class AimFromPoint(Node):
    """
    Sub: /target/point (PointStamped) in base_link
    Pub: /rws/aim/setpoint (Vector3)
        x = yaw[rad]
        y = gun_pitch [rad]
        z = sensor_pitch [rad]
    """

    def __init__(self):
        super().__init__('aim_from_point')

        self.declare_parameter('camera_follow_gun', True)
        self.declare_parameter('sensor_pitch_fixed', 0.0) #used if camera_follow_gun = False

        self.camera_follow_gun = bool(self.get_parameter('camera_follow_gun').value)
        self.sensor_pitch_fixed = float(self.get_parameter('sensor_pitch_fixed').value)


        self.pub = self.create_publisher(Vector3, '/rws/aim/setpoint', 10)
        self.sub = self.create_subscription(PointStamped, '/target/point', self.on_target, 10)

        self.get_logger().info(
            f"aim_from_point ready, camera_follow_gun={self.camera_follow_gun}, "
            f"sensor_pitch_fixed={self.sensor_pitch_fixed}"
        )    

    def on_target(self, msg: PointStamped):
        x = msg.point.x
        y = msg.point.y
        z = msg.point.z

        # yaw: angle in XY plane(base_link frame)
        yaw=math.atan2(y, x)

        # pitch: pure geometric elevation to target (no ballistic drop)
        horizontal = math.sqrt(x*x + y*y)
        gun_pitch = math.atan2(z, horizontal)

        sensor_pitch = gun_pitch if self.camera_follow_gun else self.sensor_pitch_fixed


        out = Vector3()
        out.x = float(yaw)
        out.y = float(gun_pitch)
        out.z = float(sensor_pitch)
        self.pub.publish(out)

def main():
        rclpy.init()
        node = AimFromPoint()
        rclpy.spin(node)
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
     main()