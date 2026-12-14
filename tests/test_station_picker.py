"""Check the bundled NWS snapshot and safe station selection inputs."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from pi.station_picker import SNAPSHOT, distance_km, normalize


def test_snapshot_preserves_same_codes_and_partial_coverage() -> None:
    data = json.loads(SNAPSHOT.read_text())
    assert data["retrieved"] == "2026-12-14"
    assert len(data["stations"]) >= 1000
    counties = [county for station in data["stations"] for county in station["counties"]]
    assert all(len(county["same"]) == 6 and county["same"].isdigit() for county in counties)
    assert any(county["same"].startswith("0") for county in counties)
    assert any(county["remarks"] for county in counties)


def test_source_must_be_data_assignment() -> None:
    try:
        normalize("var cclData = []; process.exit(1)")
    except ValueError:
        pass
    else:
        raise AssertionError("A trailing script must be rejected")


def test_distance_and_confirmed_county_selection() -> None:
    assert distance_km(33.5, -86.8, 33.5, -86.8) == 0
    result = subprocess.run(
        [sys.executable, "pi/station_picker.py", "--county", "001073", "--lat", "33.5", "--lon", "-86.8"],
        cwd=Path(__file__).parents[1],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "KIH54 Birmingham" in result.stdout.splitlines()[1]
    assert "reception unverified" in result.stdout
