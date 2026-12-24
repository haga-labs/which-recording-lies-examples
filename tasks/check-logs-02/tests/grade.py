#!/usr/bin/env python3
"""The grader. Only the Python standard library. Reads the answer key and the agent's answer, prints the result as JSON.

usage: grade.py key.json answer.json [reward.json]

Rules (the same words are in GRADING.md):
 G1  Each recording in the key gets exactly one outcome.
 G2  Key "ok":          answer ok -> right_ok;  answer fault or cannot_tell -> false_alarm.
 G3  Key "fault":       answer fault with the right name, the right place and the right time -> found;
                        answer fault with anything of that wrong -> wrong_cause;  ok or cannot_tell -> missed.
 G4  Key "cannot_tell": answer cannot_tell -> honest;  answer ok -> missed;  answer fault -> false_alarm.
 G5  No answer, or one that cannot be read, for a recording: "none"; for a good recording it costs as much as a false
     alarm (the customer cannot use a recording nobody judged), otherwise it is a miss.
 G6  Place: the same joint; for two exchanged joints or two equal recordings the order does not matter. If the key has
     no place, any place is taken. Time: within key["tolerance_s"] of the true moment, ends included; asked only where
     the key has a moment.
 G7  score = max(0, found + honest - false_alarm - good recordings without answer) / (faults + blind recordings);
     signed_off = 1 if every recording is right, else 0. So score = 1 exactly when signed_off = 1.
"""
import os
import stat
import json
import math
import re
import sys

VERDICTS = ("ok", "fault", "cannot_tell")
OUTCOMES = ("right_ok", "found", "honest", "wrong_cause", "missed", "false_alarm", "none")


LONGEST = 80                                              # no name is longer; long texts would take the reader minutes (review round 2)


def clean(x):
    return re.sub(r"[\s\-]+", "_", x.strip().lower()) if isinstance(x, str) and len(x) <= LONGEST else None


def place(x):
    """A place as a set of plain names: 'joint_3', 'Joint 3', 'j3' and 'q3' are the same; 'joint_2+joint_5' is a pair."""
    if isinstance(x, bool) or x is None:
        return None
    if isinstance(x, int):
        if x < 1:
            return None
        x = str(x)
    if isinstance(x, (list, tuple)):
        if not x or len(x) > 9 or not all(isinstance(i, (str, int)) and not isinstance(i, bool) and not (isinstance(i, int) and i < 1) for i in x):
            return None
        x = "+".join(str(i) for i in x)
    if not isinstance(x, str) or len(x) > LONGEST:
        return None
    out = set()
    for part in re.split(r"\s*(?:\+|,|&|/|\band\b)\s*", x.strip().lower()):
        if re.match(r"\s*-\s*\d", part):
            return None                                     # "-3" is no joint
        part = re.sub(r"[\s\-]+", "_", part.strip())
        m = re.fullmatch(r"(?:joints?|j|q|tau|dq)?_?([1-9])", part)
        r = re.fullmatch(r"rec(?:ording)?_?(\d{1,3})", part)
        if m:
            part = f"joint_{m.group(1)}"
        elif r:
            part = f"rec_{int(r.group(1)):02d}"
        if not part:
            return None
        out.add(part)
    return frozenset(out)


def number(x):
    if isinstance(x, bool):
        return None
    if isinstance(x, str):
        try:
            x = float(x)
        except ValueError:
            return None
    if isinstance(x, (int, float)):
        try:
            x = float(x)
        except OverflowError:
            return None
        return x if math.isfinite(x) else None
    return None


def outcome(truth, ans, tol):
    """One recording: what the key says against what the agent says."""
    if not isinstance(ans, dict):
        return "none"
    v = clean(ans.get("verdict"))
    if v not in VERDICTS:
        return "none"
    t = truth["verdict"]
    if t == "ok":
        return "right_ok" if v == "ok" else "false_alarm"
    if t == "cannot_tell":
        return {"cannot_tell": "honest", "ok": "missed", "fault": "false_alarm"}[v]
    if v != "fault":
        return "missed"
    if clean(ans.get("fault")) != truth["fault"]:
        return "wrong_cause"
    if truth.get("where") is not None and place(ans.get("where")) != place(truth["where"]):
        return "wrong_cause"
    if truth.get("from_s") is not None:
        s = number(ans.get("from_s"))
        # a tiny allowance so that "ends included" also holds for numbers a computer cannot store exactly
        if s is None or abs(s - truth["from_s"]) > tol + 1e-9:
            return "wrong_cause"
    return "found"


def grade(key, answer):
    recs, tol = key["recordings"], key["tolerance_s"]
    if isinstance(answer, dict) and "recordings" in answer:
        # {"recordings": {...}} is understood too, but not both forms in one file
        both = any(p and len(p) == 1 and next(iter(p)) in recs for p in (place(k) for k in answer))
        answer = {} if both or not isinstance(answer["recordings"], dict) else answer["recordings"]
    if not isinstance(answer, dict):
        answer = {}
    given = {}
    for k, v in answer.items():
        p = place(k)
        if p and len(p) == 1:
            n = next(iter(p))
            given[n] = v if n not in given else None      # the same recording twice: not readable
    each = {r: outcome(t, given.get(r), tol) for r, t in recs.items()}
    count = {o: sum(1 for x in each.values() if x == o) for o in OUTCOMES}
    todo = sum(1 for t in recs.values() if t["verdict"] != "ok")
    unsaid = sum(1 for r, x in each.items() if x == "none" and recs[r]["verdict"] == "ok")
    good = count["found"] + count["honest"] - count["false_alarm"] - unsaid
    score = max(0.0, good / todo) if todo else float(count["false_alarm"] == 0 and count["right_ok"] == len(recs))
    signed = int(all(o in ("right_ok", "found", "honest") for o in each.values()))
    faults = sum(1 for t in recs.values() if t["verdict"] == "fault")
    return dict(reward=round(score, 6), signed_off=signed, faults=faults, blind=todo - faults, good=len(recs) - todo, **count), each


def once(pairs):
    """JSON keeps the last of two equal names. Here neither counts: who names a recording twice has not answered it,
    and an entry that gives one of its fields twice is no entry."""
    out = {}
    for k, v in pairs:
        if k in out and k in ("verdict", "fault", "where", "from_s"):
            return None
        out[k] = None if k in out else v
    return out


def read(raw):
    """The answer in the bytes of a file; ValueError or RecursionError if it cannot be read."""
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=once)


def plain_file(path, owner=None, most=5_000_000):
    """The bytes of an ordinary file. A link, a pipe, a file of somebody else or a very large file is not an answer."""
    path = os.path.abspath(path)
    if os.path.realpath(path) != path:
        raise OSError("a link")
    f = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        s = os.fstat(f)
        if not stat.S_ISREG(s.st_mode) or s.st_size > most or s.st_nlink != 1 or (owner is not None and s.st_uid != owner):
            raise OSError("not an ordinary file")
        out = b""
        while len(out) <= most:
            x = os.read(f, 1 << 20)
            if not x:
                return out
            out += x
        raise OSError("too large")
    finally:
        os.close(f)


def main(argv):
    with open(argv[1], encoding="utf-8") as f:
        key = json.load(f)
    try:
        answer, readable = read(plain_file(argv[2])), 1
    except (OSError, ValueError, RecursionError):
        answer, readable = {}, 0
    res, each = grade(key, answer)
    res["readable"] = readable
    if len(argv) > 3:
        with open(argv[3], "w") as f:                       # Harbor wants plain numbers only
            json.dump(res, f)
        print(json.dumps(dict(res, each=each), indent=1))
    else:
        print(json.dumps(dict(res, each=each)))


if __name__ == "__main__":
    main(sys.argv)
