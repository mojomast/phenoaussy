from __future__ import annotations
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from .models import CueObservation, SeasonalTask, ThermalSignal, ActionWindow

STATUS_ORDER = ["watch", "prepare", "act", "wind-down", "recover"]
FALSE_SPRING_CUES = {"false-spring", "warm-spell", "early-bud", "heat-spike"}
FROST_CLEAR_CUES = {"last-frost", "frost-clear", "soil-warm", "night-warm"}
FROST_RISK_CUES = {"frost-warning", "hard-freeze", "cold-reversal"}

@dataclass
class Recommendation:
    task: SeasonalTask
    window: ActionWindow
    matched_cues: list[str]
    thermal_value: float
    false_spring_risk: bool = False

class PhenoaEngine:
    def __init__(self, today: str | None = None):
        self.today = parse_date(today) if today else date.today()

    def recommend(self, tasks: list[SeasonalTask], cues: list[CueObservation], signals: list[ThermalSignal]) -> list[Recommendation]:
        recs=[self.evaluate_task(t,cues,signals) for t in tasks]
        recs.sort(key=lambda r: (STATUS_ORDER.index(r.window.status) if r.window.status in STATUS_ORDER else 99, r.window.task_title))
        return recs

    def evaluate_task(self, task: SeasonalTask, cues: list[CueObservation], signals: list[ThermalSignal]) -> Recommendation:
        cue_names={c.normalized_name(): c for c in cues}
        wanted=[normalize(c) for c in (task.cues or [task.required_phase])]
        matched=[c for c in wanted if c in cue_names]
        thermal=sum(s.value for s in signals if s.metric_type.lower()==task.thermal_metric.lower())
        thermal_ready=task.threshold is not None and thermal >= task.threshold
        phase_ready=bool(matched) or thermal_ready
        false_risk=self._false_spring_risk(task, cue_names)
        cue_date=self._earliest_date([cue_names[m].date for m in matched]) if matched else self.today
        if not phase_ready:
            status="watch"; start=self.today; rationale=f"waiting for cue(s): {', '.join(wanted)}"
            conf=0.45
        elif false_risk:
            status="prepare"; start=max(self.today, cue_date - timedelta(days=max(task.lead_time_days,0)))
            rationale="warmth/opening cues appeared, but frost or reversal risk remains; stage supplies but delay execution"
            conf=0.62
        else:
            start=cue_date - timedelta(days=max(task.lead_time_days,0))
            peak=cue_date
            end=cue_date + timedelta(days=max(task.duration_days,1))
            if self.today < start:
                status="watch"; rationale="cue basis found, but prep lead window has not opened yet"; conf=0.65
            elif start <= self.today < peak:
                status="prepare"; rationale="prep/booking window is open before the seasonal peak"; conf=0.78
            elif peak <= self.today <= end:
                status="act"; rationale="required seasonal cue or thermal threshold indicates the action window is active"; conf=0.86
            elif self.today <= end + timedelta(days=14):
                status="wind-down"; rationale="peak window has passed; close, clean, preserve, or schedule follow-up"; conf=0.75
            else:
                status="recover"; rationale="seasonal window appears missed; choose recovery action and adjust next year"; conf=0.68
        if phase_ready and not false_risk:
            peak=cue_date; end=cue_date + timedelta(days=max(task.duration_days,1))
        else:
            peak=self.today + timedelta(days=max(task.lead_time_days,1)); end=peak + timedelta(days=max(task.duration_days,1))
        window=ActionWindow(task.title,status,iso(start),iso(peak),iso(end),conf,rationale,task.missed_window_recovery if status=="recover" else "")
        return Recommendation(task,window,matched,thermal,false_risk)

    def _false_spring_risk(self, task: SeasonalTask, cue_names: dict[str, CueObservation]) -> bool:
        if not task.false_spring_sensitive: return False
        has_warm=bool(FALSE_SPRING_CUES & cue_names.keys()) or any("bud" in c or "warm" in c for c in cue_names)
        cleared=bool(FROST_CLEAR_CUES & cue_names.keys())
        explicit_risk=bool(FROST_RISK_CUES & cue_names.keys())
        return (has_warm and not cleared) or explicit_risk

    def _earliest_date(self, dates: list[str]) -> date:
        parsed=[parse_date(d) for d in dates]
        return min(parsed) if parsed else self.today

def normalize(s: str) -> str:
    return s.strip().lower().replace("_","-")

def parse_date(s: str | None) -> date:
    if not s: return date.today()
    return datetime.strptime(s[:10], "%Y-%m-%d").date()

def iso(d: date) -> str:
    return d.isoformat()

def seasonal_report(recs: list[Recommendation]) -> str:
    lines=["# Phenoa Seasonal Cue Board", ""]
    for r in recs:
        w=r.window
        lines.append(f"## {w.task_title} — {w.status.upper()}")
        lines.append(f"Window: {w.start_date} → {w.peak_date} → {w.end_date}")
        lines.append(f"Cue basis: {', '.join(r.matched_cues) if r.matched_cues else 'calendar/thermal fallback'}; thermal={r.thermal_value:g}")
        if r.false_spring_risk: lines.append("False-spring warning: stage supplies, delay irreversible action.")
        lines.append(f"Why: {w.rationale}")
        if w.recovery: lines.append(f"Recovery: {w.recovery}")
        lines.append("")
    return "\n".join(lines)
