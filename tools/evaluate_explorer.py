"""Actual local-AI tests on synthetic interest, skill and course constraints."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from explorer import analyze, block_reasons, approve

BASE={"year":1,"term":"fall","hours":5,"credits":5,"completed":[],"goal":"Explore pricing and customer demand for my campus venture.","reflection":"I enjoy analyzing sales tables and planning a new service.","interests":{"I1":2,"I2":5,"I3":1,"I4":3,"I5":5,"I6":4},"scenarios":{"W1":"a","W2":"a"},"tasks":{"K1":"30","K2":"a","K3":"c"}}
profiles=[
    ("student venture",{},"business"),
    ("software developer",{"goal":"Build software and test algorithms for a student venture.","reflection":"I love debugging programs and working through data patterns.","interests":{"I1":5,"I2":5,"I3":1,"I4":1,"I5":2,"I6":2},"scenarios":{"W1":"b","W2":"c"}},"informatics"),
    ("creative researcher",{"goal":"Create an accessible interaction prototype and study user needs.","reflection":"I enjoy visual creation and interviewing users to improve their experience.","interests":{"I1":2,"I2":1,"I3":5,"I4":5,"I5":2,"I6":1},"scenarios":{"W1":"c","W2":"b"}},"design"),
    ("second year prerequisites",{"year":2,"term":"spring","completed":["INF110","BUS101","DES110"]},None),
    ("low capacity",{"hours":1,"credits":1},None),
    ("tight capacity",{"hours":3,"credits":3},None),
]
rows=[]
for name,overrides,expected in profiles:
    result=analyze({**BASE,**overrides})
    p=result['profile']; programs=result['programs']; picked=[c for item in programs for c in item['courses']]
    constraints=all(not block_reasons(c,p) for c in picked) and all(item['credits']<=p['credits'] and item['weekly_hours']<=p['hours'] for item in programs)
    available=sum(bool(item['courses']) for item in programs)
    ai_starters=sum(item['starter_origin']=='AI-selected' for item in programs)
    eligible_expected=not picked if name=='low capacity' else bool(picked)
    row={"profile":name,"expected_exploration_leader":expected,"actual_leader":programs[0]['program']['id'],"expected_leader_match":expected is None or programs[0]['program']['id']==expected,"constraint_checks_passed":constraints,"capacity_case_passed":eligible_expected,"suggested_courses":len(picked),"available_programs":available,"valid_ai_starters":ai_starters,"observed_task_score":sum(t['correct'] for t in p['tasks']),"stats":result['stats'],"programs":[{"id":item['program']['id'],"points":item['rank_points'],"course_ids":[c['id'] for c in item['courses']],"excluded":item['excluded'],"starter":item['starter'],"starter_origin":item['starter_origin'],"credits":item['credits'],"weekly_hours":item['weekly_hours']} for item in programs]}
    row['reflection_topic']=p['reflection_topic']
    rows.append(row)
    print(name,row['actual_leader'],constraints,available,ai_starters,row['stats']['seconds'],flush=True)
report={"measured_at_utc":datetime.now(timezone.utc).isoformat(),"profiles":rows,"constraint_profiles_passed":sum(r['constraint_checks_passed'] and r['capacity_case_passed'] for r in rows),"profile_count":len(rows),"rank_examples_matched":sum(r['expected_leader_match'] for r in rows if r['expected_exploration_leader']),"rank_example_count":sum(bool(r['expected_exploration_leader']) for r in rows),"ai_starters":sum(r['valid_ai_starters'] for r in rows),"available_programs":sum(r['available_programs'] for r in rows)}
(ROOT/'docs'/'explorer-evaluation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='profiles'},indent=2))
