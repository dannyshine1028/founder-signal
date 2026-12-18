import unittest

from learning import COURSE, ModelError, Session, case_expected, grade, plan, public_question


CORRECT = {q["id"]: q["answer"] for q in COURSE["diagnostic"]}
GAPS = {**CORRECT, "D3":"10", "D4":"a", "D5":"c"}


def fake_embed(texts):
    return [[1.0, 0.0] for _ in texts], 100


def fake_selector(source, misses):
    return source["hints"][0]["id"], 30, 5


class LearningTests(unittest.TestCase):
    def test_diagnostic_grading_and_independent_questions(self):
        results = grade(COURSE["diagnostic"], GAPS)
        self.assertEqual(sum(r["correct"] for r in results), 2)
        self.assertTrue(all("answer" not in public_question(q) for q in COURSE["assessment"]))
        self.assertFalse({q["prompt"] for q in COURSE["diagnostic"]} & {q["prompt"] for q in COURSE["assessment"]})

    def test_adaptive_only_assigns_gap_concepts_and_valid_sources(self):
        results = grade(COURSE["diagnostic"], GAPS)
        route, stats = plan(results, "agent", fake_embed, fake_selector)
        self.assertEqual([step["concept"] for step in route], ["break_even", "validation"])
        self.assertEqual(stats["chat_calls"], 2)
        source_by_id = {s["id"]:s for s in COURSE["sources"]}
        for step in route:
            source = source_by_id[step["sources"][0]]
            self.assertEqual(source["concept"], step["concept"])
            self.assertIn(step["hint"], source["hints"])

    def test_mastered_diagnostic_skips_all_and_manual_studies_all(self):
        result = grade(COURSE["diagnostic"], CORRECT)
        route, stats = plan(result, "agent", fake_embed, fake_selector)
        self.assertEqual(route, [])
        self.assertEqual(stats["embedding_calls"], 0)
        self.assertEqual(len(plan(result, "manual")[0]), 3)

    def test_model_bad_hint_uses_grounded_fallback(self):
        route, stats = plan(grade(COURSE["diagnostic"], GAPS), "agent", fake_embed, lambda s,m: ("made-up", 4, 2))
        self.assertEqual(stats["model_errors"], 2)
        self.assertEqual(route[0]["hint_origin"], "Reference fallback")

    def test_manual_complete_flow_enforces_assessment_and_approval(self):
        session = Session("manual")
        with self.assertRaises(ValueError):
            session.export()
        session.submit_diagnostic(GAPS)
        with self.assertRaises(ValueError):
            session.start_assessment()
        for q in COURSE["practice"]:
            session.practice(q["concept"], q["answer"])
        session.start_assessment()
        session.submit_assessment({q["id"]:q["answer"] for q in COURSE["assessment"]})
        self.assertEqual(session.snapshot()["post_score"], 5)
        calc = case_expected()
        self.assertEqual(calc, {"margin_a":700,"break_even_a":20,"margin_b":1200,"break_even_b":12})
        session.submit_decision({"calculations":{**calc,"break_even_b":11}})
        self.assertEqual(session.stage, "decision")
        decision = {"calculations":calc, "choice":"both", "reason":"Customer demand has not been measured.",
                    "next_test":"Compare reservations using comparable student groups.", "approved":False}
        with self.assertRaises(ValueError):
            session.submit_decision(decision)
        session.submit_decision({**decision,"approved":True})
        self.assertEqual(session.stage,"approved")
        self.assertIn("Human-approved", session.export())

    def test_invalid_answer_rejected(self):
        with self.assertRaises(ValueError):
            grade(COURSE["diagnostic"], {**CORRECT,"D1":"NaN"})
        with self.assertRaises(ValueError):
            grade(COURSE["diagnostic"], {**CORRECT,"D2":"invalid"})


if __name__ == "__main__":
    unittest.main()
