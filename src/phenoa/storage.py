from __future__ import annotations
import json
from pathlib import Path
from dataclasses import asdict
from .models import SeasonContext, CueObservation, SeasonalTask, ThermalSignal, OutcomeReview

class Store:
    def __init__(self, path: str | Path):
        self.path=Path(path)
        self.data={"contexts":[],"cues":[],"tasks":[],"signals":[],"reviews":[]}
        if self.path.exists():
            self.data=json.loads(self.path.read_text())

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2, sort_keys=True))

    def add_context(self, c: SeasonContext): self.data.setdefault("contexts",[]).append(asdict(c)); self.save()
    def add_cue(self, c: CueObservation): self.data.setdefault("cues",[]).append(asdict(c)); self.save()
    def add_task(self, t: SeasonalTask): self.data.setdefault("tasks",[]).append(asdict(t)); self.save()
    def add_signal(self, s: ThermalSignal): self.data.setdefault("signals",[]).append(asdict(s)); self.save()
    def add_review(self, r: OutcomeReview): self.data.setdefault("reviews",[]).append(asdict(r)); self.save()

    def contexts(self): return [SeasonContext(**x) for x in self.data.get("contexts",[])]
    def cues(self): return [CueObservation(**x) for x in self.data.get("cues",[])]
    def tasks(self): return [SeasonalTask(**x) for x in self.data.get("tasks",[])]
    def signals(self): return [ThermalSignal(**x) for x in self.data.get("signals",[])]
    def reviews(self): return [OutcomeReview(**x) for x in self.data.get("reviews",[])]

    @classmethod
    def sample(cls, path: str | Path):
        st=cls(path)
        st.data={"contexts":[],"cues":[],"tasks":[],"signals":[],"reviews":[]}
        st.add_context(SeasonContext("upper-midwest", "humid continental", "shaded yard, damp basement", domains=["pollen","garden","hvac"]))
        st.add_cue(CueObservation("2026-03-20", "early-bud", note="maple buds swelling two weeks early"))
        st.add_cue(CueObservation("2026-03-24", "frost-warning", source="local advisory"))
        st.add_cue(CueObservation("2026-04-15", "first-mosquito", note="mosquito bite at dusk"))
        st.add_signal(ThermalSignal("2026-04-15", "gdd", 125.0))
        st.add_task(SeasonalTask("Stage tender seedlings", "garden", "early-bud", 10, True, "use row cover or restart seedlings", ["early-bud"], threshold=120))
        st.add_task(SeasonalTask("Start mosquito prevention", "pests", "first-mosquito", 5, False, "drain standing water and set traps", ["first-mosquito"], duration_days=30))
        st.add_task(SeasonalTask("Book AC service", "hvac", "first-80f-night", 21, False, "clean filter and use fans until appointment", ["first-80f-night"], threshold=200))
        return st
