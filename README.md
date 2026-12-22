# LeadLine: Credit Stress Radar

[![Monthly refresh](https://github.com/AyubKhan04/LeadLine---credit-stress-radar/actions/workflows/monthly-refresh.yml/badge.svg)](https://github.com/AyubKhan04/LeadLine---credit-stress-radar/actions/workflows/monthly-refresh.yml)

Can public data show household credit stress building in Tamil Nadu? LeadLine turns rainfall, Google searches, gold auctions, loan-app reviews and interest rates into a monthly 0 to 100 stress score for four districts, and shows what is driving each score.

### ▶ [Open the live dashboard](https://leadline---credit-stress-radar-8avhl3wzgvqketc4p37fwt.streamlit.app/)

It runs on free hosting. If it is asleep, press **Yes, get this app back up!** and give it a minute.

| Dark mode | Light mode |
|---|---|
| ![The Story page in dark mode: stress index by district from 2020, with known stress episodes shaded](docs/img/screen_story_dark.png) | ![The same Story page in light mode](docs/img/screen_story_light.png) |

The dashboard follows your browser's light or dark setting, and so does the tab icon. Dark mode is soft charcoal with golden yellow; light mode is white with light orange.

![A WhatsApp-style alert explaining why Chennai moved to High](docs/img/screen_alerts.png)

## What the data shows

1. **The index caught the second Covid wave but missed the first lockdown.** It averaged 61 (peak 79) in the Delta wave, and only 38 in the 2020 lockdown.
2. **Searches for pawning jewellery fell during the 2020 lockdown.** Pawn shops and branches were shut. Search data shows people trying to borrow, not hardship itself.
3. **Low rainfall may come before pawn searches by about three months.** Granger p = 0.013, but the value has moved as new months were added, so this is a hint and not proof.

The full analysis, with charts and tables, is in [docs/analysis.md](docs/analysis.md). Figures are from the December 2026 refresh.

## How it works

```mermaid
flowchart LR
  subgraph Sources["Public data, monthly"]
    A[Google Trends]
    B[Rainfall, gold price,<br/>RBI repo rate]
    C[Loan-app reviews]
    D[Gold auction notices<br/>scanned PDFs + OCR]
  end
  Sources --> P[District x month panel]
  P --> X[Analysis<br/>STL, lead-lag, Granger]
  P --> I[Stress index 0-100<br/>with reasons]
  I --> UI[Streamlit dashboard]
  I --> API[FastAPI]
  I --> BI[Power BI star schema]
  I --> N[Anomaly flags and<br/>AI notes, 6 languages]
  GH[[GitHub Actions<br/>5th of every month]] -.-> Sources
```

GitHub Actions collects new data, rebuilds the index and commits the results every month.

## The stress index

Each signal becomes a 0 to 100 sub-score, then the sub-scores are combined with fixed weights. Each is a percentile against the district's own past, so later data never leaks into an earlier month. Gold auctions are the exception: their history is too short, so they are compared with the district's average. When a signal is missing, the others are re-weighted.

| Component | Weight | Signal |
|---|---|---|
| Pawn searches | 30 | Tamil searches for pawning jewellery and jewel loans, year on year |
| Rainfall | 20 | How unusual the last 4 months were, counting both drought and flood |
| Gold auctions | 20 | Accounts in one lender's public auction notices |
| Digital credit | 15 | Loan-app searches and the share of reviews that are complaints |
| Interest rates | 10 | Repo rate and recent hikes |
| Gold price | 5 | Falling prices, which leave gold loans under water |

Bands: Low is under 40, Watch is 40 to 60, High is 60 to 75, and Severe is 75 or more.

## Does it work?

**Backtest against known episodes** ([data](data/processed/stress_index_backtest.csv), December 2026):

| Episode | Average | Peak | Months at High or above |
|---|---|---|---|
| 2020 lockdown, all districts | 38 | 54 | 0 of 16 |
| Delta wave 2021, all districts | 61 | 79 | 9 of 16 |
| RBI rate rises 2022-23, all districts | 46 | 69 | 5 of 44 |
| Cyclone Michaung, Chennai | 59 | 74 | 1 of 3 |
| Cyclone Fengal, Villupuram | 51 | 66 | 1 of 3 |

Months are counted per district.

**Validation:** the index is not yet checked against real loan defaults. The script for comparing it with district bad-loan figures is ready, but those figures have not been entered ([docs/validation.md](docs/validation.md)). Until then, read the score as "how unusual is this month for this district", not as a chance of default.

Other limits:

- The weights are judgement, not fitted, because no public monthly measure of household credit stress exists.
- Only rainfall and gold auctions differ by district. The other signals are statewide, so districts tend to move together.
- Auction data starts in April 2026, and OCR misses some entries, so counts are a minimum.
- The latest month is always partial.

Every source, its licence and its gaps are listed in [docs/data.md](docs/data.md).

## Tech stack

| Area | Tools |
|---|---|
| Data collection | Python, requests, pytrends, Beautiful Soup, pdfplumber, Tesseract OCR |
| Analysis | pandas, statsmodels (STL, Granger causality), Matplotlib |
| Dashboard | Streamlit, Folium, Plotly |
| BI | Star-schema CSVs for Power BI ([guide](docs/powerbi_guide.md)) |
| API | FastAPI: `/districts`, `/score/{district}`, `/history/{district}`, `/whatif` |
| AI (optional) | Gemini or Claude for monthly notes, review labels and questions about the data |
| Automation | GitHub Actions |

Collectors check `robots.txt` and run at low volume. Only counts are committed: reviewer names are never read, and loan numbers never reach git.

## Run it locally

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py      # dashboard, using the data in this repo
uvicorn src.api.main:app --reload   # API docs: http://127.0.0.1:8000/docs
```

To rebuild everything from the sources:

```bash
python run_collectors.py            # add gold_auctions for the auction notices (needs Tesseract)
python -m src.analysis.explore
python -m src.index.stress_index
python -m src.ai.anomaly
python -m src.ai.notes
python -m src.index.powerbi_export
```

AI keys are optional: copy `.env.example` to `.env` and add `GEMINI_API_KEY`. Without one, the notes use rules.

<details>
<summary>Folder layout</summary>

```
data/raw/          downloads and OCR text (git-ignored: may hold personal details)
data/processed/    monthly CSVs, index, flags and notes
data/powerbi/      star-schema CSVs for Power BI
data/external/     district bad-loan figures for validation
src/collectors/    one script per source
src/classify/      review complaint classifier
src/analysis/      panel builder and analysis
src/index/         stress index and Power BI export
src/api/           FastAPI app
src/ai/            anomaly flags, monthly note, ask-the-data
dashboard/         Streamlit app: app.py sets the theme and page list; views/ holds Map, Story, Replay, Alerts
.streamlit/        theme colours and fonts for light and dark mode
i18n/              interface text in 6 languages
```

</details>

## Author

**Ayub Khan**, Data Analyst & AI Engineer · [Portfolio](https://ayubkhan04.github.io) · [GitHub](https://github.com/AyubKhan04)
