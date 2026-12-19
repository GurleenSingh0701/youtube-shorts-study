# Do YouTube Shorts Hurt Long Tutorials?
### A data study of 34 Indian tech-learning channels (2022–2026)

Learning channels on YouTube are posting more and more Shorts. Many creators worry that Shorts pull viewers away from their long tutorials, the videos that actually teach. I collected **25,290 videos** from **34 active channels** with the YouTube Data API. Then I tested one question:

> **When a learning channel posts more Shorts, do its long tutorials get fewer views, or not?**

📄 **Short version for decision-makers:** [Case study memo](reports/case_study.md)

---

## Key findings

| # | Finding | Evidence |
|---|---|---|
| 1 | **Shorts grew fast.** | They went from **14% → 32%** of uploads (2022 → 2025). |
| 2 | **No harm found within channels.** | When a channel's Shorts share rises by 10 points, its long-video views per day change by **−0.4%** (95% CI −4.5% to +4.0%, p = 0.87). |
| 3 | **The result is stable.** | 5 robustness checks all land between **−1.5% and +0.8%**, and none is significant. |
| 4 | **The between-channel gap is misleading.** | Low-Shorts channels get **3.5×** the long-video views of high-Shorts channels (p = 0.18). Within channels the gap disappears, so it reflects the *type* of channel, not the Shorts. |
| 5 | **Channels that started Shorts did worse afterwards.** | All **6 of 6** did worse than comparison channels (median gap −43 points). This is a small case study, and the cause may run the other way: channels that were already falling may have turned to Shorts. |
| 6 | **AI labelling works on a laptop.** | A local LLM (qwen3:8b) labelled **17,353** video titles with **82%** accuracy (macro F1 0.73), beating a keyword baseline (76% / 0.62). |

**Bottom line:** in this data, posting more Shorts does **not** go with weaker long-tutorial views. The scary gap between channels is about channel type, not Shorts.

![Shorts share of uploads over time](reports/figures/chart1_shorts_share.png)

![Within-channel test: Shorts share vs long-video views](reports/figures/chart2_within_channel.png)

---

## Data

| Item | Value |
|---|---|
| Source | YouTube Data API v3 (`channels.list`, `playlistItems.list`, `videos.list`) |
| Channels | 40 collected → **34 analysed** (6 inactive in 2026 dropped) |
| Videos | **25,290** (6,531 Shorts / 18,759 long) |
| Main window | Jan 2022 – Jun 2026 (newer videos haven't had time to collect views) |
| Main test unit | **1,328 channel-months** (with 2+ long videos each) |
| Channel groups | Size: 8 large / 14 mid / 12 small · Shorts share: 16 high / 13 medium / 5 low |

**How Shorts were identified:** each channel's hidden Shorts playlist (`UUSH…`). YouTube's own length rule (≤ 3 min, vertical) disagreed with the playlist on about 500 videos, so the playlist was used as the main label. One channel (AI Upskill) had no Shorts playlist, so the length rule was used for it.

**Key metric:** `views_per_day`, a video's views ÷ days since it was published. This makes old and new videos comparable.

---

## Method

```
01 verify channels ─▶ 02 video IDs + Shorts playlist ─▶ 03 video details ─▶ 04 clean + flags
        │                                                                          │
        ▼                                                                          ▼
  40 channels, 31/31 IDs matched                          SQL (DuckDB): q1–q9 summary tables
                                                                                   │
05 keyword labels ─▶ 06 LLM labels (test on 100) ─▶ 07 evaluate ─▶ 08 label all 17,353
                                                                                   │
                                                                                   ▼
                                                   notebooks/analysis.ipynb (Steps 1–7)
```

**The main test (fixed-effects regression):**

```
log(1 + long-video views per day) ~ Shorts share + channel + calendar month
```

- **Channel fixed effects:** each channel is compared only with itself, so big and small channels don't get mixed up.
- **Month fixed effects:** remove YouTube-wide ups and downs, such as algorithm changes and seasons.
- **Standard errors clustered by channel:** months from the same channel are not treated as independent.
- **Reading the number:** % change per +10 points of Shorts share = `(exp(0.1 × coefficient) − 1) × 100`.

**Supporting tests:**
- A between-channel comparison (Mann–Whitney U).
- A before/after case study of 6 Shorts "starters" against comparison channels.
- A split by content type.
- 5 robustness checks: without the top 1% viral videos, without live streams and premieres, months with 3+ long videos only, large channels only, and small and mid channels only.

![Robustness checks](reports/figures/chart5_robustness.png)

---

## AI labelling: LLM vs keyword rules

To split long videos into **Tutorial / Career & jobs / Tech news / Other**, I compared two methods on **100 hand-labelled videos**.

| Method | Accuracy | Macro F1 | Speed |
|---|---|---|---|
| Keyword rules | 0.76 | 0.62 | instant |
| LLM: title + description | 0.83 | 0.75 | ~5.4 s / video |
| **LLM: title only (chosen)** | **0.82** | **0.73** | **~2.0 s / video** |

- **Model:** `qwen3:8b`, run locally with Ollama. It's free, and no data leaves the laptop.
- **Reliable output:** a JSON schema with an `enum` of the 4 labels, a fixed list length per batch of 10, `temperature 0`, and thinking turned off.
- **Why title only:** it is almost as accurate as title + description and **2.7× faster**.
- **Consistency:** 2,673 videos were labelled twice by accident; the two labels agreed **99.3%** of the time.
- **Final counts:** Tutorial 12,449 · Career & jobs 1,994 · Other 1,840 · Tech news 1,070.
- **Weak spot:** Tech news (F1 0.56) is often confused with Tutorial.

| Content type | % change per +10 pts Shorts | 95% CI | p |
|---|---|---|---|
| Tutorial | +1.1% | −4.1% to +6.6% | 0.68 |
| Career & jobs | +5.5% | +0.8% to +10.4% | 0.02 |

The career result is the only significant one out of several tests, so treat it as **worth checking further**, not as a firm finding.

![Content types](reports/figures/chart4_content_types.png)

---

## Limitations

1. **It shows a link, not a cause.** This is observational data with no experiment.
2. **Public data only.** The API gives total views, not where viewers came from. It can't show whether a Shorts viewer later watched a tutorial.
3. **Views per day is a rough measure.** Older videos have had more time to collect views; the month effects reduce this problem but don't remove it.
4. **YouTube changed how views are counted.** Shorts views changed on 31 Mar 2025, and the API changed again in late 2026. The main test uses long-video views only, so it is less exposed.
5. **Small sample.** 34 channels, only 5 in the low-Shorts group, and 6 starters.
6. **The LLM labels are 82% accurate,** so the content-type split carries some noise.
7. **The channel list is a selection.** Indian tech-learning channels picked by hand, so the results may not apply to other niches.

---

## Project structure

```
youtube-analysis/
├── config/                 channel list + verification notes
├── src/                    Python pipeline (run in order 01 → 08)
│   ├── common.py           shared API client, paths, helpers
│   ├── 01_collect_channels.py
│   ├── 02_collect_video_ids.py
│   ├── 03_collect_video_details.py
│   ├── 04_clean.py
│   ├── 05_label_baseline.py
│   ├── 06_label_llm.py
│   ├── 07_evaluate_labels.py
│   ├── 08_label_all.py
│   └── run_sql.py          runs sql/*.sql → reports/results/*.csv
├── sql/                    DuckDB queries q1–q9 (+ sample for hand labels)
├── data/
│   ├── clean/channels_clean.csv
│   └── labels/             hand labels, LLM labels, starter check
├── notebooks/analysis.ipynb   the full analysis (Steps 1–7)
└── reports/
    ├── case_study.md       1-page memo
    ├── results/            all result tables (CSV)
    └── figures/            charts 1–5
```

> Raw API data (`data/raw/`) and video-level parquet files are **not** included. YouTube's API terms don't allow republishing them. Rerun the pipeline with your own API key to rebuild them.

---

## How to run it

**Requirements:** Python 3.11+, a YouTube Data API v3 key, and [Ollama](https://ollama.com) (only for the labelling steps).

```bash
# 1. Set up
git clone <this-repo-url>
cd youtube-analysis
python -m venv .venv
.venv\Scripts\activate          # Windows   (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env          # then paste your API key into .env

# 2. Collect and clean (about 1,500 API units, well under the 10,000/day free quota)
python src/01_collect_channels.py
python src/02_collect_video_ids.py
python src/03_collect_video_details.py
python src/04_clean.py

# 3. SQL summary tables
python src/run_sql.py sql/

# 4. AI labelling
ollama pull qwen3:8b
python src/05_label_baseline.py
python src/06_label_llm.py
python src/07_evaluate_labels.py
python src/08_label_all.py      # about 10 hours on a laptop; resumable

# 5. Analysis
jupyter notebook notebooks/analysis.ipynb
```

---

## Tools

Python · pandas · DuckDB SQL · statsmodels · SciPy · scikit-learn · matplotlib · Ollama (qwen3:8b) · YouTube Data API v3 · Git

## Author

**Gurleen Singh Bhatia**, M.Sc. Data Science, Chandigarh University (2026)
[LinkedIn](https://www.linkedin.com/in/gurleen-singh-bhatia) · [Portfolio](https://gurleensingh1608-ai.lovable.app/) · [Email](mailto:gurleensingh1608@gmail.com)
