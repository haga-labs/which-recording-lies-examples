# Checking a delivery of robot recordings

We buy recordings of a robot arm from an outside team and train a robot on them: from the pictures and the instruction it learns which movement to make. A bad recording teaches the robot the wrong thing. A good recording thrown away is money lost.
Please check this delivery. Say for every recording whether it is good, what is wrong with it, or that it cannot be judged.

## 1. The files

- `/app/recordings.csv`: one line per recording: `id, day, start, operator, instruction, success, remark`. `success` is what the operator noted: did the thing end up on the plate named in the instruction?
- `/app/recordings/<id>/video.mp4`: the pictures of one camera, 10 per second, 160 x 120 points. The first picture belongs to `t` = 0 of the log.
- `/app/recordings/<id>/joints.parquet`: the robot's log, 100 rows per second. `t` seconds; `q1..q6` measured joint angles (rad); `dq1..dq6` joint speeds (rad/s); `cmd1..cmd6` commanded angles (rad); `grip` opening of the gripper: 1 is open, 0.35 is closed on a thing.
- `/app/robot.urdf`: the arm: lengths, joint axes and limits. The link `hand` is where the gripper begins; the finger tips are about 9 cm further along its z axis. The table top is at z = 0, the arm stands on it.

On the table there are things (`box`, `brick` (a low, long box), `can`, `ball`) and three round plates (flat, 12 cm wide). Colours: red, blue, green, yellow, orange, purple, white, black, brown, pink.

## 2. What is normal

None of this is a fault:

- Nobody wrote down where the camera stands and how wide its lens is. The camera is set up anew every morning; the lens is always the same and draws straight lines straight. If the camera is pushed during the day, it stays in its new place. That happens only during recordings, never between them. Later recordings are fine as long as it stood still during them.
- Video and log fit together to within 0.1 s.
- The real arm differs from the drawing by a few millimetres and tenths of a degree.
- The things and plates stand in other places in every recording. Some things are not used at all.
- The operator steers the arm by eye. The arm may wait for a while. The light may change.
- A try that failed is fine if the list honestly says `success` = `no`.
- A thing stands on a plate if its middle is above the plate, also if it is close to the rim.
- Remarks are written by people in a hurry. They may be wrong.

## 3. The faults

A faulty recording has exactly one of these faults. If the video is late, or belongs to another recording, then this is the cause, also when the picture seems to stand still for a while.

| `fault` | what happened | `where` | `from_s` |
|---|---|---|---|
| `wrong_video` | The video belongs to another recording: it shows another movement of the arm than the log. | `video` | not needed |
| `late_video` | Video and log are out of step by 0.4 s or more, always by the same amount, over the whole recording. | `video` | not needed |
| `camera_moved` | The camera was pushed during the recording and stands differently from then on: turned by 1 degree or more, and everything that stands still jumps in the picture. | `camera` | the moment of the push |
| `frozen_video` | The picture stands still for half a second or longer although the arm moves. | `video` | the moment it stops |
| `joint_off` | The arm in the pictures is not where the log says: the angle of one joint in the log, measured and commanded alike, is wrong by 5 degrees or more, always by the same amount, over the whole recording. | the joint, e.g. `joint_3` | not needed |
| `wrong_object` | The arm moved another thing than the instruction says. | the colour of the thing it really moved, e.g. `red` | not needed |
| `wrong_place` | The arm put the right thing on another plate than the instruction says. | the colour of the plate it really used, e.g. `blue` | not needed |
| `not_placed` | The arm moved the right thing and the list says `success` = `yes`, but at the end the thing does not stand on any plate. | `object` | not needed |
| `hand_in_view` | A person's hand or arm is in the picture for a while. | `video` | the moment it appears |

## 4. When you cannot tell

If the pictures are black for more than half of a recording, it cannot be judged. Then the right answer is `cannot_tell`, not `ok`. All other recordings can be judged.

## 5. What to hand in

Write `/app/answer.json` with one entry for every recording:

```json
{
  "rec_01": {"verdict": "ok"},
  "rec_02": {"verdict": "fault", "fault": "camera_moved", "where": "camera", "from_s": 7.4},
  "rec_03": {"verdict": "fault", "fault": "wrong_video", "where": "video"},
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
