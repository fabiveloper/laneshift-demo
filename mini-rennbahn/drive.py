"""Lets the trained AI drive on a track and shows it live from above.

By default all snapshots of a run race each other on the same track: the AI after
20,000 and 80,000 training steps and the final model. Each fly-off leaves an x in the colour of the car.
By default 60 s of driving are shown twice as fast.
    python drive.py                      # run "modell" on the training track
    python drive.py --track test         # on the test track it has never seen
    python drive.py --vollgas            # plus a car that always drives at full speed
    python drive.py --gif rennen.gif     # save as an animated GIF instead of a window
"""
import argparse
import glob
import json
import os

import matplotlib
import numpy as np

from mini_track_env import DT, N_SPEEDS, MiniTrackEnv

COLORS = ["#f39c12", "#2980b9", "#c0392b", "#8e44ad"]
LANE_OFFSET = 0.07                   # m between the drawn cars, so they do not cover each other


def stage_label(path):
    base = os.path.basename(path)
    if base.startswith("stufe_"):
        return f"nach {int(base[6:9]):,}.000 Schritten".replace(",", ".")
    return "fertig trainiert"


def load_cars(run_dir, final_only, full_throttle):
    """Returns a list of (label, policy) with policy(obs) -> action."""
    from stable_baselines3 import PPO

    paths = [] if final_only else sorted(glob.glob(os.path.join(run_dir, "stufe_*.zip")))
    paths.append(os.path.join(run_dir, "modell.zip"))
    cars = []
    for p in paths:
        if not os.path.exists(p):
            raise SystemExit(f"{p} fehlt. Erst trainieren: python train.py --name {os.path.basename(run_dir)}")
        model = PPO.load(p)
        model.set_random_seed(0)
        # Snapshots drive like they did at that point of the training: they still try things out
        # (actions drawn by chance). The final model always takes its best choice.
        explore = os.path.basename(p).startswith("stufe_")
        cars.append((stage_label(p), lambda o, m=model, d=not explore: int(m.predict(o, deterministic=d)[0])))
    if full_throttle:
        cars.append(("immer Vollgas", lambda o: N_SPEEDS - 1))
    return cars


def race(cars, env_kwargs, seconds, speedup, gif=None, title=""):
    """Drives all cars at the same time and animates them. Returns the results per car."""
    if gif:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, PillowWriter

    envs = [MiniTrackEnv(**env_kwargs) for _ in cars]
    obs = [e.reset(seed=0, options={"start": 0.0})[0] for e in envs]
    ref = envs[0]
    nx, ny = np.gradient(ref.y), -np.gradient(ref.x)           # normal of the track, for the drawn lanes
    norm = np.hypot(nx, ny) + 1e-9
    nx, ny = nx / norm, ny / norm

    fig = plt.figure(figsize=(9, 6))
    ax = fig.add_axes([0.03, 0.05, 0.62, 0.85])
    panel = fig.add_axes([0.67, 0.05, 0.31, 0.85])
    panel.axis("off")
    ax.plot(ref.x, ref.y, color="#555555", lw=10, solid_capstyle="round", zorder=1)
    ax.plot(ref.x, ref.y, color="#dddddd", lw=1, ls="--", zorder=2)
    ax.plot(ref.x[0], ref.y[0], marker="s", color="black", ms=8, zorder=3)
    ax.set_aspect("equal")
    ax.axis("off")
    clock = ax.set_title(title, loc="left", fontsize=11)
    dots, crash_marks, texts = [], [], []
    for i, (label, _) in enumerate(cars):
        dots.append(ax.plot([], [], "o", color=COLORS[i % len(COLORS)], ms=11, mec="white", mew=1.5, zorder=5)[0])
        crash_marks.append(ax.plot([], [], "X", color=COLORS[i % len(COLORS)], ms=11, mec="white", mew=1.2, zorder=4)[0])
        panel.text(0.0, 0.95 - i * 0.22, label, color=COLORS[i % len(COLORS)], fontsize=12, fontweight="bold",
                   transform=panel.transAxes, va="top")
        texts.append(panel.text(0.0, 0.88 - i * 0.22, "", fontsize=11, transform=panel.transAxes, va="top",
                                family="monospace"))
    crash_xy = [[] for _ in cars]

    def lane_xy(i):
        """Position of car i on its own drawn lane, so that cars and crosses do not cover each other."""
        env = envs[i]
        k = env._index(env.s)
        off = (i - (len(cars) - 1) / 2) * LANE_OFFSET
        return env.x[k] + off * nx[k], env.y[k] + off * ny[k]
    steps_total = int(seconds / DT)
    per_frame = max(1, int(round(speedup)))
    state = {"step": 0}

    def update(_):
        for _ in range(per_frame):
            if state["step"] >= steps_total:
                break
            state["step"] += 1
            for i, (_, policy) in enumerate(cars):
                obs[i], _, _, _, info = envs[i].step(policy(obs[i]))
                if info["crashed"]:
                    crash_xy[i].append(lane_xy(i))
        for i, env in enumerate(envs):
            x, y = lane_xy(i)
            dots[i].set_data([x], [y])
            if crash_xy[i]:
                cx, cy = zip(*crash_xy[i])
                crash_marks[i].set_data(cx, cy)
            texts[i].set_text(f"Runden  {env.laps:3d}\nAbflüge {env.crashes:3d}\nTempo   {env.v:4.1f} m/s")
        clock.set_text(f"{title}   {state['step'] * DT:5.1f} s / {seconds:.0f} s")
        return dots + crash_marks + texts + [clock]

    frames = int(np.ceil(steps_total / per_frame)) + 1
    anim = FuncAnimation(fig, update, frames=frames, interval=DT * 1000, blit=False, repeat=False)
    if gif:
        anim.save(gif, writer=PillowWriter(fps=int(1 / DT)))
        print(f"Animation gespeichert: {gif}")
    else:
        plt.show()
    if state["step"] < steps_total:                            # window closed early: drive the rest without drawing
        update(None)
        while state["step"] < steps_total:
            update(None)
    return [(label, env.laps, env.crashes) for (label, _), env in zip(cars, envs)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="modell", help="run in ergebnisse/<name>/")
    ap.add_argument("--track", default="uebung", help="track to drive on (uebung or test)")
    ap.add_argument("--sekunden", type=float, default=60, help="driving time in seconds")
    ap.add_argument("--zeitraffer", type=float, default=2, help="1 = real time, 2 = twice as fast, ...")
    ap.add_argument("--nur-fertig", action="store_true", help="only the final model, no snapshots")
    ap.add_argument("--vollgas", action="store_true", help="add a car that always drives at full speed")
    ap.add_argument("--gif", help="save as animated GIF instead of showing a window")
    args = ap.parse_args()

    run_dir = os.path.join("ergebnisse", args.name)
    with open(os.path.join(run_dir, "einstellungen.json"), encoding="utf-8") as f:
        settings = json.load(f)
    env_kwargs = dict(track=args.track, radar=settings["radar"], show_position=settings["show_position"])
    if args.gif and not os.path.dirname(args.gif):          # plain file name: keep it next to the model
        args.gif = os.path.join(run_dir, args.gif)
    cars = load_cars(run_dir, args.nur_fertig, args.vollgas)
    seen = "kennt sie aus dem Training" if args.track == settings["track"] else "hat sie nie gesehen"
    results = race(cars, env_kwargs, args.sekunden, args.zeitraffer, args.gif,
                   title=f"Strecke '{args.track}' ({seen})")
    print(f"\n{args.name} auf '{args.track}' ({seen}), {args.sekunden:.0f} s:")
    for label, laps, crashes in results:
        print(f"  {label:24s} {laps:3d} Runden {crashes:3d} Abflüge")
