"""Trains a PPO agent on the Mini-Rennbahn. Everything of a run lands in ergebnisse/<name>/.

While training, a line every 20,000 steps shows how the AI is doing. Three snapshots
(early, middle, final) are saved so that drive.py can let them race each other.
"""
import argparse
import csv
import glob
import json
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from mini_track_env import EPISODE_STEPS, DT, MiniTrackEnv

STAGES = (20_000, 80_000)            # snapshots besides the final model, in training steps


def read_monitor(log_dir):
    """Reads all *.monitor.csv files of a run (no pandas needed), sorted by time: (t, reward, length, crashes)."""
    episodes = []
    for path in glob.glob(os.path.join(log_dir, "*.monitor.csv")):
        with open(path, newline="", encoding="utf-8") as f:
            next(f)                                    # first line is a JSON header from Stable-Baselines3
            for row in csv.DictReader(f):
                episodes.append((float(row["t"]), float(row["r"]), int(row["l"]), int(float(row.get("crashes") or 0))))
    episodes.sort()
    return episodes


def de_int(n):
    """12345 -> '12.345' (German thousands separator)."""
    return f"{n:,}".replace(",", ".")


def de_num(x, digits=1):
    """3.75 -> '3,8' (German decimal comma)."""
    return f"{x:.{digits}f}".replace(".", ",")


def moving_mean(values, window):
    return [sum(values[max(0, i - window + 1):i + 1]) / (i - max(0, i - window + 1) + 1) for i in range(len(values))]


def plot_learning_curve(run_dir, window=20):
    """Plots reward and fly-offs per 60 s episode over the training steps."""
    episodes = read_monitor(os.path.join(run_dir, "logs"))
    if not episodes:
        print(f"Keine Episoden in {run_dir} gefunden.")
        return
    steps, rewards, crashes, total = [], [], [], 0
    for _, r, l, c in episodes:
        total += l
        steps.append(total)
        rewards.append(r)
        crashes.append(c)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7, 5.5), sharex=True)
    a1.plot(steps, rewards, color="#cccccc", lw=0.8)
    a1.plot(steps, moving_mean(rewards, window), color="#c0392b", lw=2)
    a1.set_ylabel("Belohnung pro Fahrt")
    a1.set_title(f"Lernkurve {os.path.basename(run_dir)} (je Fahrt 60 s)")
    a2.plot(steps, crashes, color="#cccccc", lw=0.8)
    a2.plot(steps, moving_mean(crashes, window), color="#2c3e50", lw=2)
    a2.set_ylabel("Abflüge pro Fahrt")
    a2.set_xlabel("Trainingsschritte")
    for a in (a1, a2):
        a.grid(alpha=0.3)
        for st in STAGES:
            a.axvline(st, color="#999999", ls=":", lw=1)
    fig.tight_layout()
    out = os.path.join(run_dir, "lernkurve.png")
    fig.savefig(out, dpi=150)
    print(f"Lernkurve gespeichert: {out}")


def make_callback(run_dir, total_steps, every=20_000):
    from stable_baselines3.common.callbacks import BaseCallback

    class Progress(BaseCallback):
        """Prints the progress in German and saves the snapshots."""

        def _on_training_start(self):
            self.next_print = every
            self.saved = set()
            self.t0 = time.time()

        def _on_step(self):
            n = self.num_timesteps
            for st in STAGES:
                if n >= st and st not in self.saved:
                    self.model.save(os.path.join(run_dir, f"stufe_{st // 1000:03d}k"))
                    self.saved.add(st)
            if n >= self.next_print:
                self.next_print += every
                eps = list(self.model.ep_info_buffer)[-20:]
                if eps:
                    laps = sum(e.get("laps", 0) for e in eps) / len(eps)
                    crashes = sum(e.get("crashes", 0) for e in eps) / len(eps)
                    reward = sum(e["r"] for e in eps) / len(eps)
                    print(f"Schritt {de_int(n):>7} von {de_int(total_steps)} | {time.time() - self.t0:5.0f} s | "
                          f"pro Fahrt: {de_num(laps):>4} Runden, {de_num(crashes):>4} Abflüge, "
                          f"Belohnung {de_num(reward):>6}")
            return True

    return Progress()


ap = argparse.ArgumentParser()
ap.add_argument("--name", default="modell", help="name of the run, results go to ergebnisse/<name>/")
ap.add_argument("--steps", type=int, default=300_000, help="training steps")
ap.add_argument("--track", default="uebung", help="training track")
ap.add_argument("--radar", default="lang", choices=["lang", "kurz"], help="how far the car looks ahead")
ap.add_argument("--position", action="store_true", help="also show the position on the lap (own experiments)")
ap.add_argument("--plot-only", action="store_true", help="only draw the learning curve of an existing run")
args = ap.parse_args()

run_dir = os.path.join("ergebnisse", args.name)
if not args.plot_only:
    from stable_baselines3 import PPO
    from stable_baselines3.common.env_util import make_vec_env

    os.makedirs(run_dir, exist_ok=True)
    settings = dict(track=args.track, radar=args.radar, show_position=args.position, steps=args.steps)
    with open(os.path.join(run_dir, "einstellungen.json"), "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)              # drive.py reads this, so the run drives with the same view
    env = make_vec_env(MiniTrackEnv, n_envs=4, seed=0, monitor_dir=os.path.join(run_dir, "logs"),
                       env_kwargs=dict(track=args.track, radar=args.radar, show_position=args.position),
                       monitor_kwargs=dict(info_keywords=("laps", "crashes")))
    print(f"Training auf '{args.track}' mit {de_int(args.steps)} Schritten, eine Fahrt = {EPISODE_STEPS * DT:.0f} s")
    t0 = time.time()
    model = PPO("MlpPolicy", env, verbose=0, seed=0)
    model.learn(total_timesteps=args.steps, callback=make_callback(run_dir, args.steps))
    model.save(os.path.join(run_dir, "modell"))
    m, s = divmod(int(time.time() - t0), 60)
    print(f"Fertig nach {m} min {s} s. Modell und Zwischenstände liegen in {run_dir}")

plot_learning_curve(run_dir)
