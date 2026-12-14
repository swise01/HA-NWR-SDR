#!/usr/bin/env python3
"""Offline, advisory NWR station suggestions from a dated NWS data snapshot."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen

SOURCE = "https://www.weather.gov/source/nwr/JS/ccl-data.js"
SNAPSHOT = Path(__file__).resolve().parent / "stations.json"
FREQUENCIES = {"162.400", "162.425", "162.450", "162.475", "162.500", "162.525", "162.550"}


def normalize(raw: str) -> list[dict]:
    match = re.fullmatch(r"\s*var\s+cclData\s*=\s*(\[.*\])\s*;?\s*", raw, re.S)
    if not match:
        raise ValueError("NWS station format changed; snapshot was not replaced")
    source = json.loads(match.group(1))  # Parse data only; never execute the source script.
    if not isinstance(source, list) or len(source) < 500:
        raise ValueError("NWS station list is unexpectedly small")
    stations = []
    for row in source:
        call = str(row.get("callsign", "")).strip()
        freq = str(row.get("freq", "")).strip()
        if not call and not freq and not row.get("lat") and not row.get("lon"):
            continue  # NWS includes one empty placeholder row.
        lat = float(row.get("lat"))
        lon = float(row.get("lon"))
        if not re.fullmatch(r"[A-Z0-9]{3,7}", call) or freq not in FREQUENCIES:
            raise ValueError("Invalid station call sign or frequency")
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError("Invalid station coordinates")
        counties = []
        for county in row.get("counties", []):
            same = str(county.get("same", ""))
            if not re.fullmatch(r"\d{6}", same):
                raise ValueError("Invalid SAME code")
            counties.append({
                "same": same,
                "name": str(county.get("county", "")),
                "state": str(county.get("st", "")),
                "remarks": str(county.get("remarks", "")),
            })
        stations.append({
            "callsign": call,
            "name": str(row.get("sitename", "")),
            "state": str(row.get("sitestate", "")),
            "frequency_mhz": freq,
            "lat": lat,
            "lon": lon,
            "status": str(row.get("status", "")),
            "counties": counties,
        })
    if len(stations) < 500:
        raise ValueError("Too few usable stations after validation")
    return stations


def distance_km(a: float, b: float, c: float, d: float) -> float:
    p1, p2 = math.radians(a), math.radians(c)
    dp, dl = p2 - p1, math.radians(d - b)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def main() -> int:
    parser = argparse.ArgumentParser(description="Suggest NWR transmitters; confirm reception yourself")
    parser.add_argument("--county", help="Confirmed six-digit SAME county code")
    parser.add_argument("--lat", type=float, help="Home latitude")
    parser.add_argument("--lon", type=float, help="Home longitude")
    parser.add_argument("--refresh", action="store_true", help="Build a new snapshot from NWS")
    args = parser.parse_args()
    if args.refresh:
        request = Request(SOURCE, headers={"User-Agent": "HA-NWR-SDR station snapshot builder"})
        with urlopen(request, timeout=20) as response:
            raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise ValueError("NWS station data exceeds the review limit")
        stations = normalize(raw.decode("utf-8"))
        data = {"source": SOURCE, "retrieved": date.today().isoformat(), "stations": stations}
        SNAPSHOT.write_text(json.dumps(data, separators=(",", ":")) + "\n")
        print(f"Saved {len(stations)} validated stations to {SNAPSHOT}")
        return 0
    if not args.county or not re.fullmatch(r"\d{6}", args.county):
        parser.error("--county requires a confirmed six-digit SAME code")
    if (args.lat is None) != (args.lon is None):
        parser.error("provide both --lat and --lon or neither")
    if args.lat is not None and not (-90 <= args.lat <= 90 and -180 <= args.lon <= 180):
        parser.error("coordinates are out of range")
    snapshot = json.loads(SNAPSHOT.read_text())
    rows = []
    for station in snapshot["stations"]:
        matches = [c for c in station["counties"] if c["same"] == args.county]
        if not matches:
            continue
        distance = distance_km(args.lat, args.lon, station["lat"], station["lon"]) if args.lat is not None else None
        rows.append((station["status"] != "NORMAL", distance if distance is not None else float("inf"), station, matches))
    rows.sort(key=lambda item: (item[0], item[1], item[2]["callsign"]))
    print(f"NWS station snapshot {snapshot['retrieved']}; advisory only, reception unverified")
    if not rows:
        print("No station lists this SAME code. Confirm the code at weather.gov/nwr/station_search.")
        return 1
    for _, km, station, matches in rows[:10]:
        distance = f"; {km:.0f} km away" if math.isfinite(km) else ""
        remark = "; coverage note: " + ", ".join(c["remarks"] for c in matches if c["remarks"]) if any(c["remarks"] for c in matches) else ""
        print(f"{station['callsign']} {station['name']}, {station['state']}: {station['frequency_mhz']} MHz; {station['status']}{distance}{remark}")
    print("Choose and confirm a station, then set SDR_FREQUENCY and FIPS_FILTER manually in sudo nwrctl edit.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"Station data unavailable: {exc}", file=sys.stderr)
        sys.exit(1)
