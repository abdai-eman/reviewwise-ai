# ReviewWise AI

**AI-Powered Multilingual Customer Review Analysis for Small Businesses in Luxembourg**

## 1. What it does

ReviewWise helps small businesses in Luxembourg make better use of customer reviews in French, German, Luxembourgish, and English. Users paste reviews or upload a CSV. The app groups recurring complaints, shows positive feedback and original supporting passages, and suggests practical improvements.

**Our main question:** What should this business improve this week?

## 2. Users and value proposition

**Target users:** Owners and managers of small businesses in Luxembourg, particularly independent cafés, restaurants, and hotels. The M3 prototype focuses on cafés.

**Potential customers:** Small businesses that regularly review customer feedback.

**Value proposition:** ReviewWise helps owners understand multilingual feedback and identify practical improvements based on recurring complaints. Each business receives an analysis based on the reviews it supplies.

## 3. How to run it

1. Open a checkout of this repository and install 64-bit Python 3.11–3.15 and [Ollama](https://ollama.com/download).
2. Run `setup.bat` on Windows or `bash setup.sh` on macOS/Linux. Initial setup downloads the Python dependencies and the `qwen2.5:3b` model.
3. Run `start.bat` on Windows or `bash start.sh` on macOS/Linux. Keep the launcher open while using the app in your browser.
4. Select the reporting week, then paste one review per line or upload a UTF-8 CSV with a `review` column. Try [Workbook1.csv](examples/Workbook1.csv) for a sample.
5. Click **Find my next improvements**. Open **Review evidence** to check the original passages behind the report.

**M5 presentation backup:** [Watch Abdourrahmane Makni’s ReviewWise demo](https://www.youtube.com/watch?v=-YUPeBeKwa4&feature=youtu.be).

The [M3 demo](https://www.youtube.com/watch?v=BEC7LJjvb2o) shows the earlier application.

## 4. Architecture

![ReviewWise local architecture](docs/architecture.svg)

Streamlit passes numbered reviews to a background worker. Python sends one review and its evidence units to local Ollama. Qwen returns complaint categories and evidence unit numbers for complaints and praise. Python validates the response, restores the original quotations, and applies precise German and Luxembourgish phrase rules where they match. The session cache stores validated AI evidence for reuse. Python counts each review once per category, builds the report, and offers local saving and export. The Ollama client uses a fixed loopback address. Setup can download software and weights. Analysis uses no remote API or API key.

## 5. AI components

**Model and prompt.** The app runs **Qwen2.5 3B (`qwen2.5:3b`)** via local Ollama at temperature 0. The [compact prompt](reviewwise/prompts.py) covers English, French, German and Luxembourgish. [Configuration](reviewwise/config.py) fixes the model, loopback address and complaint categories.

**Validation and routing.** The [evidence decoder](reviewwise/evidence.py) validates review IDs, category IDs and evidence indices. The [pipeline](reviewwise/pipeline.py) checks that quotations occur verbatim in the original review. The [hybrid rules](reviewwise/keywords.py) match short German and Luxembourgish clauses using the original text as evidence. Unmatched and ambiguous clauses use the model result. An exact rule can add a missing complaint or correct a `cold_coffee` label on the same passage. Mixed-language reviews use the same path.

**Checking the candidate.** Run the original keyword baseline, M4 AI-only mode and the hybrid on the same 70 cases. Use separate names for result files.

```bash
.venv/bin/python evaluation/run_eval.py --system keyword --label final-keyword-check
.venv/bin/python evaluation/run_eval.py --system model --label final-m4-check
.venv/bin/python evaluation/run_eval.py --system hybrid --label final-hybrid-check
```

On Windows, use `.venv\Scripts\python`. The two model modes need local Ollama running. Each run produces metrics including per-language F1 and a CSV with the per-review predictions. See the [M4 evaluation notes](evaluation/README.md) for the original benchmark.

## 6. Evaluation

Team members tested ReviewWise on each other's laptops and encountered no issues during those tests.

**M3 real-input test:** ReviewWise analyses real customer reviews with the local model and displays the resulting report in the [demo video](https://www.youtube.com/watch?v=BEC7LJjvb2o).

Windows CI separately verified the full path from fresh fictional input through the actual local model to the report shown in the app. It also passed 79 automated tests and verified the Windows package and launcher. [View the Windows CI run](https://github.com/abdai-eman/reviewwise-ai/actions/runs/42397705242).

**M4 evaluation:** We ran 70 fictional reviews in English, French, German and Luxembourgish against hand-written complaint labels. These are the 50 reviews in Workbook1 plus 20 harder ones. The main metric is F1 over (review, category) pairs. The baseline is a keyword matcher with no AI.

| Version | F1 | Precision | Recall | Worst request |
|---|---|---|---|---|
| Keyword baseline | 0.86 | 94% | 79% | — |
| M3 model (before) | 0.71 | 74% | 68% | 1.36 s |
| After five fixes | 0.83 | 88% | 79% | 0.48 s |

After the fixes, the model beats the baseline in English (F1 0.95 vs 0.70) and French (1.00 vs 0.93), but not in German (0.84 vs 0.95) or Luxembourgish (0.50 vs 0.88). Luxembourgish reviews it does not understand are often labelled "cold coffee". The method, data, failure cases and each fix are in [evaluation/README.md](evaluation/README.md).

**Final evaluation on new reviews.** The 70 original reviews were used to tune the prompt, the keyword lists and the hybrid rules, so the scores on them are optimistic: the system may have become used to those exact reviews (overfitting). To measure performance fairly, we wrote 15 new reviews that were never used for tuning and ran every version on them. The new set has 6 Luxembourgish, 3 French, 3 German and 3 English reviews, including 5 without complaints, 6 with two complaints, 5 with negation and 4 with sarcasm.

| Version | F1 (original 70) | F1 (new 15) | Precision (new) | Recall (new) | Worst request |
|---|---|---|---|---|---|
| Keyword baseline | 0.86 | 0.25 | 38% | 19% | — |
| M3 model | 0.71 | 0.45 | 83% | 31% | 3.75 s |
| M4 model | 0.83 | 0.67 | 100% | 50% | 0.39 s |
| Final hybrid | 0.97 | 0.67 | 100% | 50% | 0.42 s |

On new reviews the keyword baseline drops from best to worst (F1 0.86 → 0.25), which confirms that it was fitted to the original cases. The M4 improvements carry over: the model never reported a complaint that was not there (precision 100%), but it found only half of the real ones. The final hybrid scores 0.97 on the original reviews but 0.67 on new ones (Luxembourgish 1.00 vs 0.44): its German and Luxembourgish phrase rules fix the original cases but matched no new review, so on new reviews it gave exactly the same answers as M4. Luxembourgish is still the weakest language (F1 0.44 vs 0.80 for the others), and all four sarcastic reviews were missed. With only 15 cases, these results are indicative. We re-ran both evaluations on the final commit (`6b793d8`) on 12 December and got the same results. The data, per-language results and failure cases are in [evaluation/README.md](evaluation/README.md#final-evaluation-on-15-unseen-cases).

## 7. Limitations, risks, privacy and ethics

1. The model can miss or misclassify complaints and praise. Users should check the original passages before acting on a finding.
2. Local analysis can be slow on laptops with limited memory.
3. The “Other” category can group unrelated complaints.
4. The reporting week is selected by the user. The app does not verify or filter review dates.
5. **Found in M4:** Luxembourgish accuracy is low (F1 0.50 in our evaluation), so findings from Luxembourgish reviews need extra checking.

**Personal data and retention.** Reviews may contain names or other details about customers and staff. Analysis runs through Ollama on the same computer, with no external AI service or API key. First-time setup downloads dependencies and model weights. Review data and validated evidence can remain in memory during the session. Reports saved or exported by the user can include original review text and remain on the device until deleted. Use reviews you have a lawful basis to process and remove unnecessary identifiers before sharing inputs or reports.

**Interview consent.** The project log summarizes two M1 interviews. The project records do not specify what the interviewees agreed could be published or whether they agreed to be identified.

**Bias and oversight.** On the 15 unseen reviews, Luxembourgish F1 was 0.44, compared with 0.80 for each of the other three languages. The model missed all four sarcastic complaints. Check original quotes before acting on findings and avoid using the report to assess individual employees.

**EU AI Act.** The intended use is to summarize hospitality feedback. That use appears outside the high-risk categories in Annex III. Any use for individual employee evaluation would require a separate assessment.

## 8. Business case

Our early customer research focused on small hospitality businesses in Luxembourg. The café supervisor we interviewed was interested in practical improvement suggestions. The hotel receptionist reported spending less than 30 minutes per week handling reviews and saw more potential value for larger hotels.

Local inference has no metered API fee. Pricing and willingness to pay remain open, and hardware and electricity costs have not been measured. The M1 interviews and M2 cost estimate are in the [project log](PROJECT_LOG.md).

In M4, the approach stayed local, so there is still no API fee. Analysis takes about 0.3 s per review on an Apple M5 Pro laptop.

## 9. AI tools the team used

- **M1:** Grammarly helped with grammar and wording.
- **M2:** ChatGPT assisted with code and prompts, and Qwen2.5 3B was used in the experiments.
- **M3:** Codex assisted with implementation, automated tests, and documentation.
- **M4:** Claude Code assisted evaluation script set up, implemented the five fixes, and documentation.
- **Final evaluation:** Claude assisted with drafting the 15 new test cases, the multi-version evaluation scripts and the evaluation write-up.
- OpenAI Codex helped review the codebase, implement and test the hybrid classifier, run the 70-case development benchmark, and draft the technical documentation and slides. We ran the full hybrid benchmark on Windows and confirmed it completed all 70 cases with zero failures.

## 10. Who did what

### Contributions since M2

- **MAKNI Abdourrahmane:** Reviewed the full project, tested the application, and created the demo video.
- **HAFT Benjamin:** Contributed to application development and helped write the README.
- **ABDAI Eman:** Developed ReviewWise with Codex assistance and worked on the M3 summary PDF and project log.

### M4 contributions

- **MAKNI Abdourrahmane:** Evaluated and hand-wrote the expected labels for the test cases, and inspected the evaluation results for each M4 fix.
- **HAFT Benjamin:** Contributed to application development, helped write the README, ran the evaluation iteration fixes.
- **ABDAI Eman:** Evaluated and hand-wrote the expected labels for the test cases, and inspected the evaluation results for each M4 fix.

### Final project contributions

- **MAKNI Abdourrahmane:** Wrote and labelled 15 new review cases (with Claude assistance), extended the evaluation script to compare M3, M4 and the final version on the same cases, ran the final evaluation, analysed the failure cases, and wrote the evaluation sections of the README.
- **HAFT Benjamin:** 
- **ABDAI Eman:** Implemented the hybrid classifier with German and Luxembourgish phrase rules (with Codex assistance), and updated the architecture diagram, technical README sections and technical slides.
