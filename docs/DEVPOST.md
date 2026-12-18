# Learn2Decide — Devpost submission text

**Tagline**

Turn student founders' interests and university course options into focused learning and an evidence-backed business decision with free local AI.

## Inspiration

University students need both time and direction. In the 2026 Lumina Foundation–Gallup research, 42% of U.S. bachelor's students reported at least some consideration of changing their major due to AI. Among students using AI for coursework at least monthly, 86% valued understanding difficult material and 76% valued saving time. We wanted to help student founders identify the knowledge their venture needs, explore relevant university courses, learn efficiently and make an informed business decision.

## What it does

Learn2Decide starts with a Major & Learning Explorer. Students answer six interest questions, two scenario choices and three objective tasks, describe their interests and set a venture goal. The agent compares academic programs, retrieves relevant university courses, checks prerequisites, year, term, study hours and credits, and proposes four-week learning pathways. Students compare the evidence and explicitly approve their chosen plan.

The approved plan connects to our founder pricing lab. A five-question diagnostic identifies mastered concepts and knowledge gaps. Local AI retrieves relevant course evidence and selects personalized hints. Students practice, complete five new questions independently, check the unit economics of a synthetic student startup's pricing case, and approve a price hypothesis and customer validation experiment. The exported brief contains the chosen university pathway, course IDs, evidence, calculations and the student's rationale.

## How we built it

We use Python, HTML, CSS and JavaScript with a local Ollama server. All-MiniLM semantically ranks course descriptions and learning evidence. Qwen3 0.6B interprets a short student reflection, selects an eligible starter course and chooses source-grounded teaching hints. Structured outputs are validated. Explicit eligibility rules and cumulative credit and workload checks govern course selections. Objective answers and financial calculations use reference keys and formulas. The demonstration includes a fictional university with three programs and twelve courses; other university catalogs can be imported as JSON with an academic year and official source URL.

## Challenges we ran into

We needed to make small, free local models useful while keeping recommendations inspectable. We separated self-reported interests, scenario preferences and observed task outcomes, kept the student's original reflection visible, and validated AI selections against the available catalog. The pricing lab independently verifies calculations. A further challenge was distinguishing a planned reduction in lesson blocks from measured student learning or time savings.

## Accomplishments that we're proud of

- Six out of six synthetic student profiles passed all course eligibility and capacity checks. All fifteen available program plans had a valid AI-selected starter course, and three illustrative profiles matched their authored exploration leaders.
- All six synthetic pricing diagnostic profiles produced the expected lesson routes. All eight assigned lessons had relevant source links and all eight hint requests selected a valid source-grounded hint.
- Twelve unit tests passed. Real-browser testing demonstrated assessment, course selection, four-week planning, explicit approval, export, and the connected founder lab through a completed pricing brief.
- The scripted pricing case assigns two of three lessons after a 2/5 diagnostic. This reduces planned lesson time from 12 to 8 minutes at four minutes per block, an estimated 33.3% reduction. The learner subsequently completes a different five-question assessment and checks the business calculations. These scripted answers illustrate the workflow; independent student trials are needed to measure learning impact.

## What we learned

Students benefit from a continuous learning workflow that connects their interests and goals to available educational opportunities, then tests understanding through an independent application. Visible evidence, explicit course constraints and correct financial calculations help learners check the agent's recommendations and decide their own next step.

## What's next for Learn2Decide

We plan to test with consenting students using alternate pricing cases and real university catalogs, measuring end-to-end time, transfer performance, course-plan usefulness and delayed retention. The modular catalog and course-pack formats can support additional academic departments and entrepreneurial tasks such as customer research, forecasting and product validation.

## Human Judgment

Students inspect their task-level feedback, compare pathway candidates, choose the courses and write their own rationale before explicitly approving a pathway. They can revise their input or start the pricing lab directly. The founder independently answers the assessment, checks calculations, selects a hypothesis and specifies a customer experiment. Export requires correct business calculations and explicit approval. The final decisions and any course registration or customer interaction remain under human control.

## AI Disclosure Statement

All-MiniLM (`all-minilm:latest`, local Ollama, open-weight Apache-2.0) performs semantic retrieval. Qwen3 0.6B (`qwen3:0.6b`, local Ollama, open-weight Apache-2.0) identifies the reflection topic, chooses eligible starter courses and selects teaching hints from retrieved evidence. The explorer uses one embedding request, one reflection request and at most one additional chat request per eligible program. The sample measured 1 embedding and 4 chat calls (598 chat prompt tokens, 43 generated tokens). The pricing lab uses at most one embedding and one chat request per assigned lesson. No paid AI API is used at runtime. Actual usage and timings are recorded in `docs/explorer-evaluation.json` and `docs/evaluation-result.json`. OpenAI Codex assisted development, synthetic learning content, testing and documentation.

## Time-Saved Report

The pricing demonstration assigns two of three lesson blocks. At four planned minutes per concept, the full-material baseline is 12 minutes and the adaptive route is 8 minutes, a 33.3% estimated reduction in planned lesson time. The interface records actual session duration and model time and supports a manual comparison. All six explorer test profiles respected course constraints; the sample model workflow took 0.98 seconds. This measures technical execution only. The time needed for human academic planning, overall learning effects and complete task-time savings require participant studies. See `docs/TIME_SAVED.md`.

## Responsible AI

The prototype uses original synthetic learning content, a fictional university catalog and a fictional pricing case. Local open-weight models run at a fixed loopback endpoint. Course recommendations are exploratory and the questionnaire has no established psychometric validity. The interface distinguishes self-reported interests, scenario choices and observed task performance. The student can inspect source IDs, edit inputs and choose alternatives. University-specific enrollment and program-change rules require confirmation with the institution. Model choices are restricted to valid catalog or evidence IDs and business calculations use explicit formulas. Data is held in local server memory and exported on demand. Final judgments belong to the students.

## Built with

Python, JavaScript, HTML, CSS, Ollama, Qwen3, All-MiniLM, Playwright (testing), FFmpeg (media).

Research: [Gallup, College Students Weigh AI's Impact on Majors and Careers](https://news.gallup.com/poll/704087/college-students-weigh-impact-majors-careers.aspx), [Lumina Foundation–Gallup 2026](https://www.gallup.com/file/analytics/704282/Lumina-Foundation-Gallup-SOHE_AI_Press-Release.pdf), [HEPI 2026](https://www.hepi.ac.uk/reports/student-generative-ai-survey-2026/).
