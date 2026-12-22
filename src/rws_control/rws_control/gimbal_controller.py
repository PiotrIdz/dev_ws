import math
import os
import time

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient

from geometry_msgs.msg import Vector3
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint


class GimbalController(Node):
    """
    Sub:  /rws/aim/setpoint  (geometry_msgs/Vector3)  x=yaw, y=gun_pitch, z=sensor_pitch [rad]
    Out:  Action goal to /rws_trajectory_controller/follow_joint_trajectory (FollowJointTrajectory)
    """

    def __init__(self):
        super().__init__('gimbal_controller')

        # Parameters
        self.declare_parameter('action_name', '/rws_trajectory_controller/follow_joint_trajectory')
        self.declare_parameter('time_to_goal', 1.5)          # seconds
        self.declare_parameter('send_rate_hz', 10.0)         # how often to evaluate/schedule new goal
        self.declare_parameter('min_delta_rad', 0.01)        # send only if change > this
        self.declare_parameter('cooldown_after_abort', 0.5)  # seconds

        self.declare_parameter('joint_names', [
            'turret_yaw_joint', 'gun_pitch_joint', 'sensor_pitch_joint'
        ])

        # Limits (rad). Adjust if your URDF limits differ.
        self.declare_parameter('yaw_min', -math.pi)
        self.declare_parameter('yaw_max',  math.pi)
        self.declare_parameter('gun_pitch_min', -0.261799)
        self.declare_parameter('gun_pitch_max',  1.0472)
        self.declare_parameter('sensor_pitch_min', -0.261799)
        self.declare_parameter('sensor_pitch_max',  1.0472)

        self.action_name = self.get_parameter('action_name').get_parameter_value().string_value
        self.time_to_goal = float(self.get_parameter('time_to_goal').value)
        self.send_rate_hz = float(self.get_parameter('send_rate_hz').value)
        self.min_delta = float(self.get_parameter('min_delta_rad').value)
        self.cooldown_after_abort = float(self.get_parameter('cooldown_after_abort').value)
        self.joint_names = list(self.get_parameter('joint_names').value)

        self.yaw_min = float(self.get_parameter('yaw_min').value)
        self.yaw_max = float(self.get_parameter('yaw_max').value)
        self.gun_pitch_min = float(self.get_parameter('gun_pitch_min').value)
        self.gun_pitch_max = float(self.get_parameter('gun_pitch_max').value)
        self.sensor_pitch_min = float(self.get_parameter('sensor_pitch_min').value)
        self.sensor_pitch_max = float(self.get_parameter('sensor_pitch_max').value)

        # State
        self.latest_setpoint = [0.0, 0.0, 0.0]   # raw incoming
        self.last_sent = [None, None, None]      # last sent (clamped)
        self.goal_handle = None
        self.goal_in_flight = False
        self.abort_until_time = 0.0              # cooldown timer

        # ROS I/O
        self.sub = self.create_subscription(Vector3, '/rws/aim/setpoint', self.on_setpoint, 10)
        self.client = ActionClient(self, FollowJointTrajectory, self.action_name)
        trace = os.getenv('MGR_TIMER_TRACE')
        self.trace = open(trace, 'x', buffering=1) if trace else None
        self.timer = self.create_timer(1.0 / self.send_rate_hz, self.on_timer)

        self.get_logger().info(
            f"gimbal_controller: action={self.action_name}, joints={self.joint_names}, "
            f"time_to_goal={self.time_to_goal}s, send_rate={self.send_rate_hz}Hz"
        )

    def on_setpoint(self, msg: Vector3):
        self.latest_setpoint = [float(msg.x), float(msg.y), float(msg.z)]

    @staticmethod
    def clamp(v: float, lo: float, hi: float) -> float:
        return max(lo, min(hi, v))

    def significant_change(self, a, b) -> bool:
        if a is None or b is None:
            return True
        return abs(a - b) >= self.min_delta

    def should_send(self, candidate_positions) -> bool:
        # candidate_positions are clamped values
        ls = self.last_sent
        return (self.significant_change(candidate_positions[0], ls[0]) or
                self.significant_change(candidate_positions[1], ls[1]) or
                self.significant_change(candidate_positions[2], ls[2]))

    def on_timer(self):
        if self.trace:
            print(self.get_clock().now().nanoseconds, file=self.trace)
        now = time.time()
        if now < self.abort_until_time:
            return

        if not self.client.wait_for_server(timeout_sec=0.0):
            return

        # ---- clamp setpoint to joint limits ----
        yaw = self.clamp(self.latest_setpoint[0], self.yaw_min, self.yaw_max)
        gun = self.clamp(self.latest_setpoint[1], self.gun_pitch_min, self.gun_pitch_max)
        sens = self.clamp(self.latest_setpoint[2], self.sensor_pitch_min, self.sensor_pitch_max)
        clamped_positions = [yaw, gun, sens]
        # ---------------------------------------

        if not self.should_send(clamped_positions):
            return

        # If a goal is in flight, cancel it and replace (simple strategy)
        if self.goal_in_flight and self.goal_handle is not None:
            _ = self.goal_handle.cancel_goal_async()
            self.goal_in_flight = False

        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = self.joint_names

        pt = JointTrajectoryPoint()
        pt.positions = clamped_positions

        whole = int(self.time_to_goal)
        frac = self.time_to_goal - whole
        pt.time_from_start.sec = whole
        pt.time_from_start.nanosec = int(frac * 1e9)

        goal.trajectory.points = [pt]

        send_future = self.client.send_goal_async(goal, feedback_callback=self.on_feedback)
        send_future.add_done_callback(self.on_goal_response)

        # Important: remember what we actually sent (clamped)
        self.last_sent = list(clamped_positions)

    def on_goal_response(self, future):
        self.goal_handle = future.result()
        if not self.goal_handle.accepted:
            self.get_logger().warn("Goal rejected by controller")
            self.goal_in_flight = False
            return

        self.goal_in_flight = True
        result_future = self.goal_handle.get_result_async()
        result_future.add_done_callback(self.on_result)

    def on_feedback(self, feedback_msg):
        # Keep quiet by default; enable logs if you need them
        pass

    def on_result(self, future):
        self.goal_in_flight = False
        res = future.result()
        status = res.status
        result = res.result

        # 4 == SUCCEEDED, 5 == CANCELED, 6 == ABORTED
        if status == 4:
            return
        if status == 6:
            self.get_logger().warn(f"ABORTED: {result.error_string}")
            # cooldown to avoid spamming goals after an abort
            self.abort_until_time = time.time() + self.cooldown_after_abort
        else:
            self.get_logger().info(f"Goal finished with status={status}: {result.error_string}")


def main():
    rclpy.init()
    node = GimbalController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()