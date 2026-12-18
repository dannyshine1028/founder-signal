import copy
import unittest

from explorer import CATALOG, analyze, approve, block_reasons, validate_catalog
from learning import Session


def profile(**overrides):
    value = {"year":1,"term":"fall","hours":5,"credits":5,"completed":[],
             "goal":"Test prices and understand customer demand for a campus service.","reflection":"I enjoy data, planning business ideas and explaining findings.",
             "interests":{"I1":3,"I2":5,"I3":2,"I4":4,"I5":5,"I6":3},
             "scenarios":{"W1":"a","W2":"a"},"tasks":{"K1":"30","K2":"a","K3":"c"}}
    return {**value,**overrides}


def fake_embed(texts):
    return [[1.0,0.0] for _ in texts],100


def fake_select(courses,goal,reflection):
    return courses[0]["id"],40,5


def fake_reflect(reflection):
    return "business",30,5


class ExplorerTests(unittest.TestCase):
    def test_profile_separates_interests_preferences_and_objective_tasks(self):
        result = analyze(profile(),fake_embed,fake_select,fake_reflect)
        p = result["profile"]
        self.assertEqual(sum(t["correct"] for t in p["tasks"]),2)
        self.assertEqual(p["interests"]["data"]["value"],5)
        self.assertEqual([s["area"] for s in p["preferences"]],["data","business"])
        self.assertEqual(result["stats"]["embedding_calls"],1)
        self.assertEqual(result["stats"]["chat_calls"],4)
        self.assertEqual(p["reflection_topic"]["area"],"business")

    def test_every_suggested_course_satisfies_constraints(self):
        result = analyze(profile(year=2,term="spring",completed=["INF110","BUS101","DES110"],hours=4,credits=4),fake_embed,fake_select,fake_reflect)
        for item in result["programs"]:
            self.assertLessEqual(item["weekly_hours"],4)
            self.assertLessEqual(item["credits"],4)
            for course in item["courses"]:
                self.assertEqual(block_reasons(course,result["profile"]),[])
            for week in item["weeks"]:
                self.assertLessEqual(week["hours"],4)

    def test_unavailable_courses_and_invalid_model_choice(self):
        result = analyze(profile(hours=1,credits=1),fake_embed,fake_select,fake_reflect)
        self.assertTrue(all(not item["courses"] for item in result["programs"]))
        with self.assertRaises(ValueError):
            approve(result,{"program_id":"business","rationale":"Review this plan.","confirmed":True})
        result = analyze(profile(),fake_embed,lambda *args:("INF999",4,1),fake_reflect)
        self.assertEqual(result["stats"]["model_errors"],3)
        self.assertTrue(all(item["starter_origin"]=="Semantic ranking fallback" for item in result["programs"]))

    def test_catalog_validation(self):
        bad = copy.deepcopy(CATALOG)
        bad["courses"][0]["prerequisites"]=["MISSING"]
        with self.assertRaises(ValueError):validate_catalog(bad)
        bad = copy.deepcopy(CATALOG)
        bad["courses"][0]["prerequisites"]=["INF220"]
        with self.assertRaises(ValueError):validate_catalog(bad)
        bad = copy.deepcopy(CATALOG)
        bad["synthetic"]=False
        with self.assertRaises(ValueError):validate_catalog(bad)

    def test_student_approval_passed_into_learning_session(self):
        result = analyze(profile(),fake_embed,fake_select,fake_reflect)
        with self.assertRaises(ValueError):
            approve(result,{"program_id":"business","rationale":"My venture needs pricing knowledge.","confirmed":False})
        approved = approve(result,{"program_id":"business","rationale":"My venture needs pricing knowledge.","confirmed":True})
        session = Session("agent",approved)
        self.assertTrue(session.snapshot()["exploration"]["approved"])
        self.assertEqual(session.snapshot()["exploration"]["program"],"Entrepreneurship & Management")

    def test_declared_program_restriction(self):
        catalog=copy.deepcopy(CATALOG)
        catalog["courses"][0]["allowed_programs"]=["informatics"]
        result=analyze(profile(catalog=catalog,current_program="business"),fake_embed,fake_select,fake_reflect)
        option=next(p for p in result["programs"] if p["program"]["id"]=="informatics")
        self.assertTrue(any(c["id"]=="INF101" and "Restricted" in " ".join(c["reasons"]) for c in option["excluded"]))


if __name__ == "__main__":
    unittest.main()
