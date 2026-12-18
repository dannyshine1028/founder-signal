"""Evaluate actual local retrieval and adaptive routes against synthetic profiles."""

from pathlib import Path
import sys
import json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from learning import COURSE, SOURCES, grade, plan

correct = {q["id"]:q["answer"] for q in COURSE["diagnostic"]}
profiles = [
    ("mastered", {}, []),
    ("margin gap", {"D1":"900","D2":"a"}, ["margin"]),
    ("rounding gap", {"D4":"a"}, ["break_even"]),
    ("demand gap", {"D5":"c"}, ["validation"]),
    ("demo profile", {"D3":"10","D4":"a","D5":"c"}, ["break_even","validation"]),
    ("all gaps", {"D1":"900","D2":"a","D3":"10","D4":"a","D5":"c"}, ["margin","break_even","validation"]),
]

report = []
for name, overrides, expected in profiles:
    route, stats = plan(grade(COURSE["diagnostic"], {**correct,**overrides}), "agent")
    actual = [step["concept"] for step in route]
    linked = all(all(SOURCES[s]["concept"] == step["concept"] for s in step["sources"]) for step in route)
    hints = sum(step["hint_origin"] == "AI-selected" for step in route)
    row = {"profile":name,"expected":expected,"actual":actual,"correct":actual==expected,"sources_verified":linked,
           "ai_selected_hints":hints,"lessons":len(route),"stats":stats,"route":route}
    report.append(row)
    print(name, actual, stats, flush=True)

result = {"measured_at_utc":datetime.now(timezone.utc).isoformat(),"profiles":report,
          "route_matches":sum(row["correct"] for row in report),"profile_count":len(report),
          "verified_sources":sum(row["lessons"] for row in report if row["sources_verified"]),
          "assigned_lessons":sum(row["lessons"] for row in report),"ai_selected_hints":sum(row["ai_selected_hints"] for row in report)}
path = ROOT / "docs" / "evaluation-result.json"
path.parent.mkdir(exist_ok=True)
path.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(json.dumps({key:value for key,value in result.items() if key!="profiles"}, indent=2))
