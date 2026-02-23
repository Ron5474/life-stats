# life-stats Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a live-ticking terminal display of your life statistics — age, heartbeats, life progress, countdowns, and milestones — refreshing every second.

**Architecture:** Single file `life_stats.py`. On first run prompts for birthdate and saves to `~/.life-stats.json`; auto-loads thereafter. `compute_stats(birthdate, now)` derives all values. `rich.Live` renders 4 panels, refreshing every second.

**Tech Stack:** `rich`, Python stdlib only (`datetime`, `json`, `pathlib`)

---

### Task 1: Scaffold project

**Files:**
- Create: `life-stats/life_stats.py`
- Create: `life-stats/tests/__init__.py`
- Create: `life-stats/tests/test_stats.py`

**Step 1: Create life_stats.py skeleton**

```python
#!/usr/bin/env python3
"""life-stats — a live-ticking display of your life statistics."""

import json
import time
from datetime import date, datetime, timedelta
from pathlib import Path

from rich import box
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table

CONFIG_PATH            = Path.home() / ".life-stats.json"
AVERAGE_LIFESPAN_YEARS = 80
HEARTBEATS_PER_MIN     = 70
BREATHS_PER_MIN        = 15

MILESTONES_SECONDS = [
    ("500M seconds",  500_000_000),
    ("1B seconds",  1_000_000_000),
    ("2B seconds",  2_000_000_000),
]
MILESTONES_MINUTES = [
    ("500M minutes",  500_000_000),
    ("1B minutes",  1_000_000_000),
]
```

**Step 2: Create tests/__init__.py (empty)**

**Step 3: Commit scaffold**

```bash
git add life-stats/
git commit -m "feat: scaffold life-stats project"
```

---

### Task 2: Config — load or prompt for birthdate

**Files:**
- Modify: `life-stats/life_stats.py`
- Modify: `life-stats/tests/test_stats.py`

**Step 1: Write failing tests**

```python
# tests/test_stats.py
import json
import tempfile
from datetime import date
from pathlib import Path
from unittest.mock import patch

def test_load_config_reads_existing(tmp_path):
    config = tmp_path / ".life-stats.json"
    config.write_text(json.dumps({"birthdate": "1990-05-14"}))
    with patch("life_stats.CONFIG_PATH", config):
        from life_stats import load_or_create_config
        result = load_or_create_config()
    assert result == date(1990, 5, 14)

def test_load_config_creates_on_missing(tmp_path):
    config = tmp_path / ".life-stats.json"
    with patch("life_stats.CONFIG_PATH", config), \
         patch("builtins.input", return_value="1990-05-14"):
        from life_stats import load_or_create_config
        result = load_or_create_config()
    assert result == date(1990, 5, 14)
    assert config.exists()
```

**Step 2: Run tests to verify they fail**

```bash
cd life-stats && python -m pytest tests/test_stats.py -v
```
Expected: `ImportError`.

**Step 3: Implement load_or_create_config()**

```python
def load_or_create_config() -> date:
    if CONFIG_PATH.exists():
        data = json.loads(CONFIG_PATH.read_text())
        return date.fromisoformat(data["birthdate"])

    console = Console()
    console.print("[bold]Welcome to life-stats![/bold]")
    raw = console.input("Enter your birthdate [dim](YYYY-MM-DD)[/dim]: ").strip()
    birthdate = date.fromisoformat(raw)
    CONFIG_PATH.write_text(json.dumps({"birthdate": birthdate.isoformat()}))
    return birthdate
```

**Step 4: Run tests to verify they pass**

```bash
python -m pytest tests/test_stats.py -v
```
Expected: 2 PASS.

**Step 5: Commit**

```bash
git add life-stats/life_stats.py life-stats/tests/test_stats.py
git commit -m "feat: add config load/create for birthdate"
```

---

### Task 3: Core stats computation

**Files:**
- Modify: `life-stats/life_stats.py`
- Modify: `life-stats/tests/test_stats.py`

**Step 1: Write failing tests**

```python
from datetime import datetime
from life_stats import compute_stats

BIRTHDATE = date(1990, 1, 1)
NOW       = datetime(2026, 1, 1, 12, 0, 0)   # exactly 36 years later

def test_compute_total_days():
    stats = compute_stats(BIRTHDATE, NOW)
    assert stats["total_days"] == 36 * 365 + 9  # 9 leap years: 1992,96,00,04,08,12,16,20,24

def test_compute_total_seconds():
    stats = compute_stats(BIRTHDATE, NOW)
    expected = stats["total_days"] * 86400 + 12 * 3600
    assert stats["total_seconds"] == expected

def test_compute_heartbeats():
    stats = compute_stats(BIRTHDATE, NOW)
    assert stats["heartbeats"] == stats["total_minutes"] * 70

def test_compute_life_pct():
    stats = compute_stats(BIRTHDATE, NOW)
    assert 0.4 < stats["life_pct"] < 0.5

def test_next_birthday_future():
    # NOW is Jan 1 2026 — birthday is Jan 1, already passed today
    stats = compute_stats(BIRTHDATE, NOW)
    # Next birthday is Jan 1 2027
    assert stats["days_to_birthday"] == 365

def test_next_decade_age():
    stats = compute_stats(BIRTHDATE, NOW)
    assert stats["next_decade_age"] == 40  # currently 36, next decade is 40
```

**Step 2: Run tests to verify they fail**

```bash
python -m pytest tests/test_stats.py -v
```
Expected: `ImportError`.

**Step 3: Implement compute_stats()**

```python
def compute_stats(birthdate: date, now: datetime) -> dict:
    birth_dt = datetime(birthdate.year, birthdate.month, birthdate.day)
    delta    = now - birth_dt

    total_seconds = int(delta.total_seconds())
    total_minutes = total_seconds // 60
    total_hours   = total_minutes // 60
    total_days    = delta.days
    total_years   = total_days / 365.25

    heartbeats = total_minutes * HEARTBEATS_PER_MIN
    breaths    = total_minutes * BREATHS_PER_MIN
    life_pct   = total_years / AVERAGE_LIFESPAN_YEARS

    # Next birthday
    this_year_bday = date(now.year, birthdate.month, birthdate.day)
    if this_year_bday <= now.date():
        next_bday = date(now.year + 1, birthdate.month, birthdate.day)
    else:
        next_bday = this_year_bday
    days_to_birthday = (next_bday - now.date()).days

    # Next round-number decade
    current_age     = int(total_years)
    next_decade_age = ((current_age // 10) + 1) * 10
    next_decade_dt  = date(
        birthdate.year + next_decade_age, birthdate.month, birthdate.day
    )
    days_to_decade = (next_decade_dt - now.date()).days

    return {
        "total_seconds":    total_seconds,
        "total_minutes":    total_minutes,
        "total_hours":      total_hours,
        "total_days":       total_days,
        "total_years":      total_years,
        "heartbeats":       heartbeats,
        "breaths":          breaths,
        "life_pct":         life_pct,
        "days_to_birthday": days_to_birthday,
        "days_to_decade":   days_to_decade,
        "next_decade_age":  next_decade_age,
    }
```

**Step 4: Run tests to verify they pass**

```bash
python -m pytest tests/test_stats.py -v
```
Expected: all 6 PASS.

**Step 5: Commit**

```bash
git add life-stats/life_stats.py life-stats/tests/test_stats.py
git commit -m "feat: add core stats computation"
```

---

### Task 4: Milestones computation

**Files:**
- Modify: `life-stats/life_stats.py`
- Modify: `life-stats/tests/test_stats.py`

**Step 1: Write failing tests**

```python
from life_stats import compute_milestones

def test_past_milestone():
    # 1B seconds = ~31.7 years. Birthdate 1990, now 2026 = 36 years → past
    milestones = compute_milestones(BIRTHDATE, NOW)
    billion = next(m for m in milestones if m["name"] == "1B seconds")
    assert billion["past"] is True
    assert "age_years" in billion

def test_future_milestone():
    # 2B seconds = ~63.4 years. Birthdate 1990, now 2026 = 36 years → future
    milestones = compute_milestones(BIRTHDATE, NOW)
    two_billion = next(m for m in milestones if m["name"] == "2B seconds")
    assert two_billion["past"] is False
    assert "days_until" in two_billion
    assert two_billion["days_until"] > 0
```

**Step 2: Run tests to verify they fail**

```bash
python -m pytest tests/test_stats.py -v
```
Expected: `ImportError`.

**Step 3: Implement compute_milestones()**

```python
def compute_milestones(birthdate: date, now: datetime) -> list:
    birth_dt      = datetime(birthdate.year, birthdate.month, birthdate.day)
    total_seconds = int((now - birth_dt).total_seconds())
    total_minutes = total_seconds // 60

    results = []

    for name, threshold in MILESTONES_SECONDS:
        if total_seconds >= threshold:
            reached_dt  = birth_dt + timedelta(seconds=threshold)
            age_days    = (reached_dt.date() - birthdate).days
            results.append({
                "name":      name,
                "past":      True,
                "age_years": age_days / 365.25,
                "age_days":  age_days,
            })
        else:
            days_until = (threshold - total_seconds) / 86400
            results.append({"name": name, "past": False, "days_until": days_until})

    for name, threshold in MILESTONES_MINUTES:
        threshold_seconds = threshold * 60
        if total_seconds >= threshold_seconds:
            reached_dt  = birth_dt + timedelta(seconds=threshold_seconds)
            age_days    = (reached_dt.date() - birthdate).days
            results.append({
                "name":      name,
                "past":      True,
                "age_years": age_days / 365.25,
                "age_days":  age_days,
            })
        else:
            days_until = (threshold_seconds - total_seconds) / 86400
            results.append({"name": name, "past": False, "days_until": days_until})

    return results
```

**Step 4: Run tests to verify they pass**

```bash
python -m pytest tests/test_stats.py -v
```
Expected: all 8 PASS.

**Step 5: Commit**

```bash
git add life-stats/life_stats.py life-stats/tests/test_stats.py
git commit -m "feat: add milestones computation"
```

---

### Task 5: Rich TUI panels

**Files:**
- Modify: `life-stats/life_stats.py`

No unit tests for rendering — verify manually.

**Step 1: Implement the four panel renderers**

```python
def _you_are_panel(stats: dict) -> Panel:
    years  = int(stats["total_years"])
    rem    = stats["total_days"] - int(years * 365.25)
    months = rem // 30
    days   = rem % 30

    lines = [
        f"[bold]{years}[/bold] years, [bold]{months}[/bold] months, [bold]{days}[/bold] days",
        "",
        f"[cyan]{stats['total_days']:,}[/cyan] days  ·  [cyan]{stats['total_hours']:,}[/cyan] hours",
        f"[cyan]{stats['total_minutes']:,}[/cyan] minutes  ·  [bold cyan]{stats['total_seconds']:,}[/bold cyan] seconds",
        "",
        f"[red]♥[/red]  [bold]{stats['heartbeats']:,}[/bold] heartbeats",
        f"~  [bold]{stats['breaths']:,}[/bold] breaths",
    ]
    return Panel("\n".join(lines), title="[bold]YOU ARE[/bold]", box=box.ROUNDED)


def _progress_panel(stats: dict) -> Panel:
    pct       = stats["life_pct"]
    bar_width = 42
    filled    = int(pct * bar_width)
    bar       = "█" * filled + "░" * (bar_width - filled)
    color     = "green" if pct < 0.5 else "yellow" if pct < 0.75 else "red"
    content   = f"[{color}]{bar}[/]  [bold]{pct * 100:.1f}%[/bold]  of {AVERAGE_LIFESPAN_YEARS}-year average"
    return Panel(content, title="[bold]LIFE PROGRESS[/bold]", box=box.ROUNDED)


def _countdowns_panel(stats: dict) -> Panel:
    lines = [
        f"Next birthday      → [bold]{stats['days_to_birthday']:,}[/bold] days",
        f"Turn [bold]{stats['next_decade_age']}[/bold]             → [bold]{stats['days_to_decade']:,}[/bold] days",
    ]
    return Panel("\n".join(lines), title="[bold]COUNTDOWNS[/bold]", box=box.ROUNDED)


def _milestones_panel(milestones: list) -> Panel:
    lines = []
    for m in milestones:
        if m["past"]:
            y = int(m["age_years"])
            d = int(m["age_days"] % 365)
            lines.append(f"[green]✓[/green]  {m['name']:<22} (age {y}y {d}d)")
        else:
            lines.append(
                f"[yellow]→[/yellow]  {m['name']:<22} (in [bold]{int(m['days_until']):,}[/bold] days)"
            )
    return Panel(
        "\n".join(lines) if lines else "—",
        title="[bold]MILESTONES[/bold]",
        box=box.ROUNDED,
    )


def make_display(stats: dict, milestones: list) -> Layout:
    layout = Layout()
    layout.split_column(
        Layout(_you_are_panel(stats),       name="you_are"),
        Layout(_progress_panel(stats),      name="progress",   size=3),
        Layout(_countdowns_panel(stats),    name="countdowns", size=4),
        Layout(_milestones_panel(milestones), name="milestones"),
    )
    return layout
```

**Step 2: Commit**

```bash
git add life-stats/life_stats.py
git commit -m "feat: add rich TUI panel renderers"
```

---

### Task 6: Wire main() and manual test

**Files:**
- Modify: `life-stats/life_stats.py`

**Step 1: Implement main()**

```python
def main():
    birthdate = load_or_create_config()
    console   = Console()

    with Live(console=console, refresh_per_second=1, screen=True) as live:
        try:
            while True:
                now        = datetime.now()
                stats      = compute_stats(birthdate, now)
                milestones = compute_milestones(birthdate, now)
                live.update(make_display(stats, milestones))
                time.sleep(1)
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
```

**Step 2: Run full test suite**

```bash
python -m pytest tests/ -v
```
Expected: all 8 PASS.

**Step 3: Manual test**

```bash
python life_stats.py
```

Expected:
- First run: prompts for birthdate, saves `~/.life-stats.json`
- Subsequent runs: loads birthdate automatically
- TUI shows all 4 panels, seconds tick every second
- Ctrl+C exits cleanly

**Step 4: Make executable and commit**

```bash
chmod +x life-stats/life_stats.py
git add life-stats/life_stats.py
git commit -m "feat: wire main loop — life-stats complete"
```
