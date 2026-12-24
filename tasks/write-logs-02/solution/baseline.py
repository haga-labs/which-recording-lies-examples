"""A plain rule script, as many data checkers work today: no arm model, no camera model, no comparison between recordings.
It answers the question "is a simple script enough?".   python3 baseline.py <delivery folder> <answer.json>"""
import json, pathlib, sys
import numpy as np
import pandas as pd


def runs(flag):
    """Longest run of True: (start, length)."""
    best, s = (0, 0), None
    for i, f in enumerate(np.append(flag, False)):
        if f and s is None:
            s = i
        if not f and s is not None:
            best = max(best, (s, i - s), key=lambda x: x[1]); s = None
    return best


def logs(d, tr):
    t = d.t.to_numpy(); dt = float(np.median(np.diff(t))); J = range(1, 7)
    q = d[[f"q{j}" for j in J]].to_numpy(); c = d[[f"cmd{j}" for j in J]].to_numpy();
    if tr is not None and tr.x.isna().mean() > .5:
        return dict(verdict="cannot_tell")
    if "tau1" in d and (np.abs(d[[f"tau{j}" for j in J]].to_numpy()).max(1) < 1e-6).mean() > .5:
        return dict(verdict="cannot_tell")
    if np.abs(q - c).max() < 1e-5:
        return dict(verdict="fault", fault="command_copy", where="joints")
    for j in range(6):                                     # one angle column stands still although its command moves
        s, n = runs(np.abs(np.diff(q[:, j])) < 1e-7)
        if n * dt >= .25 and np.ptp(c[s:s + n + 1, j]) > .005:
            return dict(verdict="fault", fault="frozen_sensor", where=f"joint_{j+1}", from_s=round(float(t[s]), 2))
    s, n = runs((np.abs(np.diff(q, 2, axis=0)).max(1) < 2.1e-5) & (np.abs(np.diff(q, axis=0))[1:].max(1) > 5e-5))
    if n * dt >= .4:                                       # straight lines in all columns
        return dict(verdict="fault", fault="filled_gap", where="joints", from_s=round(float(t[s]), 2))
    e = np.array([[np.sqrt(np.mean((q[:, a] - c[:, b]) ** 2)) for b in range(6)] for a in range(6)])
    for a in range(6):                                     # a column follows the command of another joint
        for b in range(a + 1, 6):
            if e[a, b] < .3 * e[a, a] and e[b, a] < .3 * e[b, b]:
                return dict(verdict="fault", fault="swapped_joints", where=f"joint_{a+1}+joint_{b+1}")
    return None


def pictures(path, d):
    import av
    with av.open(str(path)) as f:
        g = np.stack([x.to_ndarray(format="gray").astype(np.float32) for x in f.decode(video=0)])
    if (g.mean((1, 2)) < 30).mean() > .5:
        return dict(verdict="cannot_tell")
    t = np.arange(len(g)) / 10
    q = d[[f"q{j}" for j in range(1, 7)]].to_numpy(); speed = np.interp(t[1:], d.t[1:], np.abs(np.diff(q, axis=0)).max(1) * 100)
    diff = np.abs(np.diff(g, axis=0))
    s, n = runs((diff.mean((1, 2)) < .15 * np.median(diff.mean((1, 2)))) & (speed > .1))
    if n >= 5:
        return dict(verdict="fault", fault="frozen_video", where="video", from_s=round(float(t[s]), 2))
    moved = (diff > 12).mean((1, 2))                       # everything in the picture changes at once and stays changed
    light = g.mean((1, 2)); moved[np.abs(np.diff(light)) > .08 * np.median(light)] = 0     # the light changed, not the camera
    k = int(np.argmax(moved))
    if moved[k] > 4 * np.partition(moved, -3)[-3] and 3 < k < len(g) - 4:
        return dict(verdict="fault", fault="camera_moved", where="camera", from_s=round(float(t[k + 1]), 2))
    return None


def main(folder, out):
    folder, ans = pathlib.Path(folder), {}
    for r in sorted((folder / "recordings").iterdir()):
        try:
            d = pd.read_parquet(r / "joints.parquet"); tr = pd.read_parquet(r / "tracker.parquet") if (r / "tracker.parquet").exists() else None
            a = logs(d, tr)
            if a is None and (r / "video.mp4").exists():
                a = pictures(r / "video.mp4", d)
        except Exception as e:
            print(r.name, repr(e), file=sys.stderr); a = None
        ans[r.name] = a or dict(verdict="ok")
    pathlib.Path(out).write_text(json.dumps(ans))


if __name__ == "__main__":
    main(*sys.argv[1:3])
