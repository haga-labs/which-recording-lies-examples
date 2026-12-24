#!/usr/bin/env python3
"""Try the example tasks without Harbor.

  python3 try.py                                  list the tasks
  python3 try.py check-logs-02 answer.json        grade your answers for a "check" task
  python3 try.py write-logs-02 check.py           run your program on the 8 blind deliveries and grade it

For a "check" task this needs only Python. For the "write" task your program runs as you, without a sandbox and with the answers
in reach, so run only a program you trust. Harbor runs it closed off.
"""
import importlib.util, json, pathlib, subprocess, sys, tempfile

TASKS = pathlib.Path(__file__).resolve().parent / "tasks"


def grader(task):
    spec = importlib.util.spec_from_file_location("grade", task / "tests" / "grade.py")
    m = importlib.util.module_from_spec(spec); sys.dont_write_bytecode = True; spec.loader.exec_module(m)
    return m


def one(g, key_file, answer_file, show):
    key = json.loads(key_file.read_text(encoding="utf-8"))
    try:
        answer = g.read(g.plain_file(answer_file))
    except (OSError, ValueError, RecursionError) as e:
        print(f"  no readable answer file ({type(e).__name__}: {e}): it counts as empty"); answer = {}
    total, each = g.grade(key, answer)
    if show:
        words = dict(right_ok="right, it is good", found="right, fault found", honest="right, nobody can tell", wrong_cause="a fault, but wrong name, place or time",
                     missed="missed", false_alarm="false alarm", none="no answer")
        for r, o in each.items():
            print(f"  {r}  {words[o]}")
    return total


def main(argv):
    if len(argv) != 2 or not (TASKS / argv[0] / "tests").is_dir():
        print(__doc__); print("Tasks:")
        for t in sorted(TASKS.iterdir()):
            level = next(x.split('"')[1] for x in (t / "task.toml").read_text().splitlines() if x.startswith("level"))
            print(f"  {t.name:16}{level}")
        return 0 if not argv else 2
    task, mine = TASKS / argv[0], pathlib.Path(argv[1]).absolute(); g = grader(task)
    mine = mine.parent.resolve() / mine.name                # the folder may be reached by a link, the file itself may not be one
    if not mine.is_file():
        print("There is no file", argv[1]); return 2
    if (task / "tests" / "key.json").exists():
        r = one(g, task / "tests" / "key.json", mine, True)
        print(f"score {r['reward']:.2f}   (found {r['found']} of {r['faults']} faults, said 'cannot tell' rightly {r['honest']} of {r['blind']}, false alarms {r['false_alarm']})")
        return 0
    scores = []
    for h in sorted(p for p in (task / "tests" / "hidden").iterdir() if p.is_dir()):
        with tempfile.TemporaryDirectory() as box:
            out = pathlib.Path(box).resolve() / "answer.json"; note = ""
            try:
                p = subprocess.run([sys.executable, str(mine), str(h), str(out)], cwd=box, timeout=360, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
                note = (p.stderr.strip().splitlines() or [""])[-1]
            except subprocess.TimeoutExpired:
                out.unlink(missing_ok=True); note = "stopped after 6 minutes"
            r = one(g, h.with_name(h.name + "_key.json"), out, False); scores.append(r["reward"])
            print(f"  {h.name}  {r['reward']:.2f}   {note}")
    print(f"score {sum(scores) / len(scores):.2f}   (mean of {len(scores)} blind deliveries)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
