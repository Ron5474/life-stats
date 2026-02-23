import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from pathlib import Path
from unittest.mock import patch
import life_stats


def test_load_config_reads_existing(tmp_path):
    config = tmp_path / ".life-stats.json"
    config.write_text(json.dumps({"birthdate": "1990-05-14"}))
    with patch.object(life_stats, "CONFIG_PATH", config):
        result = life_stats.load_or_create_config()
    assert result == date(1990, 5, 14)


def test_load_config_creates_on_missing(tmp_path):
    config = tmp_path / ".life-stats.json"
    with patch.object(life_stats, "CONFIG_PATH", config), \
         patch("builtins.input", return_value="1990-05-14"):
        result = life_stats.load_or_create_config()
    assert result == date(1990, 5, 14)
    assert config.exists()
    saved = json.loads(config.read_text())
    assert saved["birthdate"] == "1990-05-14"

from datetime import datetime
import life_stats

BIRTHDATE = date(1990, 1, 1)
NOW       = datetime(2026, 1, 1, 12, 0, 0)  # exactly 36 years later


def test_compute_total_days():
    stats = life_stats.compute_stats(BIRTHDATE, NOW)
    # 36 years * 365 + 9 leap years (1992,96,00,04,08,12,16,20,24)
    assert stats["total_days"] == 36 * 365 + 9


def test_compute_total_seconds():
    stats = life_stats.compute_stats(BIRTHDATE, NOW)
    expected = stats["total_days"] * 86400 + 12 * 3600
    assert stats["total_seconds"] == expected


def test_compute_heartbeats():
    stats = life_stats.compute_stats(BIRTHDATE, NOW)
    assert stats["heartbeats"] == stats["total_minutes"] * 70


def test_compute_life_pct():
    stats = life_stats.compute_stats(BIRTHDATE, NOW)
    assert 0.4 < stats["life_pct"] < 0.5


def test_next_birthday_future():
    # NOW is Jan 1 2026, birthday is Jan 1 — already passed today (same day counts as passed)
    stats = life_stats.compute_stats(BIRTHDATE, NOW)
    # Next birthday is Jan 1 2027 = 365 days away
    assert stats["days_to_birthday"] == 365


def test_next_decade_age():
    stats = life_stats.compute_stats(BIRTHDATE, NOW)
    assert stats["next_decade_age"] == 40  # age 36, next decade is 40


def test_past_milestone():
    # 1B seconds = ~31.7 years. Age 36 at NOW → past
    milestones = life_stats.compute_milestones(BIRTHDATE, NOW)
    billion = next(m for m in milestones if m["name"] == "1B seconds")
    assert billion["past"] is True
    assert "age_years" in billion


def test_future_milestone():
    # 2B seconds = ~63.4 years. Age 36 at NOW → future
    milestones = life_stats.compute_milestones(BIRTHDATE, NOW)
    two_billion = next(m for m in milestones if m["name"] == "2B seconds")
    assert two_billion["past"] is False
    assert "days_until" in two_billion
    assert two_billion["days_until"] > 0
