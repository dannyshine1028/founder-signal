# Learn2Decide

**An adaptive learning and major-exploration agent for student founders.** Explore interests and observed skills, select a university-grounded learning pathway, diagnose knowledge gaps, independently check understanding, and apply it to a real business decision.

Built for the [AI Agents for Founders Challenge — HETIC 2026](https://ai-agents-founders-hetic-26.devpost.com/). The working prototype combines a fictional university's three programs and twelve courses, a synthetic campus design-service pricing case, and two free local AI models.

![Major and Learning Explorer](docs/explorer-profile.png)

![Personalized study route](docs/demo-route.png)

## Quick start

Requires Python 3.10+ and [Ollama](https://ollama.com/download). The browser application uses Python's standard library and vanilla JavaScript. Run from the repository root after installing and starting Ollama:

```sh
ollama pull all-minilm:latest
ollama pull qwen3:0.6b
python3 -B server.py
```

Open **http://127.0.0.1:8095/explorer.html** in a browser and choose **Load sample profile** or enter your own answers. Analyze, compare programs, and approve a proposed four-week pathway. Select **Apply learning in the founder lab**. You can also open `http://127.0.0.1:8095/` to start the pricing lab directly. The HTML file alone cannot run local inference or learning sessions. Use `python3 -B server.py --port 8096` if needed.

## Complete example

First, the [Major & Learning Explorer](docs/EXPLORER.md) uses interest ratings, scenario choices, objective tasks and a written reflection with university constraints. Pick a pathway and explicitly approve the plan. Its course IDs and venture goal are carried into the pricing lab. The bundled catalog is fictional; another university can be represented by a user-imported JSON catalog derived from its official course information.

1. Take the five-question diagnostic. The sample demo answers correctly identify contribution margin, but have gaps in break-even and price validation.
2. The actual local embedding model matches the gaps to source material. Qwen3 selects a relevant, pre-authored source-grounded hint. The adaptive path skips mastered topics. Read the evidence and practice the two assigned concepts.
3. Complete five independent questions with different numbers or scenarios. No tutoring hints are displayed during this check.
4. Apply the concepts to a synthetic case: fixed costs of ¥14,000, variable costs of ¥300 and prices of ¥1,000 and ¥1,500. Check both margins and break-even volumes.
5. Choose a price hypothesis and write a potential customer experiment. Explicitly confirm your evidence and judgment. The approved Markdown brief is downloaded locally.

For a manual baseline, select **Manual comparison**. This exposes the entire three-concept study path and the same independent assessment and business decision workflow. Timing includes real elapsed session time. A controlled human comparison should use equivalent alternate questions and vary the workflow order to minimize familiarity effects.

## Architecture

![Integrated architecture](docs/explorer-architecture.png)

![Architecture](docs/architecture.png)

The course pack contains fixed source IDs, concept tags, teaching hints, practice problems, diagnostic and held-out assessment questions with reference answers. The server grades structured answers and checks calculations deterministically. It sends only the relevant educational context to the local service. The embedding model ranks the two source excerpts associated with a missed concept. The chat model chooses one of the source's curated hints under a constrained JSON schema. A model error preserves the human-readable source and uses a labeled reference fallback. The learner controls the final decision; approval requires valid calculations, a selected price hypothesis, a rationale, a customer experiment and explicit consent.

### Sources and implementation

- `data/course.json` — original synthetic course material, three concepts and question sets.
- `data/university.json`, `data/explorer-questions.json` — sample catalog and assessment inputs.
- `explorer.py` — program exploration, constrained planning, evidence and approval.
- `tests/test_explorer.py`, `tools/evaluate_explorer.py` — deterministic grading and planning tests and actual model evaluation.
- `learning.py` — grading, local model requests, adaptive route, sessions, calculations and approval gate.
- `server.py` — loopback-only web/API server.
- `web/` — responsive diagnostic, study, assessment, decision and time-comparison UI.
- `tests/test_learning.py` — six deterministic workflow tests.
- `tools/evaluate.py` — real-model evaluation using six synthetic diagnostic profiles.
- `docs/evaluation-result.json` — actual run results with per-profile source and hint IDs, inference times and usage.

## Evaluation

```sh
python3 -B -m unittest discover -s tests -v
python3 -B tools/evaluate.py
python3 -B tools/evaluate_explorer.py
```

All six synthetic diagnostic profiles produced the expected concept routes, all eight assigned lessons had source references in the course pack, and the local model selected a valid grounded hint for all eight. This verifies the adaptive workflow and documented source links; learning effectiveness requires independent student trials. In the scripted browser example, a 2/5 diagnostic produces two of three assigned lesson blocks. Planned lesson time is reduced from 12 to 8 minutes (33.3% estimated reduction in planned study time). The independent assessment uses new questions and permits a complete 5/5 result in the demonstration. The sample inputs are scripted and do not establish a measured student learning gain.

The UI records session time, displays AI runtime separately and supports a measured comparison after both modes have been completed on the same device. For the interpretation and limitations, see [Time-Saved Report](docs/TIME_SAVED.md).

The separate explorer evaluation also passed all course constraints for six synthetic diagnostic profiles. All fifteen available program plans had a valid AI-selected starter course. The ranking, tasks and exploratory interest questions are prototype aids and have not been validated as aptitude or future success predictors. See [Explorer method and evaluation](docs/EXPLORER.md).

## AI Disclosure

| Tool | Role | Runtime access |
|---|---|---|
| [All-MiniLM](https://ollama.com/library/all-minilm) | Semantic retrieval of university courses and learning evidence | Open-weight, Apache-2.0, local |
| [Qwen3 0.6B](https://huggingface.co/Qwen/Qwen3-0.6B) | Reflection analysis, eligible course selection and teaching hints | Open-weight, Apache-2.0, local |
| Ollama | Local model service | Free local installation |
| OpenAI Codex | AI-assisted development, original synthetic materials, documentation and testing | Development only |

The explorer makes one embedding request, one chat request for the student reflection, and up to one chat request per available program. The pricing lab makes at most one embedding request and one small structured chat request per assigned concept. A diagnostic showing mastery of all concepts requires no model request. The exact measured model usage is in the evaluation JSON. No paid AI API or cloud inference is used. Playwright and FFmpeg are optional tools for browser testing and demo recording.

## Responsible learning and human judgment

The project provides practice and business-learning feedback. Independent assessments use authored answer keys and numeric calculations. The model can rank sources or select less helpful hints; the original material stays visible and model output is restricted to a known hint ID. Course-specific mastery and a brief independent check cannot establish durable retention. The lesson materials, assessment scenarios and venture data are synthetic. The user decides what to learn, supplies independent answers, interprets the outcome and approves the business hypothesis and experiment. No customer communication or real purchase takes place. Session data is held in local server memory, and the approved brief is downloaded on demand.

## HETIC submission resources

- [English project text](docs/DEVPOST.md)
- [University and learning explorer](docs/EXPLORER.md)
- [Time-Saved Report](docs/TIME_SAVED.md)
- [Architecture image](docs/architecture.png)
- [Integrated architecture image](docs/explorer-architecture.png)
- [Actual explorer profile](docs/explorer-profile.png)
- [Actual four-week plan](docs/explorer-plan.png)
- [Actual connected founder lab](docs/explorer-connected.png)
- [Actual adaptive route screenshot](docs/demo-route.png)
- [Actual approved brief screenshot](docs/demo-approved.png)
- [Full walkthrough](docs/DEMO_WALKTHROUGH.md)

The integrated captioned demo MP4 is generated locally with `python3 -B tools/explorer_demo.py --record` (output `docs/explorer-demo.mp4`). It is kept outside the GitHub commits for the separate unlisted video upload. The pricing-only recording is also available through `tools/browser_demo.py`. The optional recording tools require Playwright with Chromium or Chrome, and system FFmpeg. The runtime has no additional Python package requirements.
