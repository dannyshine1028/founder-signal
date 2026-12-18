# Time-Saved Report — Learn2Decide

## What is being optimized

A student founder must study three concepts and apply them to a pricing decision. The full-material baseline assigns contribution margin, break-even, and price validation. The adaptive workflow diagnoses prerequisite knowledge, retrieves the evidence and hints for remaining gaps, and proceeds to a new independent check and the same business decision.

## Actual technical evaluation

Six synthetic diagnostic patterns were evaluated locally with the installed All-MiniLM and Qwen3 0.6B models. All six route outputs matched the expected concept sets. All eight assigned lessons were linked to valid sources for the relevant concepts, and all eight hint selections returned a valid source-grounded hint. See the [actual per-profile results](evaluation-result.json).

The example with two knowledge gaps took 1.60 seconds of model workflow time in the evaluation, using one embedding call and two chat calls (633 chat prompt tokens and 24 generated tokens). The first non-empty route after an idle period took 31.67 seconds. The other non-empty route evaluations took 0.81–1.60 seconds. Actual timing depends on model state and the device.

These results check the workflow and grounding. They are separate from human learning measurements. A scripted browser test exercised diagnostic grading, study-route selection, correction of an incorrect practice response, independent assessment, correction of a miscalculated break-even volume, approval and export. The application supports a complete manual route as a comparison.

## Planned lesson time estimate

For the synthetic browser demonstration, the initial diagnostic has 2/5 correct responses: contribution margin is mastered and the remaining two concepts need practice. We allocate four minutes per concept for planning purposes.

| Study route | Lesson blocks | Planned lesson time |
|---|---:|---:|
| Full material | 3 | 12 minutes |
| Adaptive | 2 | 8 minutes |
| Estimated reduction | 1 | 4 minutes (33.3%) |

This 33.3% figure is a reduction in estimated lesson blocks, with the same assumed four minutes per block. It does not measure a human's total session time or establish a gain in learning. Common diagnostic, assessment and decision work remains part of both workflows. Actual AI runtime is recorded per run and shown in the interface. The demonstration's 2/5 to 5/5 reflects scripted inputs, so it cannot establish independent human learning improvement.

## Measuring real learning efficiency

Use consenting students and two equivalent pricing cases with different numerical values. Give each participant a pre-test and an independent post-test, and counterbalance the order of manual and adaptive study. Time the entire process, including the human decision. Compare elapsed time, post-test score, correctness of pricing calculations and the quality of the written reasoning. A delayed test could measure knowledge retention. No independent human comparison has been completed yet.

The prototype records completed manual and assisted session durations on the same device for a quick comparison. Repeating the same case introduces possible practice or familiarity effects. A formal comparison needs alternate case forms and human participants. The goals are a 30% time reduction and at least 4/5 on the independent assessment, pending actual measurement.

## Major & Learning Explorer evaluation

The explorer adds an optional academic-planning stage. In the measured local run, six synthetic student profiles passed all course eligibility and capacity checks (6/6), and all fifteen available program plans had a valid AI-selected starter course (15/15). Three illustrative expected program leaders matched (3/3). The sample's one embedding and four chat calls took 0.98 seconds of model workflow time. The six results ranged from 0.33 to 1.29 seconds in that run. The inputs, outputs, individual exclusions and actual usage are available in [explorer-evaluation.json](explorer-evaluation.json).

For student trials, compare the complete academic planning task using a university catalog alone and using the explorer, counterbalancing cases and recording elapsed time, eligibility violations and independent ratings of the plan's usefulness. A 30% reduction in planning time is a research target; no human academic-planning time saving or aptitude-prediction performance has been measured. The explorer's technical timing and the pricing lab's planned lesson estimate describe different activities and cannot be added as a combined human time saving.
