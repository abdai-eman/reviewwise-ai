# ReviewWise — Business case

Final package, December 2026. Prices exclude VAT. Every number below is either sourced (see
[Sources](#sources)) or marked **assumption**. Rough numbers are deliberate: the point is to show the
arithmetic and what it depends on.

## 1. Customer and user

| Role | Who | Evidence |
|---|---|---|
| **User** | The manager, supervisor or front-desk employee who reads reviews today | Bloom café: the supervisor checks reviews weekly or every two weeks. Hotel Bristol: the receptionist handles them (M1 interviews) |
| **Payer** | The owner of an independent café, restaurant or small hotel | Neither interviewee is the owner, so the person who reads reviews is not the person who pays. The café pays nothing for review software today (M1) |
| **Decision-maker** | The owner. In hotel groups or chains, the general or regional manager | The hotel receptionist thought larger hotels would benefit more (M1) |

**Problem.** Reviews arrive in French, German, Luxembourgish and English on several platforms. Reading
them by hand takes up to 30 minutes a week (hotel interview), and recurring problems are easy to miss
when they are written in different languages.

**Value.** ReviewWise turns a week of reviews into a short list of recurring complaints, each linked to
the original sentences, and suggests what to fix first. Analysis runs on the owner's own computer, so
reviews do not leave the business.

## 2. Segment and size

- Luxembourg had **2,752 active enterprises in accommodation and food service activities in 2023**
  (STATEC, *Luxembourg in Figures 2026*, p. 50) [1]. The sector employed **24,500 people in 2025**
  (same publication, p. 27).
- **Assumption: one location per enterprise.** STATEC counts enterprises, not cafés or hotels on the street.
  An enterprise with several locations (a small chain or hotel group) would buy one subscription per
  location, so the real number of locations is at least 2,752. Counting one location each keeps the
  estimate conservative.
- **Assumption:** about 60% of these businesses receive enough online reviews (around 20 or more a
  month across platforms) to need help reading them. Very small or offline businesses are excluded.
  This gives 2,752 × 60% = **a serviceable market of about 1,650 locations**.
- **Target:** 100 paying locations within 12 months, which is 3.6% of all 2,752 enterprises and about
  6% of the serviceable market.
- At €19/month, 1,650 locations would be worth 1,650 × €19 × 12 = **€376,200 a year**. Luxembourg alone
  is a small market, so growth means the Greater Region (Lorraine, Saarland, Rhineland-Palatinate,
  Wallonia), where the same French/German mix applies.

## 3. Business model

**Subscription per location, billed monthly** (or yearly with two months free: €190/year). The software
runs on the customer's own laptop through Ollama. The subscription pays for the licence, updates
(new prompts, phrase rules and models), and email support. There is no per-review fee, so the owner can
analyse every review.

## 4. Price: €19 per location per month

Evidence for the price:

1. **Time it replaces.** The hotel receptionist spends up to 30 minutes a week on reviews. At the
   Luxembourg unskilled social minimum wage of €16.02 gross per hour (June 2026) [2]:
   0.5 h × 52 weeks ÷ 12 months = 2.17 h a month × €16.02 = **€34.71 a month** of staff time, before
   employer contributions. €19 is 55% of that, so the tool pays for itself if it saves just over half of
   the reading time.
2. **What alternatives cost.** Review-management platforms aimed at multi-location businesses cost far
   more: Birdeye about **$299–$449 per location per month** [3] and Trustpilot Business from **$319 per
   month** for the Plus plan [4]. ReviewWise is a much narrower product, so it must be priced well below them.
3. **Willingness to pay is not proven.** The café pays nothing for review software today and no amount
   was established (M1). This is why we start with a free one-month trial and a low price, and why
   measuring conversion is the first goal of the pilot (section 11).

## 5. Unit economics

**Unit = one active paying location per month.** **Assumption:** a typical location analyses
**100 reviews a month**.

**AI and API cost per unit: €0.00 to us.**
- The model, Qwen2.5 3B, runs locally through Ollama on the customer's computer. There is no metered
  API and no API key.
- The customer's electricity cost is negligible. We measured **0.32 s per review** for the final
  version: [latency](#latency-measurement) gives the hardware and code version.
  - 100 reviews × 0.32 s = 32 s of computation a month.
  - **Assumption:** the laptop draws 60 W while analysing.
  - 0.06 kW × 32 s ÷ 3,600 = 0.00053 kWh. Even at €1 per kWh this is less than €0.001 a month.
- **For comparison, the same work through a cloud API.** GPT-4.1 mini costs $0.40 per million input
  tokens and $1.60 per million output tokens [5].
  - One review needs about 500 input tokens: the prompt (1,541 characters, about 385 tokens) plus the
    review. It needs about 50 output tokens.
  - Cost per review: 500 × $0.40 ÷ 1,000,000 + 50 × $1.60 ÷ 1,000,000 = $0.00028.
  - For 100 reviews: **$0.028 a month**.
  - So AI cost is not what drives our margin either way. We chose local inference for privacy, not price.

**Other variable costs per unit:**

| Item | Arithmetic | € per unit per month |
|---|---|---|
| Model inference (local) | see above | 0.00 |
| Payment processing (Stripe, EEA standard cards, 1.5% + €0.25 [6]) | €19 × 1.5% + €0.25 | 0.54 |
| Customer support. **Assumption:** 10 minutes per location per month at €22/h (skilled minimum wage €19.22/h [2] plus about 15% employer contributions, an assumption) | 10 ÷ 60 × €22 | 3.67 |
| Software and model downloads (GitHub releases and the Ollama model library, free) | — | 0.00 |
| **Total variable cost** | | **4.21** |

**Margin per unit:**
- Price: **€19.00**
- Contribution margin: €19.00 − €4.21 = **€14.79**
- Margin percentage: €14.79 ÷ €19.00 × 100 = **77.8%**

Support time is the largest cost. Fewer support questions (clearer setup, a one-click installer) raise
the margin more than anything on the AI side.

## 6. Fixed costs and break-even

Monthly fixed costs. All are **estimates**, and founders' time is not included:

| Item | € per month |
|---|---|
| Website, domain and email | 25 |
| Small server for licence keys and payments | 20 |
| Apple Developer Program ($99/year) and a Windows code-signing certificate (about €300/year) | 33 |
| Accounting and business insurance | 150 |
| Tools (GitHub, office software) | 22 |
| **Total** | **250** |

**Break-even:**
- Fixed costs only: €250 ÷ €14.79 = 16.9 → **17 paying locations**.
- With one person employed at the unskilled minimum wage: €2,771.33 gross per month [2], plus about 15%
  employer contributions (the same assumption as in section 5), gives €2,771.33 × 1.15 = €3,187.03.
  (€250 + €3,187.03) ÷ €14.79 = 232.4 → **233 paying locations**, about 8.5% of the 2,752 enterprises.
- So a side project breaks even quickly. A business that pays a salary needs either the Greater Region,
  or larger customers such as hotel groups with several locations.

## 7. Cold start

ReviewWise needs no shared data and no network effect: it works on the first day with the reviews a
business already has. What it needs is:

- **The reviews themselves.** Today the owner pastes them or uploads a CSV. This is the main friction.
  An import from the Google Business Profile API and Booking.com is the first integration to build.
- **A laptop that can run the model.** The model download is about 2 GB, and setup takes three steps
  (README section 3). We will test on the cheapest laptops our pilot customers own.
- **Trust in the results.** Every finding links back to the original sentences, so the owner can check
  them.

**First 100 locations:**
1. 20 pilots from personal visits to cafés and restaurants in Luxembourg City, Esch-sur-Alzette and
   Belval: a free first month, then €19.
2. A presentation through HORESCA, the federation of hoteliers, restaurateurs and café owners [7], and
   through the Chamber of Commerce's House of Entrepreneurship.
3. Referrals: one free month for both businesses when an existing customer refers another.

## 8. Competition

| Alternative | What it costs | Where it falls short | ReviewWise's difference |
|---|---|---|---|
| **Status quo:** reading reviews by hand | €0, but up to 2 h of staff time a month (€34.71) | Repeated problems across languages and platforms are easy to miss; nothing is counted | Counts recurring complaints across all four languages, with evidence |
| **Platform tools** (Google Business Profile, Booking.com translation and replies) | Free | One platform at a time; translation, but no grouping of complaints | Combines reviews from every platform into one weekly report |
| **Birdeye** | $299–$449 per location per month [3] | Built for multi-location chains; cloud-based; no Luxembourgish focus | About 15× cheaper; reviews stay on the owner's computer |
| **Trustpilot Business** | From $319 per month [4] | Centred on Trustpilot's own platform | Works with reviews from any source |
| **ChatGPT or similar, copy and paste** | Free to about €20/month | Reviews go to a third-party service; no consistent categories or counts week to week; no link to evidence | Fixed categories, verified quotations and local processing |

## 9. Go-to-market

- **Channel for the first 100:** direct visits plus HORESCA (section 7).
- **Customer acquisition cost (assumption):**
  - One visit takes about 45 minutes including travel, and one in four visited businesses becomes a
    paying customer after the free month.
  - Visits: 4 × 0.75 h × €22/h = €66.
  - Free month: €4.21. Printed material: about €5.
  - **CAC ≈ €75.**
- **Payback:** €75 ÷ €14.79 = **5.1 months**. With a 12-month average customer lifetime (assumption),
  lifetime contribution is about €177, 2.4 times the CAC.

## 10. Risks

1. **Model licence (important).**
   - **What the licence says.** Qwen2.5 3B is released under the *Qwen RESEARCH LICENSE AGREEMENT*
     (19 September 2024) [8]. It allows use "for research or evaluation purposes only" (section 1(i)).
     Section 2(b) adds: "If you are commercially using the Materials, you shall request a license from
     us", where "us" is Alibaba Cloud. Ollama's page for `qwen2.5:3b` shows the same licence [10].
   - **What this means for us.** Our course project is research and evaluation, so it is covered. Selling
     ReviewWise subscriptions while it runs Qwen2.5 3B would be commercial use, which needs a separate
     licence from Alibaba Cloud. The licence names no price and no contact address for this.
   - **Mitigation.** The other Qwen2.5 sizes, except 72B, are under Apache 2.0, which allows commercial
     use. For example, the Qwen2.5 7B model card lists `apache-2.0` [11]. Before selling, we would
     either get a licence from Alibaba Cloud, or switch to Qwen2.5 7B or another Apache-licensed local
     model. We would then re-run the 70 + 15 case evaluation and keep the switch only if F1 holds.
     A 7B model needs more memory and is slower, so the hardware requirement would also rise.
   - The model name is set in one place, `reviewwise/config.py`, so the switch itself is small.
2. **Model availability.** We depend on Ollama and on open model weights. Ollama is open source, and
   several local models exist, so this dependency can be replaced. Our evaluation suite measures any
   replacement.
3. **Accuracy in Luxembourgish.** F1 is 0.44 on unseen Luxembourgish reviews (README section 6). This
   is the language that makes us different from foreign competitors, so it is also our main product risk.
4. **Rights to the data.** Customers analyse reviews about their own business. We do not scrape
   platforms; scraping would breach most platforms' terms. Imports must use official APIs or the
   owner's own exports.
5. **Regulation.** GDPR applies to names in reviews. The EU AI Act's minimal-risk category applies (see
   README section 7). The obligations are light, but users must be told the output is AI-generated and
   can be wrong.
6. **Customer hardware.** Very old or low-memory laptops may be too slow. A paid cloud option would
   bring back API costs and data transfer, so it would be offered only with consent and a data-processing
   agreement.

## 11. Next steps: what three months and €50,000 would buy

| Budget | What it buys | Goal by the end of month 3 |
|---|---|---|
| €24,000 | One developer for 3 months (about €8,000 a month in employer cost, estimate) | Commercially licensed model in place; Google Business Profile import; one-click Windows/Mac installer |
| €5,000 | Native speakers labelling about 3,000 Luxembourgish and German reviews (about 150 h at about €30/h) | Luxembourgish F1 of at least 0.75 on a new unseen test set |
| €6,000 | Part-time student for sales visits and support (3 × €2,000) | 30 paying pilot locations, and a measured trial-to-paid conversion rate |
| €7,000 | HORESCA event, website, printed material, referral credits | A waiting list for the Greater Region |
| €4,000 | Legal review: GDPR documentation, terms of service, model licence | Terms ready for paying customers |
| €4,000 | Test laptops, code-signing certificates, contingency | Setup verified on low-end Windows hardware |
| **€50,000** | | |

## Sources

All accessed on 9 December 2026.

1. STATEC, *Luxembourg in Figures 2026*, p. 50 "Enterprises by economic activity in 2023" and p. 27
   "Domestic employment by branches".
   https://statistiques.public.lu/dam-assets/catalogue-publications/luxembourg-en-chiffres/2026/luxembourg-in-figures-2026.pdf
2. PwC Luxembourg, *Social parameters on 1st June 2026*: social minimum wage, unskilled €16.0192 per
   hour or €2,771.33 per month; skilled €19.2231 per hour.
   https://www.pwc.lu/en/newsletter/2026/social-parameters-june-2026.html
3. Birdeye, *What does Birdeye cost?* (Starter $299, Growth $399, Dominate $449 per location), and
   SocialPilot, *Birdeye pricing breakdown*.
   https://birdeye.com/blog/what-does-birdeye-cost, https://www.socialpilot.co/reviews/blogs/birdeye-pricing
4. Trustpilot Business, *Plans* (Plus from $319 per month per domain, billed annually).
   https://business.trustpilot.com/plans
5. OpenAI, *GPT-4.1 mini* model page ($0.40 per 1M input tokens, $1.60 per 1M output tokens).
   https://developers.openai.com/api/docs/models/gpt-4.1-mini
6. Stripe, *Pricing updates for businesses based in the EEA* (standard EEA cards 1.5% + €0.25).
   https://support.stripe.com/questions/pricing-updates-for-businesses-based-in-the-european-economic-area-(eea)
7. HORESCA, Fédération nationale des hôteliers, restaurateurs et cafetiers.
   https://www.horesca.lu
8. Alibaba Cloud, *Qwen RESEARCH LICENSE AGREEMENT* (release date 19 September 2024), for Qwen2.5-3B-Instruct.
   https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/main/LICENSE
9. M1 interviews (Hotel Bristol, 10 October 2026; Bloom Specialty Coffee, 9 October 2026), in
   [PROJECT_LOG.md](../PROJECT_LOG.md).
10. Ollama, *qwen2.5:3b* library page (licence layer: Qwen RESEARCH LICENSE AGREEMENT).
    https://ollama.com/library/qwen2.5:3b
11. Hugging Face, *Qwen/Qwen2.5-7B-Instruct* model card (licence: apache-2.0).
    https://huggingface.co/Qwen/Qwen2.5-7B-Instruct

## Latency measurement

Measured on 11 December 2026 with the final version (commit `6b793d8` on the `evaluation-unseen` branch,
hybrid mode), Qwen2.5 3B (`qwen2.5:3b`, digest `357c53f`), Ollama 0.40.17, on an Apple M5 Pro laptop with
48 GB of memory and macOS 26.6.2. One review per request, after a warm-up request.

| Test set | Seconds per review | Median request | Worst request |
|---|---|---|---|
| 15 unseen reviews | 0.32 s | 0.29 s | 0.46 s |
| 70 original reviews | 0.31 s | 0.29 s | 0.48 s |

The quality results of this run match the team's final evaluation on the 15 unseen reviews (F1 0.67,
precision 100%, recall 50%). Slower laptops will take longer. The M4 figure of about 0.3 s per review
came from the same laptop.
