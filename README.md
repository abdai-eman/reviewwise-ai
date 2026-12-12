# ReviewWise AI

**AI-Powered Multilingual Customer Review Analysis for Small Businesses in Luxembourg**

## 1. What it does

ReviewWise shows small businesses in Luxembourg what to improve this week, based on their customer reviews in French, German, Luxembourgish and English. The owner pastes reviews or uploads a CSV. A local AI model, checked by Python rules, groups recurring complaints, shows positive feedback, links every finding to the original sentences and suggests practical next steps. Reviews are analysed on the owner's own computer, with no API fees and no review text sent to outside services.

## 2. Users and value proposition

| Role | Who |
|---|---|
| **User** | The manager, supervisor or front-desk employee who reads the reviews |
| **Payer** | The owner of an independent café, restaurant or small hotel |
| **Decision-maker** | The owner; in hotel groups, the general or regional manager |

**Problem.** Reviews arrive in four languages on several platforms. Our M1 interviews found that staff read them by hand: up to 30 minutes a week at a 30-room hotel, and weekly or every two weeks at a specialty café. Neither business uses review software, and recurring problems written in different languages are easy to miss.

**Value proposition.** For owners of small cafés, restaurants and hotels in Luxembourg who receive reviews in several languages, ReviewWise is a local AI review analyser that turns a week of reviews into a short, evidence-linked list of what to fix first, unlike reading every review by hand or paying about $300 a month for a review-management platform.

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

**Limitations.**

1. The model can miss or misclassify complaints. On 15 unseen reviews it found only half of the real complaints (recall 50%), although it reported no false ones. Users should check the original passages before acting.
2. Luxembourgish is the weakest language (F1 0.44 on unseen reviews), and all four sarcastic reviews were missed.
3. Local analysis can be slow on laptops with limited memory.
4. The "Other" category can group unrelated complaints.
5. The reporting week is selected by the user. The app does not verify or filter review dates.
6. Qwen2.5 3B is released under the Qwen Research License, which allows use "for research or evaluation purposes only". Our course project is covered, but selling ReviewWise with this model would need a separate licence from Alibaba Cloud, or a switch to an Apache-2.0 model such as Qwen2.5 7B (see the [business case](docs/business_case.md#10-risks)).

**Personal data and retention.** Reviews may contain names or other details about customers and staff. Analysis runs through Ollama on the same computer, with no external AI service or API key. First-time setup downloads dependencies and model weights. Review data and validated evidence can remain in memory during the session. Reports saved or exported by the user can include original review text and remain on the device until deleted. Use reviews you have a lawful basis to process and remove unnecessary identifiers before sharing inputs or reports.

**Interview consent.** The project log summarizes two M1 interviews. The project records do not specify what the interviewees agreed could be published or whether they agreed to be identified.

**Bias and oversight.** On the 15 unseen reviews, Luxembourgish F1 was 0.44, compared with 0.80 for each of the other three languages. The model missed all four sarcastic complaints. Check original quotes before acting on findings and avoid using the report to assess individual employees.

**EU AI Act.** The intended use is to summarize hospitality feedback. That use appears outside the high-risk categories in Annex III. Any use for individual employee evaluation would require a separate assessment.

## 8. Business case

The full business case, with every source, assumption and calculation, is in [docs/business_case.md](docs/business_case.md).

| | |
|---|---|
| **Segment** | 2,752 active accommodation and food-service enterprises in Luxembourg in 2023 (STATEC, *Luxembourg in Figures 2026*, p. 50), counted as one location each. Assuming 60% have enough reviews to need help, about 1,650 locations. Target: 100 paying locations in year 1. |
| **Model and price** | Subscription, €19 per location per month (or €190 a year). Evidence: 30 minutes of reading a week is worth €34.71 a month at the unskilled minimum wage (€16.02/h, June 2026), and Birdeye costs $299–$449 per location per month. |
| **Unit** | One active paying location per month, about 100 reviews. |
| **AI cost per unit** | €0: Qwen2.5 3B runs locally, at 0.32 s per review (final version, Apple M5 Pro; see the [latency measurement](docs/business_case.md#latency-measurement)). The same work through GPT-4.1 mini ($0.40 / $1.60 per 1M input/output tokens) would cost about $0.03 a month. |
| **Other variable costs** | Stripe fees €0.54 + support (10 min at €22/h) €3.67 = **€4.21** |
| **Contribution margin** | €19.00 − €4.21 = **€14.79 (77.8%)** |
| **Fixed costs and break-even** | €250 a month → €250 ÷ €14.79 = **17 locations**. Paying one person at minimum wage plus 15% employer contributions as well: (€250 + €3,187.03) ÷ €14.79 = **233 locations**. |
| **Go-to-market** | Visits to cafés in Luxembourg City and Esch-sur-Alzette with a free first month, HORESCA and the Chamber of Commerce. Estimated acquisition cost €75, paid back in 5.1 months. |
| **Competition** | Reading by hand (status quo), free platform tools (Google Business Profile, Booking.com), Birdeye, Trustpilot Business and copy-pasting into ChatGPT. ReviewWise is cheaper, keeps reviews local, counts complaints across languages and links each one to evidence. |
| **Main risks** | Model licence (Qwen2.5 3B is for research and evaluation only), Luxembourgish accuracy, data rights (no scraping), GDPR, and dependence on Ollama and open model weights. |
| **Next €50,000 over 3 months** | A developer (€24k), Luxembourgish labelled data (€5k), a sales and support student (€6k), marketing (€7k), legal review (€4k), test hardware and contingency (€4k). Goal: 30 paying pilots and Luxembourgish F1 ≥ 0.75. |

## 9. AI tools the team used

- **M1:** Grammarly helped with grammar and wording.
- **M2:** ChatGPT assisted with code and prompts, and Qwen2.5 3B was used in the experiments.
- **M3:** Codex assisted with implementation, automated tests, and documentation.
- **M4:** Claude Code assisted evaluation script set up, implemented the five fixes, and documentation.
- **Final evaluation:** Claude assisted with drafting the 15 new test cases, the multi-version evaluation scripts and the evaluation write-up.
- **Final business case:** Claude Code helped search for sources (STATEC, minimum wage, competitor and API prices, the model licence), check the arithmetic and draft the business case and the business slides.
- OpenAI Codex helped review the codebase, implement and test the hybrid classifier, run the 70-case development benchmark, and draft the technical documentation and slides. We ran the full hybrid benchmark on Windows and confirmed it completed all 70 cases with zero failures.

## 10. Who did what

| Member | M2–M4 | Final package |
|---|---|---|
| **MAKNI Abdourrahmane** | Reviewed the full project, tested the application, created the demo video, inspected results for each M4 fix. | Wrote and labelled 15 new review cases (with Claude assistance), extended the evaluation script to compare M3, M4 and the final version on the same cases, ran the final evaluation and verified it on the final commit, analysed the failure cases, wrote the evaluation sections of the README, made the evaluation slides, and recorded the backup demo video. |
| **HAFT Benjamin** | Contributed to application development, helped write the README, created and ran evaluation iteration fixes, evaluated and inspected results for each M4 fix. | Researched and wrote the business case (market size, pricing, unit economics, break-even, go-to-market, competition, risks, next steps), measured the final version's latency, updated the limitations, added `.env.example`, coordinated the README and PROJECT_LOG, and made the business slides. |
| **ABDAI Eman** | Developed ReviewWise with Codex assistance, worked on the M3 summary PDF and project log, evaluated and hand-wrote the expected labels for test cases, inspected results for each M4 fix. | Implemented the hybrid classifier with German and Luxembourgish phrase rules (with Codex assistance), updated the M5 architecture diagram, technical README sections and technical slides, and wrote the privacy, risk and ethics section. |
