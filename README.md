# What should Swiggy fix first?
 
A product analysis of 103 public Reddit complaints about Swiggy food delivery, with the data pipeline, dashboard and recommendation behind it.
 
**Answer: refunds for wrong, missing and bad food.** 29 of 103 complaints (28%) describe this problem, and 18 of those 29 involved unsafe food or losing most of the money.
 
![Dashboard showing the top fixable problems](docs/dashboard.png)
 
- **Dashboard:** open `index.html`
- **Recommendation (draft):** [docs/recommendation.md](docs/recommendation.md)
- **Data:** [data/labels.csv](data/labels.csv)
 
## The question
 
Food delivery can go wrong in many ways, and a product team can't fix them all at once. This project asks which problem comes up most in public complaints, has a clear fix, and costs customers the most.
 
## What the data shows
 
The complaints were posted between 2026-01-03 and 2026-12-28.
 
### Problems with one clear fix
 
| Problem | Complaints | Share | Severe |
|---|---:|---:|---:|
| Wrong, missing or bad food without a fair refund | 29 | 28% | 18 |
| Customer pays, or can't cancel free, after Swiggy's side fails | 16 | 16% | 6 |
| Never delivered, refund refused or passed around | 5 | 5% | 5 |
 
The other 53 complaints don't point to a single fix. "Severe" means unsafe food or losing most of the money.
 
### What went wrong first
 
| Category | Complaints | Share | Severe |
|---|---:|---:|---:|
| Wrong, missing or incomplete order | 21 | 20% | 11 |
| Late delivery or wrong ETA | 19 | 18% | 0 |
| Order never arrived or was cancelled on them | 17 | 17% | 9 |
| High or unclear charges | 16 | 16% | 0 |
| Bad, stale or unsafe food | 13 | 13% | 9 |
| Cancellation charge or dispute | 13 | 13% | 6 |
| Other | 4 | 4% | 0 |
 
In 75 of 103 posts, the customer said support did not solve the problem. 11 said they were told to send an email instead.
 
### Examples
 
Paraphrased from public posts:
 
| Problem | What the customer described | Source |
|---|---|---|
| Wrong, missing or bad food without a fair refund | Two large cakes worth Rs 2,800 replaced by two cupcakes; offered Rs 400 | [Post](https://www.reddit.com/r/swiggy/comments/1yrznrd/2800_worth_of_items_missing_and_swiggy_customer/) |
| Wrong, missing or bad food without a fair refund | Completely wrong order worth Rs 572; offered Rs 245 | [Post](https://www.reddit.com/r/bangalorefoodies/comments/1yoyxnv/swiggy_delivered_an_entirely_wrong_order_worth/) |
| Wrong, missing or bad food without a fair refund | Spoiled food; Rs 11 refunded | [Post](https://www.reddit.com/r/swiggy/comments/1qvgwn2/swiggy_fraud_delivered_spoiled_food_then_refund/) |
| Customer pays, or can't cancel free, after Swiggy's side fails | ETA jumped from 15 to 59 minutes after payment; Rs 102 charged to cancel | [Post](https://www.reddit.com/r/swiggy/comments/1v74ffa/swiggytoing_charged_me_102_because_their_app/) |
| Customer pays, or can't cancel free, after Swiggy's side fails | No rider for half an hour; cancelled with a fee nobody mentioned | [Post](https://www.reddit.com/r/swiggy/comments/1usq72r/cancellation_fee_charged_without_confirmation/) |
| Never delivered, refund refused or passed around | Marked delivered but never received; refund refused | [Post](https://www.reddit.com/r/swiggy/comments/1wqxsv1/swiggy_is_having_poor_customer_support/) |
 
## Recommendation
 
**Refund the affected item to the original payment method by default.** Low-value claims from accounts with a normal claim history are refunded straight away. Other claims go to a person, with a stated deadline. A coupon can be a choice, but never the only option.
 
- **Main measure:** share of valid item complaints refunded to the original payment method within 24 hours
- **Must not get worse:** refund cost per order, and share of false claims
- **Test:** launch in one city and compare it with a similar city
 
The [full recommendation](docs/recommendation.md) covers risks, the runner-up and open questions.
 
## How it works
 
```
Reddit search -> clean -> label with AI -> check by hand -> dashboard
```
 
| Step | File | What it does |
|---|---|---|
| 1 | `src/collect.py` | Runs 8 Reddit searches through Monid's API |
| 2 | `src/clean.py` | Removes repeats, off-topic posts and personal details |
| 3 | `src/label.py` | Labels each post with an AI model and a fixed rubric |
| 4 | `src/evaluate.py` | Compares AI labels with labels made by hand |
| 5 | `src/build_dashboard.py` | Builds the dashboard as one HTML page |
 
`src/run_all.py` runs steps 1, 2, 3 and 5 together. The labelling rules are in `src/taxonomy.py`. The code uses only Python's standard library.
 
### How the published data was made
 
The 8 searches returned 200 results, or 168 different posts. Claude, an AI assistant, removed 65 that were off-topic, repeated or empty, then labelled the remaining 103 from their text using the rubric.
 
### Do two AI models agree?
 
The full pipeline was then run separately with Gemini (`gemini-3.1-flash-lite`), using the same searches and similar rules.
 
| | Claude (published) | Gemini |
|---|---:|---:|
| Complaints kept | 103 | 98 |
| Wrong, missing or bad food without a fair refund | 29 (28%) | 37 (38%) |
| Customer pays, or can't cancel free, after Swiggy's side fails | 16 (16%) | 22 (22%) |
| Never delivered, refund refused | 5 (5%) | 15 (15%) |
| Told to send an email | 11 | 21 |
 
Both put the three problems in the same order, but the totals differ. The ranking is more reliable than the exact counts.
 
## Run it yourself
 
To rebuild the dashboard from the published data, you need only Python 3:
 
```
python src/build_dashboard.py
```
 
To run the full pipeline on fresh data, copy `.env.example` to `.env`, add a Monid key and an AI service key, then run:
 
```
python src/run_all.py
```
 
This creates `live.html` and leaves the published data unchanged.
 
## Limits
 
- **Complaints, not orders.** Reddit over-represents unhappy customers. These numbers don't show how often Swiggy orders go wrong.
- **Search words matter.** The top problem stays first if any one search is removed. If the four searches closest to it are all removed, the cancellation problem leads 14 to 5.
- **AI labels.** The labels have not been checked against hand labels yet.
- **Cut-off text.** 39 of the 103 posts were cut at 1,000 characters.
- **No user interviews yet.** The [interview guide](docs/interview_guide.md) is ready to use.
 
## Privacy
 
Full post text and usernames are not published. The data contains paraphrased summaries and links to public posts.
 
## Credits
 
By Siddharth Verma. Built with help from Claude, which wrote the code, labelled the published data and drafted the recommendation.
 
Independent student project, not connected with Swiggy.
 