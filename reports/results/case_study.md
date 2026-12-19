# Case Study: Do Shorts Hurt Long Tutorials on Learning Channels?

**Author:** Gurleen Singh Bhatia · **Date:** December 2026
**Data:** 34 Indian tech-learning channels · 25,290 videos · Jan 2022 – Jun 2026

---

## 1. The decision

A tech-learning creator, or the team running an education channel, has to decide:

> **Should we post more Shorts, or will that pull viewers away from our long tutorials?**

Long tutorials are where these channels teach, build trust and sell courses. If Shorts take views away from them, every Short has a hidden cost.

## 2. Answer in one line

**In this data, posting more Shorts did not go with fewer long-tutorial views.** The large gap between channels comes from the *type* of channel, not from the Shorts.

## 3. What the data shows

| Question | Result | What it means |
|---|---|---|
| Are channels posting more Shorts? | **14% → 32%** of uploads (2022 → 2025) | This is a real shift, so the question matters. |
| Do channels with many Shorts get fewer long-video views? | **Yes, 3.5× fewer** (p = 0.18, not significant) | A first look suggests Shorts are harmful… |
| But within the **same** channel, do months with more Shorts have weaker long videos? | **No: −0.4% per +10 pts** (95% CI −4.5% to +4.0%, p = 0.87) | …but compared with itself, a channel shows no harm. The gap above is about channel type. |
| Does it hold up? | **5 of 5 robustness checks** fall between −1.5% and +0.8% | The result doesn't depend on viral videos, live streams, thin months or channel size. |
| Tutorials only? | **+1.1%** (p = 0.68) | Tutorials show no harm either. |
| Career & jobs videos? | **+5.5%** (p = 0.02) | A possible small *boost*; it needs a second check before anyone acts on it. |

## 4. The warning sign

All **6 channels that started Shorts** during the period did worse afterwards than comparison channels (median gap **−43 points**). For example, Neso Academy's long-video views per day fell from 68.1 to 39.4 (−42%).

**Why this does not overturn the main result:**
- 6 channels is a small sample.
- The cause may run the other way: channels that were already losing views may have turned to Shorts *because of* the drop.
- The main test, across 1,328 channel-months, shows no such effect.

**Still:** it is a reason for a channel to **watch its own long-video numbers** after it starts Shorts, rather than assume it is safe.

## 5. Recommendation

1. **Don't avoid Shorts out of fear of hurting tutorials.** The data gives no evidence that this happens on average.
2. **Measure it on your own channel.** Compare long-video views per day for 3 months before and after a change in Shorts volume, against your own seasonal pattern.
3. **Test Shorts that link to career content.** It is the only content type with a positive signal; run a small, deliberate test before scaling.
4. **Use YouTube Studio's traffic-source data** (not available in the public API). It would show directly whether Shorts viewers go on to watch tutorials, which is the step this study could not observe.

## 6. How it was done

- **Data:** the YouTube Data API v3. 40 channels were checked (all handles verified); 34 were active in 2026. Shorts were identified from each channel's hidden Shorts playlist.
- **Main test:** a fixed-effects regression on 1,328 channel-months. Each channel is compared only with itself, calendar-month effects remove YouTube-wide changes, and errors are clustered by channel.
- **AI labelling:** a local LLM (qwen3:8b via Ollama) sorted 17,353 long videos into 4 content types. It scored 82% accuracy against 100 hand labels, compared with 76% for keyword rules, and agreed with itself on 99.3% of repeat labels.
- **Tools:** Python, DuckDB SQL, pandas, statsmodels, scikit-learn, matplotlib.

## 7. Limits

- The study shows a link, not a cause. There was no experiment.
- Public view counts only; the data can't show where each viewer came from.
- 34 hand-picked Indian tech-learning channels; other niches may behave differently.
- YouTube changed how Shorts views are counted in 2025 and 2026. The main test uses long-video views only, to limit the impact.
- The content-type labels are 82% accurate, so those splits carry some noise.

---

*Full code, SQL and notebook: see the [README](../README.md).*
