# life-stats — Design Doc

Date: 2026-02-22

## Overview

A live-ticking terminal display of your life statistics. Enter your birthdate once; it's saved to `~/.life-stats.json`. Every second, the TUI updates to show how long you've been alive, your life progress, upcoming countdowns, and notable milestones.

## Architecture

Single file: `life-stats/life_stats.py`

Dependencies:
- `rich` only

Config: `~/.life-stats.json` — stores birthdate. Prompted interactively on first run, saved and auto-loaded thereafter.

## Layout (4 panels, refresh every second)

```
┌─────────────────────────────────────────┐
│  YOU ARE                                │
│  35 years, 4 months, 12 days            │
│  12,908 days  ·  309,816 hours          │
│  18,588,971 minutes  ·  1,115,338,274s  │
│  ♥ 2,101,140,870 heartbeats             │
│  ~ 428,804,258 breaths                  │
├─────────────────────────────────────────┤
│  LIFE PROGRESS          [avg 80 yrs]    │
│  ████████████████░░░░░░  44.3%          │
├─────────────────────────────────────────┤
│  COUNTDOWNS                             │
│  Next birthday    →  127 days           │
│  Turn 40          →  1,663 days         │
├─────────────────────────────────────────┤
│  MILESTONES                             │
│  ✓ 1 billion seconds   (age 31y 251d)   │
│  → 500 million minutes (in 412 days)    │
│  → 2 billion seconds   (in 1,270 days)  │
└─────────────────────────────────────────┘
```

## Stats

**You Are panel:**
- Age in years/months/days
- Total days, hours, minutes, seconds (ticking)
- Heartbeats (avg 70 bpm)
- Breaths (avg 15/min)

**Life Progress:**
- Percentage of 80-year average lifespan elapsed
- Visual progress bar

**Countdowns:**
- Days until next birthday
- Days until next round-number decade age

**Milestones:**
- Past milestones: shown with ✓ and the age when reached
- Upcoming milestones: shown with → and days until reached
- Milestones tracked: 500M seconds, 1B seconds, 2B seconds, 500M minutes, 1B minutes

## File Structure

```
life-stats/
  life_stats.py
  docs/plans/
```
