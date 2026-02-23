# life-stats

A live-ticking terminal view of your life in numbers. Enter your birthdate once — it remembers. Watch your seconds, heartbeats, and milestones update in real time.

## What it shows

- **You Are** — age in years, months, days, plus total hours, minutes, and seconds (ticking), heartbeats, and breaths
- **Life Progress** — a bar showing what percentage of an 80-year average lifespan you've used, colour-coded green → yellow → red
- **Countdowns** — days until your next birthday and your next decade age
- **Milestones** — past ones with the age you hit them, upcoming ones with days remaining (500M seconds, 1B seconds, 2B seconds, 500M minutes, 1B minutes)

## Install

```bash
pip install rich
```

## Run

```bash
python life_stats.py
```

First run prompts for your birthdate (`YYYY-MM-DD`) and saves it to `~/.life-stats.json`. Every run after that loads it automatically.

Press `Ctrl+C` to quit.

## Requirements

- Python 3.8+
- `rich` — terminal rendering

## Vibe coded

Built through vibe coding — no frameworks, no config files beyond a single JSON, no dependencies beyond `rich`. Everything is computed fresh each second from your birthdate and the current time. One file, runs anywhere Python runs.
