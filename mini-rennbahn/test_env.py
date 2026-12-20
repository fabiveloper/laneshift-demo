"""Quick self-test without training: random driver vs. a simple hand-made driver."""
import numpy as np

from mini_track_env import GRIP, KAPPA_MAX, N_SPEEDS, V_MAX, MiniTrackEnv


def run(env, policy, seed=0):
    obs, _ = env.reset(seed=seed)
    total, done = 0.0, False
    while not done:
        obs, r, term, trunc, info = env.step(policy(obs))
        total += r
        done = term or trunc
    return total, info


def careful(obs):
    """Drives as fast as the tightest curve in the radar allows."""
    k = max(obs[1:6]) * KAPPA_MAX
    v = V_MAX if k == 0 else min(V_MAX, 0.9 * (GRIP / k) ** 0.5)
    return int(v / V_MAX * (N_SPEEDS - 1))


rng = np.random.default_rng(0)
for track in ("uebung", "test"):
    env = MiniTrackEnv(track=track)
    assert env.observation_space.shape == (6,)
    r_rand, i_rand = run(env, lambda o: int(rng.integers(N_SPEEDS)))
    r_full, i_full = run(env, lambda o: N_SPEEDS - 1)
    r_care, i_care = run(env, careful)
    print(f"{track:7s} Rundenlänge {env.length:.2f} m | "
          f"Zufall: {r_rand:6.1f} Punkte, {i_rand['crashes']} Abflüge | "
          f"Vollgas: {r_full:6.1f}, {i_full['crashes']} Abflüge | "
          f"Vorsichtig: {r_care:6.1f}, {i_care['crashes']} Abflüge, {i_care['laps']} Runden")
    assert i_full["crashes"] > 0, "full throttle must fly off somewhere"
    assert i_care["crashes"] < i_full["crashes"], "the careful driver must fly off less than full throttle"
    assert r_care > r_full and r_care > r_rand
assert MiniTrackEnv(show_position=True).observation_space.shape == (7,)
assert MiniTrackEnv(radar="kurz").observation_space.shape == (3,)
env = MiniTrackEnv()
obs, _ = env.reset(seed=3, options={"start": 0.0})
assert env.s == 0.0 and env.v == 0.0, "fixed start for drive.py"
for name in ("uebung", "test"):                  # tracks must be closed and not too tight
    e = MiniTrackEnv(track=name)
    gap = ((e.x[0] - e.x[-1]) ** 2 + (e.y[0] - e.y[-1]) ** 2) ** 0.5
    assert gap < 0.05, f"track {name} is not closed"
    assert float(e.kappa.max()) < KAPPA_MAX, f"track {name} has a curve tighter than 1/KAPPA_MAX"
print("Selbsttest OK")
