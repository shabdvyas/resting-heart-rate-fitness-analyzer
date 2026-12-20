#!/usr/bin/env python3
"""
Resting Heart Rate Fitness Analyzer
Interprets resting heart rate by age/fitness bands, tracks 7-day trend, and estimates heart-rate reserve training zones (Karvonen).

Author: Shabd Vyas — AI Engineer
Website: https://shabdvyas.in
LinkedIn: https://www.linkedin.com/in/shabdvyas

Stdlib only. Run `python3 resting_heart_rate_fitness_analyzer.py` for a non-interactive demo.
Note: general fitness guidance, not medical advice.
"""
from __future__ import annotations

import argparse
import math
import statistics
from dataclasses import dataclass, field
from typing import Iterable, Sequence


# ---------------------------------------------------------------------------
# Small shared helpers (kept dependency-free on purpose)
# ---------------------------------------------------------------------------

def clamp(value: float, low: float, high: float) -> float:
    """Return *value* limited to the inclusive [low, high] range."""
    return max(low, min(high, value))


def pct(part: float, whole: float) -> float:
    """Percentage of *part* in *whole*; 0.0 when whole is zero."""
    return 0.0 if whole == 0 else 100.0 * part / whole


def inr(amount: float) -> str:
    """Format an amount in Indian style, e.g. Rs 12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = int(round(abs(amount)))
    s = str(whole)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return f"{sign}Rs {s}"


def num(value: float, digits: int = 1) -> str:
    """Compact number formatting without trailing noise."""
    return f"{value:,.{digits}f}"


def bar(label: str, value: float, maximum: float, width: int = 28) -> str:
    """One ASCII bar row, scaled against *maximum*."""
    filled = 0 if maximum <= 0 else int(round(width * clamp(value / maximum, 0, 1)))
    return f"  {label:<26} {'#' * filled}{'.' * (width - filled)} {num(value)}"


def score_band(score: float) -> str:
    """Human label for a 0-100 score."""
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "Good"
    if score >= 55:
        return "Fair - room to improve"
    if score >= 40:
        return "Needs attention"
    return "Action needed"


def mean(values: Sequence[float]) -> float:
    return statistics.fmean(values) if values else 0.0


def median(values: Sequence[float]) -> float:
    return statistics.median(values) if values else 0.0


@dataclass
class Report:
    """Structured result returned by analyze()."""

    title: str
    rows: list[tuple[str, str]] = field(default_factory=list)
    chart: list[tuple[str, float]] = field(default_factory=list)
    score: float = 0.0
    recommendations: list[str] = field(default_factory=list)

    def render(self) -> str:
        lines = ["=" * 68, self.title, "=" * 68]
        for key, value in self.rows:
            lines.append(f"  {key:<34} {value}")
        if self.chart:
            lines.append("-" * 68)
            top = max(v for _, v in self.chart) or 1.0
            lines.extend(bar(k, v, top) for k, v in self.chart)
        lines.append("-" * 68)
        lines.append(f"  Overall score: {self.score:.0f}/100  ({score_band(self.score)})")
        if self.recommendations:
            lines.append("  Recommendations:")
            lines.extend(f"   - {r}" for r in self.recommendations)
        return "\n".join(lines)


def validate_positive(**values: float) -> None:
    """Raise ValueError naming the first non-positive input."""
    for name, value in values.items():
        if value is None or (isinstance(value, (int, float)) and value < 0):
            raise ValueError(f"{name} must not be negative, got {value!r}")


def fitness_band(age: int, rhr: float) -> str:
    # Simplified bands for adults (athlete < excellent < good < average < poor)
    if rhr < 55:
        return "Athlete level"
    if rhr < 62:
        return "Excellent"
    if rhr < 68:
        return "Good"
    if rhr < 75:
        return "Average"
    return "Below average - build aerobic base"


def analyze(age: int = 28, rhr_history=None) -> Report:
    """Analyse a week of morning resting heart-rate readings."""
    history = rhr_history or [64, 63, 65, 62, 64, 71, 63]
    validate_positive(age=age)
    baseline = median(history)
    latest = history[-1]
    hr_max = 220 - age
    reserve = hr_max - baseline
    rows = [("Age", str(age)), ("Median resting HR", f"{baseline:.0f} bpm"),
            ("Latest reading", f"{latest} bpm"),
            ("Fitness band", fitness_band(age, baseline)),
            ("Estimated max HR", f"{hr_max} bpm"),
            ("Heart-rate reserve", f"{reserve:.0f} bpm")]
    chart = []
    for zone, (lo, hi) in {"Zone 1 recovery": (0.5, 0.6), "Zone 2 aerobic": (0.6, 0.7),
                           "Zone 3 tempo": (0.7, 0.8), "Zone 4 threshold": (0.8, 0.9),
                           "Zone 5 max": (0.9, 1.0)}.items():
        rows.append((zone, f"{baseline + reserve * lo:.0f}-{baseline + reserve * hi:.0f} bpm"))
        chart.append((zone, baseline + reserve * hi))
    spread = max(history) - min(history)
    rows.append(("7-day spread", f"{spread} bpm"))
    score = clamp(110 - baseline, 0, 100)
    recs = ["Measure RHR right after waking, before getting out of bed.",
            "Most cardio should sit in Zone 2 for aerobic base building."]
    if latest >= baseline + 7:
        recs.append("Latest RHR is well above baseline - possible poor recovery/illness; take it easy.")
    if spread > 10:
        recs.append("High day-to-day variability - check sleep, alcohol and stress.")
    recs.append("Persistent high RHR or symptoms: consult a doctor.")
    return Report("Resting heart rate analysis", rows, chart, score, recs)


def demo_reports() -> list[Report]:
    return [analyze(),
            analyze(age=22, rhr_history=[52, 51, 53, 52, 50, 52, 51]),
            analyze(age=45, rhr_history=[78, 80, 77, 79, 82, 78, 86])]

def demo() -> None:
    """Run built-in example scenarios (no keyboard input needed)."""
    print("Resting Heart Rate Fitness Analyzer - demo scenarios\n")
    for report in demo_reports():
        print(report.render())
        print()


def main() -> None:
    parser = argparse.ArgumentParser(description="Interprets resting heart rate by age/fitness bands, tracks 7-day trend, and estimates heart-rate reserve training zones (Karvonen).")
    parser.add_argument("--demo", action="store_true",
                        help="run the built-in demo (this is also the default)")
    parser.parse_args()
    demo()


if __name__ == "__main__":
    main()
