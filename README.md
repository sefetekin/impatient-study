# Impatient robot study

Participants answer 36 multiple-choice questions (plus 3 practice) in a browser.
There is no visible timer and only correct answers score, but every answer is timed.
On each question Reachy is **calm**, **impatient** (antenna taps, head tilts, glances
at the door, aimed at the participant) or **busy** (the same movements, but with its
base turned away). The condition changes randomly from question to question, balanced
so that every question is in every condition across participants.

Files: `impatient_study.py` (everything), `questions.py` (the questions, edit freely).
Results: `results/P01.csv` etc., one row per answer.

## Run

Use the shared iCloud-safe venv at `HRI/venv.nosync`. From this folder:

```
cd ~/Desktop/Imperial/HRI/final_project/impatient_study
PY=../../venv.nosync/bin/python
```

**Test without a robot** (prints what the robot would do):
```
$PY impatient_study.py -p 99 --no-robot
```

**Simulator.** Quit the Reachy Mini Control app first (both use port 8000). Terminal 1:
```
~/Desktop/Imperial/HRI/start_sim.sh
```
Terminal 2:
```
$PY impatient_study.py -p 99
```

**Real robot:**
```
$PY impatient_study.py -p 1 --host reachy-mini.local
```

Then open **http://localhost:8080** in a browser, make it full screen, and hand over.
`-p` is the participant number. It picks the counterbalancing list (A/B/C) and the
shuffle, and refuses to overwrite an existing results file. Delete
`results/P99.csv` after a test run.

By default Impatient and Busy play a soft tap sound from the laptop with every antenna tap
(Calm is silent), so those two stay matched. `--no-sound` turns it off for movement only.
It's logged in the `sound` column. Keep the laptop volume the same for every participant;
`TAP_VOLUME` in the script sets the level.

`--no-busy` runs only calm and impatient (24 questions each), if busy doesn't work
somewhere.

## Results columns

`participant, list, trial, practice, qid, qtype, condition, prev_condition, rt_s,
choice, correct, lure_chosen, timeout, sound, time`

- `rt_s`: seconds from the question appearing to the click, measured in the browser.
- `lure_chosen`: 1 if they picked the tempting wrong answer.
- `prev_condition`: the condition of the previous question, for the spillover check.
- `timeout`: 1 if they hit the hidden 60 s cap.

## Tuning

These are constants at the top of `impatient_study.py`: `CUE_DELAY_S` (1.5 s),
`DOOR_YAW_DEG` (which side the door is: flip the sign if the door is on the robot's
left), `BUSY_BODY_DEG` (how far the base turns away), `TIMEOUT_S` (60 s).
The movements themselves are in `Behaviour.target()`.
