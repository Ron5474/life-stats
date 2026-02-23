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


def load_or_create_config() -> date:
    if CONFIG_PATH.exists():
        data = json.loads(CONFIG_PATH.read_text())
        return date.fromisoformat(data["birthdate"])

    console = Console()
    console.print("[bold]Welcome to life-stats![/bold]")
    raw = input("Enter your birthdate (YYYY-MM-DD): ").strip()
    birthdate = date.fromisoformat(raw)
    CONFIG_PATH.write_text(json.dumps({"birthdate": birthdate.isoformat()}))
    return birthdate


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


def compute_milestones(birthdate: date, now: datetime) -> list:
    birth_dt      = datetime(birthdate.year, birthdate.month, birthdate.day)
    total_seconds = int((now - birth_dt).total_seconds())

    results = []

    for name, threshold in MILESTONES_SECONDS:
        if total_seconds >= threshold:
            reached_dt = birth_dt + timedelta(seconds=threshold)
            age_days   = (reached_dt.date() - birthdate).days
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
            reached_dt = birth_dt + timedelta(seconds=threshold_seconds)
            age_days   = (reached_dt.date() - birthdate).days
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
        Layout(_you_are_panel(stats),         name="you_are"),
        Layout(_progress_panel(stats),        name="progress",    size=3),
        Layout(_countdowns_panel(stats),      name="countdowns",  size=4),
        Layout(_milestones_panel(milestones), name="milestones"),
    )
    return layout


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
