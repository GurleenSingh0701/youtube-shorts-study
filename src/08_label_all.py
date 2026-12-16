"""Step 5d: label ALL long videos in the main window with the LLM (title only).

Uses the method that won on the 100 hand labels: qwen3:8b, title only, 10 videos per request.
Input : data/clean/videos_clean.parquet
Output: data/labels/content_labels_all.csv  (video_id, content_label)
Safe to stop and restart: videos already in the output file are skipped.
"""
import json
import time
from pathlib import Path

import ollama
import pandas as pd

MODEL = "qwen3:8b"
BATCH_SIZE = 10
LABELS = ["Tutorial", "Career & jobs", "Tech news", "Other"]
OUT = Path("data/labels/content_labels_all.csv")

PROMPT = """You label YouTube videos from Indian tech-education channels.
Give each video exactly one label:
- Tutorial: teaches a specific skill, tool or topic, including course lectures and full courses.
- Career & jobs: placements, interviews, internships, salary, career advice, learning roadmaps.
- Tech news: news, launches, layoffs, product or trend opinions and reviews.
- Other: anything else, such as vlogs, live Q&A, podcasts, announcements, promotions.
Return a JSON list "labels" with exactly one label per video, in the same order as the videos."""


def answer_shape(n):
    """JSON shape the model must follow: a list of exactly n labels, each one of our 4."""
    return {"type": "object",
            "properties": {"labels": {"type": "array", "items": {"type": "string", "enum": LABELS},
                                      "minItems": n, "maxItems": n}},
            "required": ["labels"]}


def ask_model(titles):
    """Send a list of titles; return the same number of labels, or None if unusable."""
    text = "\n".join(f"{i}. Title: {t}" for i, t in enumerate(titles, start=1))
    response = ollama.chat(model=MODEL,
                           messages=[{"role": "system", "content": PROMPT},
                                     {"role": "user", "content": text}],
                           format=answer_shape(len(titles)), think=False,
                           options={"temperature": 0})
    try:
        labels = json.loads(response.message.content or "")["labels"]
    except (json.JSONDecodeError, KeyError):
        return None
    if len(labels) != len(titles) or any(l not in LABELS for l in labels):
        return None
    return labels


def label_batch(titles):
    """Try the batch twice, then fall back to one title at a time."""
    for _ in range(2):
        labels = ask_model(titles)
        if labels:
            return labels
    return [(ask_model([t]) or ["MISSING"])[0] for t in titles]


# 1. Which videos still need a label?
videos = pd.read_parquet("data/clean/videos_clean.parquet")
todo = videos[~videos["is_short_final"] & videos["in_main_window"]][["video_id", "title"]]
done = set(pd.read_csv(OUT)["video_id"]) if OUT.exists() else set()
todo = todo[~todo["video_id"].isin(done)].reset_index(drop=True)
print(f"Already labelled: {len(done)}  |  To do now: {len(todo)}")

# 2. Label 10 at a time, saving after every batch
OUT.parent.mkdir(parents=True, exist_ok=True)
t_start = time.time()
for start in range(0, len(todo), BATCH_SIZE):
    batch = todo.iloc[start:start + BATCH_SIZE]
    labels = label_batch(batch["title"].tolist())
    pd.DataFrame({"video_id": batch["video_id"], "content_label": labels}).to_csv(
        OUT, mode="a", header=not OUT.exists(), index=False)

    finished = start + len(batch)
    if finished % 200 == 0 or finished == len(todo):    # progress report every 20 batches
        per_video = (time.time() - t_start) / finished
        hours_left = per_video * (len(todo) - finished) / 3600
        print(f"{finished}/{len(todo)} done  |  {per_video:.1f} s per video  |  about {hours_left:.1f} h left")

result = pd.read_csv(OUT)
print(f"\nFinished: {len(result)} videos labelled -> {OUT}")
print(result["content_label"].value_counts().to_string())