"""Mini-Rennbahn: a tiny slot car track for reinforcement learning.

One car drives along the centre line of a closed track. The agent picks a target
speed, the car accelerates or brakes towards it. If the lateral acceleration
v^2 * curvature exceeds the grip limit, the car flies off, stands still for one
second and continues from the same spot.

Observation (all roughly in 0..1):
    speed / V_MAX, curvature under the car and at points ahead / KAPPA_MAX
    (+ position on the lap, only with show_position=True, for own experiments)
Action: index of a target speed (0 .. V_MAX in N_SPEEDS steps)
Reward: metres driven per step, minus CRASH_PENALTY per fly-off
"""
import gymnasium as gym
import numpy as np
from gymnasium import spaces

DT = 0.05                    # s per step (20 decisions per second)
V_MAX = 4.0                  # m/s, top speed
N_SPEEDS = 9                 # target speeds 0, 0.5, ..., 4.0 m/s
ACCEL = 3.0                  # m/s^2 when speeding up
BRAKE = 5.0                  # m/s^2 when braking
GRIP = 4.0                   # m/s^2, max. lateral acceleration before the car flies off
CRASH_PENALTY = 5.0          # reward points lost per fly-off
CRASH_WAIT = 1.0             # s standing still after a fly-off
RADARS = {                   # m ahead where the curvature is measured (0 = right under the car)
    "lang": (0.0, 0.3, 0.6, 1.2, 2.0),
    "kurz": (0.0, 0.3),
}
KAPPA_MAX = 5.0              # 1/m, used to scale the curvature (radius 0.2 m)
EPISODE_STEPS = 1200         # 60 s per episode
DS = 0.01                    # m, resolution of the track tables

# A track is a closed line through these points (in metres, seen from above).
# A smooth curve (Catmull-Rom spline) is laid through them, the curvature follows from its shape.
TRACKS = {
    # training track: one long straight, wide and medium curves, a small kink
    "uebung": [(0, 0), (1.6, 0), (3.0, 0), (3.8, 0.5), (3.8, 1.4), (3.0, 1.9), (2.0, 1.7), (1.2, 2.3),
               (0.2, 2.3), (-0.6, 1.6), (-0.6, 0.6)],
    # test track: never seen in training, with a hairpin, an S-bend and a long back straight
    "test": [(0, 0), (1.2, 0), (2.3, 0), (2.95, 0.25), (3.15, 0.75), (2.75, 1.1), (2.2, 1.05), (1.75, 1.3),
             (1.75, 1.75), (2.2, 2.05), (3.3, 2.1), (3.8, 2.7), (3.3, 3.3), (2.2, 3.4), (1.0, 3.3), (-0.2, 2.9),
             (-0.6, 2.0), (-0.6, 1.0), (-0.4, 0.3)],
}


def build_track(points, smooth=0.06):
    """Lays a closed spline through the points and returns x, y and curvature (1/m), sampled every DS metres."""
    p = np.array(points, dtype=float)
    n = len(p)
    dense = []
    for i in range(n):                                   # closed Catmull-Rom spline, 200 samples per section
        p0, p1, p2, p3 = p[(i - 1) % n], p[i], p[(i + 1) % n], p[(i + 2) % n]
        for t in np.linspace(0.0, 1.0, 200, endpoint=False):
            dense.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                + (3 * p1 - p0 - 3 * p2 + p3) * t * t * t))
    dense = np.array(dense)
    closed = np.vstack([dense, dense[:1]])
    arc = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))])
    s = np.arange(0.0, arc[-1], DS)                      # resample with equal spacing along the track
    x = np.interp(s, arc, closed[:, 0])
    y = np.interp(s, arc, closed[:, 1])
    pad = 3                                              # heading change per metre = curvature
    xp, yp = np.r_[x[-pad:], x, x[:pad]], np.r_[y[-pad:], y, y[:pad]]
    heading = np.unwrap(np.arctan2(np.gradient(yp), np.gradient(xp)))[pad:-pad]
    kappa = np.abs(np.gradient(heading) / DS)
    w = max(1, int(smooth / DS))                         # smooth out the numerical noise
    kappa = np.convolve(np.r_[kappa[-w:], kappa, kappa[:w]], np.ones(w) / w, "same")[w:-w]
    return x.astype(np.float32), y.astype(np.float32), kappa.astype(np.float32)


class MiniTrackEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(self, track="uebung", radar="lang", show_position=False):
        super().__init__()
        self.track = track
        self.x, self.y, self.kappa = build_track(TRACKS[track])
        self.length = len(self.kappa) * DS
        self.radar = RADARS[radar]
        self.show_position = show_position
        n_obs = 1 + len(self.radar) + (1 if show_position else 0)
        self.observation_space = spaces.Box(0.0, 1.0, shape=(n_obs,), dtype=np.float32)
        self.action_space = spaces.Discrete(N_SPEEDS)

    def _index(self, s):
        return int((s % self.length) / DS) % len(self.kappa)

    def _kappa_at(self, s):
        return float(self.kappa[self._index(s)])

    def position(self):
        """Current x, y of the car in metres (for drawing)."""
        i = self._index(self.s)
        return float(self.x[i]), float(self.y[i])

    def _obs(self):
        o = [self.v / V_MAX] + [min(self._kappa_at(self.s + d) / KAPPA_MAX, 1.0) for d in self.radar]
        if self.show_position:
            o.append((self.s % self.length) / self.length)
        return np.array(o, dtype=np.float32)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        if options and "start" in options:               # fixed start (drive.py)
            self.s = float(options["start"])
        else:                                            # random start in training, nothing to memorise
            self.s = float(self.np_random.uniform(0, self.length))
        self.v, self.wait, self.steps = 0.0, 0, 0
        self.laps, self.crashes, self.dist = 0, 0, 0.0
        return self._obs(), {}

    def step(self, action):
        self.steps += 1
        reward = 0.0
        crashed = False
        if self.wait > 0:                                # standing still after a fly-off
            self.wait -= 1
        else:
            target = int(action) * V_MAX / (N_SPEEDS - 1)
            if target > self.v:
                self.v = min(self.v + ACCEL * DT, target)
            else:
                self.v = max(self.v - BRAKE * DT, target)
            ds = self.v * DT
            self.s += ds
            self.dist += ds
            reward += ds                                 # one point per metre
            if self.v ** 2 * self._kappa_at(self.s) > GRIP:   # too fast for this curve
                reward -= CRASH_PENALTY
                self.crashes += 1
                crashed = True
                self.v = 0.0
                self.wait = int(CRASH_WAIT / DT)
        self.laps = int(self.dist // self.length)
        truncated = self.steps >= EPISODE_STEPS
        info = {"laps": self.laps, "crashes": self.crashes, "speed": self.v, "crashed": crashed}
        return self._obs(), reward, False, truncated, info
