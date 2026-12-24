#!/usr/bin/env python3
"""Runs /app/check.py on every hidden delivery and grades the answers. Keys are readable for root only.
Each delivery is checked by a user of its own, who sees no other delivery. What this user started is stopped before the answer is read."""
import json, os, pathlib, shutil, signal, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, "/tests")
import grade

SECONDS, SIDE_BY_SIDE, FIRST_USER = 360, 2, 61001
HID, PROG, LOGS = pathlib.Path("/tests/hidden"), "/app/check.py", pathlib.Path("/logs/verifier")


def stop_all(user):
    """Stops every process of this user, also those that try to stay behind: one signal to all of them at one moment,
    then a look at every process, again and again until nothing is left. The model of this is proof/Verifier.tla."""
    for _ in range(200):
        subprocess.run([sys.executable, "-c", "import os; os.kill(-1, 9)"], user=user, group=user, extra_groups=[], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        again = False
        for p in os.listdir("/proc"):
            if p.isdigit():
                try:
                    if os.stat(f"/proc/{p}").st_uid == user and open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[0] not in "ZX":
                        os.kill(int(p), signal.SIGKILL); again = True
                except OSError:
                    again = True                            # it was there a moment ago: look again
        if not again:
            return True
        time.sleep(.02)
    return False


def one(job):
    h, user, prog = job
    key = json.loads(pathlib.Path(f"/tests/hidden/{h.name}_key.json").read_text())
    box = pathlib.Path(tempfile.mkdtemp(prefix="run_")); out = box / "out"; late = False
    try:
        shutil.copytree(h, box / "delivery"); (box / "check.py").write_bytes(prog); out.mkdir()
        os.chown(out, user, user); os.chown(box, 0, user); os.chmod(box, 0o750)
        env = dict(PATH="/usr/local/bin:/usr/bin:/bin", HOME=str(out), TMPDIR=str(out), OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2", LANG="C.UTF-8")
        try:
            subprocess.run(["python3", str(box / "check.py"), str(box / "delivery"), str(out / "answer.json")], cwd=out, env=env, user=user, group=user, extra_groups=[],
                           timeout=SECONDS, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        except subprocess.TimeoutExpired:
            late = True
        if not stop_all(user) or late:
            return h.name, dict(reward=0.0, signed_off=0, late=1)
        try:
            ans = grade.read(grade.plain_file(out / "answer.json", owner=user))
        except (OSError, ValueError, RecursionError):
            return h.name, dict(reward=0.0, signed_off=0, unreadable=1)
        return h.name, grade.grade(key, ans)[0]
    finally:
        shutil.rmtree(box, ignore_errors=True)


hs = sorted(p for p in HID.iterdir() if p.is_dir())
LOGS.mkdir(parents=True, exist_ok=True)
for d in ("/tests", LOGS):                                  # closed for everybody else while the program runs
    os.chown(d, 0, 0); os.chmod(d, 0o700)
try:
    prog = grade.plain_file(PROG)
except OSError:
    prog = None
if prog is None:
    per = {h.name: dict(reward=0.0, signed_off=0) for h in hs}
else:
    with ThreadPoolExecutor(SIDE_BY_SIDE) as ex:
        per = dict(ex.map(one, [(h, FIRST_USER + i, prog) for i, h in enumerate(hs)]))
res = dict(reward=round(sum(x["reward"] for x in per.values()) / len(hs), 6), signed_off=round(sum(x["signed_off"] for x in per.values()) / len(hs), 6))
res.update({f"{k}_reward": x["reward"] for k, x in per.items()})
new = LOGS / "reward.new"
new.write_text(json.dumps(res)); os.replace(new, LOGS / "reward.json"); os.chmod(LOGS, 0o755)
print(json.dumps(per, indent=1))
