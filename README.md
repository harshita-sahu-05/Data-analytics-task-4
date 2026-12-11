# Task 4: Data Storytelling and Statistical Validation

ApexPlanet Data Analytics internship, Task 4. Builds on Tasks 1 to 3 (cleaning, EDA and BI, segmentation dashboard).

## What is in this folder

| File | Purpose |
|---|---|
| `data_story.md` | Business data story: objective, analysis, conclusions, call to action |
| `hypothesis_testing_summary.md` | Primary hypothesis, test, p-value, confidence interval, business conclusion, 6 secondary tests |
| `01_hypothesis_tests.py` | Reproducible code for all tests, charts and CSV/JSON outputs |
| `outputs/hypothesis_tests.csv`, `.json` | Results of the 7 tests (raw and Holm-adjusted p-values) |
| `charts/` | Four charts used in the deck |
| `linkedin_video_script.md` | 7 to 10 minute stakeholder presentation script, slide by slide |
| `linkedin_post.md` | LinkedIn post (Hinglish and English) |
| `data/` | Input data copied from Tasks 1 and 3 |

The final presentation deck (11 slides, with speaker notes) is a Slides artifact. Export it as PowerPoint or PDF and save it in this folder as `Final_Presentation_Deck.pptx` before pushing to GitHub.

## Headline results

- Premium Bulk orders are 24.2% of orders but 52.5% of revenue (95% bootstrap interval 48.5% to 56.2%).
- Primary hypothesis (Q3 average order value is lower than other quarters): Rs 128,163 vs Rs 142,764, difference Rs 14,602, 95% CI Rs -31,034 to +1,831, Welch t-test p = 0.081. Suggestive, not conclusive.
- Across 7 tests, none is significant after Holm correction.

## Reproduce

```
pip install pandas numpy scipy matplotlib seaborn tabulate
python 01_hypothesis_tests.py
```

## Honest caveats

The dataset looks simulated (very even patterns). Q3 and the Mobile trend were found after looking at the data, so they are treated as exploratory and corrected for multiple testing.
