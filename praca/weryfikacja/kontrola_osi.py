"""Kontrola położenia środka na osi nieruchomej kamery Gazebo."""
from contextlib import ExitStack
import csv
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

import cv2
import numpy as np
import rclpy
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import CameraInfo, Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src/rws_1/scripts'))
from camera_markers import marker_center

WORLD = """<sdf version="1.9"><world name="kontrola">
<plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
<plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors">
  <render_engine>ogre</render_engine>
</plugin>
<model name="stala"><static>true</static><link name="kamera">
  <sensor name="test" type="camera">
    <always_on>true</always_on><update_rate>5</update_rate><topic>/kontrola/image</topic>
    <camera><camera_info_topic>/kontrola/info</camera_info_topic>
      <horizontal_fov>1.047</horizontal_fov>
      <image><width>1280</width><height>720</height><format>R8G8B8</format></image>
      <clip><near>0.05</near><far>200</far></clip>
    </camera>
  </sensor>
</link></model>
<model name="obiekt"><static>true</static><pose>5 0 0 0 0 0</pose>
  <link name="bryla"><visual name="znacznik">
    <geometry>{}</geometry>
    <material><lighting>false</lighting><diffuse>0 1 1 1</diffuse>
    <emissive>0 1 1 1</emissive></material>
  </visual></link>
</model></world></sdf>"""


def stop(proc):
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGKILL):
        if proc.poll() is not None:
            return
        try:
            os.killpg(proc.pid, sig)
            proc.wait(timeout=4)
        except subprocess.TimeoutExpired:
            continue
        except ProcessLookupError:
            return


def render(folder, name, geometry):
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
        path = Path(tmp) / 'kontrola.sdf'
        path.write_text(WORLD.format(geometry))
        env = dict(os.environ, GZ_PARTITION=f'mgr_os_{os.getpid()}_{name}',
                   GZ_HOMEDIR=tmp, GZ_IP='127.0.0.1', LIBGL_ALWAYS_SOFTWARE='1')
        node = rclpy.create_node('pomiar_' + name)
        stack.callback(node.destroy_node)
        frames, info = [], []
        for typ, topic, dest in [(Image, 'image', frames), (CameraInfo, 'info', info)]:
            node.create_subscription(typ, '/kontrola/' + topic, dest.append, qos_profile_sensor_data)
        cmds = [['gz', 'sim', '-s', '-r', str(path)],
                ['ros2', 'run', 'ros_gz_bridge', 'parameter_bridge',
                 '/kontrola/image@sensor_msgs/msg/Image[gz.msgs.Image',
                 '/kontrola/info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo']]
        for cmd in cmds:
            proc = subprocess.Popen(cmd, start_new_session=True, env=env)
            stack.callback(stop, proc)
        deadline = time.monotonic() + 40
        while len(frames) < 6 or not info:
            if time.monotonic() > deadline:
                raise TimeoutError((name, len(frames), len(info)))
            rclpy.spin_once(node, timeout_sec=.25)
        msg = frames[-1]
        if msg.encoding != 'rgb8' or (msg.width, msg.height) != (1280, 720):
            raise ValueError(msg.encoding)
        centers = [marker_center(im, 'middle') for im in frames[-5:]]
        if any(c is None for c in centers):
            raise ValueError('Brak znacznika')
        center = np.median(centers, axis=0)
        rgb = np.frombuffer(msg.data, np.uint8).reshape(msg.height, msg.step)
        rgb = rgb[:, :msg.width*3].reshape(msg.height, msg.width, 3)
        if not cv2.imwrite(str(folder / (name + '.png')), rgb[:, :, ::-1]):
            raise OSError('Błąd zapisu obrazu')
        return [name, *info[-1].k[[0, 4, 2, 5]], *center, np.max(np.ptp(centers, axis=0))]


if __name__ == '__main__':
    out = Path(sys.argv[1])
    os.environ.update(ROS_DOMAIN_ID='101', ROS_AUTOMATIC_DISCOVERY_RANGE='LOCALHOST')
    rclpy.init()
    try:
        rows = [render(out, 'plytka', '<box><size>0.02 0.30 0.30</size></box>'),
                render(out, 'kula', '<sphere><radius>0.12</radius></sphere>')]
        print(rows)
        with (out / 'os.csv').open('x') as stream:
            writer = csv.writer(stream, lineterminator='\n')
            writer.writerow('obiekt fx fy cx cy u v rozstep_px'.split())
            writer.writerows(rows)
    finally:
        rclpy.try_shutdown()
