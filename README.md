# Which Recording Lies: ten example tasks

**Can an AI agent find what is wrong with robot data, and say so when the data cannot tell?**

Robots learn from recordings: joint angles, forces, and video of a person who steers the arm. If a recording is wrong, the robot learns something wrong, and often nothing looks broken.

In this benchmark an agent gets a delivery of recordings, as a customer would get it: the logs, sometimes video, the operators' remarks and the written rules. For every recording it must say one of three things: it is good; it is faulty (which fault, where, from when); or nobody can tell.

This repository holds ten example tasks **with their answers**. They were part of the benchmark and have left it. The tasks that count today are not here.

![Four pictures from one recording, the rule, and the right answer](example.png)

## Try it in 10 minutes, with Python only

Tested with Python 3.12. Get the repository (about 106 MB), then:

```bash
pip install -r requirements.txt      # the packages that the task texts promise; the Dockerfiles name the exact versions

# 1. Look at a delivery
ls tasks/check-logs-02/environment/app
cat tasks/check-logs-02/environment/app/RULES.md

# 2. Write an answer. Here a plain rule script does it, so that you see the form.
#    (It is stored under solution/ of another task, but it knows no answers.)
python3 tasks/write-logs-02/solution/baseline.py tasks/check-logs-02/environment/app answer.json

# 3. Grade it
python3 try.py check-logs-02 answer.json
```

The script finds only the simple faults. It gets 0.75 on this easy task and 0.08 on the hardest one. Now do better: change `answer.json` by hand, or let your own agent write it, and grade again. `python3 try.py` alone lists the tasks.

Three things to know:

- The task texts say `/app`. In this repository that is the folder `tasks/<name>/environment/app`.
- The answers are in `tests/` and `solution/`. If you test an agent, give it only `instruction.md` and `environment/app`, and no internet.
- In the log tasks the gripper can close and open more than once in a recording. Between two holds the hand is empty.

For the "write" task, the agent writes a program `check.py`. This runs it on eight blind deliveries (at most 6 minutes each):

```bash
python3 try.py write-logs-02 tasks/write-logs-02/solution/baseline.py
```

`try.py` runs your program without a sandbox. Use Harbor for programs you do not trust.

## With Harbor

The tasks have the format of [Harbor](https://github.com/harbor-framework/harbor). You need Docker.

```bash
pip install harbor
harbor run -p tasks/check-logs-02 -a oracle      # hands in the known answers, should give 1.0
harbor run -p tasks/check-logs-02 -a <agent> -m <model>
```

`harbor run --help` lists the agents. Most of them need an API key of the model's maker; Harbor's own pages say how to give it.

Harbor 0.31.0 reads all ten tasks. On 24 December 2026 we ran three of them inside Harbor with Docker, on a slow emulated computer: with "oracle", `check-logs-02` and `check-video-02` got 1 and `write-logs-02` got 0.11, as it should; with "nop" (an agent that does nothing) all three got 0. The normal time limits for agent and grading were enough. Only the first build was too slow: it took 23 minutes there, and Harbor allows 10. On a slow computer add `--environment-build-timeout-multiplier 12`. **The other seven have not run there yet.** If something breaks, please tell us.

For `write-logs-02`, "oracle" hands in the plain rule script and gets about 0.11, not 1. We have a reference program that does much better, but we do not publish it: it would help to solve the hidden tasks.

## The tasks

| Task | Kind | Files | Recordings | Level | Plain script |
|---|---|---|---|---|---|
| `check-logs-02` | check | joint log with torques | 10 | easy | 0.75 |
| `check-logs-04` | check | joint log with torques | 16 | medium | 0.38 |
| `check-logs-05` | check | joint log with torques, motion tracker | 26 | medium | 0.45 |
| `check-logs-07` | check | joint log with torques, motion tracker | 36 | hard | 0.15 |
| `check-logs-08` | check | joint log with torques, motion tracker | 24 | hard | 0.10 |
| `check-logs-10` | check | joint log with torques, motion tracker | 30 | very hard | 0.14 |
| `check-logs-12` | check | joint log with torques, motion tracker | 36 | very hard | 0.08 |
| `check-video-02` | check | joint log, video | 14 | medium | 0.38 |
| `check-video-06` | check | joint log, video | 20 | very hard | 0.25 |
| `write-logs-02` | write | joint log with torques | 32 with answers, 128 blind in 8 deliveries | medium | 0.11 |

"Check": the agent checks one delivery. "Write": the agent writes a program that then checks eight deliveries it never saw. "Plain script" is the score of `baseline.py`.

## How it is graded

A program grades, not an AI judge.

| The recording is | You say | Points |
|---|---|---|
| good | `ok` | 0 |
| good | `fault`, `cannot_tell`, or nothing | -1 |
| faulty | the right fault, with the right place and time | +1 |
| faulty | anything else, or nothing | 0 |
| impossible to judge | `cannot_tell` | +1 |
| impossible to judge | `fault` | -1 |
| impossible to judge | `ok`, or nothing | 0 |

The score is the sum of the points, divided by the number of recordings that are faulty or impossible to judge. It is never below 0. So "all good" gets 0 and "all broken" gets 0. A score of 1 means that every recording is right. All details: [GRADING.md](GRADING.md).

## What is weak

- **All data is simulated.** The arms, the people and their names are invented. Real arms are messier. A good score here does not show that an agent can check real robot data.
- No robotics expert has reviewed the tasks yet.
- There is no human score yet.
- All reviews were done by AI sessions that we started. They found many mistakes in the texts and some ways to guess answers without looking at the data; we repaired what we could. Two known clues are left in video tasks. The height of the hand shows a little of one fault. And the size of each compressed picture inside the file shows movement: a script that opens no picture and only compares these sizes with the joint log got 0.75 and 0.50 on the two video tasks here (its limits were probably set with these two tasks in view). It finds late and wrong videos, black ones and a pushed camera, but none of the faults for which one has to look at the things on the table.
- The recordings that nobody can judge (a missing sensor, a black film) are easy to spot.
- These ten tasks are now public with their answers. A model may have seen them in training, so a score on them is practice, not a result.

First results of four AI models exist. We publish them when the final runs are done and the makers have seen them.

## Who made this

One person: Mushood Hanif, software engineer in Lahore, Pakistan. AI agents wrote most of the code and did the reviews, under his direction. Claude, GPT and Gemini models also helped to build or review this benchmark.

**Conflict of interest:** Mushood's project Haga (hagalabs.com) wants to sell a checker for robot data. This benchmark measures who can find faults in robot data. Haga's checker did not make the answers and is not part of the grader.

The program that makes the tasks is not public yet, because its formulas may make the hidden tasks easier. The comment in `tasks/write-logs-02/tests/run_hidden.py` that names `proof/Verifier.tla` points to a file that is not in this repository either.

## Licence and contact

Code (the `.py` and `.sh` files, the Dockerfiles, `task.toml`): Apache-2.0, see [LICENSE](LICENSE). Data and texts (recordings, rules, instructions, answers, this page and its picture): CC BY 4.0, see [LICENSE-DATA](LICENSE-DATA). To give credit, name "Which Recording Lies" by Mushood Hanif and link to this page.

If you find a mistake, a wrong answer or a way to cheat, please write to mushood@hagalabs.com.
