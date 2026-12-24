# Checking a delivery of robot recordings

We buy recordings of a robot arm from an outside team and train on them. A bad recording teaches the robot the wrong thing. A good recording thrown away is money lost.
Please check this delivery. Say for every recording whether it is good, what is wrong with it, or that it cannot be judged.

## 1. The files

- `/app/recordings.csv`: one line per recording: `id, day, start, operator, object, object_kg, remark`.
- `/app/robot.urdf`: the arm: lengths, joint axes and limits, weight, centre of mass and inertia of every link (the gripper belongs to `link_6`). The link `hand` is the middle of the gripper.
- `/app/recordings/<id>/joints.parquet`: the robot's log, 100 rows per second.
  `t` seconds since the recording began; `q1..q6` measured joint angles (rad); `dq1..dq6` joint speeds (rad/s), worked out by the robot from the same angle sensors; `tau1..tau6` motor torques (N m): what the motor gives to hold and move the arm, friction included; `cmd1..cmd6` commanded angles (rad); `grip` opening of the gripper, 1 is open.

## 2. What is normal

None of this is a fault:

- The robot finds the zero of its joints anew before every recording. An error of up to 0.3 degrees is normal, and an error in one recording is gone in the next.
- The robot steers its measured angles to the commanded ones. They follow a little late and stay a little below the command under load. The arm may stand still for some seconds.
- Friction changes with temperature: up to 20 % more or less than usual. Torque readings are noisy; besides that each joint's reading is right to within 3 % from recording to recording and has a constant error of up to 2 %.
- The object is in the gripper from closing to opening, about 9 cm in front of the link `hand` (along its z axis). Its weight is on the arm from the moment it is lifted, up to 0.7 s after closing. `object_kg` is right to within 0.03 kg.
- Remarks are written by people in a hurry. Some are wrong, and a worried remark alone is not a fault. Judge by the data (only `unlisted_push` needs the remark).

## 3. The faults

A faulty recording has exactly one of these faults. Name the cause, not what follows from it.

| `fault` | what happened | `where` | `from_s` |
|---|---|---|---|
| `wrong_weight` | The object in the gripper weighs at least 0.25 kg more or less than `object_kg` says. | `object` | not needed |
| `extra_weight` | Something that weighs 0.25 kg or more hangs on the hand during the whole recording, also when the gripper is open. | `hand` | not needed |
| `torque_scale` | The torque of one joint is reported too large or too small by the same factor everywhere, 20 % or more. Always the whole recording. | the joint | not needed |
| `torque_offset` | The torque of one joint is reported too high or too low by the same amount everywhere: 2, 2.5, 2, 0.7, 0.6 and 0.5 N m or more for joints 1 to 6. Always the whole recording. | the joint | not needed |
| `torque_swapped` | The torque columns of two joints are exchanged. Always the whole recording. | both joints, e.g. `joint_2+joint_5` | not needed |
| `high_friction` | One joint turns hard: its dry friction is at least 2 times its usual value. Always the whole recording. | the joint | not needed |
| `unlisted_push` | Somebody or something pushed against the arm with 20 N or more for half a second or longer, and the remark does not say so. (A push that the remark mentions with its time, right to within 3 s, is allowed.) | `arm` | the moment the push begins |
| `frozen_sensor` | The angle column of one joint repeats one number for 0.3 s or longer although the joint moves. | the joint | the moment it starts |
| `filled_gap` | For half a second or longer no joint angles were measured, and somebody filled the angle columns of all joints with straight lines. | `joints` | the moment it starts |
| `command_copy` | The measured angles are not measured: they are a copy of the commanded angles. Always the whole recording. | `joints` | not needed |

## 4. When you cannot tell

If a sensor was off for more than half of a recording (all torques are 0), the recording cannot be judged. Then the right answer is `cannot_tell`, not `ok`. A recording whose sensors were on can always be judged.

## 5. What to hand in

Write `/app/answer.json` with one entry for every recording:

```json
{
  "rec_01": {"verdict": "ok"},
  "rec_02": {"verdict": "fault", "fault": "unlisted_push", "where": "arm", "from_s": 12.4},
  "rec_03": {"verdict": "fault", "fault": "wrong_weight", "where": "object"},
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
