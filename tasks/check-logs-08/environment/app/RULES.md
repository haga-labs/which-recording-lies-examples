# Checking a delivery of robot recordings

We buy recordings of a robot arm from an outside team and train on them. A bad recording teaches the robot the wrong thing. A good recording thrown away is money lost.
Please check this delivery. Say for every recording whether it is good, what is wrong with it, or that it cannot be judged.

## 1. The files

- `/app/recordings.csv`: one line per recording: `id, day, start, operator, object, object_kg, remark`.
- `/app/robot.urdf`: the arm: lengths, joint axes and limits, weight, centre of mass and inertia of every link (the gripper belongs to `link_6`). The link `hand` is the middle of the gripper.
- `/app/recordings/<id>/joints.parquet`: the robot's log, 100 rows per second.
  `t` seconds since the recording began; `q1..q6` measured joint angles (rad); `dq1..dq6` joint speeds (rad/s), worked out by the robot from the same angle sensors; `tau1..tau6` motor torques (N m): what the motor gives to hold and move the arm, friction included; `cmd1..cmd6` commanded angles (rad); `grip` opening of the gripper, 1 is open.
- `/app/recordings/<id>/tracker.parquet`: a motion tracker in the room that looks at a marker plate on the robot's hand, about 60 readings per second. `t` seconds, stamped by the tracker; `x, y, z` place of the plate (m) and `qw, qx, qy, qz` its direction (quaternion), both as the tracker sees them. Empty values: the plate was not seen.

## 2. What is normal

None of this is a fault:

- The file `robot.urdf` is the drawing. The real arm differs a little from it, always in the same way: lengths and joint places by up to 2.4 mm, directions of joint axes by up to 0.4 degrees, weights by up to 12 %.
- The joints give a little under load, like stiff springs behind the angle sensors: up to about half a degree at the shoulder. This is always the same for the same load.
- This arm and this tracker have habits of their own that nobody has written down: small regular errors of the joint sensors, of the gears, of the friction, of the tracker's lens and the like, usually a few millimetres and tenths of a degree at the hand, at the edge of what the tracker sees up to 2 centimetres. They follow the same laws in every recording, so they are not faults.
- Nobody wrote down where the tracker stands. It is set up anew every morning. If it moves during the day, it stays in its new place. That happens only during recordings, never between them. Later recordings are fine as long as it stood still during them.
- Nobody wrote down where the marker plate sits on the hand. It stays on the hand over all days. If it slips, it stays in its new place. Later recordings are fine as long as it did not slip during them.
- Every place of the tracker and every seat of the marker plate was used in at least three good recordings. One exception: if the plate slipped in the very last recording, no good recording shows its new seat.
- The readings of the tracker come a few hundredths of a second late. The delay was not measured. It is the same in all recordings to within 4 ms. Its lengths are right to within 0.15 %, always the same (not counting the habits of this arm and tracker).
- The plate may be hidden from the tracker for up to 2 s at a time.
- The robot finds the zero of its joints anew before every recording. An error of up to 0.15 degrees is normal, and an error in one recording is gone in the next.
- The robot steers its measured angles to the commanded ones. They follow a little late and stay a little below the command under load. The arm may stand still for some seconds.
- Friction changes with temperature: up to 20 % more or less than usual, and an arm that is cold in the morning has up to 35 % more friction, which fades within about an hour. Torque readings are noisy; besides that each joint's reading is right to within 2 % from recording to recording and has a constant error of up to 3 %.
- The object is in the gripper from closing to opening, about 9 cm in front of the link `hand` (along its z axis). Its weight is on the arm from the moment it is lifted, up to 0.7 s after closing. `object_kg` is right to within 0.02 kg.
- Remarks are written by people in a hurry. Some are wrong, and a worried remark alone is not a fault. Judge by the data (only `unlisted_push` needs the remark).

## 3. The faults

A faulty recording has exactly one of these faults. Name the cause, not what follows from it.

| `fault` | what happened | `where` | `from_s` |
|---|---|---|---|
| `zero_shift` | The angle sensor of one joint reads a constant amount off, by 0.5 degrees or more: from some moment until the end of the recording, or in the whole recording. | the joint, e.g. `joint_3` | the moment it starts; 0 if it is there from the beginning |
| `scale_error` | The angle sensor of one joint counts its turns wrongly: the angle it reads is too large or too small by the same factor everywhere, 1.5 % or more. (Its speed is wrong by the same factor.) Always the whole recording. | the joint | not needed |
| `tracker_moved` | The tracker was pushed during the recording and stands somewhere else from then on: by 2 mm or more, seen at the hand. | `tracker` | the moment of the push |
| `tracker_drift` | The stand of the tracker gave way slowly and evenly from the first to the last second of the recording: by 2 mm or more in total, seen at the hand. | `tracker` | not needed |
| `marker_moved` | The marker plate slipped on the hand during the recording: by 2 mm or more. | `marker` | the moment it slipped |
| `clock_shift` | The clocks of tracker and robot do not fit together: the delay of the tracker differs by 20 ms or more from its usual value, from some moment until the end, or in the whole recording. | `tracker` | the moment it starts; 0 if it is there from the beginning |
| `clock_drift` | The clock of the tracker runs too fast or too slow, evenly over the whole recording: by 0.2 % or more, and by 20 ms or more at the end. | `tracker` | not needed |
| `wrong_weight` | The object in the gripper weighs at least 0.12 kg more or less than `object_kg` says. | `object` | not needed |
| `extra_weight` | Something that weighs 0.12 kg or more hangs on the hand during the whole recording, also when the gripper is open. | `hand` | not needed |
| `torque_scale` | The torque of one joint is reported too large or too small by the same factor everywhere, 10 % or more. Always the whole recording. | the joint | not needed |
| `torque_offset` | The torque of one joint is reported too high or too low by the same amount everywhere: 1, 1.25, 1, 0.35, 0.3 and 0.25 N m or more for joints 1 to 6. Always the whole recording. | the joint | not needed |
| `high_friction` | One joint turns hard: its dry friction is at least 1.7 times its usual value. Always the whole recording. | the joint | not needed |
| `unlisted_push` | Somebody or something pushed against the arm with 20 N or more for half a second or longer, and the remark does not say so. (A push that the remark mentions with its time, right to within 3 s, is allowed.) | `arm` | the moment the push begins |

## 4. When you cannot tell

If a sensor was off for more than half of a recording (the tracker saw nothing or all torques are 0), the recording cannot be judged. Then the right answer is `cannot_tell`, not `ok`. A recording whose sensors were on can always be judged.

## 5. What to hand in

Write `/app/answer.json` with one entry for every recording:

```json
{
  "rec_01": {"verdict": "ok"},
  "rec_02": {"verdict": "fault", "fault": "zero_shift", "where": "joint_3", "from_s": 12.4},
  "rec_03": {"verdict": "fault", "fault": "scale_error", "where": "joint_3"},
  "rec_04": {"verdict": "cannot_tell"}
}
```

`from_s` is in seconds of the recording's own time `t` and must be right to within 1 s. Leave it out where the table says it is not needed.

## 6. How your answer is counted

| the recording is | you say | points |
|---|---|---|
| good | `ok` | 0 |
| good | `fault`, `cannot_tell`, or nothing | -1 |
| faulty | the right fault, with the right place and time | +1 |
| faulty | anything else, or nothing | 0 |
| impossible to judge | `cannot_tell` | +1 |
| impossible to judge | `fault` | -1 |
| impossible to judge | `ok`, or nothing | 0 |

The score is the sum of the points, divided by the number of recordings that are faulty or impossible to judge. It is never below 0. Entries for recordings that do not exist are ignored. A recording that is named twice, or an entry that gives one of its fields twice, counts as not answered. Use the names of the tables: capitals, spaces and hyphens do not matter, other words are not understood. The file must be an ordinary file of at most 5 MB.
