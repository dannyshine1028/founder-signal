# Major & Learning Explorer

Learn2Decide helps a learner explore a program and course plan at their university before entering the pricing learning lab. It combines six self-reported interest ratings, two scenario preferences, three small objective tasks (numeric and choice), a short written reflection and a venture goal. The score refers to observations on those tasks; the questionnaire is an exploratory tool with no established psychometric validity.

## Try the integrated workflow

Open `http://127.0.0.1:8095/explorer.html` after starting the server and models. Use **Load sample profile** to reproduce a fictional student's answers. Analyze the profile, compare three pathways, inspect excluded courses, review a four-week plan, supply a reason and explicitly approve. Download the plan or use the **Apply learning in the founder lab** link. The existing lab retains independent diagnosis, adaptive practice, independent assessment and human approval. Its exported brief contains the approved course IDs, study plan and rationale as well as the pricing calculation and customer experiment.

## Ranking and course constraints

The exploration order consists of up to 45 points from self-reported interests in the program's tagged areas, 20 points from selected scenarios, and 35 points from local semantic relatedness of the student's interests, reflection and venture goal to the program description. Task outcomes are separately reported as evidence of specific observed skills. The ranking facilitates exploration and is not a statistical probability of success. Students can inspect and change their answers, compare alternatives and choose their own path. Qwen3 also suggests an activity area discussed in the original reflection (R1) and selects one starter course only from the eligible courses. All-MiniLM retrieves course descriptions most similar to the stated goal. The plan's reason refers to the source ID, catalog context, interests and the learner's own rationale.

Every planned course satisfies the available catalog conditions: minimum year, offered term, previously completed courses, prerequisites, any declared-program restrictions, weekly study hours and available credits. The selector cannot introduce an unknown or ineligible course. A deterministic fallback is displayed when a model returns an invalid course ID. Courses that cannot fit, including those that exceed the combined workload or credits, are listed with reasons. The four-week plan proposes a sequence of foundations, practice, application and review using allocated hours per course.

## Catalog format

The included `data/university.json` contains Harbor University, a fictional institution with three academic programs and twelve courses. It is suitable for a demonstration. To try another university, import JSON using the sample's exact structure and the official academic-year catalog as the source. Set `synthetic` to `false` and include `source_url` pointing to the official catalog. Importing text derived from a public catalog is supported. The application validates format and known constraints; students should verify that program-change rules and enrollment information are current with their institution.

- Program fields: `id`, `faculty`, `name`, `description`, `areas`.
- Course fields: `id`, `program`, `title`, `description`, `areas`, `min_year`, `terms` (spring/fall), `credits`, `hours`, `prerequisites` (course IDs), and optional `allowed_programs` (declared program IDs).
- Top-level fields: `university`, `academic_year`, `synthetic`, `source_url`, `programs`, `courses`.
- Valid areas: `systems`, `data`, `design`, `people`, `business`, `organization`.

The import accepts up to six programs and thirty courses. If appropriate, narrow a university's course catalog to a relevant selection. Course prerequisites must have catalog IDs and must not form a cycle. Leave `allowed_programs` empty or omit it where no declared-program restriction is recorded. Additional university-specific restrictions, registration capacity and personal circumstances belong in the student's human review.

## Evaluation

```sh
python3 -B -m unittest discover -s tests -v
python3 -B tools/evaluate_explorer.py
```

The actual local-model run in `docs/explorer-evaluation.json` evaluated six synthetic profiles, including business/data, software, and design interests, existing prerequisites, low study capacity and tight capacity. All 6/6 profiles passed course-constraint checks. All three illustrative leading program expectations matched, and all 15 eligible program plans returned valid AI-selected starter courses. These are functional results on authored examples, not population-level evidence of suitability. No student aptitude prediction or measured human major-selection time improvement has been established.

The integrated demonstration uses a scripted profile scoring 2/3 on the specific tasks. It approves Entrepreneurship & Management and a five-hour/week proposed pathway, then connects directly to the real founder-learning workflow. The resulting export includes both human approvals and the underlying courses and pricing calculations.
