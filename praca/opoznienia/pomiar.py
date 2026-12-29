"""Rejestracja zamkniętej pętli kamery w izolowanej symulacji."""
from collections import deque
import csv
import os
import random
from math import hypot, nan, sqrt
from pathlib import Path
import sys
import time

import cv2
import rclpy
from geometry_msgs.msg import Vector3
from camera_markers import marker_center
from center_camera import CenterCamera


def stamp(msg):
    return msg.header.stamp.sec*10**9 + msg.header.stamp.nanosec


class Pilot(CenterCamera):
    def __init__(self, path, block):
        super().__init__()
        self.frames = deque(maxlen=32)
        self.states = deque(maxlen=100)
        self.files = []
        self.block = block
        self.compare = os.getenv('MGR_COMPARE') == '1'
        self.period_study = os.getenv('MGR_PERIOD') == '1'
        self.record = False
        for key, columns in [
            ('obrazy', 'ns du dv'),
            ('stany', 'ns yaw pitch'),
            ('decyzje', 'ns obraz_ns stan_ns du dv wynik zad_yaw zad_pitch'),
        ]:
            if self.compare and key == 'decyzje':
                columns += ' wersja uzyte_du uzyte_dv fx fy cx cy yaw pitch'
            if self.period_study and key == 'decyzje':
                columns += ' okres_ms'
            stream = (path / f'{key}_{block}.csv').open('x')
            self.files.append(stream)
            writer = csv.writer(stream, lineterminator='\n')
            writer.writerow(('proba odchylenie_rad wiek_ms '+columns).split())
            setattr(self, key, writer)

    def now(self):
        return self.get_clock().now().nanoseconds

    def on_image(self, msg):
        if msg.encoding != 'rgb8':
            raise ValueError(msg.encoding)
        center = marker_center(msg, self.marker)
        du, dv = (nan, nan) if center is None else center - [msg.width//2, msg.height//2]
        self.frames.append((stamp(msg), msg, du, dv))
        if self.record:
            self.obrazy.writerow([*self.trial, stamp(msg), du, dv])

    def on_joints(self, msg):
        super().on_joints(msg)
        self.joint_ns = stamp(msg)
        yaw = self.joints['turret_yaw_joint']
        pitch = self.joints['sensor_pitch_joint']
        self.states.append((self.joint_ns, yaw, pitch))
        if self.record:
            self.stany.writerow([*self.trial, self.joint_ns, yaw, pitch])

    def step(self):
        # Zamiast timera klasy bazowej używam terminów względem początku próby.
        pass

    def wait(self, condition):
        limit = time.monotonic()+60
        while not condition():
            if time.monotonic() > limit:
                raise TimeoutError('Brak postępu symulacji lub sygnałów')
            rclpy.spin_once(self, timeout_sec=.1)

    def run(self):
        self.wait(lambda: self.info is not None and len(self.frames) >= 15
                  and self.states and self.command.get_subscription_count() and self.now() > 0)
        print('CameraInfo', list(self.info.k), flush=True)
        if self.info.width != 1280 or self.info.height != 720 or self.marker != 'middle':
            raise ValueError('Niezgodna konfiguracja kamery')
        order = [(0.1, 0), (0.2, 200), (0.1, 300), (0.2, 0), (0.1, 200), (0.2, 300)]
        offset = 2*(self.block-1)
        trace = os.getenv('MGR_TIMER_TRACE')
        schedule = [(a, w, None) for a, w in order[offset:]+order[:offset]]
        if trace:
            schedule = [(a, w, phase) for a, w in order for phase in (15, 75)]
            random.Random(800+self.block).shuffle(schedule)
        if os.getenv('MGR_VERIFY') == '1':
            if not trace:
                raise ValueError('Weryfikacja wymaga rejestracji fazy')
            sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'weryfikacja'))
            from plan import plan
            schedule = plan(self.block)
        if self.compare:
            if not trace or os.getenv('MGR_VERIFY') == '1':
                raise ValueError('Niezgodny tryb pomiaru')
            if (self.info.k[2], self.info.k[5]) != (640., 360.):
                raise ValueError('Niezgodny punkt główny kamery')
            sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'wspolrzedne'))
            from plan_ab import plan_ab
            variants = plan_ab(self.block)
            schedule = [(.2, w, 75) for _, w in variants]
        if self.period_study:
            if not trace or self.compare or self.pixel_centers or os.getenv('MGR_VERIFY') == '1':
                raise ValueError('Niezgodny tryb serii okresów')
            sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'okres'))
            from plan_okres import plan
            periods = plan(self.block)
            schedule = [(.2, w, 15) for _, w in periods]
        for i, (angle, age, phase) in enumerate(schedule, 1):
            if self.compare:
                version = variants[i-1][0]
                self.pixel_centers = version == 'B'
                print('WERSJA', version, flush=True)
            period_ms = periods[i-1][0] if self.period_study else 1800
            self.trial = (i, angle, age)
            # Przybliżone ustawienie centralne dla turkusowego znacznika przy spawn_z=0.
            yaw, pitch = .010-angle/sqrt(2), .139-angle/sqrt(2)
            self.command.publish(Vector3(x=yaw, y=0., z=pitch))
            ready = self.now()+2600000000
            self.wait(lambda: self.now() >= ready)
            if hypot(self.states[-1][1]-yaw, self.states[-1][2]-pitch) > .0005:
                raise ValueError('Nieosiągnięta pozycja początkowa')
            if trace:
                ticks = Path(trace).read_text().splitlines()
                tick = int(ticks[-1])
                if abs(tick-self.now()) > 150000000:
                    raise ValueError('Nieaktualny zegar sterownika')
                target = tick+200000000+phase*1000000
                self.wait(lambda: self.now() >= target)
                print('FAZA', i, angle, age, phase, flush=True)
            for ns, _, du, dv in self.frames:
                self.obrazy.writerow([*self.trial, ns, du, dv])
            for state in self.states:
                self.stany.writerow([*self.trial, *state])
            self.record = True
            self.centered = False
            start = self.now()
            for k in range(7):
                self.wait(lambda: self.now() >= start+k*period_ms*1000000)
                now = self.now()
                ns, self.image, du, dv = max(
                    (f for f in self.frames if f[0] <= now-age*1000000), key=lambda f:f[0])
                if now-ns > (age+150)*1000000:
                    raise ValueError('Zbyt stara klatka w buforze')
                cmd = super().step()
                status = 'korekta' if cmd else ('pasmo' if self.centered else 'brak')
                row = [*self.trial, now, ns, self.joint_ns, du, dv, status,
                       cmd.x if cmd else '', cmd.z if cmd else '']
                used = self.used_error if self.used_error is not None else (nan, nan)
                if self.compare:
                    row.extend([version, *used, *[self.info.k[j] for j in (0, 4, 2, 5)],
                                self.joints['turret_yaw_joint'], self.joints['sensor_pitch_joint']])
                if self.period_study:
                    row.append(period_ms)
                self.decyzje.writerow(row)
                print(self.trial, k, 'wiek', (now-ns)/1e6, 'px', round(hypot(*used), 2),
                      status, flush=True)
            self.wait(lambda: self.frames[-1][0] >= start+12000000000)
            self.record = False
            for stream in self.files:
                stream.flush()


if __name__ == '__main__':
    cv2.setNumThreads(1)
    rclpy.init()
    node = Pilot(Path(sys.argv[1]), int(sys.argv[2]))
    try:
        node.run()
    finally:
        for stream in node.files:
            stream.close()
        node.destroy_node()
        rclpy.try_shutdown()
