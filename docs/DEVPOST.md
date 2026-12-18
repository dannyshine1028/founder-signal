# Learn2Decide — Devpost submission text

**Tagline**

Learn only the concepts you need, prove your understanding, and make an evidence-backed founder decision with free local AI.

## Inspiration

University students need both time and understanding. In a 2026 Lumina Foundation–Gallup survey, among students who use AI for coursework at least monthly, 86% valued understanding difficult material and 76% valued saving time. Students building their first business must also learn unfamiliar concepts and translate that knowledge into informed decisions. We created Learn2Decide to combine targeted learning, independent practice and a concrete entrepreneurial decision.

## What it does

Learn2Decide begins with a five-question diagnostic. It identifies the concepts the learner has mastered, retrieves relevant original course evidence for the knowledge gaps, and selects personalized hints using two local AI models. The learner practices selected concepts and completes five new questions without tutoring hints. Finally, the learner applies the concepts to a synthetic student startup's pricing case, checks the unit economics, records a price hypothesis and customer validation experiment, and explicitly approves the decision brief.

## How we built it

We use Python, HTML, CSS and JavaScript with a local Ollama server. The course pack separates concept tags, sources, hints, diagnostic questions, different independent assessment questions and business data. All-MiniLM ranks relevant original learning material, and Qwen3 0.6B selects a grounded teaching hint using a constrained output schema. Numeric and multiple-choice answers are graded using explicit answer keys and formulas. The application checks the four business calculations before permitting the learner to approve and export the brief.

## Challenges we ran into

We wanted to use small, free models that run locally and provide inspectable educational evidence. The model's role is semantic source selection and hint selection; the course pack supplies the teaching content and objective answer criteria. Distinguishing estimated study savings from measured human learning is also important. We built a session timer, a manual baseline, a new-question assessment and a reproducible synthetic evaluation.

## Accomplishments that we're proud of

- All six synthetic diagnostic profiles produced the expected personalized lesson route. All eight assigned lessons had relevant source links and all eight hint requests selected a valid source-grounded hint.
- Six unit tests passed; the complete workflow passed real-browser testing, including an intentionally incorrect break-even calculation that prevented approval until corrected.
- The example study route assigns two out of three concepts after the diagnostic. This reduces planned lesson time from 12 to 8 minutes under equal assumed block lengths, an estimated 33.3% reduction in planned study time. The interface separately measures the actual session and local model time.
- The scripted example shows the flow from 2/5 on the diagnostic to 5/5 on a new assessment, followed by a source-linked and human-approved pricing experiment. Independent student trials are required to establish real learning effects.

## What we learned

Helping students use knowledge in a new context requires a learning loop: diagnosis, targeted material, practice, an independent check and human reflection. Keeping source evidence and calculation checks visible allows the founder to verify the advice and decide which experiment to conduct.

## What's next for Learn2Decide

We plan to test the workflow with consenting students using controlled alternate cases and measure time, transfer performance and delayed retention. The course-pack format can grow to cover other entrepreneurial tasks such as customer research, forecasting and product validation, as well as project-based university learning.

## Human Judgment

The founder answers the diagnostic, practices the weak concepts, completes an independent assessment, and personally checks the financial calculations. The founder selects the next price hypothesis, writes the rationale and specifies how customer demand will be tested. The brief can be exported only after correct calculations and an explicit approval. The agent does not publish a price or contact customers.

## AI Disclosure Statement

All-MiniLM (`all-minilm:latest`, local Ollama, open-weight Apache-2.0) ranks source evidence. Qwen3 0.6B (`qwen3:0.6b`, local Ollama, open-weight Apache-2.0) selects a curated teaching hint grounded in retrieved source material. An adaptive run uses at most one embedding request and one chat request per assigned concept. No paid AI API requests occur at runtime. `docs/evaluation-result.json` contains actual model call and token counts. OpenAI Codex was used for AI-assisted development, synthetic learning content, tests and documentation.

## Time-Saved Report

The synthetic demonstration assigns two of three lessons. Using four planned minutes per concept, the full lesson route is 12 minutes and the adaptive route is 8 minutes, a 33.3% estimated reduction in planned study time. The UI records actual model time and completed session durations and includes a full-material manual baseline. The estimates and scripted test answers do not constitute an independent human study. See `docs/TIME_SAVED.md` and `docs/evaluation-result.json`.

## Responsible AI

The course pack uses original synthetic material and a fictional pricing case. The models run on a fixed loopback endpoint using free open weights. The model selects retrieved evidence and an existing hint instead of supplying unverified formulas or answer keys. A price calculation is separate from observed customer willingness to pay. The final decision remains the learner's responsibility. Weaknesses include the limited course pack, possible imperfect source ranking or hint selection, and the need for real participant evaluation and longer-term retention testing.

## Built with

Python, JavaScript, HTML, CSS, Ollama, Qwen3, All-MiniLM, Playwright (testing), FFmpeg (media).

Research: [Lumina Foundation–Gallup 2026](https://www.gallup.com/file/analytics/704282/Lumina-Foundation-Gallup-SOHE_AI_Press-Release.pdf), [HEPI 2026](https://www.hepi.ac.uk/reports/student-generative-ai-survey-2026/).
