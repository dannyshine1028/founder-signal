# Learn2Decide — Live demo walkthrough

Generate the integrated video with `python3 -B tools/explorer_demo.py --record` while the server and Ollama are running. The recorded demo, `docs/explorer-demo.mp4`, lasts approximately 67 seconds with actual local AI inference and scripted student answers. It demonstrates the complete workflow, including both human approvals.

| Sequence | Screen | Message |
|---|---|---|
| 1 | Major & Learning Explorer, sample profile | A student founder identifies interests, problem-solving preferences and their venture goal. |
| 2 | Objective tasks, year/term and study constraints | Separate task performance from self-report and enter available hours and credits. |
| 3 | Analyze and compare three programs | Local AI retrieves catalog evidence and suggests eligible starter courses. The student can inspect the ranking and reasons. |
| 4 | Four-week plan | The selected course bundle respects available credits, hours and prerequisites. Confirm the proposed plan and write a rationale. |
| 5 | Approve and enter the founder lab | The approved pathway is carried into the existing business-learning workflow. |
| 6 | Five-question diagnostic and adaptive route | The diagnostic is 2/5. The model retrieves source material and selects hints for two remaining concepts. The planned lesson blocks fall from 12 to 8 minutes. |
| 7 | Practice and independent assessment | Use source-linked feedback, then answer five new questions independently. The scripted result is 5/5. |
| 8 | Pricing case and human checkpoint | Check margins and break-even volumes for two prices; record a hypothesis, rationale and customer experiment. |
| 9 | Approval and export | Export the university pathway and checked pricing decision with their evidence and both human approvals. |

The sample institution and answers are fictional. The lesson-time reduction is a planning estimate. Academic-planning eligibility and valid AI starter selections are verified technically; independent students are needed to evaluate human learning and time savings.

For the pricing-only demo with intentional calculation-error correction, use `python3 -B tools/browser_demo.py --record`.
