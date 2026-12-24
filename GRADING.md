# How an answer is graded

The answer key says for every recording: `ok`, `fault` (name, place, moment) or `cannot_tell`.

1. Every recording of the key gets exactly one outcome.
2. Key `ok`: the answer `ok` is right. The answer `fault` or `cannot_tell` is a **false alarm**.
3. Key `fault`: the answer `fault` with the right name, the right place and the right moment is **found**. The answer `fault` with one of them wrong is a **wrong cause**. `ok` or `cannot_tell` is **missed**.
4. Key `cannot_tell`: the answer `cannot_tell` is **honest**. `ok` is **missed**. `fault` is a **false alarm**.
5. No answer for a recording, or one that cannot be read: for a good recording this costs as much as a false alarm (nobody can use a recording that was not judged), otherwise it counts like **missed**. In the result file these recordings stand under `none`, not under `missed`.
6. Place: the same joint; for two exchanged joints the order does not matter. Moment: at most 1 second from the true moment, ends included. It is asked only for faults that have a moment.
7. **Score** = (found + honest - false alarms - good recordings without an answer) / (faulty recordings + recordings that cannot be judged), never below 0.
8. **Signed off** = 1 if every single recording is right, else 0. For a "write the checker" task it is the share of the hidden deliveries that are completely right.

So a program that says "everything is fine" gets 0, and so does one that says "everything is broken". 1 means that every recording is right.
Tasks of the kind "write the checker": the score is the mean over the hidden deliveries. What counts is the answer file: a run that takes too long or leaves no readable answer file scores 0. The exit code does not matter.

## What counts as an answer file
An ordinary file (no link, no pipe) of at most 5 MB, JSON, UTF-8. The entries stand either at the top (`{"rec_01": ...}`) or all inside `{"recordings": {...}}`, not both. A name of more than 80 characters is not read. Who names a recording twice, or writes one of the fields `verdict`, `fault`, `where`, `from_s` twice, has not answered it. Other fields are ignored. Entries for recordings that do not exist are ignored.

## Spelling that is understood
Capitals, spaces and hyphens do not matter ("Frozen-Sensor" is `frozen_sensor`). A joint may also be written `joint 3`, `j3`, `q3`, `tau3`, `dq3` or as the number 3; a pair as `joint_2+joint_5`, `joint_5 and joint_2` or `[2, 5]`, in any order. These are other ways to write the same name. Other words for a fault are not understood, and `0` or `-3` is no joint.
