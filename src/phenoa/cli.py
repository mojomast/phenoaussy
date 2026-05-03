from __future__ import annotations
import argparse, csv, json, sys
from pathlib import Path
from .models import SeasonContext, CueObservation, SeasonalTask, ThermalSignal, OutcomeReview
from .storage import Store
from .engine import PhenoaEngine, seasonal_report

def build_parser():
    p=argparse.ArgumentParser(prog="phenoa", description="Phenology-based household seasonal timing planner")
    p.add_argument("--data", default=".phenoa/phenoa.json", help="local JSON data store")
    sub=p.add_subparsers(dest="command")
    init=sub.add_parser("init", help="create household seasonal context")
    init.add_argument("--region", required=True); init.add_argument("--climate", default="temperate")
    init.add_argument("--microclimate", default=""); init.add_argument("--domains", default="pollen,garden,hvac")
    cue=sub.add_parser("cue", help="record an observed seasonal cue")
    cue.add_argument("cue_name"); cue.add_argument("--date", required=True); cue.add_argument("--source", default="observed"); cue.add_argument("--confidence", type=float, default=0.75); cue.add_argument("--note", default="")
    task=sub.add_parser("task", help="add a seasonal task")
    task.add_argument("title"); task.add_argument("--domain", required=True); task.add_argument("--phase", required=True); task.add_argument("--lead", type=int, default=7); task.add_argument("--false-spring", action="store_true"); task.add_argument("--recovery", default="choose a smaller recovery action"); task.add_argument("--cues", default=""); task.add_argument("--threshold", type=float); task.add_argument("--duration", type=int, default=21)
    sig=sub.add_parser("signal", help="add thermal signal such as GDD")
    sig.add_argument("metric_type"); sig.add_argument("value", type=float); sig.add_argument("--date", required=True); sig.add_argument("--base", type=float, default=50.0); sig.add_argument("--source-note", default="manual")
    rev=sub.add_parser("review", help="record timing outcome review")
    rev.add_argument("task_title"); rev.add_argument("--year", type=int, required=True); rev.add_argument("--result", required=True, choices=["too early","too late","false spring","missed prep lead time","microclimate mismatch","on time"]); rev.add_argument("--cue-quality", default="useful"); rev.add_argument("--adjustment", default="adjust cue threshold next year")
    board=sub.add_parser("board", help="show seasonal cue board")
    board.add_argument("--today"); board.add_argument("--json", action="store_true")
    sample=sub.add_parser("sample", help="write a sample household and print a board")
    sample.add_argument("--today", default="2026-04-16")
    export=sub.add_parser("export", help="export all local data")
    export.add_argument("--format", choices=["json","csv"], default="json")
    return p

def main(argv=None):
    args=build_parser().parse_args(argv)
    if args.command is None:
        build_parser().print_help(); return 0
    st=Store(args.data)
    if args.command=="init":
        st.add_context(SeasonContext(args.region,args.climate,args.microclimate,domains=[d.strip() for d in args.domains.split(',') if d.strip()]))
        print(f"Initialized Phenoa context for {args.region} ({args.climate}).")
    elif args.command=="cue":
        st.add_cue(CueObservation(args.date,args.cue_name,args.source,args.confidence,note=args.note))
        print(f"Recorded cue: {args.cue_name} on {args.date}.")
    elif args.command=="task":
        cues=[c.strip() for c in args.cues.split(',') if c.strip()] or [args.phase]
        st.add_task(SeasonalTask(args.title,args.domain,args.phase,args.lead,args.false_spring,args.recovery,cues,threshold=args.threshold,duration_days=args.duration))
        print(f"Added task: {args.title}.")
    elif args.command=="signal":
        st.add_signal(ThermalSignal(args.date,args.metric_type,args.value,args.base,source_note=args.source_note))
        print(f"Added {args.metric_type}={args.value:g} on {args.date}.")
    elif args.command=="review":
        st.add_review(OutcomeReview(args.task_title,args.year,args.result,args.cue_quality,args.adjustment))
        print(f"Reviewed {args.task_title}: {args.result}.")
    elif args.command=="board":
        recs=PhenoaEngine(args.today).recommend(st.tasks(), st.cues(), st.signals())
        if args.json:
            print(json.dumps([r.window.__dict__ | {"matched_cues": r.matched_cues, "thermal_value": r.thermal_value, "false_spring_risk": r.false_spring_risk} for r in recs], indent=2))
        else:
            print(seasonal_report(recs))
    elif args.command=="sample":
        st=Store.sample(args.data)
        recs=PhenoaEngine(args.today).recommend(st.tasks(), st.cues(), st.signals())
        print(seasonal_report(recs))
    elif args.command=="export":
        if args.format=="json": print(json.dumps(st.data, indent=2, sort_keys=True))
        else:
            writer=csv.writer(sys.stdout); writer.writerow(["kind","title_or_name","date_or_domain","detail"])
            for c in st.cues(): writer.writerow(["cue",c.cue_name,c.date,c.note])
            for t in st.tasks(): writer.writerow(["task",t.title,t.domain,t.required_phase])
            for s in st.signals(): writer.writerow(["signal",s.metric_type,s.date,s.value])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
