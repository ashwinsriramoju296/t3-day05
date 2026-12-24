"""ENGINEDESK prototype: engine fleet health ranking for a Kuwait aerospace fleet team.

Dataset: NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set,
NASA Ames PCoE, Saxena & Goebel 2008 (train_FD001.txt mirror).
Method: deterministic sensor deviation from a reference median/MAD.
The output is a condition band, not a remaining-useful-life prediction.
"""

from __future__ import annotations

import csv
import statistics
from dataclasses import dataclass, field

DATASET_NAME = "NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008"
CURRENCY = "KWD"
SENSORS = ("s2", "s3", "s4", "s7", "s11", "s12", "s14")
SENSOR_RANGES = {
    "s2": (550.0, 750.0),
    "s3": (1300.0, 1750.0),
    "s4": (1100.0, 1600.0),
    "s7": (400.0, 700.0),
    "s11": (35.0, 60.0),
    "s12": (400.0, 650.0),
    "s14": (7600.0, 8500.0),
}
WATCH_BAND = 2.5
CRITICAL_BAND = 5.0


def validate_record(record: dict) -> dict:
    if not isinstance(record, dict):
        raise ValueError("record must be a JSON object")
    required = ["unit", "cycle"] + list(SENSORS)
    missing = [k for k in required if k not in record]
    if missing:
        raise ValueError("missing required field(s): " + ", ".join(sorted(missing)))
    clean = {}
    for name, low, high in (("unit", 1, 1000), ("cycle", 1, 1000)):
        value = record[name]
        if isinstance(value, bool) or not isinstance(value, int) or value < low or value > high:
            raise ValueError(f"{name} must be an integer between {low} and {high}")
        clean[name] = value
    for name, (low, high) in SENSOR_RANGES.items():
        value = record[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value:
            raise ValueError(f"{name} must be a number")
        if value < low or value > high:
            raise ValueError(f"{name} must be between {low} and {high}")
        clean[name] = float(value)
    return clean


@dataclass
class EngineDeskModel:
    n_rows: int = 0
    medians: dict = field(default_factory=dict)
    mads: dict = field(default_factory=dict)

    def train(self, rows: list[dict]) -> "EngineDeskModel":
        if not rows:
            raise ValueError("cannot train on zero rows")
        missing = [c for c in ["unit", "cycle"] + list(SENSORS) if c not in rows[0]]
        if missing:
            raise ValueError("dataset missing column(s): " + ", ".join(missing))
        values = {s: [float(r[s]) for r in rows] for s in SENSORS}
        self.medians = {s: statistics.median(values[s]) for s in SENSORS}
        self.mads = {s: statistics.median([abs(v - self.medians[s]) for v in values[s]]) for s in SENSORS}
        self.n_rows = len(rows)
        return self

    @classmethod
    def from_csv(cls, path: str, limit: int | None = None) -> "EngineDeskModel":
        with open(path, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        if limit is not None:
            rows = rows[:limit]
        return cls().train(rows)

    def predict(self, record: dict) -> dict:
        if self.n_rows == 0:
            raise ValueError("model is not trained")
        clean = validate_record(record)
        deviations = []
        for sensor in SENSORS:
            scale = max(self.mads[sensor], 0.1)
            z = abs(clean[sensor] - self.medians[sensor]) / scale
            deviations.append({"sensor": sensor, "value": clean[sensor], "deviation_score": round(z, 3)})
        deviations.sort(key=lambda d: d["deviation_score"], reverse=True)
        health_score = round(sum(d["deviation_score"] for d in deviations[:2]) / 2, 3)
        if health_score >= CRITICAL_BAND:
            band = "CRITICAL"
            action = "GROUND_AND_INSPECT"
        elif health_score >= WATCH_BAND:
            band = "WATCH"
            action = "SCHEDULE_ENGINE_INSPECTION"
        else:
            band = "HEALTHY"
            action = "RELEASE_TO_SERVICE"
        return {
            "model": "ENGINEDESK",
            "currency": CURRENCY,
            "unit": clean["unit"],
            "cycle": clean["cycle"],
            "health_score": health_score,
            "band": band,
            "action": action,
            "top_deviating_sensors": deviations[:3],
            "dataset": DATASET_NAME,
            "rows_used": self.n_rows,
            "note": "Condition index from sensor deviation only; not a remaining-useful-life claim.",
        }

    def rank_fleet(self, records: list[dict]) -> list[dict]:
        if not records:
            raise ValueError("fleet snapshot is empty")
        scored = [self.predict(r) for r in records]
        scored.sort(key=lambda d: d["health_score"], reverse=True)
        for index, item in enumerate(scored, start=1):
            item["priority_rank"] = index
        return scored
