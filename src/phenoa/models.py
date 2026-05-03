from __future__ import annotations
from dataclasses import dataclass, field, asdict
from datetime import date, datetime
from typing import Any

DOMAINS = {"pollen", "pests", "garden", "hvac", "storm", "winter", "storage", "outdoor", "school", "pets", "service"}

@dataclass
class SeasonContext:
    coarse_region: str
    climate_label: str = "temperate"
    microclimate_notes: str = ""
    privacy_level: str = "local-only"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    domains: list[str] = field(default_factory=list)

@dataclass
class CueObservation:
    date: str
    cue_name: str
    source: str = "observed"
    confidence: float = 0.75
    location_scope: str = "household"
    note: str = ""
    def normalized_name(self) -> str:
        return self.cue_name.strip().lower().replace("_", "-")

@dataclass
class ThermalSignal:
    date: str
    metric_type: str
    value: float
    base_temperature: float = 50.0
    accumulation_period: str = "season"
    source_note: str = "manual"

@dataclass
class SeasonalTask:
    title: str
    domain: str
    required_phase: str
    lead_time_days: int = 7
    false_spring_sensitive: bool = False
    missed_window_recovery: str = "choose a smaller recovery action"
    cues: list[str] = field(default_factory=list)
    thermal_metric: str = "gdd"
    threshold: float | None = None
    duration_days: int = 21

@dataclass
class OutcomeReview:
    task_title: str
    season_year: int
    timing_result: str
    cue_quality: str
    next_year_adjustment: str

@dataclass
class ActionWindow:
    task_title: str
    status: str
    start_date: str
    peak_date: str
    end_date: str
    confidence: float
    rationale: str
    recovery: str = ""


def to_dict(obj: Any) -> dict[str, Any]:
    return asdict(obj)
